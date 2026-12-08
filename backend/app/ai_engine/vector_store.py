"""
StockSense AI — FAISS & Dense Vector Database Engine
Implements dense vector storage, cosine similarity search, metadata filtering,
and persistence with support for FAISS IndexFlatIP and a high-performance NumPy equivalent.
"""

import os
import json
import logging
import numpy as np
from typing import Dict, Any, List, Optional, Tuple

logger = logging.getLogger(__name__)

DEFAULT_INDEX_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "data", "vector_store")
)

class NumpyIndexFlatIP:
    """
    Exact mathematical equivalent to FAISS IndexFlatIP for L2-normalized vectors.
    Computes dense inner products: Score(q, v) = q . v
    """

    def __init__(self, dimension: int = 384):
        self.dimension = dimension
        self.vectors = np.empty((0, dimension), dtype=np.float32)

    @property
    def ntotal(self) -> int:
        return self.vectors.shape[0]

    def add(self, x: np.ndarray):
        """
        Add (N, D) float32 vectors to index.
        """
        if x.ndim == 1:
            x = x.reshape(1, -1)
        if x.shape[1] != self.dimension:
            raise ValueError(f"Vector dimension {x.shape[1]} does not match index dimension {self.dimension}")

        if self.vectors.shape[0] == 0:
            self.vectors = x.astype(np.float32)
        else:
            self.vectors = np.vstack([self.vectors, x.astype(np.float32)])

    def search(self, q: np.ndarray, k: int) -> Tuple[np.ndarray, np.ndarray]:
        """
        Search top k closest vectors by cosine similarity / inner product.
        Returns (distances, indices).
        """
        if self.ntotal == 0:
            return np.empty((1, 0), dtype=np.float32), np.empty((1, 0), dtype=np.int64)

        if q.ndim == 1:
            q = q.reshape(1, -1)

        # Matrix multiply: (1, D) @ (N, D).T -> (1, N)
        scores = np.dot(q, self.vectors.T)[0]

        top_k = min(k, self.ntotal)
        top_indices = np.argsort(scores)[::-1][:top_k]
        top_scores = scores[top_indices]

        return top_scores.reshape(1, -1), top_indices.reshape(1, -1)

class FAISSVectorStore:
    """
    Manages vector index, chunk metadata mappings, search filtering, and disk persistence.
    """

    def __init__(
        self,
        dimension: int = 384,
        index_dir: Optional[str] = None
    ):
        self.dimension = dimension
        self.index_dir = index_dir or DEFAULT_INDEX_DIR
        os.makedirs(self.index_dir, exist_ok=True)

        self.index_path = os.path.join(self.index_dir, "stocksense_vectors.npz")
        self.meta_path = os.path.join(self.index_dir, "stocksense_metadata.json")

        self._has_faiss = False
        self._faiss_index = None
        self._numpy_index = NumpyIndexFlatIP(dimension=dimension)
        self.metadata_store: List[Dict[str, Any]] = []

        self._try_init_faiss()
        self.load_from_disk()

    def clear(self):
        """
        Clear all indexed vectors and metadata in memory.
        """
        self._try_init_faiss()
        self._numpy_index = NumpyIndexFlatIP(dimension=self.dimension)
        self.metadata_store = []
        logger.info("Cleared all vectors and metadata in FAISSVectorStore.")

    def _try_init_faiss(self):
        try:
            import faiss
            self._faiss_index = faiss.IndexFlatIP(self.dimension)
            self._has_faiss = True
            logger.info("Initialized FAISS IndexFlatIP.")
        except Exception:
            self._has_faiss = False
            self._faiss_index = None
            logger.info("FAISS not installed; using StockSense NumpyIndexFlatIP.")

    @property
    def total_vectors(self) -> int:
        return self._faiss_index.ntotal if self._has_faiss else self._numpy_index.ntotal

    def add_documents(
        self,
        vectors: np.ndarray,
        metadatas: List[Dict[str, Any]]
    ) -> List[int]:
        """
        Add vectors and corresponding metadata dicts to the store.
        Returns list of newly assigned embedding indices.
        """
        if len(vectors) == 0:
            return []

        start_idx = self.total_vectors
        if self._has_faiss:
            self._faiss_index.add(vectors.astype(np.float32))
        else:
            self._numpy_index.add(vectors.astype(np.float32))

        assigned_ids = []
        for i, meta in enumerate(metadatas):
            embedding_id = start_idx + i
            meta_copy = dict(meta)
            meta_copy["embedding_id"] = embedding_id
            self.metadata_store.append(meta_copy)
            assigned_ids.append(embedding_id)

        return assigned_ids

    def search(
        self,
        query_vector: np.ndarray,
        top_k: int = 5,
        symbol: Optional[str] = None,
        min_similarity: float = 0.0
    ) -> List[Dict[str, Any]]:
        """
        Find top k matching chunks, with optional company symbol filtering and similarity cutoff.
        """
        if self.total_vectors == 0:
            return []

        # Request more candidates if filtering by symbol
        fetch_k = min(max(top_k * 25, 200) if symbol else top_k, self.total_vectors)

        if self._has_faiss:
            q = query_vector.reshape(1, -1).astype(np.float32)
            distances, indices = self._faiss_index.search(q, fetch_k)
        else:
            distances, indices = self._numpy_index.search(query_vector, fetch_k)

        results = []
        for score, idx in zip(distances[0], indices[0]):
            if idx < 0 or idx >= len(self.metadata_store):
                continue

            sim_score = float(score)
            if sim_score < min_similarity:
                continue

            meta = self.metadata_store[idx]

            # Company symbol filter if requested
            if symbol:
                clean_sym = symbol.upper()
                meta_symbols = meta.get("symbols", [])
                if isinstance(meta_symbols, str):
                    meta_symbols = [meta_symbols]
                meta_symbols_upper = [s.upper() for s in meta_symbols]

                if clean_sym not in meta_symbols_upper:
                    continue

            results.append({
                "chunk_id": meta.get("chunk_id"),
                "embedding_id": meta.get("embedding_id", idx),
                "news_id": meta.get("news_id"),
                "text": meta.get("text"),
                "similarity_score": round(sim_score, 4),
                "symbols": meta.get("symbols", []),
                "publisher": meta.get("publisher"),
                "published_at": meta.get("published_at"),
                "url": meta.get("url"),
                "sentiment": meta.get("sentiment"),
                "event_category": meta.get("event_category")
            })

            if len(results) >= top_k:
                break

        return results

    def save_to_disk(self):
        """
        Serialize index vectors and metadata to disk.
        """
        try:
            # Save vectors
            if self._has_faiss:
                import faiss
                faiss_file = os.path.join(self.index_dir, "stocksense_index.faiss")
                faiss.write_index(self._faiss_index, faiss_file)
            else:
                np.savez_compressed(self.index_path, vectors=self._numpy_index.vectors)

            # Save metadata
            with open(self.meta_path, "w", encoding="utf-8") as f:
                json.dump(self.metadata_store, f, indent=2)

            logger.info(f"Saved {self.total_vectors} vectors and metadata to {self.index_dir}")
        except Exception as e:
            logger.error(f"Failed to save vector store to disk: {e}")

    def load_from_disk(self):
        """
        Restore index and metadata from disk if files exist.
        """
        try:
            # Load metadata
            if os.path.exists(self.meta_path):
                with open(self.meta_path, "r", encoding="utf-8") as f:
                    self.metadata_store = json.load(f)

            # Load vectors
            faiss_file = os.path.join(self.index_dir, "stocksense_index.faiss")
            if self._has_faiss and os.path.exists(faiss_file):
                import faiss
                self._faiss_index = faiss.read_index(faiss_file)
                logger.info(f"Loaded {self._faiss_index.ntotal} vectors from FAISS index.")
            elif os.path.exists(self.index_path):
                data = np.load(self.index_path)
                loaded_vectors = data["vectors"]
                self._numpy_index.vectors = loaded_vectors
                logger.info(f"Loaded {loaded_vectors.shape[0]} vectors into NumPy vector store.")
        except Exception as e:
            logger.warning(f"Could not load vector store from disk: {e}")

    def get_stats(self) -> Dict[str, Any]:
        """
        Summary statistics of the vector index.
        """
        return {
            "total_vectors": self.total_vectors,
            "dimension": self.dimension,
            "engine": "faiss-cpu" if self._has_faiss else "numpy-flat-ip",
            "metadata_records": len(self.metadata_store),
            "storage_directory": self.index_dir
        }

# Singleton instance
vector_store = FAISSVectorStore()

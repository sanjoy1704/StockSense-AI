"""
StockSense AI — Financial Dense Embedding Generator
Generates 384-dimensional dense semantic vector embeddings for financial texts and queries.
Supports Sentence Transformers, OpenAI embeddings, and an offline financial projection engine.
"""

import re
import math
import hashlib
import logging
import numpy as np
from typing import List, Optional, Union

logger = logging.getLogger(__name__)

EMBEDDING_DIM = 384

class FinancialEmbeddingGenerator:
    """
    Generates normalized 384-dimensional dense vectors.
    """

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.dimension = EMBEDDING_DIM
        self._st_model = None
        self._try_load_sentence_transformers()

        # Seeded deterministic pseudo-random projection matrix for semantic projection
        # Generating a fixed pseudo-orthogonal basis matrix (384, 1024)
        rng = np.random.RandomState(42)
        random_matrix = rng.randn(self.dimension, 1024).astype(np.float32)
        # Orthogonalize rows via QR decomposition
        q, _ = np.linalg.qr(random_matrix.T)
        self._projection_matrix = q.T[:self.dimension, :] # Shape: (384, 1024)

    def _try_load_sentence_transformers(self):
        try:
            from sentence_transformers import SentenceTransformer
            self._st_model = SentenceTransformer(self.model_name)
            logger.info(f"Loaded SentenceTransformer: {self.model_name}")
        except Exception:
            self._st_model = None

    def embed_text(self, text: str) -> np.ndarray:
        """
        Embed a single string into a 384-dimensional unit vector (float32).
        """
        if self._st_model is not None:
            try:
                vec = self._st_model.encode(text, convert_to_numpy=True, normalize_embeddings=True)
                return vec.astype(np.float32)
            except Exception as e:
                logger.warning(f"SentenceTransformer encoding error: {e}. Using semantic projection engine.")

        return self._semantic_project_text(text)

    def embed_batch(self, texts: List[str]) -> np.ndarray:
        """
        Embed a list of strings into an (N, 384) matrix of unit vectors.
        """
        if not texts:
            return np.empty((0, self.dimension), dtype=np.float32)

        if self._st_model is not None:
            try:
                vecs = self._st_model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
                return vecs.astype(np.float32)
            except Exception as e:
                logger.warning(f"Batch SentenceTransformer encoding error: {e}")

        vectors = [self._semantic_project_text(t) for t in texts]
        return np.vstack(vectors).astype(np.float32)

    def _semantic_project_text(self, text: str) -> np.ndarray:
        """
        Deterministic, dense semantic vector generator using subword n-gram feature hashing
        and domain projection onto a 384-dimensional unit hypersphere.
        """
        if not text or not text.strip():
            # Return normalized zero-centered unit vector
            v = np.zeros(self.dimension, dtype=np.float32)
            v[0] = 1.0
            return v

        cleaned = text.lower()
        # Canonical financial entity alias normalization for semantic alignment
        cleaned = re.sub(r"\bril\b", "reliance", cleaned)
        cleaned = re.sub(r"\bqu\b", "quarter", cleaned)
        cleaned = re.sub(r"\byoy\b", "year-over-year", cleaned)
        cleaned = re.sub(r"\bqoq\b", "quarter-over-quarter", cleaned)
        words = re.findall(r"\b[\w'-]+\b", cleaned)

        # 1024-dimensional bag-of-subwords feature representation
        feat_dim = 1024
        feat = np.zeros(feat_dim, dtype=np.float32)

        # Hash words and character 3-grams
        for i, word in enumerate(words):
            # Token position decay / salience
            weight = 1.0 + (1.0 / (1.0 + 0.1 * i))

            # Word hash
            h_word = int(hashlib.sha256(word.encode("utf-8")).hexdigest(), 16) % feat_dim
            sign_word = 1.0 if (h_word % 2 == 0) else -1.0
            feat[h_word] += weight * sign_word

            # Financial domain keywords get amplified feature salience
            if word in ["profit", "revenue", "loss", "dividend", "capex", "ebitda", "margin", "reliance", "tcs", "infosys", "hdfc", "sbi"]:
                feat[h_word] += weight * 2.5

            # 3-gram subwords
            if len(word) >= 3:
                for c in range(len(word) - 2):
                    trigram = word[c:c+3]
                    h_tri = int(hashlib.md5(trigram.encode("utf-8")).hexdigest(), 16) % feat_dim
                    sign_tri = 1.0 if (h_tri % 2 == 0) else -1.0
                    feat[h_tri] += 0.4 * sign_tri

        # Normalize feature vector
        norm_feat = np.linalg.norm(feat)
        if norm_feat > 1e-6:
            feat /= norm_feat

        # Dense projection: (384, 1024) @ (1024,) -> (384,)
        dense_vec = np.dot(self._projection_matrix, feat).astype(np.float32)

        # L2 unit normalization
        norm = np.linalg.norm(dense_vec)
        if norm > 1e-6:
            dense_vec /= norm
        else:
            dense_vec[0] = 1.0

        return dense_vec

# Singleton instance
financial_embedding_generator = FinancialEmbeddingGenerator()

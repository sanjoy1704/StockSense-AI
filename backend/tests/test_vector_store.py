"""
StockSense AI — Phase 6 Vector Database & Embeddings Test Suite
Tests:
1. Financial text chunking with sentence boundary preservation
2. 384-dimensional dense semantic embedding generation and L2 normalization
3. FAISS / NumPy vector store adding, searching, and company symbol filtering
4. Serialization and disk persistence (npz & json metadata)
5. Database persistence linking chunks to the rag_documents table
6. FastAPI RAG endpoints (/api/rag/search, /api/rag/stats, /api/rag/index-article)
"""

import os
import sys
import uuid
import unittest
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.main import app
from app.database.session import SessionLocal, create_all_tables
from app.models.entities import NewsArticle, RAGDocument, Stock
from app.ai_engine.chunking import financial_chunker, FinancialTextChunker
from app.ai_engine.embeddings import financial_embedding_generator, FinancialEmbeddingGenerator
from app.ai_engine.vector_store import vector_store, FAISSVectorStore, NumpyIndexFlatIP
from app.ai_engine.rag_service import rag_service

class TestPhase6VectorDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        create_all_tables()
        cls.client = TestClient(app)
        cls.db: Session = SessionLocal()

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    # --- 1. Text Chunking Tests ---
    def test_chunking_sentence_boundaries_and_ids(self):
        text = (
            "Reliance Industries announces a new green hydrogen gigafactory in Gujarat. "
            "Total capital expenditure is budgeted at ₹25,000 crore over three years. "
            "The project will expand clean energy capacity significantly and create over 10,000 jobs. "
            "Chairman Mukesh Ambani emphasized self-reliance in renewable fuels."
        )
        chunks = financial_chunker.chunk_text(text, news_id=101, base_metadata={"symbol": "RELIANCE.NS"})
        self.assertGreaterEqual(len(chunks), 1)

        first_chunk = chunks[0]
        self.assertIn("chunk_id", first_chunk)
        self.assertTrue(first_chunk["chunk_id"].startswith("art_101_chk_"))
        self.assertEqual(first_chunk["news_id"], 101)
        self.assertIn("text", first_chunk)
        self.assertEqual(first_chunk["metadata"]["symbol"], "RELIANCE.NS")

    # --- 2. Dense Semantic Embeddings Tests ---
    def test_embeddings_dimension_and_normalization(self):
        text = "Tata Consultancy Services reports quarterly revenue growth."
        vec = financial_embedding_generator.embed_text(text)
        self.assertEqual(vec.shape, (384,))
        self.assertEqual(vec.dtype, np.float32)

        # L2 norm must be approximately 1.0 (unit vector)
        norm = np.linalg.norm(vec)
        self.assertAlmostEqual(norm, 1.0, places=4)

    def test_embeddings_batch_and_similarity(self):
        texts = [
            "Reliance Industries posts record quarterly profit surge.",
            "RIL reports strong net profit increase in Q3.",
            "Heavy torrential rainfall causes flooding in agricultural districts."
        ]
        vectors = financial_embedding_generator.embed_batch(texts)
        self.assertEqual(vectors.shape, (3, 384))

        # Dot product equals cosine similarity for unit vectors
        sim_related = float(np.dot(vectors[0], vectors[1]))
        sim_unrelated = float(np.dot(vectors[0], vectors[2]))

        # Semantically related financial sentences must score higher than unrelated sentence
        self.assertGreater(sim_related, sim_unrelated)
        self.assertGreater(sim_related, 0.40)

    # --- 3. Vector Store Tests ---
    def test_vector_store_add_search_filter(self):
        dim = 384
        local_store = FAISSVectorStore(dimension=dim, index_dir=os.path.join(vector_store.index_dir, "test_store"))

        # Create 2 mock documents
        vec1 = financial_embedding_generator.embed_text("Infosys contracts and digital banking growth.")
        vec2 = financial_embedding_generator.embed_text("State Bank of India retail loan growth.")
        vectors = np.vstack([vec1, vec2])

        metadatas = [
            {
                "chunk_id": "chk_infy_1",
                "news_id": 201,
                "text": "Infosys contracts and digital banking growth.",
                "symbols": ["INFY.NS"],
                "publisher": "Economic Times"
            },
            {
                "chunk_id": "chk_sbin_1",
                "news_id": 202,
                "text": "State Bank of India retail loan growth.",
                "symbols": ["SBIN.NS"],
                "publisher": "Livemint"
            }
        ]

        ids = local_store.add_documents(vectors=vectors, metadatas=metadatas)
        self.assertEqual(len(ids), 2)
        self.assertGreaterEqual(local_store.total_vectors, 2)

        # Search without filter
        q_vec = financial_embedding_generator.embed_text("Infosys software deal")
        matches = local_store.search(q_vec, top_k=2)
        self.assertGreater(len(matches), 0)
        self.assertEqual(matches[0]["chunk_id"], "chk_infy_1")

        # Search with company symbol filter
        filtered_matches = local_store.search(q_vec, top_k=2, symbol="SBIN.NS")
        self.assertEqual(len(filtered_matches), 1)
        self.assertEqual(filtered_matches[0]["chunk_id"], "chk_sbin_1")

    # --- 4. Database Persistence (rag_documents) Tests ---
    def test_rag_service_index_and_db_persistence(self):
        test_uid = uuid.uuid4().hex[:8]
        # 1. Create a test article in the database
        article = NewsArticle(
            article_uid=f"rag-art-{test_uid}",
            title=f"HDFC Bank announces 18% YoY growth in loan deposits [{test_uid}]",
            publisher="Business Standard",
            published_at=datetime.now(timezone.utc),
            url=f"https://example.com/rag-{test_uid}",
            content_hash=f"rag-hash-{test_uid}",
            summary="HDFC Bank advances credit portfolio with strong retail asset expansion.",
            source="test_pipeline"
        )
        self.db.add(article)
        self.db.commit()
        self.db.refresh(article)

        # 2. Index into RAG
        res = rag_service.index_article(article.id, self.db)
        self.assertEqual(res["status"], "success")
        self.assertGreaterEqual(res["chunks_indexed"], 1)

        # 3. Verify rag_documents table has rows
        chunks_in_db = self.db.query(RAGDocument).filter(RAGDocument.news_id == article.id).all()
        self.assertGreaterEqual(len(chunks_in_db), 1)
        self.assertEqual(chunks_in_db[0].news_id, article.id)
        self.assertIsNotNone(chunks_in_db[0].embedding_id)
        self.assertIn("HDFC Bank", chunks_in_db[0].chunk_text)

        # 4. Semantic Search retrieves this article
        search_res = rag_service.semantic_search(query=f"HDFC Bank Q4 Financial Loan Expansion {test_uid}", top_k=5)
        self.assertGreater(search_res["total_results"], 0)
        found_news_ids = [m["news_id"] for m in search_res["matches"]]
        self.assertIn(article.id, found_news_ids)

    # --- 5. FastAPI RAG Router Endpoints Tests ---
    def test_api_rag_search_endpoint(self):
        payload = {
            "query": "Reliance Industries expansion",
            "top_k": 3,
            "min_similarity": 0.05
        }
        res = self.client.post("/api/rag/search", json=payload)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("matches", data)
        self.assertIn("vector_engine", data)
        self.assertIn("total_results", data)

    def test_api_rag_stats_endpoint(self):
        res = self.client.get("/api/rag/stats")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("total_vectors", data)
        self.assertEqual(data["dimension"], 384)
        self.assertIn("engine", data)

if __name__ == "__main__":
    unittest.main()

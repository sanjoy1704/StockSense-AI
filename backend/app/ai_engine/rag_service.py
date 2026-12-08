"""
StockSense AI — RAG Service & Retrieval Orchestrator
Connects text chunking, dense vector embeddings, FAISS vector storage,
and database persistence (rag_documents) for grounding natural language queries.
"""

import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from app.models.entities import NewsArticle, RAGDocument, Stock, SentimentResult, DetectedEvent
from app.ai_engine.chunking import financial_chunker, FinancialTextChunker
from app.ai_engine.embeddings import financial_embedding_generator, FinancialEmbeddingGenerator
from app.ai_engine.vector_store import vector_store, FAISSVectorStore

logger = logging.getLogger(__name__)

class RAGService:
    """
    Orchestrates RAG ingestion (chunking, embedding, vector storage, DB indexing)
    and semantic vector retrieval with company filtering and evidence citation.
    """

    def __init__(
        self,
        chunker: Optional[FinancialTextChunker] = None,
        embedder: Optional[FinancialEmbeddingGenerator] = None,
        store: Optional[FAISSVectorStore] = None
    ):
        self.chunker = chunker or financial_chunker
        self.embedder = embedder or financial_embedding_generator
        self.store = store or vector_store

    def index_article(self, article_id: int, db: Session) -> Dict[str, Any]:
        """
        Chunk, embed, and store an article in FAISS and the rag_documents database table.
        """
        article = db.query(NewsArticle).filter(NewsArticle.id == article_id).first()
        if not article:
            raise ValueError(f"NewsArticle with ID {article_id} not found.")

        # Check if already indexed in rag_documents
        existing_chunks = db.query(RAGDocument).filter(RAGDocument.news_id == article.id).all()
        if existing_chunks:
            return {
                "status": "already_indexed",
                "article_id": article.id,
                "chunks_count": len(existing_chunks),
                "message": f"Article {article.id} already has {len(existing_chunks)} indexed chunks."
            }

        # Gather metadata
        symbols = [m.stock.symbol for m in article.stock_mappings if m.stock]
        sentiment_label = article.sentiment_results[-1].sentiment_label if article.sentiment_results else "NEUTRAL"
        event_cat = article.detected_events[-1].event_category if article.detected_events else "Market News"

        base_meta = {
            "title": article.title,
            "publisher": article.publisher,
            "published_at": article.published_at.isoformat() if article.published_at else None,
            "url": article.url,
            "symbols": symbols,
            "sentiment": sentiment_label,
            "event_category": event_cat,
            "source": article.source
        }

        # Full narrative text: title + summary + raw_content (if available)
        full_text = f"{article.title}. {article.summary or ''} {article.raw_content or ''}".strip()

        # 1. Chunk document
        chunks = self.chunker.chunk_text(
            text=full_text,
            news_id=article.id,
            base_metadata=base_meta
        )

        if not chunks:
            return {
                "status": "empty_content",
                "article_id": article.id,
                "chunks_count": 0
            }

        chunk_texts = [c["text"] for c in chunks]

        # 2. Generate dense 384-dimensional embeddings
        vectors = self.embedder.embed_batch(chunk_texts)

        # 3. Prepare metadata payloads for FAISS
        metadatas = []
        for c in chunks:
            m = dict(c["metadata"])
            m["chunk_id"] = c["chunk_id"]
            m["news_id"] = article.id
            m["text"] = c["text"]
            metadatas.append(m)

        # 4. Insert into vector store
        assigned_ids = self.store.add_documents(vectors=vectors, metadatas=metadatas)

        # 5. Persist chunk records into database table: rag_documents
        db_records = []
        for c, emb_id in zip(chunks, assigned_ids):
            doc_row = RAGDocument(
                news_id=article.id,
                chunk_id=c["chunk_id"],
                embedding_id=emb_id,
                chunk_text=c["text"]
            )
            db.add(doc_row)
            db_records.append(doc_row)

        db.commit()
        self.store.save_to_disk()

        return {
            "status": "success",
            "article_id": article.id,
            "title": article.title,
            "chunks_indexed": len(chunks),
            "assigned_embedding_ids": assigned_ids,
            "total_vectors_in_store": self.store.total_vectors
        }

    def index_all_unindexed(self, limit: int = 50, db: Session = None) -> Dict[str, Any]:
        """
        Batch index articles that do not have entries in the rag_documents table.
        """
        if db is None:
            raise ValueError("Database session is required.")

        # Articles without RAG documents
        unindexed = db.query(NewsArticle).outerjoin(
            RAGDocument, NewsArticle.id == RAGDocument.news_id
        ).filter(RAGDocument.id.is_(None)).limit(limit).all()

        indexed_count = 0
        total_chunks = 0
        items = []

        for art in unindexed:
            try:
                res = self.index_article(art.id, db)
                if res.get("status") == "success":
                    indexed_count += 1
                    total_chunks += res.get("chunks_indexed", 0)
                    items.append({
                        "article_id": art.id,
                        "title": art.title,
                        "chunks": res.get("chunks_indexed", 0)
                    })
            except Exception as e:
                logger.error(f"Failed to index article ID {art.id} for RAG: {e}")

        return {
            "total_unindexed_found": len(unindexed),
            "articles_indexed": indexed_count,
            "total_chunks_created": total_chunks,
            "indexed_articles": items
        }

    def semantic_search(
        self,
        query: str,
        symbol: Optional[str] = None,
        top_k: int = 5,
        min_similarity: float = 0.15
    ) -> Dict[str, Any]:
        """
        Perform semantic search against indexed financial chunks with verified evidence formatting.
        """
        if not query or not query.strip():
            return {
                "query": "",
                "total_results": 0,
                "matches": [],
                "disclaimer": "Query is empty."
            }

        # 1. Embed user query
        query_vector = self.embedder.embed_text(query)

        # 2. Vector search with optional company symbol filtering
        raw_matches = self.store.search(
            query_vector=query_vector,
            top_k=top_k,
            symbol=symbol,
            min_similarity=min_similarity
        )

        formatted_matches = []
        for m in raw_matches:
            formatted_matches.append({
                "chunk_id": m.get("chunk_id"),
                "news_id": m.get("news_id"),
                "text": m.get("text"),
                "similarity_score": m.get("similarity_score"),
                "symbols": m.get("symbols", []),
                "publisher": m.get("publisher"),
                "published_at": m.get("published_at"),
                "url": m.get("url"),
                "sentiment": m.get("sentiment"),
                "event_category": m.get("event_category")
            })

        return {
            "query": query,
            "filtered_symbol": symbol,
            "total_results": len(formatted_matches),
            "matches": formatted_matches,
            "vector_engine": self.store.get_stats()["engine"],
            "retrieval_timestamp": datetime.now(timezone.utc).isoformat()
        }

# Singleton instance
rag_service = RAGService()

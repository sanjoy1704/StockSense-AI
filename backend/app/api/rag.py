"""
StockSense AI — RAG & Vector Database API Router
Provides semantic search, vector indexing, and grounding endpoints for financial intelligence.
"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.ai_engine.rag_service import rag_service
from app.ai_engine.vector_store import vector_store

router = APIRouter(prefix="/rag", tags=["RAG & Vector Store"])

class SemanticSearchRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=1000, description="Natural language search query or question")
    symbol: Optional[str] = Field(None, description="Optional Indian equity ticker filter (e.g. RELIANCE.NS)")
    top_k: int = Field(5, ge=1, le=20, description="Maximum number of evidence chunks to retrieve")
    min_similarity: float = Field(0.15, ge=0.0, le=1.0, description="Minimum cosine similarity cutoff")

@router.post("/search")
async def semantic_search_chunks(request: SemanticSearchRequest):
    """
    Search indexed financial document chunks using 384-dimensional dense semantic vectors.
    Supports ticker filtering, date relevance, and cosine similarity rankings.
    """
    results = rag_service.semantic_search(
        query=request.query,
        symbol=request.symbol,
        top_k=request.top_k,
        min_similarity=request.min_similarity
    )
    return results

@router.post("/index-article/{article_id}")
async def index_article_for_rag(
    article_id: int,
    db: Session = Depends(get_db)
):
    """
    Chunk, embed, and index an individual news article into FAISS and the rag_documents table.
    """
    try:
        res = rag_service.index_article(article_id=article_id, db=db)
        return res
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"RAG indexing failed: {str(e)}"
        )

@router.post("/index-all")
async def index_all_unindexed_news(
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Batch index all news articles in the database that have not yet been stored in the vector database.
    """
    res = rag_service.index_all_unindexed(limit=limit, db=db)
    return res

@router.get("/stats")
async def get_vector_store_stats():
    """
    Retrieve vector database status, storage engine (FAISS vs NumPy), dimension, and vector count.
    """
    stats = vector_store.get_stats()
    return stats

"""
Independent AI Engine Package
Re-exports the core NLP and financial AI modules.
"""

import sys
import os

# Ensure backend root is in Python path for standalone imports
_pkg_dir = os.path.dirname(os.path.abspath(__file__))
_backend_dir = os.path.dirname(_pkg_dir)
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from app.ai_engine.sentiment import financial_sentiment_analyzer, FinancialSentimentAnalyzer
from app.ai_engine.entity_extractor import company_entity_extractor, CompanyEntityExtractor
from app.ai_engine.event_classifier import financial_event_classifier, FinancialEventClassifier
from app.ai_engine.factor_extractor import financial_factor_extractor, FinancialFactorExtractor
from app.ai_engine.nlp_engine import nlp_engine, StockSenseNLPEngine
from app.ai_engine.chunking import financial_chunker, FinancialTextChunker
from app.ai_engine.embeddings import financial_embedding_generator, FinancialEmbeddingGenerator
from app.ai_engine.vector_store import vector_store, FAISSVectorStore
from app.ai_engine.rag_service import rag_service, RAGService
from app.ai_engine.query_analyzer import financial_query_analyzer, FinancialQueryAnalyzer
from app.ai_engine.context_assembler import context_assembler, ContextAssembler
from app.ai_engine.synthesis_engine import synthesis_engine, SynthesisEngine
from app.ai_engine.chatbot import stocksense_chatbot, StockSenseChatbot

__all__ = [
    "financial_sentiment_analyzer",
    "FinancialSentimentAnalyzer",
    "company_entity_extractor",
    "CompanyEntityExtractor",
    "financial_event_classifier",
    "FinancialEventClassifier",
    "financial_factor_extractor",
    "FinancialFactorExtractor",
    "nlp_engine",
    "StockSenseNLPEngine",
    "financial_chunker",
    "FinancialTextChunker",
    "financial_embedding_generator",
    "FinancialEmbeddingGenerator",
    "vector_store",
    "FAISSVectorStore",
    "rag_service",
    "RAGService",
    "financial_query_analyzer",
    "FinancialQueryAnalyzer",
    "context_assembler",
    "ContextAssembler",
    "synthesis_engine",
    "SynthesisEngine",
    "stocksense_chatbot",
    "StockSenseChatbot"
]

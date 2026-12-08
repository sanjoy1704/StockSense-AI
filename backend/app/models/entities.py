"""
SQLAlchemy Relational Database Models
Implements all 11 tables required by the Master Build Architecture.
"""

from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, Text,
    ForeignKey, BigInteger, UniqueConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.session import Base

# 1. Users Table
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    watchlists = relationship("Watchlist", back_populates="user", cascade="all, delete-orphan")
    chat_sessions = relationship("ChatSession", back_populates="user", cascade="all, delete-orphan")

# 2. Stocks Table
class Stock(Base):
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    exchange = Column(String(20), default="NSE", nullable=False)
    sector = Column(String(100), nullable=True)
    industry = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    prices = relationship("StockPrice", back_populates="stock", cascade="all, delete-orphan")
    news_mappings = relationship("NewsStockMapping", back_populates="stock", cascade="all, delete-orphan")
    watchlist_items = relationship("Watchlist", back_populates="stock", cascade="all, delete-orphan")

# 3. Stock Prices Table (Historical OHLCV)
class StockPrice(Base):
    __tablename__ = "stock_prices"

    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), index=True, nullable=False)
    timestamp = Column(DateTime(timezone=True), index=True, nullable=False)
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(BigInteger, default=0)
    source = Column(String(50), default="yfinance")

    stock = relationship("Stock", back_populates="prices")

# 4. News Articles Table
class NewsArticle(Base):
    __tablename__ = "news_articles"

    id = Column(Integer, primary_key=True, index=True)
    article_uid = Column(String(100), unique=True, index=True, nullable=True)
    title = Column(String(500), nullable=False)
    publisher = Column(String(255), nullable=True)
    published_at = Column(DateTime(timezone=True), index=True, nullable=False)
    url = Column(String(1000), nullable=True)
    content_hash = Column(String(64), unique=True, index=True, nullable=False)
    summary = Column(Text, nullable=True)
    raw_content = Column(Text, nullable=True)
    source = Column(String(50), default="yfinance")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    stock_mappings = relationship("NewsStockMapping", back_populates="news", cascade="all, delete-orphan")
    sentiment_results = relationship("SentimentResult", back_populates="news", cascade="all, delete-orphan")
    detected_events = relationship("DetectedEvent", back_populates="news", cascade="all, delete-orphan")
    rag_documents = relationship("RAGDocument", back_populates="news", cascade="all, delete-orphan")

# 5. News-to-Stock Association Table
class NewsStockMapping(Base):
    __tablename__ = "news_stock_mapping"

    id = Column(Integer, primary_key=True, index=True)
    news_id = Column(Integer, ForeignKey("news_articles.id", ondelete="CASCADE"), index=True, nullable=False)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), index=True, nullable=False)
    relevance_score = Column(Float, default=1.0)

    news = relationship("NewsArticle", back_populates="stock_mappings")
    stock = relationship("Stock", back_populates="news_mappings")

# 6. Sentiment Analysis Results Table
class SentimentResult(Base):
    __tablename__ = "sentiment_results"

    id = Column(Integer, primary_key=True, index=True)
    news_id = Column(Integer, ForeignKey("news_articles.id", ondelete="CASCADE"), index=True, nullable=False)
    sentiment_label = Column(String(20), nullable=False)  # POSITIVE, NEGATIVE, NEUTRAL
    confidence_score = Column(Float, nullable=False)
    model_name = Column(String(100), default="ProsusAI/finbert")
    analysed_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    news = relationship("NewsArticle", back_populates="sentiment_results")

# 7. Detected Events Table
class DetectedEvent(Base):
    __tablename__ = "detected_events"

    id = Column(Integer, primary_key=True, index=True)
    news_id = Column(Integer, ForeignKey("news_articles.id", ondelete="CASCADE"), index=True, nullable=False)
    event_category = Column(String(100), nullable=False)
    confidence_score = Column(Float, default=1.0)
    detected_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    news = relationship("NewsArticle", back_populates="detected_events")

# 8. User Watchlists Table
class Watchlist(Base):
    __tablename__ = "watchlists"
    __table_args__ = (UniqueConstraint("user_id", "symbol", name="uq_user_symbol"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), index=True, nullable=True)
    symbol = Column(String(50), index=True, nullable=False)
    added_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    notes = Column(String(255), nullable=True)

    user = relationship("User", back_populates="watchlists")
    stock = relationship("Stock", back_populates="watchlist_items")

# 9. Chat Sessions Table
class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    title = Column(String(255), default="Market Conversation")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="chat_sessions")
    messages = relationship("ChatHistory", back_populates="session", cascade="all, delete-orphan")

# 10. Chat History Table
class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id", ondelete="CASCADE"), index=True, nullable=False)
    role = Column(String(20), nullable=False)  # user, assistant, system
    content = Column(Text, nullable=False)
    citations_json = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    session = relationship("ChatSession", back_populates="messages")

# 11. RAG Chunks / Document References Table (metadata for FAISS)
class RAGDocument(Base):
    __tablename__ = "rag_documents"

    id = Column(Integer, primary_key=True, index=True)
    news_id = Column(Integer, ForeignKey("news_articles.id", ondelete="CASCADE"), index=True, nullable=True)
    chunk_id = Column(String(100), unique=True, index=True, nullable=False)
    embedding_id = Column(Integer, index=True, nullable=True)  # Pointer to FAISS vector index
    chunk_text = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    news = relationship("NewsArticle", back_populates="rag_documents")

# 12. Stock Risk & Financial Factors Table (Numeric Impact & Predictions per Stock)
class StockRiskFactor(Base):
    __tablename__ = "stock_risk_factors"
    __table_args__ = (UniqueConstraint("symbol", "factor_code", name="uq_stock_factor_code"),)

    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), index=True, nullable=True)
    symbol = Column(String(50), index=True, nullable=False)
    factor_code = Column(String(20), nullable=False)
    factor_name = Column(String(120), nullable=False)
    category = Column(String(40), nullable=False)
    impact_score = Column(Float, nullable=False)
    probability_score = Column(Float, nullable=False)
    predicted_impact_pct = Column(Float, nullable=False)
    horizon = Column(String(40), nullable=False)
    description = Column(Text, nullable=False)
    prediction_summary = Column(Text, nullable=False)
    trend_series_json = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

from typing import List, Optional, Any, Union
from pydantic import BaseModel, Field

EMAIL_REGEX = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

# Health & System Schemas
class HealthResponse(BaseModel):
    status: str = Field(..., description="API operational status")
    service: str = Field(..., description="Service name")
    version: str = Field(..., description="Application version")
    environment: str = Field(..., description="Runtime environment")
    timestamp: str = Field(..., description="ISO 8601 timestamp")
    database_connected: bool = Field(True, description="Database status")
    demo_mode: bool = Field(False, description="Indicates whether the API runs in demo/mock mode")

# Market & Index Schemas
class MarketIndex(BaseModel):
    symbol: str
    name: str
    value: float
    change: float
    percent_change: float
    high: float
    low: float
    status: str
    is_demo: bool = False

class MarketOverviewResponse(BaseModel):
    market_status: str
    last_updated: str
    last_updated_ist: Optional[str] = None
    indices: List[MarketIndex]
    data_source: Optional[str] = None
    is_live: Optional[bool] = False
    is_demo: bool = False
    disclaimer: str

# Candlestick OHLCV Data for TradingView
class CandlestickPoint(BaseModel):
    time: Union[int, str]
    timestamp_ist: Optional[str] = None
    open: float
    high: float
    low: float
    close: float
    volume: Optional[int] = 0

# Stock Summaries & Details
class StockSummary(BaseModel):
    symbol: str
    name: str
    exchange: str
    sector: str
    price: float
    change: float
    percent_change: float
    volume: str
    market_cap: str
    pe_ratio: Optional[float] = None
    sparkline: List[float] = []
    is_demo: bool = False

class StockListResponse(BaseModel):
    total: int
    count: int
    data_source: str
    is_demo: bool = False
    stocks: List[StockSummary]

class StockDetail(BaseModel):
    symbol: str
    name: str
    exchange: str
    sector: str
    description: str
    price: float
    change: float
    percent_change: float
    open: float
    previous_close: float
    day_high: float
    day_low: float
    fifty_two_week_high: float
    fifty_two_week_low: float
    market_cap: str
    pe_ratio: Optional[float] = 24.5
    dividend_yield: Optional[float] = 1.0
    beta: Optional[float] = 1.0
    volume: str
    avg_volume: str = "N/A"
    last_updated: str
    last_updated_ist: Optional[str] = None
    data_source: str
    is_demo: bool = False
    history: List[CandlestickPoint] = []

class HistoryResponse(BaseModel):
    symbol: str
    period: str
    interval: str
    count: int
    data: List[CandlestickPoint]

# News Schemas
class NewsItem(BaseModel):
    id: str
    title: str
    publisher: str
    published_at: str
    url: str
    summary: str
    sentiment: str  # POSITIVE, NEGATIVE, NEUTRAL
    sentiment_score: float
    related_symbols: List[str]
    event_category: str
    is_demo: bool = False

class NewsListResponse(BaseModel):
    total: int
    data_source: str
    is_demo: bool = False
    articles: List[NewsItem]

# --- Phase 3 Auth & User Schemas ---
class UserRegister(BaseModel):
    email: str = Field(..., pattern=EMAIL_REGEX, description="Valid email address")
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=100)
    full_name: Optional[str] = None

class UserLogin(BaseModel):
    email: str = Field(..., min_length=2, max_length=255, description="Email address or username")
    password: str = Field(..., min_length=1)

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    full_name: Optional[str] = None
    is_active: bool
    is_superuser: bool = False
    created_at: Optional[Any] = None

    class Config:
        from_attributes = True

class AdminUserItem(BaseModel):
    id: int
    email: str
    username: str
    full_name: Optional[str] = None
    is_active: bool
    is_superuser: bool = False
    created_at: Optional[Any] = None
    watchlist_count: int = 0
    chat_sessions_count: int = 0

    class Config:
        from_attributes = True

class AdminUsersStats(BaseModel):
    total_users: int
    active_users: int
    inactive_users: int
    admin_users: int
    new_last_7_days: int

class AdminUsersListResponse(BaseModel):
    stats: AdminUsersStats
    count: int
    users: List[AdminUserItem]

class AdminUserUpdateRequest(BaseModel):
    is_active: Optional[bool] = None
    is_superuser: Optional[bool] = None

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

# --- Phase 3 Watchlist Schemas ---
class WatchlistCreate(BaseModel):
    symbol: str
    notes: Optional[str] = None

class WatchlistResponse(BaseModel):
    id: int
    symbol: str
    added_at: Optional[Any] = None
    notes: Optional[str] = None
    price: Optional[float] = None
    change: Optional[float] = None
    percent_change: Optional[float] = None

    class Config:
        from_attributes = True

class WatchlistListResponse(BaseModel):
    total: int
    items: List[WatchlistResponse]

# --- Phase 3 Chat History Schemas ---
class ChatSessionCreate(BaseModel):
    title: Optional[str] = "Market Intelligence Session"

class ChatMessageCreate(BaseModel):
    role: str = Field(..., description="user or assistant")
    content: str
    citations_json: Optional[str] = None

class ChatMessageResponse(BaseModel):
    id: int
    role: str
    content: str
    citations_json: Optional[str] = None
    created_at: Optional[Any] = None

    class Config:
        from_attributes = True

class ChatSessionResponse(BaseModel):
    id: int
    title: str
    created_at: Optional[Any] = None
    messages: List[ChatMessageResponse] = []

    class Config:
        from_attributes = True

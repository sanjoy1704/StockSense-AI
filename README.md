# StockSense AI — Indian Stock Market Intelligence

An AI-powered Indian Stock Market Chatbot and Financial Terminal built for NSE and BSE securities, grounded in financial news, market data, and RAG architecture.

> **Live Demo:** [https://stocksense-ai-qd0n.onrender.com/](https://stocksense-ai-qd0n.onrender.com/)  
> **Repository:** [https://github.com/sanjoy1704/StockSense-AI](https://github.com/sanjoy1704/StockSense-AI)  
> **Current Implementation:** PHASE 8 COMPLETE (Background Processing, Export & Production Hardening)  
> **Notice:** Market data is ingested via `yfinance` with TradingView Lightweight Charts. The system features a complete Retrieval-Augmented Generation (RAG) architecture combining 384-dimensional FAISS vector retrieval, FinBERT sentiment evidence, real-time yfinance market quotes, an authoritative 7-section financial synthesis engine, APScheduler background synchronization, and institutional Markdown/JSON research report export.

---

## 🌟 Features (Phases 1 through 8 Complete)

- **Background Processing & Scheduled Ingestion (`scheduler_service.py`):**
  - **APScheduler In-Process Service:** Recurring daemon jobs for market news ingestion (`news_ingestion`), proactive quote cache warm-up (`market_cache_refresh`), and vector store synchronization (`vector_index_sync`).
  - **Celery & Redis Worker Abstraction:** Abstract `BaseTask` and `CeleryTaskAdapter` documenting and demonstrating seamless transition to distributed Celery workers and Redis message brokers (`redis://localhost:6379/0`) without altering business logic.
  - **Dynamic Task Controls & History:** Thread-safe execution metrics, duration tracking, success/failure counts, ring-buffer run logs, and manual execution triggers (`/api/scheduler/trigger/{task_id}`).

- **Institutional Research & Dialogue Export (`export_service.py`):**
  - **Markdown Report (`.md`):** Institutional-grade research report with Executive Summary, real-time market snapshots, message timeline, unified citations table with source URLs, and SEBI compliance disclaimers.
  - **Structured JSON (`.json`):** Full machine-readable export with session metadata, message turns, parsed citation arrays, and platform provenance.
  - **One-Click Export UI:** Export dropdown in `AIAssistant.jsx` supporting instant file download or clipboard copying for both authenticated sessions and guest inquiries.

- **System Diagnostics & Health Monitoring (`/api/system/status`):**
  - Consolidated operational status across Database (SQLite / MySQL), Market Provider (circuit breaker, cache count), Vector Store (FAISS chunks count, dimensionality), FinBERT AI Engine, and Background Scheduler.

- **Advanced Conversational RAG Pipeline (`ai_engine/`):**
  - **Query Analyzer (`query_analyzer.py`):** Automatically detects user intent (Company-specific, Comparison, Macro, Sector, Financial metrics) and maps target NSE/BSE tickers.
  - **Verified Context Assembler (`context_assembler.py`):** Unifies FAISS semantic vector evidence, live market quotes, and FinBERT sentiment with `[1]`, `[2]` citation markers.
  - **7-Section Financial Synthesizer (`synthesis_engine.py`):** Formulates responses conforming to Section 8:
    1. Executive Summary
    2. Verified Facts & Metrics
    3. Recent Corporate Developments
    4. Market Context & Valuation
    5. FinBERT Sentiment Analysis
    6. Important Risks & Financial Factors
    7. Citations & References
  - **Strict Grounding & Safety Boundaries:** Explicitly returns standardized unavailable guidance when evidence is missing; zero fabricated figures or hallucinations.
  - **Chatbot Orchestrator (`chatbot.py`):** Synchronizes conversation history with `chat_sessions` and `chat_history` tables.
  - **Interactive Terminal Assistant (`AIAssistant.jsx`):** Conversational chat interface with live typing streams, market context pills, quick prompts, and expandable citation drawer with verified publisher links.

- **FAISS Vector Database & Semantic Embeddings (`ai_engine/`):**
  - **FAISS Vector Store (`vector_store.py`):** High-speed dense vector index supporting FAISS `IndexFlatIP` and built-in NumPy equivalent with cosine similarity ranking and metadata persistence.
  - **384-Dimensional Embeddings (`embeddings.py`):** $L_2$-normalized dense vectors with semantic entity aliasing (RIL $\leftrightarrow$ Reliance).
  - **Financial Text Chunker (`chunking.py`):** Sentence-boundary-aware sliding-window chunking that protects financial figures and currency metrics from being fragmented.
  - **RAG Orchestrator (`rag_service.py`):** Synchronizes vector embeddings with the `rag_documents` table in SQLite/MySQL.
  - **Semantic Search in Terminal UI (`AIAssistantPlaceholder.jsx`):** Real-time vector search across indexed Indian market news with similarity scores, publisher citations, and source URLs.

- **FinBERT Financial Sentiment & NLP Engine (`ai_engine/`):**
  - **Sentiment Analysis (`sentiment.py`):** Calibrated financial domain classification (POSITIVE, NEGATIVE, NEUTRAL) with softmax probability distribution, confidence scores, and contextual negation awareness.
  - **Company & Institution Entity Resolver (`entity_extractor.py`):** Multi-alias resolution for Indian equities (RELIANCE.NS, TCS.NS, INFY.NS, etc.), BSE scrip codes, regulators (RBI, SEBI), and indices (^NSEI, ^BSESN, ^NSEBANK, ^CNXIT).
  - **15-Category Event Classifier (`event_classifier.py`):** Classifies news into Earnings results, Revenue growth, Profit decline, M&A, Regulatory changes, RBI policy, Interest-rate changes, Government policy, Corporate expansion, Debt/financial distress, Management changes, Legal issues, Product launches, Dividend announcements, and Other events.
  - **Grounded Factor Extractor (`factor_extractor.py`):** Extracts explicit currency numbers (₹, $, crore, billion) and percentage changes without numerical hallucination.
  - **FinBERT Studio UI (`AIAnalyzerModal.jsx`):** Interactive modal for testing financial news snippets with live sentiment confidence gauges, probability distribution bars, entity tags, and factor breakdowns.

- **Financial News Ingestion & Deduplication Pipeline (`news_service.py`):**
  - Modular `BaseNewsProvider` abstract interface allowing flexible ingestion from Yahoo Finance, RSS, or premium feeds.
  - Deterministic SHA-256 content hashing across title and canonical URL to prevent duplicate articles.
  - Multi-company entity recognition and symbol resolution (`COMPANY_KEYWORD_RULES`) linking news stories to NSE/BSE tickers.
  - Persistent storage across `news_articles` and `news_stock_mapping` junction tables.
  - Ingestion triggers and company-specific news endpoints.

- **Interactive News Intelligence Terminal (`NewsSection.jsx`):**
  - On-demand "Ingest Market News" action with live progress indicator and stats feedback banner.
  - Quick company filter pills (All Equities, Reliance, TCS, Infosys, HDFC Bank, ICICI Bank, SBI, ITC, L&T).
  - Real-time client-side keyword search across headlines and publisher metadata.
  - SHA-256 cryptographic provenance verification badge and verified links to publisher sources.

- **Relational Database Layer (SQLAlchemy & MySQL / SQLite):**
  - Complete relational schema comprising all 11 tables:
    1. `users` (Bcrypt hashed credentials, JWT session identity)
    2. `stocks` (NSE & BSE equity securities universe)
    3. `stock_prices` (Historical OHLCV price records)
    4. `news_articles` (Normalized financial news with SHA-256 deduplication)
    5. `news_stock_mapping` (Many-to-many article-to-ticker mapping)
    6. `sentiment_results` (FinBERT sentiment analysis results)
    7. `detected_events` (Financial event classification)
    8. `watchlists` (User-specific saved stocks with notes)
    9. `chat_sessions` (Conversational sessions)
    10. `chat_history` (Dialogue turns with evidence citations)
    11. `rag_documents` (Chunk text & FAISS vector pointer IDs)
  - Full MySQL DDL script available in [`docs/schema.sql`](file:///C:/Users/Sanjoy%20Mandal/.gemini/antigravity/scratch/StockSense-AI/docs/schema.sql).
  - Resilient database engine connecting to MySQL with automatic local SQLite fallback for dev.

- **Bcrypt Password Security & JWT Bearer Authentication:**
  - Secure registration: `POST /api/auth/register`
  - Secure login: `POST /api/auth/login`
  - Current profile: `GET /api/auth/me`
  - Client-side token storage in `localStorage` with Axios auto-interceptor.

- **Personal Watchlists:**
  - Persistent watchlist storage per user.
  - Live quote lookup on saved watchlist securities.
  - Interactive Star toggle buttons on `StockTable` and `StockDetailModal`.
  - Dedicated Watchlist tab in the terminal sidebar.

- **TradingView Lightweight Charts v5 (`TradingViewChart.jsx`):**
  - High-performance interactive financial charts rendered via WebGL/Canvas.
  - Candlestick & Area line series toggle.
  - Timeframe switcher: **5D**, **1M**, **3M**, **6M**, **1Y**.
  - Volume histogram bars and live crosshair inspection legend.

- **Dedicated Yahoo Finance Provider Layer (`yfinance_provider.py`):**
  - NSE (`.NS`), BSE (`.BO`), BSE numeric codes (`500325.BO`), and indices (`^NSEI`, `^BSESN`, `^NSEBANK`, `^CNXIT`).
  - Thread-safe TTL caching (3 min quotes, 15 min history, 1 hour fundamentals).
  - Fast circuit breaker protecting against DNS timeouts and network drops.
  - Accurate Asia/Kolkata (`IST`) user-facing timestamps.

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 18, Vite 6, Tailwind CSS, TradingView Lightweight Charts v5, Lucide React, Axios |
| **Backend** | Python 3.13, FastAPI 0.141, Pydantic 2.13, Uvicorn 0.52 |
| **Database** | MySQL 8.0, SQLAlchemy 2.1, PyMySQL, SQLite Fallback |
| **Security** | Bcrypt 5.0 (Password Hashing), PyJWT 2.15 (Bearer Tokens) |
| **Market Data** | Yahoo Finance (`yfinance` 1.8.0), Pandas, NumPy |
| **Testing** | Python `unittest`, `fastapi.testclient.TestClient`, live socket HTTP integration |

---

## 🚀 Installation & Execution

### Prerequisites
- Python 3.10+
- Node.js 18+ and npm 9+
- (Optional) MySQL 8.0+ running on `localhost:3306` (defaults to SQLite if MySQL is offline)

### 1. Backend Setup & Run

Open a terminal and navigate to the `backend` directory:

```bash
cd "C:\Users\Sanjoy Mandal\.gemini\antigravity\scratch\StockSense-AI\backend"

# Run the FastAPI server with auto-reload
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

The FastAPI backend will start at:
- **API Base:** `http://127.0.0.1:8000`
- **Interactive Swagger Docs:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`

---

### 2. Frontend Setup & Run

Open a second terminal and navigate to the `frontend` directory:

```bash
cd "C:\Users\Sanjoy Mandal\.gemini\antigravity\scratch\StockSense-AI\frontend"

# Start the Vite development server
npm run dev
```

The Vite dev server will start at:
- **Web App:** `http://localhost:3000` (or `http://localhost:5173`)

To create an optimized production build:
```bash
npm run build
```

---

## 🧪 Running Automated Tests

Run all 71 automated backend, authentication, database, news ingestion, AI engine, FAISS vector store, RAG chatbot, and background scheduler tests:

```bash
cd "C:\Users\Sanjoy Mandal\.gemini\antigravity\scratch\StockSense-AI\backend"

# Run all test modules at once:
python -m unittest discover -s tests -p "test_*.py"

# Or run individual test suites:
python -m unittest tests/test_api.py
python -m unittest tests/test_e2e_http.py
python -m unittest tests/test_auth_and_db.py
python -m unittest tests/test_news_engine.py
python -m unittest tests/test_ai_engine.py
python -m unittest tests/test_vector_store.py
python -m unittest tests/test_rag_chatbot.py
python -m unittest tests/test_phase8_scheduler.py
```

Expected output:
```text
Ran 13 tests in 0.12s (tests/test_api.py) ........ OK
Ran 6 tests in 0.30s (tests/test_e2e_http.py) ... OK
Ran 7 tests in 0.25s (tests/test_auth_and_db.py)  OK
Ran 4 tests in 0.14s (tests/test_news_engine.py)  OK
Ran 16 tests in 0.11s (tests/test_ai_engine.py) . OK
Ran 7 tests in 0.10s (tests/test_vector_store.py) OK
Ran 9 tests in 0.45s (tests/test_rag_chatbot.py)  OK
Ran 9 tests in 0.39s (tests/test_phase8_scheduler.py) OK
----------------------------------------------------------------------
Ran 71 tests in 3.28s (discover) ................ OK
All 71 tests passing!
```

---

## 📡 API Endpoints Reference

| Method | Endpoint | Description | Auth Required |
|---|---|---|---|
| `GET` | `/` | API status, version, and endpoints map | No |
| `GET` | `/api/health` | Health check with database connection flag | No |
| `GET` | `/api/system/status` | Consolidated system diagnostics (DB, FAISS, Cache, Scheduler) | No |
| `POST` | `/api/auth/register` | Register new user account with bcrypt hash | No |
| `POST` | `/api/auth/login` | Authenticate credentials and receive JWT | No |
| `GET` | `/api/auth/me` | Retrieve profile of authenticated user | **Bearer JWT** |
| `GET` | `/api/watchlist` | Get saved stocks in user's watchlist | **Bearer JWT** |
| `POST` | `/api/watchlist` | Add stock to user's watchlist | **Bearer JWT** |
| `DELETE`| `/api/watchlist/{symbol}` | Remove stock from user's watchlist | **Bearer JWT** |
| `POST` | `/api/chat/ask` | Full RAG conversational question answering & grounding | Optional |
| `GET` | `/api/chat/sessions` | List user's conversation threads | **Bearer JWT** |
| `POST` | `/api/chat/sessions` | Create a new conversation thread | **Bearer JWT** |
| `GET` | `/api/chat/sessions/{id}` | Get full conversation messages | **Bearer JWT** |
| `GET` | `/api/chat/sessions/{id}/export` | Export session as Markdown, JSON, or Text report | Optional |
| `POST` | `/api/chat/export-quick` | Export single-turn Q&A research report immediately | No |
| `GET` | `/api/scheduler/status` | Background scheduler state, active jobs, and run metrics | No |
| `POST` | `/api/scheduler/start` | Start or resume background scheduler | No |
| `POST` | `/api/scheduler/pause` | Pause background scheduler execution | No |
| `POST` | `/api/scheduler/trigger/{id}` | Immediately execute background job (news, cache, vector) | No |
| `GET` | `/api/scheduler/tasks` | List background task profiles & Celery adapter info | No |
| `GET` | `/api/market/overview` | Major Indian market indices (^NSEI, ^BSESN, etc.) | No |
| `GET` | `/api/stocks` | List tracked Indian stocks with current quotes | No |
| `GET` | `/api/stocks/search?q={query}` | Search Indian stocks across NSE & BSE | No |
| `GET` | `/api/stocks/{symbol}` | Detailed stock metrics, 52W range, and company profile | No |
| `GET` | `/api/stocks/{symbol}/history` | Historical OHLCV candlestick records for TradingView | No |
| `POST` | `/api/news/ingest` | Ingest, deduplicate (SHA-256), and map Indian news | No |
| `GET` | `/api/news` | List persisted financial news with pagination & filtering | No |
| `GET` | `/api/news/company/{symbol}` | List news specifically mapped to a stock ticker | No |
| `GET` | `/api/news/{id}` | Full article detail, publisher metadata, and source URL | No |
| `POST` | `/api/ai/analyze-text` | Multi-task NLP: FinBERT sentiment, entities, events, factors | No |
| `POST` | `/api/ai/process-article/{id}` | Execute AI pipeline on article and persist in database | No |
| `POST` | `/api/ai/process-all-unprocessed` | Batch annotate unprocessed articles in database | No |
| `GET` | `/api/ai/events` | List all 15 supported financial event categories | No |
| `GET` | `/api/ai/sentiment-summary` | Aggregated macro sentiment distribution across Indian market | No |
| `POST` | `/api/rag/search` | 384-dim semantic vector search with company filter | No |
| `POST` | `/api/rag/index-article/{id}` | Chunk, embed, and index article in FAISS & DB | No |
| `POST` | `/api/rag/index-all` | Batch index all unindexed articles in database | No |
| `GET` | `/api/rag/stats` | Vector store status, dimension, and vector counts | No |
| `GET` | `/api/market/overview` | Major Indian market indices (^NSEI, ^BSESN, etc.) | No |
| `GET` | `/api/stocks` | List tracked Indian stocks with current quotes | No |
| `GET` | `/api/stocks/search?q={query}` | Search Indian stocks across NSE & BSE | No |
| `GET` | `/api/stocks/{symbol}` | Detailed stock metrics, 52W range, and company profile | No |
| `GET` | `/api/stocks/{symbol}/history` | Historical OHLCV candlestick records for TradingView | No |
| `POST` | `/api/news/ingest` | Ingest, deduplicate (SHA-256), and map Indian news | No |
| `GET` | `/api/news` | List persisted financial news with pagination & filtering | No |
| `GET` | `/api/news/company/{symbol}` | List news specifically mapped to a stock ticker | No |
| `GET` | `/api/news/{id}` | Full article detail, publisher metadata, and source URL | No |
| `POST` | `/api/ai/analyze-text` | Multi-task NLP: FinBERT sentiment, entities, events, factors | No |
| `POST` | `/api/ai/process-article/{id}` | Execute AI pipeline on article and persist in database | No |
| `POST` | `/api/ai/process-all-unprocessed` | Batch annotate unprocessed articles in database | No |
| `GET` | `/api/ai/events` | List all 15 supported financial event categories | No |
| `GET` | `/api/ai/sentiment-summary` | Aggregated macro sentiment distribution across Indian market | No |
| `POST` | `/api/rag/search` | 384-dim semantic vector search with company filter | No |
| `POST` | `/api/rag/index-article/{id}` | Chunk, embed, and index article in FAISS & DB | No |
| `POST` | `/api/rag/index-all` | Batch index all unindexed articles in database | No |
| `GET` | `/api/rag/stats` | Vector store status, dimension, and vector counts | No |

---

## 📁 Project Directory Structure

```text
StockSense-AI/
├── .env.example              # Environment variables template
├── .gitignore                # Git ignore rules
├── README.md                 # Project documentation & instructions
├── docs/
│   ├── PROGRESS.md           # Development tracking log & architecture roadmap
│   └── schema.sql            # Complete MySQL 8.0 DDL schema (11 tables)
├── backend/
│   ├── requirements.txt      # Python dependencies
│   ├── app/
│   │   ├── main.py           # FastAPI entry point & CORS configuration
│   │   ├── core/
│   │   │   ├── config.py     # Settings and configuration
│   │   │   └── security.py   # Bcrypt password hashing & JWT authentication
│   │   ├── database/
│   │   │   └── session.py    # SQLAlchemy session factory & fallback engine
│   │   ├── models/
│   │   │   └── entities.py   # All 11 SQLAlchemy table models
│   │   ├── schemas/
│   │   │   └── stock.py      # Pydantic schemas for auth, stocks, and watchlist
│   │   ├── ai_engine/
│   │   │   ├── sentiment.py          # FinBERT financial sentiment analyzer
│   │   │   ├── entity_extractor.py   # Indian company, institution & index extractor
│   │   │   ├── event_classifier.py   # 15-category corporate event classifier
│   │   │   ├── factor_extractor.py   # Grounded financial factor & figures extractor
│   │   │   ├── nlp_engine.py         # Unified NLP orchestrator & DB persistence
│   │   │   ├── chunking.py           # Financial sentence chunker with overlap
│   │   │   ├── embeddings.py         # 384-dimensional dense semantic embeddings
│   │   │   ├── vector_store.py       # FAISS & NumPy dense vector database
│   │   │   ├── rag_service.py        # RAG orchestrator & rag_documents indexer
│   │   │   ├── query_analyzer.py     # Indian ticker & intent analyzer
│   │   │   ├── context_assembler.py  # Multi-source verified context assembler
│   │   │   ├── synthesis_engine.py   # 7-section financial report synthesis engine
│   │   │   └── chatbot.py            # Master conversational RAG orchestrator
│   │   ├── providers/
│   │   │   └── yfinance_provider.py  # Dedicated Yahoo Finance market data provider
│   │   ├── services/
│   │   │   ├── market_data_service.py # Service abstraction layer
│   │   │   ├── news_service.py        # Ingestion, deduplication, & mapping service
│   │   │   ├── scheduler_service.py   # APScheduler & Celery background worker service
│   │   │   ├── export_service.py      # Markdown & JSON research export service
│   │   │   └── demo_data_service.py   # Baseline demo dataset
│   │   └── api/
│   │       ├── health.py     # Health endpoint
│   │       ├── auth.py       # User registration, login, and profile
│   │       ├── watchlist.py  # User watchlist CRUD
│   │       ├── chat.py       # Chat sessions, RAG asking & export endpoints
│   │       ├── market.py     # Market overview endpoint
│   │       ├── stocks.py     # Stock list, search, detail & history endpoints
│   │       ├── news.py       # Financial news endpoint
│   │       ├── ai.py         # AI analysis, event taxonomy & sentiment summary
│   │       ├── rag.py        # Vector search, FAISS indexing & statistics
│   │       ├── scheduler.py  # Background scheduler controls & task triggers
│   │       └── system.py     # Consolidated system diagnostics & health
│   ├── ai_engine/            # Independent AI engine package
│   └── tests/
│       ├── test_api.py       # API unit tests (13 tests)
│       ├── test_e2e_http.py  # Live socket HTTP integration tests (6 tests)
│       ├── test_auth_and_db.py # Database and authentication tests (7 tests)
│       ├── test_news_engine.py # News ingestion & deduplication tests (4 tests)
│       ├── test_ai_engine.py # FinBERT NLP & entity tests (16 tests)
│       ├── test_vector_store.py # FAISS vector store & RAG tests (7 tests)
│       ├── test_rag_chatbot.py # Conversational RAG chatbot tests (9 tests)
│       └── test_phase8_scheduler.py # Background scheduler & export tests (9 tests)
└── frontend/
    ├── package.json          # Frontend packages & scripts
    ├── vite.config.js        # Vite build & proxy configuration
    ├── tailwind.config.js    # Dark financial terminal color palette
    ├── postcss.config.js     # PostCSS configuration
    ├── index.html            # Main HTML document
    └── src/
        ├── index.css         # Global Tailwind & typography styles
        ├── main.jsx          # React DOM entry point wrapped in AuthProvider
        ├── App.jsx           # Master dashboard & tab routing
        ├── context/
        │   └── AuthContext.jsx # Authentication state & JWT handling
        ├── services/
        │   └── api.js        # Axios HTTP client with Bearer interceptors
        └── components/
            ├── Header.jsx                # Top status bar, market clock & user avatar
            ├── Sidebar.jsx               # Terminal navigation with Watchlist badge
            ├── IndexCard.jsx             # Market index cards
            ├── StockTable.jsx            # Equities table with sparklines & Star toggle
            ├── StockDetailModal.jsx      # Slide-over detail view with TradingView chart
            ├── TradingViewChart.jsx      # TradingView Lightweight Charts component
            ├── WatchlistView.jsx         # Dedicated personal watchlist view
            ├── AuthModal.jsx             # Sign In / Register dialog
            ├── NewsSection.jsx           # Financial news feed
            ├── AIAssistant.jsx           # Interactive RAG assistant & report export
            ├── AIAssistantPlaceholder.jsx # RAG assistant wrapper
            ├── AIAnalyzerModal.jsx       # FinBERT sentiment & NLP interactive studio
            ├── TerminalSettings.jsx      # Diagnostics & roadmap
            ├── LoadingState.jsx          # Skeleton loaders
            ├── ErrorState.jsx            # Error alert with retry
            └── EmptyState.jsx            # No-results state
```

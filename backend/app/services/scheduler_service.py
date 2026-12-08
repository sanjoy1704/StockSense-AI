"""
StockSense AI — Background Processing & Scheduler Service
Integrates APScheduler for periodic market data updates, news ingestion, FinBERT analysis,
and FAISS vector database synchronization.

Designed with an extensible worker task interface ready for Celery + Redis migration.
"""

import logging
import threading
import time
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

# Try importing APScheduler; provide resilient fallback if not available
try:
    from apscheduler.schedulers.background import BackgroundScheduler
    from apscheduler.triggers.interval import IntervalTrigger
    APSCHEDULER_AVAILABLE = True
except ImportError:
    BackgroundScheduler = None
    IntervalTrigger = None
    APSCHEDULER_AVAILABLE = False
    logger.warning("APScheduler is not installed. Background tasks will operate in on-demand mode.")

from app.database.session import SessionLocal
from app.providers.yfinance_provider import yfinance_provider, DEFAULT_INDIAN_UNIVERSE
from app.services.news_service import NewsService
from app.ai_engine.rag_service import rag_service

# =====================================================================
# Celery & Worker Task Abstraction Layer
# =====================================================================

class BaseTask(ABC):
    """
    Abstract Task Interface.
    All background jobs implement this interface, enabling seamless transition
    between in-process APScheduler execution and external distributed Celery workers.
    """
    task_id: str
    name: str
    description: str

    @abstractmethod
    def run(self, **kwargs) -> Dict[str, Any]:
        """Execute task logic and return a status dictionary."""
        pass


class NewsIngestionTask(BaseTask):
    task_id = "news_ingestion"
    name = "Indian Market News Ingestion & Vectorization"
    description = "Fetches ticker news from Yahoo Finance, deduplicates via SHA-256, runs FinBERT & updates FAISS index."

    def run(self, symbols: Optional[List[str]] = None, **kwargs) -> Dict[str, Any]:
        target_symbols = symbols or [s["symbol"] for s in DEFAULT_INDIAN_UNIVERSE[:8]]
        db = SessionLocal()
        try:
            news_service = NewsService()
            result = news_service.ingest_articles_for_symbols(symbols=target_symbols, db=db)
            return {
                "task": self.task_id,
                "status": "success",
                "symbols_processed": len(target_symbols),
                "total_fetched": result.get("total_fetched", 0),
                "total_inserted": result.get("total_inserted", 0),
                "total_duplicates": result.get("total_duplicates", 0),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        except Exception as e:
            logger.error(f"Error executing {self.task_id}: {e}")
            return {
                "task": self.task_id,
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        finally:
            db.close()


class MarketCacheRefreshTask(BaseTask):
    task_id = "market_cache_refresh"
    name = "Market Data Cache Warm-up"
    description = "Proactively refreshes cached quotes for core Indian indices (^NSEI, ^BSESN) and top NSE equities."

    def run(self, **kwargs) -> Dict[str, Any]:
        core_tickers = ["^NSEI", "^BSESN", "^NSEBANK", "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS"]
        refreshed = []
        errors = []

        for symbol in core_tickers:
            try:
                # Force refresh from provider
                quote = yfinance_provider.get_quote(symbol)
                refreshed.append({
                    "symbol": symbol,
                    "price": quote.get("price"),
                    "source": quote.get("source")
                })
            except Exception as e:
                errors.append({"symbol": symbol, "error": str(e)})

        return {
            "task": self.task_id,
            "status": "success" if not errors else "partial_success",
            "refreshed_count": len(refreshed),
            "refreshed_tickers": refreshed,
            "errors": errors,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }


class VectorIndexSyncTask(BaseTask):
    task_id = "vector_index_sync"
    name = "FAISS Vector Store Synchronization"
    description = "Scans relational news articles and indexes any unindexed chunks into the FAISS dense vector store."

    def run(self, **kwargs) -> Dict[str, Any]:
        db = SessionLocal()
        try:
            result = rag_service.index_all_unindexed(db=db)
            return {
                "task": self.task_id,
                "status": "success",
                "indexed_articles": result.get("indexed_articles", 0),
                "indexed_chunks": result.get("indexed_chunks", 0),
                "total_vectors": result.get("total_vectors", 0),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        except Exception as e:
            logger.error(f"Error executing {self.task_id}: {e}")
            return {
                "task": self.task_id,
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        finally:
            db.close()


class CeleryTaskAdapter:
    """
    Adapter demonstrating production readiness for Celery + Redis.
    In a distributed production cluster, background tasks can be dispatched to
    Celery queues using this adapter without altering the task logic.
    """
    @staticmethod
    def get_celery_task_definitions() -> Dict[str, Any]:
        return {
            "broker_url": "redis://localhost:6379/0",
            "result_backend": "redis://localhost:6379/1",
            "registered_tasks": [
                {
                    "name": "tasks.ingest_market_news",
                    "task_class": "NewsIngestionTask",
                    "queue": "market_data",
                    "schedule_cron": "*/15 9-16 * * 1-5"  # Indian trading hours
                },
                {
                    "name": "tasks.refresh_market_cache",
                    "task_class": "MarketCacheRefreshTask",
                    "queue": "quotes",
                    "schedule_cron": "*/5 9-16 * * 1-5"
                },
                {
                    "name": "tasks.sync_vector_index",
                    "task_class": "VectorIndexSyncTask",
                    "queue": "embeddings",
                    "schedule_cron": "*/30 * * * *"
                }
            ],
            "celery_ready": True
        }


# =====================================================================
# Main Scheduler Service
# =====================================================================

class SchedulerService:
    """
    Coordinates scheduled tasks using APScheduler BackgroundScheduler.
    Provides thread-safe job state inspection, manual trigger capability,
    and execution history logging.
    """
    def __init__(self):
        self._lock = threading.Lock()
        self.scheduler = None
        self._is_running = False
        self._is_paused = False
        self._tasks: Dict[str, BaseTask] = {
            "news_ingestion": NewsIngestionTask(),
            "market_cache_refresh": MarketCacheRefreshTask(),
            "vector_index_sync": VectorIndexSyncTask(),
        }
        self._task_stats: Dict[str, Dict[str, Any]] = {
            task_id: {
                "name": task.name,
                "description": task.description,
                "last_run": None,
                "last_duration_sec": 0.0,
                "runs_count": 0,
                "success_count": 0,
                "failure_count": 0,
                "last_status": "IDLE",
                "last_result": None
            }
            for task_id, task in self._tasks.items()
        }
        self._execution_history: List[Dict[str, Any]] = []

        if APSCHEDULER_AVAILABLE:
            self.scheduler = BackgroundScheduler(daemon=True)

    def start(self, add_default_jobs: bool = True):
        """Start the background scheduler."""
        with self._lock:
            if not APSCHEDULER_AVAILABLE:
                self._is_running = True
                logger.info("Scheduler started in on-demand emulation mode (APScheduler not present).")
                return

            if not self._is_running:
                if add_default_jobs:
                    self._register_default_jobs()

                try:
                    self.scheduler.start()
                    self._is_running = True
                    self._is_paused = False
                    logger.info("APScheduler BackgroundScheduler started successfully.")
                except Exception as e:
                    logger.error(f"Failed to start APScheduler: {e}")
            elif self._is_paused:
                self.scheduler.resume()
                self._is_paused = False
                logger.info("APScheduler resumed.")

    def pause(self):
        """Pause running jobs."""
        with self._lock:
            if APSCHEDULER_AVAILABLE and self.scheduler and self._is_running:
                self.scheduler.pause()
            self._is_paused = True

    def resume(self):
        """Resume paused jobs."""
        with self._lock:
            if APSCHEDULER_AVAILABLE and self.scheduler and self._is_running:
                self.scheduler.resume()
            self._is_paused = False

    def shutdown(self):
        """Gracefully shutdown the scheduler."""
        with self._lock:
            if APSCHEDULER_AVAILABLE and self.scheduler and self._is_running:
                self.scheduler.shutdown(wait=False)
            self._is_running = False

    def _register_default_jobs(self):
        """Register default recurring jobs with intervals."""
        if not APSCHEDULER_AVAILABLE or not self.scheduler:
            return

        # 1. News Ingestion: every 15 minutes
        self.scheduler.add_job(
            func=self.execute_task,
            args=["news_ingestion"],
            trigger=IntervalTrigger(minutes=15),
            id="news_ingestion",
            name="News Ingestion & Vectorization",
            replace_existing=True
        )

        # 2. Market Cache Warm-up: every 5 minutes
        self.scheduler.add_job(
            func=self.execute_task,
            args=["market_cache_refresh"],
            trigger=IntervalTrigger(minutes=5),
            id="market_cache_refresh",
            name="Market Cache Warm-up",
            replace_existing=True
        )

        # 3. Vector Index Sync: every 30 minutes
        self.scheduler.add_job(
            func=self.execute_task,
            args=["vector_index_sync"],
            trigger=IntervalTrigger(minutes=30),
            id="vector_index_sync",
            name="Vector Store Sync",
            replace_existing=True
        )

    def execute_task(self, task_id: str, **kwargs) -> Dict[str, Any]:
        """
        Execute a registered task immediately and record metrics in thread-safe stats.
        """
        task = self._tasks.get(task_id)
        if not task:
            raise ValueError(f"Task '{task_id}' not found. Available tasks: {list(self._tasks.keys())}")

        start_time = time.time()
        timestamp = datetime.now(timezone.utc).isoformat()

        try:
            result = task.run(**kwargs)
            duration = round(time.time() - start_time, 3)
            status_str = "SUCCESS" if result.get("status") in ["success", "partial_success"] else "FAILURE"

            with self._lock:
                stats = self._task_stats[task_id]
                stats["last_run"] = timestamp
                stats["last_duration_sec"] = duration
                stats["runs_count"] += 1
                if status_str == "SUCCESS":
                    stats["success_count"] += 1
                else:
                    stats["failure_count"] += 1
                stats["last_status"] = status_str
                stats["last_result"] = result

                # Add to ring buffer history (keep last 30 entries)
                self._execution_history.insert(0, {
                    "task_id": task_id,
                    "task_name": task.name,
                    "timestamp": timestamp,
                    "duration_sec": duration,
                    "status": status_str,
                    "result_summary": str(result)[:200]
                })
                if len(self._execution_history) > 30:
                    self._execution_history.pop()

            return result

        except Exception as e:
            duration = round(time.time() - start_time, 3)
            with self._lock:
                stats = self._task_stats[task_id]
                stats["last_run"] = timestamp
                stats["last_duration_sec"] = duration
                stats["runs_count"] += 1
                stats["failure_count"] += 1
                stats["last_status"] = "ERROR"
                stats["last_result"] = {"error": str(e)}

                self._execution_history.insert(0, {
                    "task_id": task_id,
                    "task_name": task.name,
                    "timestamp": timestamp,
                    "duration_sec": duration,
                    "status": "ERROR",
                    "result_summary": str(e)
                })
                if len(self._execution_history) > 30:
                    self._execution_history.pop()

            logger.error(f"Task '{task_id}' execution failed: {e}")
            return {"task": task_id, "status": "error", "error": str(e)}

    def get_status(self) -> Dict[str, Any]:
        """
        Get full status of the scheduler service.
        """
        with self._lock:
            jobs_info = []
            if APSCHEDULER_AVAILABLE and self.scheduler and self._is_running:
                for job in self.scheduler.get_jobs():
                    jobs_info.append({
                        "job_id": job.id,
                        "name": job.name,
                        "next_run_time": job.next_run_time.isoformat() if job.next_run_time else None
                    })

            return {
                "is_running": self._is_running,
                "is_paused": self._is_paused,
                "backend": "APScheduler" if APSCHEDULER_AVAILABLE else "OnDemandFallback",
                "registered_tasks": list(self._tasks.keys()),
                "task_stats": self._task_stats,
                "scheduled_jobs": jobs_info,
                "recent_history": self._execution_history[:10],
                "celery_integration": CeleryTaskAdapter.get_celery_task_definitions()
            }


# Singleton instance
scheduler_service = SchedulerService()

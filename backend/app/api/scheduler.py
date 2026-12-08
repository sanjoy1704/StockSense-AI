"""
StockSense AI — Background Scheduler API Endpoints
Provides real-time inspection, lifecycle controls, and manual execution triggers
for background ingestion, cache refresh, and vector store synchronization tasks.
"""

from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.services.scheduler_service import scheduler_service

router = APIRouter(prefix="/scheduler", tags=["Background Scheduler & Workers"])


class TriggerTaskRequest(BaseModel):
    task_id: str = Field(..., description="ID of task to trigger: news_ingestion, market_cache_refresh, or vector_index_sync")
    symbols: Optional[list] = Field(None, description="Optional custom symbols list for news_ingestion")


@router.get("/status")
async def get_scheduler_status() -> Dict[str, Any]:
    """
    Get real-time operational status of the background task scheduler,
    including running state, registered jobs, last run durations, success/failure counts,
    and Celery production adapter schema.
    """
    return scheduler_service.get_status()


@router.post("/start")
async def start_scheduler() -> Dict[str, Any]:
    """
    Start or resume the background scheduler.
    """
    scheduler_service.start(add_default_jobs=True)
    return {
        "status": "success",
        "message": "Background scheduler started.",
        "scheduler_state": scheduler_service.get_status()
    }


@router.post("/pause")
async def pause_scheduler() -> Dict[str, Any]:
    """
    Pause execution of scheduled background jobs.
    """
    scheduler_service.pause()
    return {
        "status": "success",
        "message": "Background scheduler paused.",
        "scheduler_state": scheduler_service.get_status()
    }


@router.post("/trigger/{task_id}")
async def trigger_task_now(task_id: str) -> Dict[str, Any]:
    """
    Immediately execute a registered background task and return execution metrics.
    Supported task_ids:
    - news_ingestion
    - market_cache_refresh
    - vector_index_sync
    """
    available_tasks = list(scheduler_service._tasks.keys())
    if task_id not in available_tasks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task '{task_id}' not found. Available tasks: {available_tasks}"
        )

    result = scheduler_service.execute_task(task_id)
    return {
        "status": "executed",
        "task_id": task_id,
        "result": result
    }


@router.get("/tasks")
async def list_available_tasks() -> Dict[str, Any]:
    """
    List all background tasks with their descriptions and execution profiles.
    """
    tasks_info = []
    for tid, task in scheduler_service._tasks.items():
        stats = scheduler_service._task_stats.get(tid, {})
        tasks_info.append({
            "task_id": tid,
            "name": task.name,
            "description": task.description,
            "last_run": stats.get("last_run"),
            "runs_count": stats.get("runs_count", 0),
            "success_count": stats.get("success_count", 0),
            "failure_count": stats.get("failure_count", 0),
            "last_status": stats.get("last_status")
        })

    return {
        "total_tasks": len(tasks_info),
        "tasks": tasks_info,
        "celery_ready": True
    }

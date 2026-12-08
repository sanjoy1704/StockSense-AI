from datetime import datetime, timedelta, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.entities import User, Watchlist, ChatSession
from app.schemas.stock import (
    AdminUserItem,
    AdminUsersStats,
    AdminUsersListResponse,
    AdminUserUpdateRequest,
)
from app.core.security import get_current_admin_user

router = APIRouter(prefix="/admin", tags=["Admin Dashboard"])


@router.get("/users", response_model=AdminUsersListResponse)
async def list_registered_users(
    search: Optional[str] = Query(None, description="Filter by name, username, or email"),
    status_filter: str = Query("all", alias="status", description="all, active, or inactive"),
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
):
    """
    Return summary statistics and all registered users with activity counts (Admin only).
    """
    all_users_rows = db.query(User).all()
    now_utc = datetime.now(timezone.utc)
    cutoff_7d = now_utc - timedelta(days=7)

    total_users = len(all_users_rows)
    active_users = sum(1 for u in all_users_rows if u.is_active)
    inactive_users = total_users - active_users
    admin_users = sum(1 for u in all_users_rows if u.is_superuser)
    new_last_7_days = 0
    for u in all_users_rows:
        if u.created_at is not None:
            dt = u.created_at.replace(tzinfo=timezone.utc) if u.created_at.tzinfo is None else u.created_at.astimezone(timezone.utc)
            if dt >= cutoff_7d:
                new_last_7_days += 1

    query = db.query(User)
    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                User.email.ilike(term),
                User.username.ilike(term),
                User.full_name.ilike(term),
            )
        )

    if status_filter == "active":
        query = query.filter(User.is_active.is_(True))
    elif status_filter == "inactive":
        query = query.filter(User.is_active.is_(False))

    filtered_users = query.order_by(User.created_at.desc(), User.id.desc()).all()

    wl_counts = dict(
        db.query(Watchlist.user_id, func.count(Watchlist.id))
        .group_by(Watchlist.user_id)
        .all()
    )
    chat_counts = dict(
        db.query(ChatSession.user_id, func.count(ChatSession.id))
        .group_by(ChatSession.user_id)
        .all()
    )

    items = [
        AdminUserItem(
            id=u.id,
            email=u.email,
            username=u.username,
            full_name=u.full_name,
            is_active=bool(u.is_active),
            is_superuser=bool(u.is_superuser),
            created_at=u.created_at,
            watchlist_count=int(wl_counts.get(u.id, 0)),
            chat_sessions_count=int(chat_counts.get(u.id, 0)),
        )
        for u in filtered_users
    ]

    return AdminUsersListResponse(
        stats=AdminUsersStats(
            total_users=total_users,
            active_users=active_users,
            inactive_users=inactive_users,
            admin_users=admin_users,
            new_last_7_days=new_last_7_days,
        ),
        count=len(items),
        users=items,
    )


@router.patch("/users/{user_id}", response_model=AdminUserItem)
async def update_registered_user(
    user_id: int,
    payload: AdminUserUpdateRequest,
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
):
    """
    Update a registered user's active status or administrator role (Admin only).
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    if user.id == current_admin.id:
        if payload.is_active is False:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Administrators cannot deactivate their own account.",
            )
        if payload.is_superuser is False:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Administrators cannot remove their own admin privileges.",
            )

    if payload.is_active is not None:
        user.is_active = payload.is_active
    if payload.is_superuser is not None:
        user.is_superuser = payload.is_superuser

    db.commit()
    db.refresh(user)

    wl_count = db.query(func.count(Watchlist.id)).filter(Watchlist.user_id == user.id).scalar() or 0
    chat_count = db.query(func.count(ChatSession.id)).filter(ChatSession.user_id == user.id).scalar() or 0

    return AdminUserItem(
        id=user.id,
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        is_active=bool(user.is_active),
        is_superuser=bool(user.is_superuser),
        created_at=user.created_at,
        watchlist_count=int(wl_count),
        chat_sessions_count=int(chat_count),
    )

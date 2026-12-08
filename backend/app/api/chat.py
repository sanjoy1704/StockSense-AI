from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import PlainTextResponse, JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.entities import User, ChatSession, ChatHistory
from app.schemas.stock import (
    ChatSessionCreate, ChatSessionResponse, ChatMessageCreate, ChatMessageResponse
)
from app.core.security import get_current_user, get_optional_current_user
from app.ai_engine.chatbot import stocksense_chatbot
from app.services.export_service import export_service

router = APIRouter(prefix="/chat", tags=["Chat & RAG Assistant"])

class ChatAskRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=1500, description="Natural language financial question")
    session_id: Optional[int] = Field(None, description="Optional existing session ID to append conversation turns")
    symbol: Optional[str] = Field(None, description="Optional focus Indian stock ticker (e.g. RELIANCE.NS)")
    model: Optional[str] = Field("stocksense-4o", description="AI model engine to synthesize response")

@router.post("/ask")
async def ask_stock_assistant(
    request: ChatAskRequest,
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    """
    Full-stack RAG Chatbot:
    1. Analyzes user intent & target Indian equities.
    2. Searches FAISS vector store for semantic evidence chunks.
    3. Fetches live/delayed market data quotes via yfinance.
    4. Evaluates FinBERT sentiment distribution.
    5. Synthesizes a structured 7-section financial report with citations [1], [2].
    6. Persists dialogue turns to chat_sessions and chat_history when session is provided.
    """
    user_id = current_user.id if current_user else None

    response = stocksense_chatbot.answer_question(
        question=request.question,
        session_id=request.session_id,
        symbol=request.symbol,
        user_id=user_id,
        db=db,
        model=request.model
    )
    return response

@router.get("/sessions", response_model=List[ChatSessionResponse])
async def list_chat_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List user's saved conversation sessions.
    """
    sessions = db.query(ChatSession).filter(
        ChatSession.user_id == current_user.id
    ).order_by(ChatSession.updated_at.desc()).all()
    return [ChatSessionResponse.model_validate(s) for s in sessions]

@router.post("/sessions", response_model=ChatSessionResponse, status_code=status.HTTP_201_CREATED)
async def create_chat_session(
    session_in: ChatSessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new chat conversation session.
    """
    new_session = ChatSession(
        user_id=current_user.id,
        title=session_in.title or "Market Intelligence Session"
    )
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return ChatSessionResponse.model_validate(new_session)

@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_chat_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retrieve full conversation history for a specific chat session.
    """
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat session {session_id} not found."
        )

    return ChatSessionResponse.model_validate(session)

@router.post("/sessions/{session_id}/messages", response_model=ChatMessageResponse, status_code=status.HTTP_201_CREATED)
async def add_chat_message(
    session_id: int,
    message_in: ChatMessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Append a user query or assistant response message with citations to session history.
    """
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat session {session_id} not found."
        )

    new_msg = ChatHistory(
        session_id=session.id,
        role=message_in.role,
        content=message_in.content,
        citations_json=message_in.citations_json
    )
    db.add(new_msg)
    db.commit()
    db.refresh(new_msg)
    return ChatMessageResponse.model_validate(new_msg)


class QuickExportRequest(BaseModel):
    question: str
    answer: str
    symbol: Optional[str] = None
    market_context: Optional[Dict[str, Any]] = None
    citations: Optional[List[Dict[str, Any]]] = None
    format: str = Field("markdown", pattern="^(markdown|json|text)$")


@router.get("/sessions/{session_id}/export")
async def export_chat_session(
    session_id: int,
    format: str = Query("markdown", pattern="^(markdown|json|text)$"),
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    """
    Export an entire conversation session as Markdown, JSON, or Text.
    Includes full dialogue history, 7-section financial report structures,
    market quote summaries, verified citations, and SEBI compliance disclaimers.
    """
    query = db.query(ChatSession).filter(ChatSession.id == session_id)
    if current_user:
        query = query.filter(ChatSession.user_id == current_user.id)
    session = query.first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat session {session_id} not found."
        )

    messages = db.query(ChatHistory).filter(
        ChatHistory.session_id == session.id
    ).order_by(ChatHistory.created_at.asc()).all()

    if format == "json":
        data = export_service.export_session_to_json(session, messages)
        return JSONResponse(content=data)
    elif format == "text":
        txt = export_service.export_session_to_text(session, messages)
        return PlainTextResponse(content=txt, media_type="text/plain; charset=utf-8")
    else:
        # Default Markdown
        md = export_service.export_session_to_markdown(session, messages)
        return PlainTextResponse(content=md, media_type="text/markdown; charset=utf-8")


@router.post("/export-quick")
async def export_quick_report(request: QuickExportRequest):
    """
    Export a single question & answer response immediately as Markdown, JSON, or Text
    without requiring a saved session.
    """
    response_data = {
        "answer": request.answer,
        "symbol": request.symbol,
        "market_context": request.market_context,
        "citations": request.citations or []
    }

    if request.format == "json":
        data = export_service.export_quick_report(request.question, response_data, format_type="json")
        return JSONResponse(content=data)
    elif request.format == "text":
        data = export_service.export_quick_report(request.question, response_data, format_type="text")
        return PlainTextResponse(content=data, media_type="text/plain; charset=utf-8")
    else:
        md = export_service.export_quick_report(request.question, response_data, format_type="markdown")
        return PlainTextResponse(content=md, media_type="text/markdown; charset=utf-8")


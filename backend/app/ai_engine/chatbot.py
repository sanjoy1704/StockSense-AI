"""
StockSense AI — Conversational Intelligence Chatbot Orchestrator
Connects Query Analysis, Multi-Source RAG Context Assembly, Grounded Synthesis,
and Database Session Persistence into a unified conversational pipeline.
"""

import json
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from app.models.entities import ChatSession, ChatHistory, User, Stock, StockRiskFactor
from app.ai_engine.query_analyzer import financial_query_analyzer, FinancialQueryAnalyzer
from app.ai_engine.context_assembler import context_assembler, ContextAssembler
from app.ai_engine.synthesis_engine import synthesis_engine, SynthesisEngine

logger = logging.getLogger(__name__)

class StockSenseChatbot:
    """
    Master conversational financial assistant engine for Indian Equities.
    """

    def __init__(
        self,
        query_analyzer: Optional[FinancialQueryAnalyzer] = None,
        assembler: Optional[ContextAssembler] = None,
        synthesizer: Optional[SynthesisEngine] = None
    ):
        self.query_analyzer = query_analyzer or financial_query_analyzer
        self.assembler = assembler or context_assembler
        self.synthesizer = synthesizer or synthesis_engine

    def answer_question(
        self,
        question: str,
        session_id: Optional[int] = None,
        symbol: Optional[str] = None,
        user_id: Optional[int] = None,
        db: Optional[Session] = None,
        model: Optional[str] = "stocksense-4o"
    ) -> Dict[str, Any]:
        """
        Execute full RAG question-answering workflow with optional session persistence.
        """
        # 1. Query Analysis & Intent Classification
        query_plan = self.query_analyzer.analyze_query(question, explicit_symbol=symbol)

        # 2. Multi-Source Verified Context Assembly (FAISS + yfinance + FinBERT)
        context = self.assembler.assemble_context(
            query=question,
            query_plan=query_plan,
            top_k=4
        )

        # 3. Grounded Financial Answer Synthesis
        synthesis = self.synthesizer.synthesize_answer(
            query=question,
            assembled_context=context,
            model=model
        )

        active_session_id = session_id

        # 4. Persistence into chat_sessions and chat_history
        if db is not None:
            try:
                active_session = None
                if session_id:
                    active_session = db.query(ChatSession).filter(ChatSession.id == session_id).first()

                # If no session or session not found, create new session if user_id or guest
                if not active_session and user_id:
                    clean_title = (question[:36] + "...") if len(question) > 36 else question
                    active_session = ChatSession(
                        user_id=user_id,
                        title=clean_title
                    )
                    db.add(active_session)
                    db.flush()

                if active_session:
                    active_session_id = active_session.id
                    # Update session title if default
                    if active_session.title == "Market Conversation":
                        active_session.title = (question[:36] + "...") if len(question) > 36 else question
                    active_session.updated_at = datetime.now(timezone.utc)

                    # Persist user question
                    user_msg = ChatHistory(
                        session_id=active_session.id,
                        role="user",
                        content=question
                    )
                    db.add(user_msg)

                    # Persist assistant response with citations
                    assistant_msg = ChatHistory(
                        session_id=active_session.id,
                        role="assistant",
                        content=synthesis["answer"],
                        citations_json=json.dumps(synthesis.get("citations", []))
                    )
                    db.add(assistant_msg)
                    db.commit()

            except Exception as e:
                logger.error(f"Failed to persist chat session/messages: {e}")
                db.rollback()

            # Persist stock-specific numeric Risk & Financial Factors into stock_risk_factors
            risk_factors = synthesis.get("risk_factors", [])
            if risk_factors:
                try:
                    target_sym = risk_factors[0].get("symbol")
                    stock_row = db.query(Stock).filter(Stock.symbol == target_sym).first() if target_sym else None
                    for rf in risk_factors:
                        existing_rf = db.query(StockRiskFactor).filter(
                            StockRiskFactor.symbol == rf["symbol"],
                            StockRiskFactor.factor_code == rf["factor_code"]
                        ).first()
                        trend_json = json.dumps(rf.get("trend_series", []))
                        if existing_rf:
                            existing_rf.stock_id = stock_row.id if stock_row else existing_rf.stock_id
                            existing_rf.factor_name = rf["factor_name"]
                            existing_rf.category = rf["category"]
                            existing_rf.impact_score = float(rf["impact_score"])
                            existing_rf.probability_score = float(rf["probability_score"])
                            existing_rf.predicted_impact_pct = float(rf["predicted_impact_pct"])
                            existing_rf.horizon = rf["horizon"]
                            existing_rf.description = rf["description"]
                            existing_rf.prediction_summary = rf["prediction_summary"]
                            existing_rf.trend_series_json = trend_json
                            existing_rf.updated_at = datetime.now(timezone.utc)
                        else:
                            db.add(StockRiskFactor(
                                stock_id=stock_row.id if stock_row else None,
                                symbol=rf["symbol"],
                                factor_code=rf["factor_code"],
                                factor_name=rf["factor_name"],
                                category=rf["category"],
                                impact_score=float(rf["impact_score"]),
                                probability_score=float(rf["probability_score"]),
                                predicted_impact_pct=float(rf["predicted_impact_pct"]),
                                horizon=rf["horizon"],
                                description=rf["description"],
                                prediction_summary=rf["prediction_summary"],
                                trend_series_json=trend_json,
                            ))
                    db.commit()
                except Exception as rf_err:
                    logger.warning(f"Failed to persist stock risk factors: {rf_err}")
                    db.rollback()

        return {
            "session_id": active_session_id,
            "answer": synthesis["answer"],
            "citations": synthesis.get("citations", []),
            "market_context": synthesis.get("market_context", {}),
            "risk_factors": synthesis.get("risk_factors", []),
            "query_plan": query_plan,
            "engine": synthesis.get("engine", "StockSense RAG"),
            "model": model or "stocksense-4o",
            "disclaimer": synthesis.get("disclaimer"),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

# Singleton instance
stocksense_chatbot = StockSenseChatbot()

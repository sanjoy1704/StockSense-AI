"""
StockSense AI — Research Report & Conversation Export Service
Provides structured export of conversations and research queries into Markdown, JSON, and Text formats,
including financial market context, verified citations table, and regulatory compliance disclaimers.
"""

import json
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from app.models.entities import ChatSession, ChatHistory
from app.providers.yfinance_provider import yfinance_provider

class ExportService:
    """
    Handles formatting and export of conversational intelligence sessions.
    """

    @staticmethod
    def export_session_to_markdown(session: ChatSession, messages: List[ChatHistory]) -> str:
        """
        Generate a Markdown Research Report.
        """
        now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        lines = [
            f"# StockSense AI — Financial Intelligence Research Report",
            f"**Session:** {session.title}",
            f"**Session ID:** `{session.id}`",
            f"**Exported At:** {now_utc}",
            f"**Platform:** StockSense AI v0.8.0 (Indian Equities — NSE/BSE)",
            "",
            "---",
            ""
        ]

        # Gather citations across all messages
        all_citations: List[Dict[str, Any]] = []

        for idx, msg in enumerate(messages, 1):
            role_title = "User Inquiry" if msg.role == "user" else "StockSense AI Analysis"
            msg_time = msg.created_at.strftime("%Y-%m-%d %H:%M:%S UTC") if msg.created_at else now_utc
            lines.append(f"### {idx}. {role_title} ({msg_time})")
            lines.append("")
            lines.append(msg.content.strip())
            lines.append("")

            # Parse citations if available
            if msg.citations_json:
                try:
                    c_data = json.loads(msg.citations_json) if isinstance(msg.citations_json, str) else msg.citations_json
                    if isinstance(c_data, list):
                        for c in c_data:
                            if c not in all_citations:
                                all_citations.append(c)
                except Exception:
                    pass

        # Append unified citations section if present
        if all_citations:
            lines.append("---")
            lines.append("## Verified Evidence & Citation Index")
            lines.append("| Index | Title / Topic | Publisher | Published Date | Source Link |")
            lines.append("| :--- | :--- | :--- | :--- | :--- |")
            for c in all_citations:
                cid = c.get("citation_id") or c.get("id", "N/A")
                title = (c.get("title") or c.get("chunk_text", "Article Snippet"))[:60].replace("|", "-")
                publisher = c.get("publisher", "Yahoo Finance")
                pub_date = c.get("published_at", "N/A")[:10]
                url = c.get("url", "#")
                link_md = f"[Open Source]({url})" if url and url != "#" else "Archive"
                lines.append(f"| `[{cid}]` | {title} | {publisher} | {pub_date} | {link_md} |")
            lines.append("")

        # Append SEBI / Regulatory Disclaimer
        lines.append("---")
        lines.append("### Regulatory & Compliance Disclaimer")
        lines.append(
            "> **NOTICE:** This report was generated automatically by StockSense AI for research and educational purposes only. "
            "It does not constitute investment, financial, tax, or legal advice, nor an endorsement or solicitation under "
            "SEBI (Investment Advisers) Regulations, 2013. Stock market investments are subject to market risks. "
            "Please read all scheme-related and financial disclosure documents carefully and consult a SEBI-registered "
            "financial adviser before making investment decisions."
        )
        lines.append("")

        return "\n".join(lines)

    @staticmethod
    def export_session_to_json(session: ChatSession, messages: List[ChatHistory]) -> Dict[str, Any]:
        """
        Generate structured JSON export.
        """
        msg_list = []
        for msg in messages:
            citations = []
            if msg.citations_json:
                try:
                    citations = json.loads(msg.citations_json) if isinstance(msg.citations_json, str) else msg.citations_json
                except Exception:
                    citations = []

            msg_list.append({
                "id": msg.id,
                "role": msg.role,
                "content": msg.content,
                "citations": citations,
                "created_at": msg.created_at.isoformat() if msg.created_at else None
            })

        return {
            "session": {
                "id": session.id,
                "title": session.title,
                "user_id": session.user_id,
                "created_at": session.created_at.isoformat() if session.created_at else None,
                "updated_at": session.updated_at.isoformat() if session.updated_at else None
            },
            "messages_count": len(msg_list),
            "messages": msg_list,
            "export_metadata": {
                "platform": "StockSense AI",
                "version": "0.8.0",
                "exported_at": datetime.now(timezone.utc).isoformat(),
                "disclaimer": "Educational and research intelligence only. Not SEBI registered investment advice."
            }
        }

    @staticmethod
    def export_session_to_text(session: ChatSession, messages: List[ChatHistory]) -> str:
        """
        Generate plain text format.
        """
        now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        lines = [
            f"STOCKSENSE AI — FINANCIAL RESEARCH SUMMARY",
            f"Session Title: {session.title}",
            f"Session ID: {session.id}",
            f"Exported At: {now_utc}",
            "=" * 70,
            ""
        ]

        for idx, msg in enumerate(messages, 1):
            role = "USER" if msg.role == "user" else "STOCKSENSE AI"
            lines.append(f"[{idx}] {role}:")
            lines.append(msg.content.strip())
            lines.append("-" * 70)
            lines.append("")

        lines.append("DISCLAIMER: Educational and research purposes only. Not investment advice.")
        return "\n".join(lines)

    @classmethod
    def export_quick_report(cls, question: str, response_data: Dict[str, Any], format_type: str = "markdown") -> Any:
        """
        Generate an immediate export for a single question/answer response without needing a saved session.
        """
        answer = response_data.get("answer", "")
        citations = response_data.get("citations", [])
        symbol = response_data.get("symbol")
        market_context = response_data.get("market_context")

        if format_type == "json":
            return {
                "question": question,
                "focus_symbol": symbol,
                "market_context": market_context,
                "answer": answer,
                "citations": citations,
                "exported_at": datetime.now(timezone.utc).isoformat(),
                "platform": "StockSense AI v0.8.0"
            }

        now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        lines = [
            "# StockSense AI — Spot Financial Intelligence Report",
            f"**Inquiry:** {question}",
            f"**Generated At:** {now_utc}",
            f"**Target Equity:** `{symbol}`" if symbol else "**Scope:** Indian Equities (NSE/BSE)",
            "",
            "---",
            ""
        ]

        if market_context and isinstance(market_context, dict):
            lines.append("### Real-Time Market Snapshot")
            p = market_context.get("price")
            p_str = f"₹{p:,.2f}" if p else "N/A"
            chg = market_context.get("change_percent")
            chg_str = f"{chg:+.2f}%" if chg is not None else "N/A"
            lines.append(f"- **Current Quote:** {p_str} ({chg_str})")
            if market_context.get("fifty_two_week"):
                ftw = market_context["fifty_two_week"]
                lines.append(f"- **52-Week Range:** ₹{ftw.get('low', 'N/A')} – ₹{ftw.get('high', 'N/A')}")
            if market_context.get("pe_ratio"):
                lines.append(f"- **P/E Ratio:** {market_context['pe_ratio']}")
            lines.append("")

        lines.append("### Intelligence Assessment")
        lines.append(answer)
        lines.append("")

        if citations:
            lines.append("---")
            lines.append("### Verified Evidence Citations")
            for c in citations:
                cid = c.get("citation_id") or c.get("id", "N/A")
                title = c.get("title", "Evidence Snippet")
                publisher = c.get("publisher", "Yahoo Finance")
                url = c.get("url", "#")
                lines.append(f"- `[{cid}]` **{title}** ({publisher}) — [Source Link]({url})")
            lines.append("")

        lines.append("---")
        lines.append("> **DISCLAIMER:** For educational and research purposes only. Not investment advice.")
        return "\n".join(lines)


export_service = ExportService()

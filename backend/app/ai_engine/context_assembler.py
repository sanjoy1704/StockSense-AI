"""
StockSense AI — Multi-Source Verified Context Assembler
Combines retrieved FAISS vector chunks, real-time yfinance market quotes,
and FinBERT sentiment evidence into a grounded, citation-indexed context payload.
"""

import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

from app.ai_engine.rag_service import rag_service
from app.providers.yfinance_provider import yfinance_provider

logger = logging.getLogger(__name__)

class ContextAssembler:
    """
    Builds a grounded, verified evidence context combining dense vector retrieval,
    live market metrics from yfinance, and FinBERT sentiment annotations.
    """

    def assemble_context(
        self,
        query: str,
        query_plan: Dict[str, Any],
        top_k: int = 4
    ) -> Dict[str, Any]:
        """
        Assemble verified multi-source context payload.
        """
        symbols = query_plan.get("all_symbols", [])
        is_comparison = query_plan.get("is_comparison", False)
        intent = query_plan.get("intent")

        retrieved_chunks = []
        citations = []

        # 1. Retrieve Vector Evidence
        if intent == "CONVERSATIONAL":
            # Conversational greetings & assistance queries do not search vector evidence
            retrieved_chunks = []
        elif intent == "MACRO_POLICY":
            # For macro / RBI policy queries, only accept chunks directly relevant to macro economics
            res = rag_service.semantic_search(query=query, top_k=top_k, min_similarity=0.45)
            macro_keywords = ("rbi", "repo", "inflation", "monetary", "policy", "interest rate", "gdp", "budget", "liquidity")
            macro_matches = [
                m for m in res.get("matches", [])
                if any(k in (m.get("text", "")).lower() for k in macro_keywords)
            ]
            retrieved_chunks = macro_matches
        elif is_comparison and len(symbols) >= 2:
            # Multi-company retrieval: split budget across companies
            for sym in symbols[:2]:
                res = rag_service.semantic_search(query=query, symbol=sym, top_k=2)
                retrieved_chunks.extend(res.get("matches", []))
        else:
            primary_sym = query_plan.get("primary_symbol")
            res = rag_service.semantic_search(query=query, symbol=primary_sym, top_k=top_k)
            retrieved_chunks.extend(res.get("matches", []))

        # Filter out synthetic test fixtures if real documents exist
        clean_chunks = []
        for ch in retrieved_chunks:
            txt = f"{ch.get('publisher', '')} {ch.get('text', '')}"
            if "Unique Test Article" in txt or "[343129bb]" in txt or "[cbeca008]" in txt:
                continue
            clean_chunks.append(ch)
        if clean_chunks:
            retrieved_chunks = clean_chunks

        # Format Citations
        for i, chunk in enumerate(retrieved_chunks, start=1):
            cit = {
                "citation_num": i,
                "label": f"[{i}]",
                "chunk_id": chunk.get("chunk_id"),
                "publisher": chunk.get("publisher", "Financial Wire"),
                "published_at": chunk.get("published_at"),
                "url": chunk.get("url"),
                "symbols": chunk.get("symbols", []),
                "sentiment": chunk.get("sentiment", "NEUTRAL"),
                "event_category": chunk.get("event_category", "Market News"),
                "similarity_score": chunk.get("similarity_score", 0.0),
                "snippet": chunk.get("text", "")[:150] + "..."
            }
            citations.append(cit)

        # 2. Retrieve Market Data via yfinance Provider
        market_data_map: Dict[str, Any] = {}
        if query_plan.get("requires_market_data", True):
            for sym in symbols[:3]:
                try:
                    quote = yfinance_provider.get_quote(sym)
                    market_data_map[sym] = {
                        "symbol": quote.get("symbol", sym),
                        "price": quote.get("price"),
                        "change": quote.get("change"),
                        "change_percent": quote.get("change_percent") if quote.get("change_percent") is not None else quote.get("percent_change"),
                        "currency": quote.get("currency", "INR"),
                        "high_52w": quote.get("fifty_two_week_high") if quote.get("fifty_two_week_high") is not None else quote.get("high_52w"),
                        "low_52w": quote.get("fifty_two_week_low") if quote.get("fifty_two_week_low") is not None else quote.get("low_52w"),
                        "pe_ratio": quote.get("pe_ratio"),
                        "market_cap": quote.get("market_cap"),
                        "data_source": quote.get("data_source", "yfinance"),
                        "timestamp": quote.get("timestamp"),
                        "is_demo": quote.get("is_demo", False)
                    }
                except Exception as e:
                    logger.warning(f"Market quote retrieval failed for {sym}: {e}")

        # 3. Build Evidence Text Representation for Synthesizer
        context_blocks = []
        for i, chunk in enumerate(retrieved_chunks, start=1):
            block = (
                f"[{i}] SOURCE: {chunk.get('publisher', 'Financial Wire')} ({chunk.get('published_at', 'Recent')})\n"
                f"SYMBOLS: {', '.join(chunk.get('symbols', []))}\n"
                f"EVENT: {chunk.get('event_category', 'General')}\n"
                f"SENTIMENT: {chunk.get('sentiment', 'NEUTRAL')}\n"
                f"CONTENT: {chunk.get('text')}\n"
            )
            context_blocks.append(block)

        formatted_context_text = "\n---\n".join(context_blocks) if context_blocks else "NO_VERIFIED_NEWS_CHUNKS_FOUND"

        return {
            "query": query,
            "query_plan": query_plan,
            "total_chunks_retrieved": len(retrieved_chunks),
            "chunks": retrieved_chunks,
            "citations": citations,
            "market_data": market_data_map,
            "context_text": formatted_context_text,
            "has_evidence": len(retrieved_chunks) > 0 or len(market_data_map) > 0 or intent in ("CONVERSATIONAL", "MACRO_POLICY")
        }

# Singleton instance
context_assembler = ContextAssembler()

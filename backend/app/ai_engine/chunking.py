"""
StockSense AI — Financial Text Chunker
Implements sentence-boundary aware sliding-window chunking for financial news,
filings, and reports with metadata preservation.
"""

import re
import hashlib
from typing import Dict, Any, List, Optional

class FinancialTextChunker:
    """
    Chunks financial documents and news into semantically coherent segments
    while respecting numerical clauses, sentence boundaries, and currency context.
    """

    def __init__(self, target_chunk_size: int = 400, overlap_size: int = 80):
        self.target_chunk_size = target_chunk_size
        self.overlap_size = overlap_size

    def chunk_text(
        self,
        text: str,
        news_id: Optional[int] = None,
        base_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Split text into overlapping chunks, each carrying unique ID and metadata.
        """
        if not text or not text.strip():
            return []

        # Split on sentence boundaries, being careful not to split on currency dots like ₹12.5 crore
        # Splits on period/exclamation/question mark followed by space and capital letter or digit
        sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9₹$])", text.strip())
        if not sentences:
            sentences = [text.strip()]

        chunks = []
        current_chunk_sentences = []
        current_chunk_len = 0
        chunk_index = 0

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            sent_len = len(sentence)

            # If adding this sentence exceeds target size and current chunk is not empty, seal chunk
            if current_chunk_len + sent_len > self.target_chunk_size and current_chunk_sentences:
                chunk_text = " ".join(current_chunk_sentences)
                chunk_id = self._generate_chunk_id(news_id, chunk_index, chunk_text)

                chunk_obj = {
                    "chunk_id": chunk_id,
                    "news_id": news_id,
                    "chunk_index": chunk_index,
                    "text": chunk_text,
                    "char_count": len(chunk_text),
                    "metadata": dict(base_metadata or {})
                }
                chunks.append(chunk_obj)
                chunk_index += 1

                # Keep overlap sentences
                overlap_sentences = []
                overlap_len = 0
                for s in reversed(current_chunk_sentences):
                    if overlap_len + len(s) <= self.overlap_size:
                        overlap_sentences.insert(0, s)
                        overlap_len += len(s)
                    else:
                        break

                current_chunk_sentences = overlap_sentences + [sentence]
                current_chunk_len = overlap_len + sent_len
            else:
                current_chunk_sentences.append(sentence)
                current_chunk_len += sent_len

        # Append final chunk
        if current_chunk_sentences:
            chunk_text = " ".join(current_chunk_sentences)
            chunk_id = self._generate_chunk_id(news_id, chunk_index, chunk_text)
            chunks.append({
                "chunk_id": chunk_id,
                "news_id": news_id,
                "chunk_index": chunk_index,
                "text": chunk_text,
                "char_count": len(chunk_text),
                "metadata": dict(base_metadata or {})
            })

        return chunks

    @staticmethod
    def _generate_chunk_id(news_id: Optional[int], index: int, text: str) -> str:
        """
        Produce a deterministic chunk ID based on article ID and text content.
        """
        text_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()[:10]
        prefix = f"art_{news_id}" if news_id is not None else "doc"
        return f"{prefix}_chk_{index}_{text_hash}"

# Singleton instance
financial_chunker = FinancialTextChunker()

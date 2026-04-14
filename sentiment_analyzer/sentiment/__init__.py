"""Financial sentiment scoring using Loughran–McDonald lexicons."""

from .dictionary import load_lm_dictionary
from .scorer import (
    SENTIMENT_METHODOLOGY,
    extract_text_from_docx,
    score_company,
    score_document,
    tokenize,
)

__all__ = [
    "load_lm_dictionary",
    "SENTIMENT_METHODOLOGY",
    "extract_text_from_docx",
    "tokenize",
    "score_document",
    "score_company",
]

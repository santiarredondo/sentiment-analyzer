"""Extract text from Word articles, tokenize, and score with Loughran–McDonald lexicons."""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document

SENTIMENT_METHODOLOGY = """
Positive Score: Average number of Loughran-McDonald positive words per article (avg_pos_per_doc).
Negative Score: Average number of Loughran-McDonald negative words per article (avg_neg_per_doc).
Final Sentiment Score: (avg_pos_per_doc - avg_neg_per_doc) / (avg_pos_per_doc + avg_neg_per_doc + 1)
  - Bounded in (-1, 1); +1 denominator prevents division by zero.
  - Positive values indicate net positive sentiment; negative values indicate net negative sentiment.
Companies with no articles are excluded from ranking.
""".strip()


def extract_text_from_docx(filepath: str) -> str:
    """Join all paragraph texts from a .docx file; on failure print a warning and return ''."""
    try:
        doc = Document(filepath)
        parts = [p.text for p in doc.paragraphs]
        return " ".join(parts)
    except Exception as exc:  # noqa: BLE001 — caller wants any format/corruption handled
        print(f"Warning: skipping unreadable .docx {filepath!r}: {exc}")
        return ""


_NON_LETTER_SPACE = re.compile(r"[^A-Z ]")


def tokenize(text: str) -> list[str]:
    """Uppercase, keep only letters and spaces, split on whitespace into non-empty tokens."""
    upper = text.upper()
    cleaned = re.sub(_NON_LETTER_SPACE, " ", upper)
    return [t for t in cleaned.split() if t]


def score_document(text: str, pos_words: set, neg_words: set) -> dict:
    """Token-level LM counts for one document body."""
    tokens = tokenize(text)
    pos_count = sum(1 for t in tokens if t in pos_words)
    neg_count = sum(1 for t in tokens if t in neg_words)
    return {"total_tokens": len(tokens), "pos_count": pos_count, "neg_count": neg_count}


def score_company(
    folder_name: str,
    articles_base_dir: str,
    pos_words: set,
    neg_words: set,
) -> dict | None:
    """Score up to 10 .docx files in articles_base_dir/folder_name (non-recursive)."""
    folder = Path(articles_base_dir) / folder_name
    if not folder.is_dir():
        return None

    docx_files = sorted(
        p for p in folder.iterdir() if p.is_file() and p.suffix.lower() == ".docx"
    )
    if not docx_files:
        return None

    if len(docx_files) > 10:
        print(f"Warning: {folder_name} has {len(docx_files)} .docx files; using only the first 10.")
        docx_files = docx_files[:10]

    total_docs = len(docx_files)
    total_tokens = 0
    total_pos = 0
    total_neg = 0

    for path in docx_files:
        text = extract_text_from_docx(str(path))
        doc_scores = score_document(text, pos_words, neg_words)
        total_tokens += doc_scores["total_tokens"]
        total_pos += doc_scores["pos_count"]
        total_neg += doc_scores["neg_count"]

    avg_pos_per_doc = total_pos / total_docs
    avg_neg_per_doc = total_neg / total_docs
    final_sentiment_score = (avg_pos_per_doc - avg_neg_per_doc) / (avg_pos_per_doc + avg_neg_per_doc + 1)

    return {
        "total_docs": total_docs,
        "total_tokens": total_tokens,
        "total_pos": total_pos,
        "total_neg": total_neg,
        "avg_pos_per_doc": avg_pos_per_doc,
        "avg_neg_per_doc": avg_neg_per_doc,
        "final_sentiment_score": final_sentiment_score,
    }


if __name__ == "__main__":
    from pathlib import Path

    import sys

    _pkg = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(_pkg))

    import config
    from sentiment.dictionary import load_lm_dictionary

    _root = Path(__file__).resolve().parent.parent
    pos = load_lm_dictionary(str((_root / config.POSITIVE_DICT_PATH).resolve()))
    neg = load_lm_dictionary(str((_root / config.NEGATIVE_DICT_PATH).resolve()))
    articles_base = str((_root / config.ARTICLES_BASE_DIR).resolve())
    print(score_company("apple", articles_base, pos, neg))

"""Load Loughran–McDonald CSV word lists (one token per row, no header)."""

from __future__ import annotations


def load_lm_dictionary(filepath: str) -> set[str]:
    """Read a CSV of one word per row; strip, uppercase, skip blanks; return a set."""
    words: set[str] = set()
    with open(filepath, encoding="utf-8", errors="replace") as f:
        for line in f:
            token = line.strip().upper()
            if token:
                words.add(token)
    return words


if __name__ == "__main__":
    from pathlib import Path

    import sys

    _pkg = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(_pkg))
    import config

    _root = Path(__file__).resolve().parent.parent
    pos = load_lm_dictionary(str((_root / config.POSITIVE_DICT_PATH).resolve()))
    neg = load_lm_dictionary(str((_root / config.NEGATIVE_DICT_PATH).resolve()))
    print(f"Positive dictionary size: {len(pos)}")
    print(f"Negative dictionary size: {len(neg)}")

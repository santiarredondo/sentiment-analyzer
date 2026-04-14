"""
Build a plain-text sentiment report from pipeline outputs.

Run from repo root: ``python generate_report.py``
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent
OUTPUT_DIR = REPO / "sentiment_analyzer" / "output"
SCORES_CSV = OUTPUT_DIR / "scores.csv"
MONTHLY_CSV = OUTPUT_DIR / "monthly_summary.csv"
REPORT_TXT = OUTPUT_DIR / "sentiment_report.txt"


def _load_sentiment_methodology() -> str:
    pkg = REPO / "sentiment_analyzer"
    sys.path.insert(0, str(pkg))
    try:
        from sentiment.scorer import SENTIMENT_METHODOLOGY  # noqa: PLC0415

        return SENTIMENT_METHODOLOGY
    except Exception as exc:  # noqa: BLE001
        return f"[Could not load SENTIMENT_METHODOLOGY: {exc}]"


def _format_table(df: pd.DataFrame) -> str:
    try:
        from tabulate import tabulate

        return tabulate(df, headers="keys", tablefmt="github", showindex=False, floatfmt=".4f")
    except ImportError:
        return df.to_string(index=False)


def _load_top5_scores() -> tuple[pd.DataFrame | None, str | None]:
    if not SCORES_CSV.is_file():
        return None, f"File not found: {SCORES_CSV}"
    df = pd.read_csv(SCORES_CSV)
    if "final_sentiment_score" not in df.columns:
        return None, "scores.csv missing column final_sentiment_score"
    ranked = df.dropna(subset=["final_sentiment_score"]).sort_values(
        "final_sentiment_score", ascending=False
    )
    if ranked.empty:
        return None, "No rows with non-NaN final_sentiment_score in scores.csv"
    top = ranked.head(5).reset_index(drop=True)
    out = pd.DataFrame(
        {
            "Rank": range(1, len(top) + 1),
            "Ticker": top["ticker"],
            "Company": top["company_folder"],
            "Sector": top["sector"],
            "Avg Pos/Doc": top["avg_pos_per_doc"],
            "Avg Neg/Doc": top["avg_neg_per_doc"],
            "Final Score": top["final_sentiment_score"],
        }
    )
    return out, None


def _load_monthly_summary() -> tuple[pd.DataFrame | None, str | None]:
    if not MONTHLY_CSV.is_file():
        return None, f"File not found: {MONTHLY_CSV}"
    df = pd.read_csv(MONTHLY_CSV)
    if df.empty:
        return None, "monthly_summary.csv is empty"
    return df, None


def build_report() -> str:
    lines: list[str] = []

    lines.extend(
        [
            "---",
            "SENTIMENT PORTFOLIO REPORT",
            "Dow Jones Industrial Average — 2025 News Sentiment Analysis",
            "---",
            "",
            "## 1. Sentiment Methodology",
            "",
            _load_sentiment_methodology(),
            "",
            "Missing-data companies (no .docx articles in the company folder) are excluded from the "
            "sentiment ranking; their score fields are assigned NaN in scores.csv and they sort last.",
            "",
            "## 2. Selected Portfolio (Top 5 by Final Sentiment Score)",
            "",
        ]
    )

    top5, err = _load_top5_scores()
    if top5 is not None:
        lines.append(_format_table(top5))
        lines.append("")
        lines.append("Investment: $200,000 per stock ($1,000,000 total).")
    else:
        lines.append(f"(Portfolio selection unavailable: {err})")
    lines.append("")

    lines.extend(
        [
            "## 3. Portfolio Performance: Jan 2 – Mar 31, 2026",
            "",
        ]
    )

    monthly, m_err = _load_monthly_summary()
    if monthly is not None:
        lines.append(_format_table(monthly))
        lines.append("")
    else:
        lines.append(f"(Month-end performance table skipped: {m_err})")
        lines.append("")

    lines.extend(
        [
            "# TODO: Describe overall portfolio performance vs DJI benchmark",
            "# TODO: Explain any month-specific trends",
            "",
            "## 4. Advantages & Disadvantages of Algorithmic Trading",
            "",
            "Advantages:",
            "  - TODO: [e.g., removes emotional bias from trading decisions]",
            "  - TODO:",
            "  - TODO:",
            "Disadvantages:",
            "  - TODO: [e.g., bag-of-words ignores context and sarcasm]",
            "  - TODO:",
            "  - TODO:",
            "",
            "## 5. How to Improve the Sentiment Analyzer",
            "",
            "  - TODO: [e.g., use TF-IDF weighting instead of raw counts]",
            "  - TODO: [e.g., incorporate entity-level sentiment to isolate company-specific mentions]",
            "  - TODO: [e.g., expand news sources beyond LexisNexis]",
            "  - TODO: [e.g., use a fine-tuned FinBERT model instead of bag-of-words]",
            "",
            "---",
            "",
            "Edit output/sentiment_report.txt to complete the TODO sections for your writeup.",
        ]
    )

    return "\n".join(lines)


def main() -> None:
    report = build_report()
    print(report)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_TXT.write_text(report + "\n", encoding="utf-8")
    print()
    print(f"Wrote {REPORT_TXT}")


if __name__ == "__main__":
    main()

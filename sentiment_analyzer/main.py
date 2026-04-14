"""Score Dow company folders with LM lexicons, rank by sentiment, optional CSV export."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

import config
from sentiment.dictionary import load_lm_dictionary
from sentiment.scorer import score_company


def _project_root() -> Path:
    return Path(__file__).resolve().parent


def _resolve(path_str: str) -> Path:
    return (_project_root() / path_str).resolve()


def _format_ranked_table(df: pd.DataFrame) -> str:
    try:
        from tabulate import tabulate

        return tabulate(df, headers="keys", tablefmt="github", showindex=False)
    except ImportError:
        return df.to_string(index=False)


def run(*, dry_run: bool = False) -> pd.DataFrame:
    pos = load_lm_dictionary(str(_resolve(config.POSITIVE_DICT_PATH)))
    neg = load_lm_dictionary(str(_resolve(config.NEGATIVE_DICT_PATH)))
    articles_base = str(_resolve(config.ARTICLES_BASE_DIR))

    rows: list[dict[str, object]] = []
    nan = float("nan")
    for folder_name, ticker in config.COMPANY_FOLDERS.items():
        sector = config.SECTORS[ticker]
        scored = score_company(folder_name, articles_base, pos, neg)
        if scored is None:
            rows.append(
                {
                    "ticker": ticker,
                    "company_folder": folder_name,
                    "sector": sector,
                    "total_docs": nan,
                    "total_pos": nan,
                    "total_neg": nan,
                    "avg_pos_per_doc": nan,
                    "avg_neg_per_doc": nan,
                    "final_sentiment_score": nan,
                }
            )
        else:
            rows.append(
                {
                    "ticker": ticker,
                    "company_folder": folder_name,
                    "sector": sector,
                    "total_docs": scored["total_docs"],
                    "total_pos": scored["total_pos"],
                    "total_neg": scored["total_neg"],
                    "avg_pos_per_doc": scored["avg_pos_per_doc"],
                    "avg_neg_per_doc": scored["avg_neg_per_doc"],
                    "final_sentiment_score": scored["final_sentiment_score"],
                }
            )

    columns = [
        "ticker",
        "company_folder",
        "sector",
        "total_docs",
        "total_pos",
        "total_neg",
        "avg_pos_per_doc",
        "avg_neg_per_doc",
        "final_sentiment_score",
    ]
    df = pd.DataFrame(rows, columns=columns)
    ranked = df.sort_values(
        "final_sentiment_score",
        ascending=False,
        na_position="last",
    ).reset_index(drop=True)

    print(_format_ranked_table(ranked))
    print()

    valid = ranked.dropna(subset=["final_sentiment_score"])
    top = valid.head(5).reset_index(drop=True)

    print("=== SENTIMENT PORTFOLIO (Top 5) ===")
    print("Rank | Ticker | Company Folder | Sector | Final Sentiment Score")
    for i, r in top.iterrows():
        rank = i + 1
        score = float(r["final_sentiment_score"])
        print(
            f"{rank} | {r['ticker']} | {r['company_folder']} | {r['sector']} | {score:.6f}"
        )

    if not dry_run:
        out_dir = _project_root() / "output"
        out_dir.mkdir(parents=True, exist_ok=True)
        scores_path = out_dir / "scores.csv"
        ranked.to_csv(scores_path, index=False)
        print()
        print(f"Wrote {scores_path}")
    else:
        print()
        print("(dry-run: skipped saving output/scores.csv)")

    return ranked


def main() -> None:
    parser = argparse.ArgumentParser(description="Financial sentiment pipeline over company article folders.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run and print results without writing output/scores.csv",
    )
    args = parser.parse_args()
    run(dry_run=args.dry_run)


if __name__ == "__main__":
    main()

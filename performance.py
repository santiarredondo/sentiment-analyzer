"""
Backtest a $1M equal-notional portfolio (5 x $200k) vs. ^DJI for a fixed window.

Run from the repo root: ``python performance.py`` or ``python performance.py --tickers AAPL,MSFT,...``
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import yfinance as yf

START = "2026-01-02"
END = "2026-04-01"  # yfinance end exclusive; includes through 2026-03-31
NOTIONAL_PER_STOCK = 200_000
PORTFOLIO_NOTIONAL = 1_000_000
BENCHMARK = "^DJI"


def _repo_root() -> Path:
    return Path(__file__).resolve().parent


def _output_dir() -> Path:
    return _repo_root() / "sentiment_analyzer" / "output"


def _scores_path() -> Path:
    return _output_dir() / "scores.csv"


def load_top_tickers_from_scores(path: Path) -> list[str]:
    if not path.is_file():
        raise SystemExit(f"Missing scores file: {path}. Run sentiment_analyzer/main.py first.")
    df = pd.read_csv(path)
    if "ticker" not in df.columns or "final_sentiment_score" not in df.columns:
        raise SystemExit(f"Unexpected scores.csv schema at {path}")
    ranked = df.dropna(subset=["final_sentiment_score"]).sort_values(
        "final_sentiment_score", ascending=False
    )
    if len(ranked) < 5:
        raise SystemExit(
            f"Need at least 5 tickers with non-NaN final_sentiment_score in {path}; found {len(ranked)}."
        )
    tickers = ranked["ticker"].astype(str).str.strip().head(5).tolist()
    return tickers


def parse_tickers_arg(s: str) -> list[str]:
    out = [p.strip().upper() for p in s.split(",") if p.strip()]
    if len(out) != 5:
        raise SystemExit("--tickers must list exactly 5 symbols, comma-separated (e.g. AAPL,MSFT,JPM,GS,HD).")
    return out


def fmt_dollars(x: float) -> str:
    return f"${x:,.2f}"


def fmt_pct(x: float) -> str:
    return f"{x:.2f}%"


def download_closes(tickers: list[str]) -> pd.DataFrame:
    """Daily adjusted close (via auto_adjust) for tickers + benchmark; columns = symbols."""
    tickers_all = list(tickers) + [BENCHMARK]
    raw = yf.download(
        tickers_all,
        start=START,
        end=END,
        auto_adjust=True,
        progress=False,
        threads=True,
    )
    if raw.empty:
        raise SystemExit("yfinance returned no rows for the requested range and tickers.")
    if isinstance(raw.columns, pd.MultiIndex):
        closes = raw["Close"].copy()
    else:
        closes = raw[["Close"]].copy()
        closes.columns = tickers_all[:1]
    closes = closes.ffill()
    return closes


def first_entry_date(closes: pd.DataFrame, tickers: list[str]) -> pd.Timestamp:
    """First calendar date on or after START where all five names have a finite close."""
    start_ts = pd.Timestamp(START)
    sub = closes[tickers].copy()
    mask = sub.index >= start_ts
    sub = sub.loc[mask]
    valid = sub.dropna(how="any")
    if valid.empty:
        raise SystemExit("No overlapping trading dates with full price data on/after entry window start.")
    return valid.index[0]


def build_daily_series(closes: pd.DataFrame, tickers: list[str]) -> tuple[pd.DataFrame, pd.Timestamp, dict[str, float]]:
    entry_dt = first_entry_date(closes, tickers)
    window = closes.loc[closes.index >= entry_dt].copy()
    entry_row = window[tickers].iloc[0]
    shares: dict[str, float] = {}
    for t in tickers:
        px = float(entry_row[t])
        if not (px > 0) or pd.isna(px):
            raise SystemExit(f"Invalid entry price for {t} on {entry_dt}: {px}")
        shares[t] = NOTIONAL_PER_STOCK / px

    port_vals: list[float] = []
    for _, row in window[tickers].iterrows():
        val = sum(shares[t] * float(row[t]) for t in tickers)
        port_vals.append(val)

    dji = window[BENCHMARK].astype(float)
    dji_entry = float(dji.iloc[0])

    daily = pd.DataFrame(
        {
            "portfolio_value": port_vals,
            "portfolio_return_pct": [(v - PORTFOLIO_NOTIONAL) / PORTFOLIO_NOTIONAL * 100.0 for v in port_vals],
            "dji_return_pct": (dji / dji_entry - 1.0) * 100.0,
        },
        index=window.index,
    )
    for t in tickers:
        daily[f"close_{t}"] = window[t].astype(float)
    daily["dji_close"] = dji

    return daily, entry_dt, shares


def last_trading_day_in_month(index: pd.DatetimeIndex, year: int, month: int) -> pd.Timestamp:
    m = index[(index.year == year) & (index.month == month)]
    if len(m) == 0:
        raise SystemExit(f"No price rows for {year}-{month:02d} in the downloaded range.")
    return m.max()


def month_end_snapshots(daily: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for month in (1, 2, 3):
        d = last_trading_day_in_month(daily.index, 2026, month)
        r = daily.loc[d]
        rows.append(
            {
                "Date": d.strftime("%Y-%m-%d"),
                "Portfolio Value ($)": r["portfolio_value"],
                "Portfolio Return (%)": r["portfolio_return_pct"],
                "DJI Return (%)": r["dji_return_pct"],
            }
        )
    return pd.DataFrame(rows)


def print_month_end_table(snap: pd.DataFrame) -> None:
    print("Month-end snapshots (last trading day in Jan / Feb / Mar 2026 in the series):")
    print("Date | Portfolio Value ($) | Portfolio Return (%) | DJI Return (%)")
    for _, row in snap.iterrows():
        print(
            f"{row['Date']} | {fmt_dollars(row['Portfolio Value ($)'])} | "
            f"{fmt_pct(row['Portfolio Return (%)'])} | {fmt_pct(row['DJI Return (%)'])}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Portfolio performance vs ^DJI from sentiment top 5 or CLI tickers.")
    parser.add_argument(
        "--tickers",
        type=str,
        default=None,
        help="Override: five comma-separated tickers (e.g. AAPL,MSFT,JPM,GS,HD).",
    )
    args = parser.parse_args()

    if args.tickers:
        tickers = parse_tickers_arg(args.tickers)
    else:
        tickers = load_top_tickers_from_scores(_scores_path())

    print("Tickers:", ", ".join(tickers))
    print(f"Benchmark: {BENCHMARK} | Window: {START} .. 2026-03-31 (inclusive trading days)")
    print()

    closes = download_closes(tickers)
    for t in tickers + [BENCHMARK]:
        if t not in closes.columns:
            raise SystemExit(f"Missing column for {t} in download result.")

    daily, entry_dt, _shares = build_daily_series(closes, tickers)
    print(f"Entry date (first full row on/after {START}): {entry_dt.strftime('%Y-%m-%d')}")
    print()

    snap = month_end_snapshots(daily)
    print_month_end_table(snap)

    out_dir = _output_dir()
    out_dir.mkdir(parents=True, exist_ok=True)
    perf_path = out_dir / "portfolio_performance.csv"
    monthly_path = out_dir / "monthly_summary.csv"

    daily_out = daily.reset_index()
    daily_out = daily_out.rename(columns={daily_out.columns[0]: "Date"})
    daily_out["Date"] = pd.to_datetime(daily_out["Date"]).dt.strftime("%Y-%m-%d")
    entry_str = entry_dt.strftime("%Y-%m-%d")
    tickers_str = ";".join(tickers)
    daily_out.insert(1, "entry_date", entry_str)
    daily_out.insert(2, "portfolio_tickers", tickers_str)
    daily_out.to_csv(perf_path, index=False)
    snap.to_csv(monthly_path, index=False)

    first_d = daily_out["Date"].iloc[0]
    last_d = daily_out["Date"].iloc[-1]
    n_days = len(daily_out)
    print()
    print(f"Daily series: {n_days} trading days ({first_d} → {last_d}), entry_date={entry_str}")
    print(f"Wrote {perf_path}")
    print(f"Wrote {monthly_path}")


if __name__ == "__main__":
    main()

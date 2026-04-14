# Sentiment Analyzer

This project scores news-style articles for **Dow Jones Industrial Average** constituents using **Loughran–McDonald** positive and negative word lists, ranks companies by a composite sentiment score, optionally backtests a **top-five** equal-notional portfolio against **^DJI**, and can assemble a **plain-text report** from those outputs.

---

## What the program does

### 1. Sentiment pipeline (`sentiment_analyzer/main.py`)

- Loads LM dictionaries from CSV files (one uppercase token per line).
- For each company configured in `sentiment_analyzer/config.py`, reads up to **10** `.docx` files from a folder named after the company (for example `articles/apple/` for Apple / `AAPL`).
- Extracts paragraph text from each document, tokenizes (letters only, uppercased), and counts matches against the positive and negative lexicons.
- Computes per company:
  - **avg_pos_per_doc** / **avg_neg_per_doc** — averages of LM hits per article.
  - **final_sentiment_score** — \((\text{avg\_pos} - \text{avg\_neg}) / (\text{avg\_pos} + \text{avg\_neg} + 1)\), in roughly \((-1, 1)\); companies with no usable folder or no `.docx` files get missing scores and sort last.
- Prints a ranked table and a **top 5** “sentiment portfolio” summary.
- Writes **`sentiment_analyzer/output/scores.csv`** unless you pass `--dry-run`.

### 2. Performance backtest (`performance.py`, repo root)

- Builds a **$1M** portfolio: **$200k** notional in each of **five** tickers.
- By default, the five tickers are the top five rows in `scores.csv` by `final_sentiment_score` (requires a prior run of `main.py` with at least five valid scores).
- Alternatively, pass **`--tickers AAPL,MSFT,...`** with **exactly five** symbols (comma-separated).
- Downloads daily prices via **yfinance** for the window configured in the script (currently early **2026** through end of March **2026**) and compares portfolio return to **^DJI**.
- Writes **`sentiment_analyzer/output/portfolio_performance.csv`** (daily series) and **`sentiment_analyzer/output/monthly_summary.csv`** (month-end snapshots).

### 3. Report generator (`generate_report.py`, repo root)

- Reads `scores.csv` and, if present, `monthly_summary.csv`.
- Prints a draft report and writes **`sentiment_analyzer/output/sentiment_report.txt`** (includes TODO placeholders for narrative sections you can fill in).

---

## Required data layout

From the **repository root**, you should have:

| Path | Purpose |
|------|---------|
| `articles/<company_folder>/` | One folder per company key in `config.COMPANY_FOLDERS` (e.g. `articles/apple/`, `articles/microsoft/`), each containing `.docx` news articles. |
| `Loughran_Mcdonald_word_list/LoughranMcDonald_Positive.csv` | LM positive list (one word per line). |
| `Loughran_Mcdonald_word_list/LoughranMcDonald_Negative.csv` | LM negative list (one word per line). |

Paths are resolved relative to the `sentiment_analyzer` package as defined in `sentiment_analyzer/config.py`.

---

## Packages to install

Dependencies are listed in **`sentiment_analyzer/requirements.txt`**:

| Package | Role |
|---------|------|
| `python-docx` | Read text from `.docx` article files. |
| `pandas` | Tables, CSV I/O, and time series in the performance step. |
| `tabulate` | Nicer console tables (optional fallbacks exist if it is missing, but installing it is recommended). |
| `yfinance` | Historical prices for the backtest (needs **internet access** when you run `performance.py`). |

Install them into a virtual environment (recommended):

```bash
cd /path/to/sentiment-analyzer
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r sentiment_analyzer/requirements.txt
```

Use a recent **Python 3** (for example 3.10 or newer) compatible with these package versions.

---

## How to run the program

Commands assume your **current working directory** is the **repository root** unless noted.

### Step A — Score articles and write `scores.csv`

```bash
cd sentiment_analyzer
python main.py
```

Optional: print results only, do not write CSV:

```bash
python main.py --dry-run
```

### Step B — Backtest the top five (or custom five tickers)

From the **repo root**:

```bash
python performance.py
```

Override tickers (must be exactly five):

```bash
python performance.py --tickers AAPL,MSFT,JPM,GS,HD
```

### Step C — Generate the text report

From the **repo root**:

```bash
python generate_report.py
```

---

## Typical end-to-end order

1. Place LM CSVs and `articles/` folders as described above.  
2. `cd sentiment_analyzer && python main.py`  
3. `cd .. && python performance.py`  
4. `python generate_report.py`  

Outputs accumulate under **`sentiment_analyzer/output/`**.

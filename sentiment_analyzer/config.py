"""Project configuration: paths, universe, and sector metadata."""

from __future__ import annotations

COMPANY_FOLDERS: dict[str, str] = {
    "3m": "MMM",
    "amazon": "AMZN",
    "amex": "AXP",
    "amgen": "AMGN",
    "apple": "AAPL",
    "boeing": "BA",
    "caterpillar": "CAT",
    "chevron": "CVX",
    "cisco": "CSCO",
    "coca-cola": "KO",
    "goldman-sachs": "GS",
    "home-depot": "HD",
    "honeywell": "HON",
    "ibm": "IBM",
    "johnson": "JNJ",
    "jpmorgan": "JPM",
    "mcdonalds": "MCD",
    "merck": "MRK",
    "microsoft": "MSFT",
    "nike": "NKE",
    "nvidia": "NVDA",
    "procter-gamble": "PG",
    "salesforce": "CRM",
    "shwerwin-williams": "SHW",
    "travelers": "TRV",
    "united-health": "UNH",
    "verizon": "VZ",
    "visa": "V",
    "walmart": "WMT",
    "walt-disney": "DIS",
}

TICKER_TO_COMPANY: dict[str, str] = {ticker: folder for folder, ticker in COMPANY_FOLDERS.items()}

ARTICLES_BASE_DIR = "../articles"
POSITIVE_DICT_PATH = "../Loughran_Mcdonald_word_list/LoughranMcDonald_Positive.csv"
NEGATIVE_DICT_PATH = "../Loughran_Mcdonald_word_list/LoughranMcDonald_Negative.csv"

INVESTMENT_TOTAL = 1_000_000
N_STOCKS = 5

# GICS sector labels (broad sectors) for the Dow universe.
SECTORS: dict[str, str] = {
    "MMM": "Industrials",
    "AMZN": "Consumer Discretionary",
    "AXP": "Financials",
    "AMGN": "Health Care",
    "AAPL": "Information Technology",
    "BA": "Industrials",
    "CAT": "Industrials",
    "CVX": "Energy",
    "CSCO": "Information Technology",
    "KO": "Consumer Staples",
    "GS": "Financials",
    "HD": "Consumer Discretionary",
    "HON": "Industrials",
    "IBM": "Information Technology",
    "JNJ": "Health Care",
    "JPM": "Financials",
    "MCD": "Consumer Discretionary",
    "MRK": "Health Care",
    "MSFT": "Information Technology",
    "NKE": "Consumer Discretionary",
    "NVDA": "Information Technology",
    "PG": "Consumer Staples",
    "CRM": "Information Technology",
    "SHW": "Materials",
    "TRV": "Financials",
    "UNH": "Health Care",
    "VZ": "Communication Services",
    "V": "Financials",
    "WMT": "Consumer Staples",
    "DIS": "Communication Services",
}

"""Download the raw data for the empirical sections.

Each source is a function; run `python3 get_data.py fred wb` etc. Files go to raw/<source>/.
Sources that need network access not yet allowed fail with a clear message and are skipped.
"""
import json
import os
import sys
import time
import urllib.request

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
UA = {"User-Agent": "Mozilla/5.0 (research; crypto-sanctions paper)"}


def fetch(url, path, tries=3, timeout=90):
    """Download with curl (urllib does not go through this environment's proxy)."""
    import subprocess
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for k in range(tries):
        r = subprocess.run(["curl", "-sS", "-L", "--fail", "-m", str(timeout),
                            "-o", path, url], capture_output=True, text=True)
        if r.returncode == 0:
            return True
        err = r.stderr.strip()
        time.sleep(1 + 2 * k)
    print(f"  FAILED {url}: {err}")
    return False


# ---------------------------------------------------------------------------------
# FRED: Russian macro series, oil, Bitcoin
# ---------------------------------------------------------------------------------
FRED = {
    "XTIMVA01RUM667S": "Russia imports of goods, USD, monthly, SA",
    "XTEXVA01RUM667S": "Russia exports of goods, USD, monthly, SA",
    "CCUSMA02RUM618N": "RUB per USD, monthly average",
    "IRSTCI01RUM156N": "Russia interbank/policy rate, monthly",
    "RUSCPIALLMINMEI": "Russia CPI, monthly (to 2022M3)",
    "NGDPRNSAXDCRUQ": "Russia real GDP, quarterly, NSA",
    "POILBREUSDM": "Brent, USD per barrel, monthly",
    "DCOILBRENTEU": "Brent, daily",
    "CBBTCUSD": "Bitcoin, Coinbase, daily",
    "DTWEXBGS": "Broad US dollar index, daily",
}


def get_fred():
    for sid, desc in FRED.items():
        ok = fetch(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}", f"{RAW}/fred/{sid}.csv")
        print(("ok   " if ok else "fail ") + f"{sid}: {desc}")


# ---------------------------------------------------------------------------------
# World Bank WDI: annual country panel
# ---------------------------------------------------------------------------------
WB = {
    "NY.GDP.MKTP.KD.ZG": "GDP growth",
    "NE.IMP.GNFS.KD": "Imports, constant USD",
    "NE.EXP.GNFS.KD": "Exports, constant USD",
    "FP.CPI.TOTL.ZG": "Inflation, CPI",
    "IT.NET.USER.ZS": "Internet users, % population",
    "PA.NUS.FCRF": "Official exchange rate",
    "NY.GDP.PCAP.KD": "GDP per capita, constant USD",
    "BX.TRF.PWKR.DT.GD.ZS": "Remittances received, % GDP",
}


def get_wb():
    for ind, desc in WB.items():
        url = (f"https://api.worldbank.org/v2/country/all/indicator/{ind}"
               f"?format=json&per_page=20000&date=2000:2025")
        ok = fetch(url, f"{RAW}/wb/{ind}.json")
        print(("ok   " if ok else "fail ") + f"{ind}: {desc}")
    fetch("https://api.worldbank.org/v2/country?format=json&per_page=400", f"{RAW}/wb/countries.json")


# ---------------------------------------------------------------------------------
# Bank of Russia: official daily USD/RUB, key rate and inflation
# ---------------------------------------------------------------------------------
def get_cbr():
    fetch("https://www.cbr.ru/scripts/XML_dynamic.asp?date_req1=01/01/2014&date_req2=31/12/2026&VAL_NM_RQ=R01235",
          f"{RAW}/cbr/usdrub_daily.xml")
    fetch("https://www.cbr.ru/eng/hd_base/infl/?UniDbQuery.Posted=True&UniDbQuery.From=01.01.2013&UniDbQuery.To=31.12.2026",
          f"{RAW}/cbr/infl.html")
    print("ok   cbr")


# ---------------------------------------------------------------------------------
# Binance public archive: daily klines for fiat pairs (premium and crypto activity)
# ---------------------------------------------------------------------------------
BINANCE_PAIRS = ["USDTRUB", "BTCRUB", "BTCUSDT"]


def get_binance(pairs=None, start=(2017, 8), end=(2026, 11)):
    import io
    import zipfile
    for pair in pairs or BINANCE_PAIRS:
        y, m = start
        n = 0
        while (y, m) <= end:
            tag = f"{y}-{m:02d}"
            url = f"https://data.binance.vision/data/spot/monthly/klines/{pair}/1d/{pair}-1d-{tag}.zip"
            path = f"{RAW}/binance/{pair}/{pair}-1d-{tag}.zip"
            if not os.path.exists(path):
                import subprocess
                r = subprocess.run(["curl", "-s", "-L", "--fail", "-m", "60", "-o", path, url],
                                   capture_output=True)
                if r.returncode != 0 and os.path.exists(path):
                    os.remove(path)
            if os.path.exists(path):
                n += 1
            m += 1
            if m > 12:
                y, m = y + 1, 1
        print(f"ok   binance {pair}: {n} months")


SOURCES = {"fred": get_fred, "wb": get_wb, "cbr": get_cbr, "binance": get_binance}

if __name__ == "__main__":
    os.makedirs(f"{RAW}/binance", exist_ok=True)
    for p_ in BINANCE_PAIRS:
        os.makedirs(f"{RAW}/binance/{p_}", exist_ok=True)
    for s in sys.argv[1:] or SOURCES:
        print(f"== {s}")
        SOURCES[s]()

"""Binance BTC/fiat daily klines for the country panel (crypto activity and implied FX)."""
import concurrent.futures as cf
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PAIRS = ["BTCTRY", "BTCUAH", "BTCBRL", "BTCNGN", "BTCARS", "BTCZAR", "BTCEUR", "BTCGBP", "BTCAUD",
         "BTCPLN", "BTCRON", "BTCJPY", "BTCMXN", "BTCBIDR", "BTCIDRT", "BTCKZT", "BTCCZK", "BTCCOP"]


def job(pair, y, m):
    tag = f"{y}-{m:02d}"
    path = os.path.join(HERE, "raw", "binance", pair, f"{pair}-1d-{tag}.zip")
    if os.path.exists(path):
        return 1
    os.makedirs(os.path.dirname(path), exist_ok=True)
    url = f"https://data.binance.vision/data/spot/monthly/klines/{pair}/1d/{pair}-1d-{tag}.zip"
    r = subprocess.run(["curl", "-s", "--fail", "-m", "60", "-o", path, url], capture_output=True)
    return int(r.returncode == 0 and os.path.exists(path))


if __name__ == "__main__":
    tasks = [(p, y, m) for p in PAIRS for y in range(2019, 2027) for m in range(1, 13) if (y, m) <= (2026, 11)]
    with cf.ThreadPoolExecutor(6) as ex:
        res = list(ex.map(lambda a: job(*a), tasks))
    print(f"{sum(res)} of {len(tasks)} monthly files")
    for p in PAIRS:
        d = os.path.join(HERE, "raw", "binance", p)
        files = sorted(os.listdir(d)) if os.path.isdir(d) else []
        print(p, len(files), files[0][-11:-4] if files else "-", files[-1][-11:-4] if files else "-")

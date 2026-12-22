"""Daily number of A7A5 transfers on Tron (Tronscan public API).

The API returns at most 50 transfers per page but reports the total number of
transfers in any time window ('rangeTotal'), so one request per day gives the
daily transfer count. Output: raw/tron/a7a5_daily_transfers.csv (resumable).
"""
import csv
import datetime as dt
import json
import os
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "raw", "tron", "a7a5_daily_transfers.csv")
CONTRACT = "TLeVfrdym8RoJreJ23dAGyfJDygRtiWKBZ"   # A7A5, issued 2025-01-27
START = dt.date(2025, 1, 27)
END = dt.date(2026, 12, 13)


def count(day):
    t0 = int(dt.datetime(day.year, day.month, day.day, tzinfo=dt.timezone.utc).timestamp() * 1000)
    t1 = t0 + 86_400_000 - 1
    url = (f"https://apilist.tronscanapi.com/api/token_trc20/transfers?contract_address={CONTRACT}"
           f"&limit=1&start=0&start_timestamp={t0}&end_timestamp={t1}")
    for k in range(4):
        r = subprocess.run(["curl", "-s", "--fail", "-m", "40", url], capture_output=True, text=True)
        if r.returncode == 0:
            try:
                return json.loads(r.stdout)["rangeTotal"]
            except Exception:  # noqa: BLE001
                pass
        time.sleep(2 + 3 * k)
    return None


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    done = set()
    if os.path.exists(OUT):
        with open(OUT) as f:
            done = {r["date"] for r in csv.DictReader(f)}
    new = not os.path.exists(OUT)
    with open(OUT, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["date", "transfers"])
        day = START
        while day <= END:
            if day.isoformat() not in done:
                w.writerow([day.isoformat(), count(day)])
                f.flush()
                time.sleep(0.3)
            day += dt.timedelta(days=1)


if __name__ == "__main__":
    main()

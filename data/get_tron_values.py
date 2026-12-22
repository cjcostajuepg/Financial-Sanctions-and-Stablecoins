"""Daily value of A7A5 transfers on Tron (Tronscan public API), by paging through all transfers.

For each day (split into 6-hour windows on heavy days, since the API serves at most 10,000
records per window), sums the value of all successful transfers and of those that are neither
mints nor burns. 1 A7A5 = 1 ruble. Output (resumable): raw/tron/a7a5_daily_values.csv
"""
import concurrent.futures as cf
import csv
import datetime as dt
import json
import os
import subprocess
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "raw", "tron", "a7a5_daily_values.csv")
COUNTS = os.path.join(HERE, "raw", "tron", "a7a5_daily_transfers.csv")
CONTRACT = "TLeVfrdym8RoJreJ23dAGyfJDygRtiWKBZ"
ZERO = "T9yD14Nj9j7xAB4dbGeiX9h8unkKHxuWwb"     # Tron zero address (mint/burn)
LOCK = threading.Lock()


def get(url):
    for k in range(6):
        r = subprocess.run(["curl", "-s", "--fail", "-m", "45", url], capture_output=True, text=True)
        if r.returncode == 0:
            try:
                return json.loads(r.stdout)
            except Exception:  # noqa: BLE001
                pass
        time.sleep(2 + 4 * k)
    return None


def window(t0, t1):
    base = (f"https://apilist.tronscanapi.com/api/token_trc20/transfers?contract_address={CONTRACT}"
            f"&limit=50&start_timestamp={t0}&end_timestamp={t1}")
    first = get(base + "&start=0")
    if first is None:
        return None
    n = first["rangeTotal"]
    recs = list(first["token_transfers"])
    for start in range(50, min(n, 10000), 50):
        d = get(base + f"&start={start}")
        if d is None:
            return None
        recs += d["token_transfers"]
    return n, recs


def day_value(day, count):
    t0 = int(dt.datetime(day.year, day.month, day.day, tzinfo=dt.timezone.utc).timestamp() * 1000)
    parts = 4 if count > 9000 else 1
    step = 86_400_000 // parts
    n_tot, recs = 0, []
    for p in range(parts):
        w = window(t0 + p * step, t0 + (p + 1) * step - 1)
        if w is None:
            return None
        n_tot += w[0]
        recs += w[1]
    ok = [r for r in recs if r.get("finalResult", "SUCCESS") == "SUCCESS" and not r.get("revert")]
    val = sum(int(r["quant"]) for r in ok) / 1e6
    mint = sum(int(r["quant"]) for r in ok if r["from_address"] == ZERO) / 1e6
    burn = sum(int(r["quant"]) for r in ok if r["to_address"] == ZERO) / 1e6
    big = sum(int(r["quant"]) for r in ok if int(r["quant"]) >= 1_000_000 * 1e6) / 1e6
    return dict(date=day.isoformat(), n_range=n_tot, n_fetched=len(recs), value_rub=val,
                mint_rub=mint, burn_rub=burn, value_excl_mintburn_rub=val - mint - burn,
                value_ge_1m_rub=big)


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    counts = {r["date"]: int(r["transfers"]) for r in csv.DictReader(open(COUNTS))}
    done = set()
    if os.path.exists(OUT):
        done = {r["date"] for r in csv.DictReader(open(OUT))}
    fields = ["date", "n_range", "n_fetched", "value_rub", "mint_rub", "burn_rub",
              "value_excl_mintburn_rub", "value_ge_1m_rub"]
    new = not os.path.exists(OUT)
    f = open(OUT, "a", newline="")
    w = csv.DictWriter(f, fieldnames=fields)
    if new:
        w.writeheader()
    todo = [(dt.date.fromisoformat(d), c) for d, c in sorted(counts.items()) if d not in done]

    def job(args):
        res = day_value(*args)
        if res is not None:
            with LOCK:
                w.writerow(res)
                f.flush()
        return res is not None

    with cf.ThreadPoolExecutor(5) as ex:
        ok = list(ex.map(job, todo))
    f.close()
    print(f"days done this run: {sum(ok)} of {len(todo)}")


if __name__ == "__main__":
    main()

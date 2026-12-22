"""Monthly sanction-designation indices by target country from OpenSanctions.

Input: raw/opensanctions/entities.ftm.json (collection 'sanctions').
Output: clean/designations_monthly.csv with, per target country and month:
  n_west      new designations by Western senders (US, EU, UK, CA, AU, CH, JP, NZ, NO)
  n_west_ent  entities designated for the first time by any Western sender
  n_crypto    new Western designations of entities that hold a crypto wallet
  n_all       new designations by any sender
"""
import collections
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "raw", "opensanctions", "entities.ftm.json")
OUT = os.path.join(HERE, "clean", "designations_monthly.csv")
WEST = {"us", "eu", "gb", "ca", "au", "ch", "jp", "nz", "no"}
CPROPS = ("country", "nationality", "jurisdiction", "mainCountry", "registrationCountry",
          "citizenship", "incorporationCountry", "flag")


def month(d):
    # dates come as YYYY, YYYY-MM or YYYY-MM-DD; keep only those with a month
    return d[:7] if len(d) >= 7 and d[4] == "-" else None


def main():
    countries = {}
    wallet_holders = set()
    sanctions = []
    with open(SRC) as f:
        for line in f:
            e = json.loads(line)
            p = e["properties"]
            if e["schema"] == "Sanction":
                sanctions.append(p)
            elif e["schema"] == "CryptoWallet":
                wallet_holders.update(p.get("holder", []))
            else:
                cs = set()
                for k in CPROPS:
                    cs.update(c.lower()[:2] for c in p.get(k, []))
                if cs:
                    countries[e["id"]] = cs
    counts = collections.defaultdict(lambda: collections.Counter())
    first_west = {}
    for p in sanctions:
        dates = [m for m in (month(d) for d in p.get("listingDate", []) + p.get("startDate", [])) if m]
        if not dates:
            continue
        m = min(dates)
        senders = {c.lower() for c in p.get("country", [])}
        west = bool(senders & WEST)
        for ent in p.get("entity", []):
            for tc in countries.get(ent, ()):
                key = (tc, m)
                counts[key]["n_all"] += 1
                if west:
                    counts[key]["n_west"] += 1
                    if ent in wallet_holders:
                        counts[key]["n_crypto"] += 1
            if west:
                if ent not in first_west or m < first_west[ent]:
                    first_west[ent] = m
    for ent, m in first_west.items():
        for tc in countries.get(ent, ()):
            counts[(tc, m)]["n_west_ent"] += 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["iso2", "month", "n_west", "n_west_ent", "n_crypto", "n_all"])
        for (tc, m), c in sorted(counts.items()):
            if "1990-01" <= m <= "2026-12":
                w.writerow([tc, m, c["n_west"], c["n_west_ent"], c["n_crypto"], c["n_all"]])
    print(f"sanction records: {len(sanctions)}, wallet holders: {len(wallet_holders)}, rows: {len(counts)}")


if __name__ == "__main__":
    main()

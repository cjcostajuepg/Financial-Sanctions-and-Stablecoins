"""Quarterly index of Russian capital controls on export earnings, 2014Q1-2026Q4.

cc_t = average over the quarter of (share of export FX earnings that must be sold) / 0.8,
so that the 80% mandatory sale of February 2022 equals one. Daily regime:
  28 Feb 2022  80% sale (Presidential decree No. 79)                   -> 1.0
  23 May 2022  50% sale (decree No. 303)                               -> 0.625
  10 Jun 2022  0% (Government Commission)                               -> 0
  16 Oct 2023  80% repatriation, 90% of it sold (43 groups)             -> 0.9
  21 Jun 2024  60% repatriation                                         -> 0.675
  15 Jul 2024  40% repatriation                                         -> 0.45
  1 May 2025   decree lapsed; reinstated 25 May 2025 at 40%             -> 0, then 0.45
  14 Aug 2025  zero                                                     -> 0
Sources: Lidings (2023), Bank of Russia (26 May 2022), Interfax (28 Jun 2022,
21 Jun 2024, 26 May 2025, 14 Aug 2025), Carnegie (Oct 2023).
"""
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REGIME = [("2014-01-01", 0.0), ("2022-02-28", 1.0), ("2022-05-23", 0.625), ("2022-06-10", 0.0),
          ("2023-10-16", 0.9), ("2024-06-21", 0.675), ("2024-07-15", 0.45), ("2025-05-01", 0.0),
          ("2025-05-25", 0.45), ("2025-08-14", 0.0)]


def main():
    days = pd.date_range("2014-01-01", "2026-12-31")
    s = pd.Series(0.0, index=days)
    for d, v in REGIME:
        s.loc[d:] = v
    q = s.resample("QE").mean()
    q.index = q.index.to_period("Q")
    q.name = "cc"
    q.to_csv(os.path.join(HERE, "clean", "capital_controls_quarterly.csv"))
    print(q.loc["2021Q4":].round(3).to_string())


if __name__ == "__main__":
    main()

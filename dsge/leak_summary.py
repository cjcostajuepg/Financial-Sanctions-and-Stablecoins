"""Leak, crypto share and GDP losses from pf_paths<tag>.csv (no welfare needed)."""
import sys
import pandas as pd


def summary(tag):
    p = pd.read_csv(f"pf_paths{tag}.csv")
    p = p[(p.t >= 1) & (p.t <= 20)]

    def avg(sc, v, pct=True):
        d = p[(p.scenario == sc) & (p["var"] == v)]
        return (100 * (d.value / d.ss0 - 1)).mean() if pct else 100 * d.value.mean()
    gb, gn, ge = avg("Baseline", "gdp"), avg("No crypto", "gdp"), avg("Enforcement in 2022Q2", "gdp")
    mb, mn = avg("Baseline", "M"), avg("No crypto", "M")
    return dict(tag=tag, gdp_base=gb, gdp_nocrypto=gn, leak=100 * (1 - gb / gn), leak_early=100 * (1 - ge / gn),
                leak_M=100 * (1 - mb / mn), om=avg("Baseline", "om", False))


if __name__ == "__main__":
    print(pd.DataFrame([summary(t) for t in sys.argv[1:]]).round(3).to_string())

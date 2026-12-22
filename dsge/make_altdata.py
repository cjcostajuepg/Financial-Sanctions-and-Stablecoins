"""Share of import payments (and export receipts) settled outside currencies of the
countries on Russia's 'unfriendly' list (Government Order 430-r), quarterly, from the
Bank of Russia table cur_str_new.xlsx (sheets 'ИМПОРТ кварталы', 'ЭКСПОРТ кварталы', row 'Всего').
alt = rubles + other currencies = 100 - unfriendly currencies. Adds alt_obs (imports)
and altx_obs (exports), as log-odds x100, to realdata.mat -> realdata_alt.mat (2014Q2-2026Q2; NaN before 2019Q1)."""
import sys, re, numpy as np, pandas as pd, scipy.io as sio, openpyxl
src = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/cbr/dl/cur_str_new.xlsx"
wb = openpyxl.load_workbook(src, data_only=True)
def series(sheet):
    rows = [list(r) for r in wb[sheet].iter_rows(values_only=True)]
    hdr = next(r for r in rows if any(isinstance(x, str) and "квартал" in x for x in r))
    tot = next(i for i, r in enumerate(rows) if r[0] == "Всего")
    unf = rows[tot + 1]; assert "перечню" in str(unf[1])
    out = {}
    for j, h in enumerate(hdr):
        if isinstance(h, str) and "квартал" in h:
            q, y = re.findall(r"(\d)\s*квартал\s*(\d{4})", h)[0]
            out[f"{y}Q{q}"] = 100 - float(unf[j])
    return pd.Series(out)
imp, exp = series("ИМПОРТ кварталы"), series("ЭКСПОРТ кварталы")
pd.DataFrame({"alt_imports": imp, "alt_exports": exp}).to_csv("/home/claude/dsge/alt_share_cbr.csv")
q = pd.period_range("2014Q2", "2026Q2", freq="Q").astype(str)
d = sio.loadmat("/home/claude/dsge/realdata.mat"); d = {k: v for k, v in d.items() if not k.startswith("__")}
lo = lambda v: 100*np.log(v/(100-v))   # log-odds x100, as in the measurement equation
d["alt_obs"] = np.array([lo(imp.get(x, np.nan)) for x in q])[:, None]
d["altx_obs"] = np.array([lo(exp.get(x, np.nan)) for x in q])[:, None]
sio.savemat("/home/claude/dsge/realdata_alt.mat", d)
print(pd.DataFrame({"imp": imp, "exp": exp}).round(1).T.to_string())

"""Niat vs perilaku nyata: apakah donor yang berniat kembali benar-benar kembali?"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from . import bayes

ACTUAL, DAYS = "kembali_nyata", "hari_kembali"


def conversion_table(df: pd.DataFrame, outcome: str) -> pd.DataFrame:
    """Persentase donor yang benar-benar kembali untuk tiap tingkat niat (1-5)."""
    rows = []
    for lv, d in df.groupby(outcome):
        k, n = int(d[ACTUAL].sum()), len(d)
        lo, hi = bayes.wilson(k, n)
        rows.append({"Niat": int(lv), "n": n, "Kembali": k, "% kembali": k / n, "Bawah 95%": lo, "Atas 95%": hi})
    return pd.DataFrame(rows)


def conversion_rate(df: pd.DataFrame, outcome: str, threshold: int = 4) -> dict:
    """P(kembali | niat >= ambang) dan P(kembali | niat < ambang), plus uji Fisher."""
    hi, lo = df[df[outcome] >= threshold][ACTUAL], df[df[outcome] < threshold][ACTUAL]
    out = {"n_hi": len(hi), "n_lo": len(lo), "rate_hi": float(hi.mean()) if len(hi) else float("nan"),
           "rate_lo": float(lo.mean()) if len(lo) else float("nan"), "overall": float(df[ACTUAL].mean())}
    if len(hi) and len(lo):
        tab = [[int(hi.sum()), int(len(hi) - hi.sum())], [int(lo.sum()), int(len(lo) - lo.sum())]]
        out["p_fisher"] = float(stats.fisher_exact(tab)[1])
    else:
        out["p_fisher"] = float("nan")
    return out


def logistic(df: pd.DataFrame, outcome: str) -> dict:
    """Regresi logistik: kembali_nyata ~ niat. Odds ratio per kenaikan 1 poin niat, dan AUC."""
    y = df[ACTUAL].astype(int)
    if y.nunique() < 2 or df[outcome].nunique() < 2:
        return {"or": float("nan"), "lo": float("nan"), "hi": float("nan"), "p": float("nan"), "auc": float("nan")}
    m = sm.Logit(y, sm.add_constant(df[[outcome]].astype(float))).fit(disp=False)
    ci = np.exp(m.conf_int().loc[outcome])
    pos, neg = df[outcome][y == 1], df[outcome][y == 0]
    u = stats.mannwhitneyu(pos, neg).statistic
    return {"or": float(np.exp(m.params[outcome])), "lo": float(ci[0]), "hi": float(ci[1]),
            "p": float(m.pvalues[outcome]), "auc": float(u / (len(pos) * len(neg)))}


def return_interval(df: pd.DataFrame) -> dict:
    """Jarak hari sampai kembali, HANYA di antara donor yang kembali (donor yang belum kembali tidak ikut)."""
    d = df.loc[(df[ACTUAL] == 1) & df[DAYS].notna(), DAYS]
    if d.empty:
        return {"n": 0}
    return {"n": len(d), "median": float(d.median()), "mean": float(d.mean()),
            "q25": float(d.quantile(.25)), "q75": float(d.quantile(.75)),
            "within": {t: float((d <= t).mean()) for t in (60, 90, 120)}, "values": d.values}

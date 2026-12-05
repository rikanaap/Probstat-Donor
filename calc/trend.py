"""Tren antar periode dan perbandingan dua periode."""
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests


def period_means(df: pd.DataFrame, cols: list, period: str = "periode") -> pd.DataFrame:
    out = df.groupby(period)[cols].mean()
    out.insert(0, "n", df.groupby(period).size())
    return out.sort_index()


def trend_test(df: pd.DataFrame, cols: list, period: str = "periode") -> pd.DataFrame:
    """Korelasi Spearman antara urutan periode dan nilai tiap responden + kemiringan (poin per periode)."""
    order = {p: i for i, p in enumerate(sorted(df[period].unique()))}
    t = df[period].map(order)
    rows = []
    for c in cols:
        if df[c].nunique() < 2 or t.nunique() < 2:
            rows.append({"Variabel": c, "rho": np.nan, "p": np.nan, "Kemiringan/periode": np.nan})
            continue
        rho, p = stats.spearmanr(t, df[c])
        rows.append({"Variabel": c, "rho": float(rho), "p": float(p), "Kemiringan/periode": float(stats.linregress(t, df[c]).slope)})
    out = pd.DataFrame(rows)
    ok = out["p"].notna()
    out["p Holm"] = np.nan
    if ok.any():
        out.loc[ok, "p Holm"] = multipletests(out.loc[ok, "p"], method="holm")[1]
    return out


def compare_periods(df: pd.DataFrame, a: str, b: str, cols: list, period: str = "periode") -> pd.DataFrame:
    """Periode A vs B: selisih rerata, Mann-Whitney, koreksi Holm."""
    rows = []
    for c in cols:
        x, y = df[df[period] == a][c], df[df[period] == b][c]
        try:
            p = float(stats.mannwhitneyu(x, y).pvalue)
        except ValueError:
            p = float("nan")
        rows.append({"Variabel": c, "Rerata A": x.mean(), "Rerata B": y.mean(), "Selisih (B-A)": y.mean() - x.mean(), "p": p})
    out = pd.DataFrame(rows)
    ok = out["p"].notna()
    out["p Holm"] = np.nan
    if ok.any():
        out.loc[ok, "p Holm"] = multipletests(out.loc[ok, "p"], method="holm")[1]
    return out

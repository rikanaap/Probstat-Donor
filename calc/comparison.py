"""Perbandingan antar kelompok (nonparametrik) dan ringkasan segmen."""
from itertools import combinations
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from . import bayes


def kruskal(df: pd.DataFrame, value: str, group: str) -> dict:
    groups = [g[value].values for _, g in df.groupby(group) if len(g) > 0]
    n, k = len(df), len(groups)
    try:
        h, p = stats.kruskal(*groups)
    except ValueError:  # semua nilai identik / kelompok kurang dari 2
        return {"H": float("nan"), "p": float("nan"), "epsilon²": float("nan")}
    return {"H": h, "p": p, "epsilon²": (h - k + 1) / (n - k) if n > k else float("nan")}


def pairwise(df: pd.DataFrame, value: str, group: str) -> pd.DataFrame:
    """Uji Mann-Whitney antar pasangan kelompok + koreksi Holm."""
    rows = []
    for a, b in combinations(sorted(df[group].dropna().unique()), 2):
        x, y = df[df[group] == a][value], df[df[group] == b][value]
        try:
            p = stats.mannwhitneyu(x, y).pvalue
        except ValueError:
            p = float("nan")
        rows.append((a, b, x.mean(), y.mean(), p))
    out = pd.DataFrame(rows, columns=["Kelompok A", "Kelompok B", "Rerata A", "Rerata B", "p mentah"])
    if out.empty:
        out["p Holm"] = []
        return out
    ok = out["p mentah"].notna()
    out["p Holm"] = np.nan
    out.loc[ok, "p Holm"] = multipletests(out.loc[ok, "p mentah"], method="holm")[1]
    return out


def group_summary(df: pd.DataFrame, group: str, outcome: str, satisfaction: str, threshold: int = 4) -> pd.DataFrame:
    """Per kelompok: n, rerata, dan % niat kembali (>= threshold) beserta selang Wilson 95%."""
    rows = []
    for g, d in df.groupby(group):
        k, n = int((d[outcome] >= threshold).sum()), len(d)
        lo, hi = bayes.wilson(k, n)
        rows.append({"Kelompok": g, "n": n, "Rerata niat kembali": d[outcome].mean(),
                     "Rerata kepuasan": d[satisfaction].mean(), "% niat kembali": k / n,
                     "Bawah 95%": lo, "Atas 95%": hi})
    return pd.DataFrame(rows)


def compare_groups(df: pd.DataFrame, value: str, group: str) -> dict:
    """Uji beda skor antar kelompok: Mann-Whitney (2 kelompok) atau Kruskal-Wallis (>2)."""
    labels = sorted(df[group].dropna().unique())
    if len(labels) < 2:
        return {"test": "-", "p": float("nan"), "effect": float("nan")}
    if len(labels) == 2:
        x, y = (df[df[group] == g][value] for g in labels)
        try:
            u, p = stats.mannwhitneyu(x, y)
        except ValueError:
            return {"test": "Mann-Whitney U", "p": float("nan"), "effect": float("nan")}
        return {"test": "Mann-Whitney U", "p": float(p), "effect": float(1 - 2 * u / (len(x) * len(y)))}  # rank-biserial
    r = kruskal(df, value, group)
    return {"test": "Kruskal-Wallis", "p": float(r["p"]), "effect": float(r["epsilon²"])}


def proportion_test(df: pd.DataFrame, group: str, outcome: str, threshold: int = 4) -> dict:
    """Chi-kuadrat independensi: apakah proporsi niat kembali berbeda antar kelompok? + Cramer's V."""
    tab = pd.crosstab(df[group], df[outcome] >= threshold)
    tab = tab.loc[tab.sum(axis=1) > 0, tab.sum(axis=0) > 0] if tab.shape[1] > 1 else tab
    if tab.shape[0] < 2 or tab.shape[1] < 2:
        return {"p": float("nan"), "v": float("nan")}
    chi2, p, _, _ = stats.chi2_contingency(tab)
    n = tab.values.sum()
    return {"p": float(p), "v": float(np.sqrt(chi2 / (n * (min(tab.shape) - 1))))}

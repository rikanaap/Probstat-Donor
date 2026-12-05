"""Komentar terbuka dan tren antar waktu."""
import pandas as pd
from calc import config, textmining, trend


def has_comments(df: pd.DataFrame) -> bool:
    return "komentar" in df.columns and df["komentar"].fillna("").astype(str).str.strip().ne("").sum() >= 5


def comment_report(df: pd.DataFrame, items: dict) -> dict:
    parsed = textmining.analyze(df["komentar"].replace("", pd.NA))
    summ = textmining.theme_summary(parsed)
    score = df[list(items)].mean()
    summ["Layanan"] = summ["tema"].map(lambda t: items.get(t, "Lainnya"))
    summ["Nilai survei"] = summ["tema"].map(lambda t: score.get(t, float("nan")))
    n_with = int(df["komentar"].replace("", pd.NA).notna().sum())
    return {"parsed": parsed, "summary": summ, "n_comments": n_with, "n_total": len(df)}


def has_trend(df: pd.DataFrame) -> bool:
    return "periode" in df.columns and df["periode"].dropna().nunique() >= 2


def trend_report(df: pd.DataFrame, items: dict) -> dict:
    d = df.dropna(subset=["periode"])
    cols = [*items, config.SATISFACTION, config.OUTCOME]
    names = {**items, config.SATISFACTION: "Kepuasan umum", config.OUTCOME: "Niat kembali"}
    means = trend.period_means(d, cols).rename(columns=names)
    tt = trend.trend_test(d, cols)
    tt["Variabel"] = tt["Variabel"].map(names)
    return {"means": means, "test": tt, "periods": sorted(d["periode"].unique()), "names": names, "cols": cols, "data": d}


def compare(d: pd.DataFrame, a: str, b: str, cols: list, names: dict) -> pd.DataFrame:
    out = trend.compare_periods(d, a, b, cols)
    out["Variabel"] = out["Variabel"].map(names)
    return out

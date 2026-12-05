"""Segmentasi donor dan perbandingan niat dengan perilaku nyata."""
import pandas as pd
from calc import behavior, comparison, config
from . import insights


def available(df: pd.DataFrame) -> dict:
    """Kolom segmen yang ada dan punya >= 2 kelompok. {kolom: nama tampilan}"""
    return {c: n for c, n in config.SEGMENTS.items() if c in df.columns and df[c].dropna().nunique() >= 2}


def summarize(df: pd.DataFrame, seg: str) -> dict:
    d = df.dropna(subset=[seg])
    return {"table": comparison.group_summary(d, seg, config.OUTCOME, config.SATISFACTION, config.THRESHOLD),
            "score_test": comparison.compare_groups(d, config.OUTCOME, seg),
            "prop_test": comparison.proportion_test(d, seg, config.OUTCOME, config.THRESHOLD),
            "n": len(d), "missing": len(df) - len(d)}


def priorities_by_segment(df: pd.DataFrame, items: dict, seg: str, top: int = 3) -> dict:
    """Prioritas per kelompok; kelompok kecil ditandai None."""
    out = {}
    for g, d in df.dropna(subset=[seg]).groupby(seg):
        out[g] = insights.priorities(d.reset_index(drop=True), items, top) if len(d) >= config.MIN_GROUP else None
    return out


def has_behavior(df: pd.DataFrame) -> bool:
    return "kembali_nyata" in df.columns and df["kembali_nyata"].notna().sum() >= 20


def behavior_report(df: pd.DataFrame) -> dict:
    d = df.dropna(subset=["kembali_nyata"]).copy()
    return {"n": len(d), "table": behavior.conversion_table(d, config.OUTCOME),
            "rates": behavior.conversion_rate(d, config.OUTCOME, config.THRESHOLD),
            "logit": behavior.logistic(d, config.OUTCOME),
            "interval": behavior.return_interval(d) if "hari_kembali" in d.columns else {"n": 0}}


def observed_conversion(df: pd.DataFrame):
    """P(kembali nyata | niat >= ambang), dipakai sebagai faktor konversi di simulasi. None bila tak ada data."""
    if not has_behavior(df):
        return None
    r = behavior.conversion_rate(df.dropna(subset=["kembali_nyata"]), config.OUTCOME, config.THRESHOLD)
    return None if r["rate_hi"] != r["rate_hi"] else r["rate_hi"]

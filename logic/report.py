"""Merangkum semua hasil analisis sekali jalan (dipanggil saat tombol Analisis ditekan)."""
import pandas as pd
from calc import config, regression
from . import insights


def build(df: pd.DataFrame, items: dict) -> dict:
    keys = list(items)
    diag = regression.diagnostics(df, keys, config.OUTCOME)
    diag["table"] = diag["table"].rename(index=items)
    return {"top": insights.priorities(df, items), "quality": insights.data_quality(df, items),
            "scores": insights.item_scores(df, items), "sessions": insights.session_summary(df),
            "diag": diag, "consistency": insights.consistency(df, items), "items": items}

"""Ordered logit: model yang cocok untuk jawaban skala Likert 1-5 (ordinal)."""
import numpy as np
import pandas as pd
from scipy.special import expit
from statsmodels.miscmodels.ordinal_model import OrderedModel


def fit(df: pd.DataFrame, items: list, outcome: str):
    levels = sorted(df[outcome].astype(int).unique())
    y = pd.Categorical(df[outcome].astype(int), categories=levels, ordered=True)
    res = OrderedModel(y, df[items].astype(float), distr="logit").fit(method="bfgs", disp=False, maxiter=500)
    res._levels = levels  # simpan urutan level untuk prob_ge
    res._items = list(items)
    return res


def prob_ge(res, x: pd.DataFrame, threshold: int) -> np.ndarray:
    """P(Y >= threshold) untuk tiap baris x."""
    items, levels = res._items, res._levels
    k = len(items)
    beta = np.asarray(res.params)[:k]
    cuts = np.asarray(res.model.transform_threshold_params(np.asarray(res.params)))  # [-inf, c1, ..., inf]
    xb = x[items].values.astype(float) @ beta
    j0 = sum(1 for lv in levels if lv < threshold)  # banyaknya level di bawah ambang
    if j0 == 0:
        return np.ones(len(x))
    if j0 >= len(levels):
        return np.zeros(len(x))
    return 1.0 - expit(cuts[j0] - xb)


def summary(res) -> pd.DataFrame:
    k = len(res._items)
    p = np.asarray(res.params)[:k]
    se = np.asarray(res.bse)[:k]
    z = p / se
    from scipy.stats import norm
    return pd.DataFrame({"Koefisien (log-odds)": p, "Odds ratio": np.exp(p),
                         "p": 2 * (1 - norm.cdf(np.abs(z)))}, index=res._items)

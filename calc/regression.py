"""Perhitungan inti: pengaruh tiap item terhadap niat kembali, plus diagnostik model."""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor


def fit(df: pd.DataFrame, items: list, outcome: str):
    return sm.OLS(df[outcome], sm.add_constant(df[items])).fit()


def standardized_beta(df: pd.DataFrame, items: list, outcome: str) -> pd.Series:
    cols = items + [outcome]
    z = (df[cols] - df[cols].mean()) / df[cols].std(ddof=1)
    return sm.OLS(z[outcome], z[items]).fit().params


def priority_map(df: pd.DataFrame, items: list, outcome: str) -> pd.DataFrame:
    return pd.DataFrame({"Pengaruh (beta)": standardized_beta(df, items, outcome),
                         "Kinerja (rerata)": df[items].mean()})


def vif(df: pd.DataFrame, items: list) -> pd.Series:
    """Variance Inflation Factor tiap item. >5 patut dicurigai, >10 serius."""
    x = sm.add_constant(df[items]).values
    with np.errstate(divide="ignore", invalid="ignore"):
        vals = [variance_inflation_factor(x, i + 1) for i in range(len(items))]
    return pd.Series(vals, index=items, name="VIF")


def diagnostics(df: pd.DataFrame, items: list, outcome: str) -> dict:
    """Seberapa bisa dipercaya modelnya: R2, koefisien + selang 95%, p-value, VIF."""
    m = fit(df, items, outcome)
    ci = m.conf_int().loc[items]
    table = pd.DataFrame({"Koefisien": m.params[items], "Bawah 95%": ci[0], "Atas 95%": ci[1],
                          "p": m.pvalues[items], "VIF": vif(df, items)})
    return {"table": table, "r2": float(m.rsquared), "adj_r2": float(m.rsquared_adj),
            "f_p": float(m.f_pvalue), "n": int(m.nobs), "max_vif": float(np.nanmax(table["VIF"].values))}

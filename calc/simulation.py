"""Simulasi skenario: kenaikan layanan -> peluang niat kembali -> ekspektasi donor.

Dua model tersedia:
  "ols"     : regresi linear + residual normal (sederhana, cepat)
  "ordinal" : ordered logit (lebih cocok untuk skala Likert)
Ketidakpastian dihitung dengan bootstrap responden (berpasangan, termasuk ketidakpastian koefisien),
bukan rumus Wald dua proporsi independen.
"""
import numpy as np
import pandas as pd
from scipy import stats
from . import ordinal, regression


def _shifted(df, items, changes):
    ch = pd.Series(changes, dtype=float).reindex(items).fillna(0.0)
    return (df[items] + ch).clip(1, 5)


def _delta_ols(df, items, outcome, changes, threshold):
    model = regression.fit(df, items, outcome)
    coef = model.params[items]
    sigma = max(float(np.sqrt(model.mse_resid)), 1e-6)
    new = _shifted(df, items, changes)
    shift = ((new - df[items]) * coef).sum(axis=1)
    cut = threshold - 0.5  # jawaban bulat: Y >= threshold  <=>  Y* > threshold - 0.5
    base = model.fittedvalues
    return float((stats.norm.sf((cut - base - shift) / sigma) - stats.norm.sf((cut - base) / sigma)).mean())


def _delta_ordinal(df, items, outcome, changes, threshold):
    res = ordinal.fit(df, items, outcome)
    new = _shifted(df, items, changes)
    return float((ordinal.prob_ge(res, new, threshold) - ordinal.prob_ge(res, df[items], threshold)).mean())


def _point(df, items, outcome, changes, threshold, model):
    """(p0, p1): proporsi niat kembali sebelum dan sesudah. p0 = proporsi teramati, p1 = p0 + selisih model."""
    p0 = float((df[outcome] >= threshold).mean())
    delta = (_delta_ordinal if model == "ordinal" else _delta_ols)(df, items, outcome, changes, threshold)
    return p0, float(np.clip(p0 + delta, 0, 1))


def scenario(df, items, outcome, changes, N, threshold=4, model="ols", conversion=1.0):
    """Estimasi titik. conversion = peluang niat -> benar-benar kembali (1.0 = anggap niat = kedatangan)."""
    p0, p1 = _point(df, items, outcome, changes, threshold, model)
    c = float(np.clip(conversion, 0, 1))
    return {"p0": p0, "p1": p1, "N": N, "conversion": c,
            "exp0": N * p0 * c, "exp1": N * p1 * c, "extra_donors": N * (p1 - p0) * c}


def bootstrap(df, items, outcome, changes, N, threshold=4, model="ols", conversion=1.0, B=500, seed=0):
    """Bootstrap responden + Monte Carlo Binomial.

    ci_extra : selang 95% tambahan donor (ketidakpastian estimasi, berpasangan)
    pred1    : simulasi jumlah donor kembali setelah perbaikan ~ Binomial(N, p1) dengan p1 hasil bootstrap
    """
    rng = np.random.default_rng(seed)
    n, c = len(df), float(np.clip(conversion, 0, 1))
    p0s, p1s = [], []
    for _ in range(B):
        d = df.iloc[rng.integers(0, n, n)].reset_index(drop=True)
        try:
            a, b = _point(d, items, outcome, changes, threshold, model)
        except Exception:  # sampel bootstrap yang gagal difit dilewati
            continue
        p0s.append(a), p1s.append(b)
    if len(p0s) < max(20, B // 5):
        raise RuntimeError("Bootstrap gagal: model tidak stabil pada data ini.")
    p0s, p1s = np.array(p0s), np.array(p1s)
    extra = N * (p1s - p0s) * c
    exp0, exp1 = N * p0s * c, N * p1s * c
    pred1 = rng.binomial(N, np.clip(p1s * c, 0, 1))
    q = lambda a: tuple(float(v) for v in np.percentile(a, [2.5, 97.5]))
    return {"extra": extra, "exp0": exp0, "exp1": exp1, "pred1": pred1,
            "ci_extra": q(extra), "ci0": q(exp0), "ci1": q(exp1), "pred_ci1": q(pred1),
            "prob_positive": float((extra > 0).mean()), "B_used": len(p0s)}


def sensitivity(df, items, outcome, step, N, threshold=4, model="ols", conversion=1.0) -> pd.DataFrame:
    """Tambahan donor jika HANYA satu layanan naik sebesar `step` (untuk tornado chart)."""
    rows = []
    for k in items:
        r = scenario(df, items, outcome, {k: step}, N, threshold, model, conversion)
        rows.append({"item": k, "extra_donors": r["extra_donors"]})
    return pd.DataFrame(rows).sort_values("extra_donors", ascending=False).reset_index(drop=True)

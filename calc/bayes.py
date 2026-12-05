"""Inferensi proporsi: Beta-Binomial (Bayesian) dan selang Wilson (frekuentis) sebagai pembanding."""
import numpy as np
from scipy import stats
from statsmodels.stats.proportion import proportion_confint


def beta_posterior(k: int, n: int, a: float = 1.0, b: float = 1.0, level: float = 0.95) -> dict:
    """Prior Beta(a,b) + k sukses dari n  ->  posterior Beta(a+k, b+n-k)."""
    post = stats.beta(a + k, b + n - k)
    lo, hi = post.interval(level)
    return {"k": k, "n": n, "mle": k / n if n else float("nan"), "mean": float(post.mean()),
            "lo": float(lo), "hi": float(hi), "a": a + k, "b": b + n - k}


def wilson(k: int, n: int, level: float = 0.95) -> tuple:
    if n == 0:
        return (float("nan"), float("nan"))
    lo, hi = proportion_confint(k, n, alpha=1 - level, method="wilson")
    return float(lo), float(hi)


def prob_greater(k1, n1, k2, n2, a=1.0, b=1.0, draws=20000, seed=0) -> float:
    """P(p1 > p2) dari dua posterior Beta, dihitung dengan Monte Carlo."""
    rng = np.random.default_rng(seed)
    p1 = rng.beta(a + k1, b + n1 - k1, draws)
    p2 = rng.beta(a + k2, b + n2 - k2, draws)
    return float((p1 > p2).mean())

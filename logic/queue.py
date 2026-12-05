"""Model antrean dari catatan kedatangan donor."""
import pandas as pd
from calc import config, queueing


def analyze_arrivals(timestamps: pd.Series, sessions: dict = None) -> dict:
    sessions = sessions or config.DEFAULT_SESSIONS
    counts = queueing.hourly_counts(timestamps)
    if counts.empty:
        return {"empty": True}
    rates = queueing.rate_by_hour(counts)
    lam_peak = rates.loc[rates["lambda (donor/jam)"].idxmax()]
    return {"empty": False, "counts": counts, "rates": rates, "check": queueing.poisson_check(rates),
            "by_session": queueing.lambda_by_session(rates, sessions),
            "peak_hour": int(lam_peak["Jam"]), "lam_peak": float(lam_peak["lambda (donor/jam)"]),
            "days": int(counts["date"].nunique())}


def evaluate(lam: float, service_min: float, c: int, target_min: float) -> dict:
    m = queueing.mmc(lam, service_min, c)
    return {**m, "p_over_target": queueing.p_wait_more_than(lam, service_min, c, target_min),
            "p_overload": queueing.p_overload(lam, service_min, c),
            "c_needed": queueing.min_servers(lam, service_min, target_min),
            "target": target_min, "service_min": service_min}


def curve(lam: float, service_min: float, c_max: int) -> pd.DataFrame:
    start = max(1, int(lam * service_min / 60) + 1)
    return queueing.wait_curve(lam, service_min, range(start, max(start + 1, c_max) + 1))

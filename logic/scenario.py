"""Perkiraan dampak perbaikan berbasis teori probabilitas."""
from calc import config, simulation


def what_if(df, items: dict, improve: list, step: float, total_donors: int, model: str = "ols",
            conversion: float = 1.0, boot: int = 500) -> dict:
    keys = list(items)
    changes = {k: (step if k in improve else 0.0) for k in keys}
    point = simulation.scenario(df, keys, config.OUTCOME, changes, total_donors, config.THRESHOLD, model, conversion)
    bs = simulation.bootstrap(df, keys, config.OUTCOME, changes, total_donors, config.THRESHOLD, model, conversion, B=boot)
    sens = simulation.sensitivity(df, keys, config.OUTCOME, step, total_donors, config.THRESHOLD, model, conversion)
    sens["Layanan"] = sens["item"].map(items)
    return {**point, "boot": bs, "sens": sens, "model": model, "improve": improve, "step": step,
            "donor_tambahan": point["extra_donors"], "total": total_donors}

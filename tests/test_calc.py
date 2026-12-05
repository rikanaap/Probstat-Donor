import math
import numpy as np
import pandas as pd
import pytest
from calc import bayes, comparison, config, queueing, sampling, simulation, textmining
from logic import data_io, insights, plan, report, segments, synthetic, voices


@pytest.fixture(scope="module")
def prepared():
    raw = synthetic.generate({"Pagi": 90, "Siang": 90, "Sore": 90})
    df, items, notes, errs = data_io.prepare(raw)
    assert not errs
    return df, items


# ---- sampling & rencana
def test_cochran_and_green():
    assert sampling.cochran(300, 0.10) == 73
    assert sampling.min_for_regression(7) == 111


def test_plan_warns_on_pooled_total_not_per_session():
    rows = plan.make_plan({"Pagi": 300, "Siang": 300, "Sore": 300}, "Standar (disarankan)")
    assert sum(r["Form yang dibagikan"] for r in rows) == 219  # 3 x 73 > 111
    assert plan.pooled(rows, 7)["ok"]
    assert not any("Total form" in w for w in plan.warnings(rows, 7))


def test_plan_ignores_outside_sessions():
    rows = plan.make_plan({"Pagi": 100, plan.OUTSIDE: 50}, "Standar (disarankan)")
    assert [r["Sesi"] for r in rows] == ["Pagi"]


# ---- data
def test_prepare_drops_bad_rows_instead_of_rejecting():
    raw = synthetic.generate({"Pagi": 30, "Siang": 30}, extras=False)
    raw.loc[0, "alur"] = np.nan
    raw.loc[1, "tunggu"] = 9
    df, items, notes, errs = data_io.prepare(raw)
    assert not errs and len(df) == 58 and any("2 baris" in n for n in notes)


def test_prepare_missing_columns_and_custom_items():
    _, _, _, errs = data_io.prepare(pd.DataFrame({"sesi": ["a"]}))
    assert errs
    raw = synthetic.generate({"Pagi": 20}, extras=False).rename(columns={"alur": "parkir"})
    _, items, _, errs = data_io.prepare(raw)
    assert not errs and "parkir" in items and items["parkir"] == "Parkir"


# ---- bayes
def test_beta_posterior_and_wilson():
    p = bayes.beta_posterior(30, 100)
    assert p["mean"] == pytest.approx(31 / 102)
    assert p["lo"] < 0.30 < p["hi"]
    lo, hi = bayes.wilson(30, 100)
    assert lo < 0.30 < hi
    assert bayes.prob_greater(80, 100, 20, 100) > 0.99


# ---- antrean
def test_mm1_matches_closed_form():
    lam, service = 4.0, 10.0  # mu = 6/jam, rho = 2/3
    m = queueing.mmc(lam, service, 1)
    mu = 60 / service
    assert m["rho"] == pytest.approx(lam / mu)
    assert m["p_wait"] == pytest.approx(lam / mu)          # M/M/1: P(wait) = rho
    assert m["wq_min"] == pytest.approx(60 * (lam / mu) / (mu - lam))  # Wq = rho/(mu - lam)


def test_erlang_c_known_value_and_stability():
    assert queueing.erlang_c(2, 1.0) == pytest.approx(1 / 3)  # Erlang C klasik: c=2, a=1
    assert not queueing.mmc(10, 15, 2)["stabil"]
    assert queueing.min_servers(10, 15, 5) >= 3


def test_poisson_check_on_poisson_data():
    t = synthetic.generate_arrivals()
    rates = queueing.rate_by_hour(queueing.hourly_counts(t))
    assert rates["lambda (donor/jam)"].max() > 0
    assert queueing.poisson_check(rates)["p"] > 0.01  # data sintetis ~ Poisson


# ---- simulasi
def test_bootstrap_interval_contains_point_and_is_ordered(prepared):
    df, items = prepared
    keys = list(items)
    ch = {"tunggu": 1.0, "ramah": 1.0, "tusuk": 1.0}
    pt = simulation.scenario(df, keys, config.OUTCOME, ch, 300)
    bs = simulation.bootstrap(df, keys, config.OUTCOME, ch, 300, B=120)
    lo, hi = bs["ci_extra"]
    assert lo < pt["extra_donors"] < hi and lo > 0
    assert bs["prob_positive"] > 0.95 and bs["pred_ci1"][0] < bs["pred_ci1"][1]


def test_conversion_scales_effect(prepared):
    df, items = prepared
    a = simulation.scenario(df, list(items), config.OUTCOME, {"tunggu": 1.0}, 300, conversion=1.0)
    b = simulation.scenario(df, list(items), config.OUTCOME, {"tunggu": 1.0}, 300, conversion=0.5)
    assert b["extra_donors"] == pytest.approx(a["extra_donors"] / 2)


def test_ordinal_runs_and_agrees_in_direction(prepared):
    df, items = prepared
    r = simulation.scenario(df, list(items), config.OUTCOME, {"tunggu": 1.0, "ramah": 1.0}, 300, model="ordinal")
    o = simulation.scenario(df, list(items), config.OUTCOME, {"tunggu": 1.0, "ramah": 1.0}, 300, model="ols")
    assert r["extra_donors"] > 0 and abs(r["extra_donors"] - o["extra_donors"]) < 0.5 * o["extra_donors"]


# ---- insight
def test_priorities_use_dynamic_items(prepared):
    df, items = prepared
    top = insights.priorities(df, items)
    assert len(top) == 3 and top[0]["key"] == "tunggu"  # bobot sebenarnya terbesar di data sintetis


def test_pairwise_and_session_summary(prepared):
    df, _ = prepared
    s = insights.session_summary(df)
    assert s["rendah"] == "Siang" and s["tinggi"] == "Pagi" and len(s["pairwise"]) == 3
    assert (s["pairwise"]["p Holm"] >= s["pairwise"]["p mentah"] - 1e-12).all()


def test_kruskal_identical_values_does_not_crash():
    df = pd.DataFrame({"v": [3] * 10, "g": list("aabbccddee")})
    assert math.isnan(comparison.kruskal(df, "v", "g")["p"])


# ---- segmen, perilaku, komentar, tren
def test_segments_and_behavior(prepared):
    df, items = prepared
    assert {"donor_baru", "jenis_kelamin"} <= set(segments.available(df))
    s = segments.summarize(df, "donor_baru")
    base = s["table"].set_index("Kelompok")["% niat kembali"]
    assert base["Baru"] < base["Ulang"]
    b = segments.behavior_report(df)
    assert b["rates"]["rate_hi"] > b["rates"]["rate_lo"] and b["logit"]["or"] > 1
    assert 0 < segments.observed_conversion(df) < 1


def test_text_clauses_split_sentiment():
    p = textmining.analyze(pd.Series(["Petugas ramah, tapi antre lama", "Penusukan tidak sakit"]))
    got = {(r.tema, r.sentimen) for r in p.itertuples()}
    assert ("ramah", "Positif") in got and ("tunggu", "Negatif") in got and ("tusuk", "Positif") in got


def test_comment_and_trend_reports(prepared):
    df, items = prepared
    c = voices.comment_report(df, items)
    neg = c["summary"].set_index("tema")["% negatif"]
    assert "tunggu" in neg.index
    t = voices.trend_report(df, items)
    assert len(t["periods"]) >= 2
    assert t["test"].set_index("Variabel").loc["Lama menunggu", "rho"] > 0  # sengaja membaik di data demo


# ---- laporan
def test_export_roundtrip(prepared):
    from logic import export
    df, items = prepared
    secs = export.sections(df, items, report.build(df, items))
    assert export.to_pdf(secs)[:5] == b"%PDF-"
    assert export.to_excel(secs, df)[:2] == b"PK"

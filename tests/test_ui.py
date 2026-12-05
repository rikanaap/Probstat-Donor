"""Uji asap: tiap halaman dirender tanpa galat, dengan data contoh sudah ada di sesi."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

PAGES = ["plan", "result", "segments", "voices", "queue", "report_page", "info", "about"]
SIMPLE = ["plan", "result", "voices"]  # halaman yang punya versi Menu Utama (expert=False)
APP = str(Path(__file__).resolve().parents[1] / "app.py")


def _script(page, expert=True):
    import streamlit as st
    from logic import data_io, report, synthetic
    from ui import theme
    from ui.pages import about, home, info, plan, queue, report_page, result, segments, voices
    mods = dict(about=about, info=info, home=home, plan=plan, result=result, segments=segments, voices=voices, queue=queue, report_page=report_page)
    theme.apply()
    if "data" not in st.session_state:
        df, items, notes, _ = data_io.prepare(synthetic.generate({"Pagi": 90, "Siang": 90, "Sore": 90}))
        st.session_state.update({"data": df, "items": items, "notes": notes, "report": report.build(df, items)})
    fn = mods[page].render
    fn(expert=False) if not expert else fn()


@pytest.mark.parametrize("page", PAGES)
def test_page_renders(page):
    at = AppTest.from_function(_script, args=(page,), default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]


@pytest.mark.parametrize("page", SIMPLE)
def test_simple_page_renders(page):
    at = AppTest.from_function(_script, args=(page, False), default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]


def test_home_renders_with_and_without_data():
    at = AppTest.from_function(_script, args=("home",), default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]

    def empty():
        from ui import theme
        from ui.pages import home
        theme.apply()
        home.render()
    at = AppTest.from_function(empty, default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]
    assert any(b.label == "Unggah data survei" for b in at.button)


def test_home_service_button_preselects_and_navigates():
    at = AppTest.from_function(_script, args=("home",), default_timeout=60).run()
    at.button(key="fix_0").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.session_state["nav_Menu Utama"] == "Hasil" and len(at.session_state["sim_choice"]) == 1


def test_manage_data_panel_opens_and_demo_loads_data():
    at = AppTest.from_file(APP, default_timeout=90).run()
    at.button(key="dp_open").click().run()
    assert not at.exception, [e.value for e in at.exception]
    at.button(key="demo_survey").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.session_state["data"] is not None and "report" in at.session_state


def test_report_page_only_offers_pdf():
    at = AppTest.from_function(_script, args=("report_page",), default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]
    labels = [b.label for b in at.get("download_button")]
    assert labels == ["Unduh laporan (PDF)"], labels


def test_plan_demo_data_flow():
    at = AppTest.from_function(_script, args=("plan",), default_timeout=60).run()
    at.radio[0].set_value("Catatan jam kedatangan donor").run()
    assert not at.exception and any(b.label == "Kelola data" for b in at.button)  # belum ada data -> arahkan ke panel
    from logic import synthetic
    at.session_state["arrivals"] = synthetic.generate_arrivals()
    at.run()
    assert not at.exception
    assert any("Total dibagikan" in m.value for m in at.markdown)


def test_simulation_button_runs():
    at = AppTest.from_function(_script, args=("result",), default_timeout=120).run()
    btn = next(b for b in at.button if b.label == "Hitung perkiraan")
    btn.click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.session_state["sim"]["boot"]["prob_positive"] > 0.9


def test_simple_simulation_hides_technical_controls():
    at = AppTest.from_function(_script, args=("result", False), default_timeout=120).run()
    assert not at.radio  # tanpa pilihan model
    next(b for b in at.button if b.label == "Hitung perkiraan").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert "sim" in at.session_state


def test_queue_demo_runs():
    at = AppTest.from_function(_script, args=("queue",), default_timeout=60).run()
    assert not at.exception and any(b.label == "Kelola data" for b in at.button)
    from logic import synthetic
    at.session_state["arrivals"] = synthetic.generate_arrivals()
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert "queue_lines" in at.session_state


def test_full_app_switches_modes():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.session_state["mode"] == "Menu Utama"
    utama = at.radio(key="nav_Menu Utama").options
    assert any(o.endswith("Beranda") for o in utama) and not any(o.endswith("Antrean") for o in utama)
    at.radio(key="mode").set_value("Menu Ahli").run()
    assert not at.exception, [e.value for e in at.exception]
    ahli = at.radio(key="nav_Menu Ahli").options
    assert any(o.endswith("Antrean") for o in ahli) and not any(o.endswith("Beranda") for o in ahli)


def test_info_and_about_in_both_modes_without_profile_avatar():
    at = AppTest.from_file(APP, default_timeout=60).run()
    for mode in ("Menu Utama", "Menu Ahli"):
        at.radio(key="mode").set_value(mode).run()
        opts = at.radio(key=f"nav_{mode}").options
        assert any(o.endswith("Informasi") for o in opts) and any(o.endswith("Pengembang") for o in opts)
    html = " ".join(m.value for m in at.markdown)
    assert "class='avatar'" not in html and "class='brand'" in html and "<svg" in html


def test_extra_indicator_is_accepted():
    import numpy as np
    from logic import data_io, synthetic
    raw = synthetic.generate({"Pagi": 40, "Siang": 40})
    raw["toilet_bersih"] = np.random.default_rng(0).integers(1, 6, len(raw))
    df, items, _, errs = data_io.prepare(raw)
    assert not errs and items["toilet_bersih"] == "Toilet bersih"

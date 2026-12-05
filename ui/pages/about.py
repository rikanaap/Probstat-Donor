"""Halaman Pengembang: tim pembuat aplikasi dan dosen pembimbing."""
import base64
from html import escape
from pathlib import Path

import streamlit as st
from calc import config
from .. import components as c

ASSETS = Path(__file__).resolve().parents[2] / "assets" / "team"
MIME = {".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}


def _photo(name: str) -> str:
    """Foto jadi data-URI supaya tampil tanpa server berkas statis. Berkas tak ada -> lingkaran kosong."""
    f = ASSETS / name
    if not f.is_file():
        return "data:image/svg+xml;base64," + base64.b64encode(
            b"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 10'><rect width='10' height='10' fill='#E6E6EA'/></svg>").decode()
    return f"data:{MIME.get(f.suffix.lower(), 'image/png')};base64," + base64.b64encode(f.read_bytes()).decode()


def _person(photo: str, name: str, sub: str, lead: bool = False) -> str:
    return (f"<div class='person{' lead' if lead else ''}'><img src='{_photo(photo)}' alt='Foto {escape(name)}'>"
            f"<div class='nm'>{escape(name)}</div><div class='sub'>{escape(sub)}</div></div>")


def render():
    c.header("Pengembang", f"Aplikasi ini dibuat oleh Tim “{config.TEAM_NAME}”.")
    team, lead = st.columns([3, 1.25], gap="large")
    with team:
        with c.card():
            st.markdown(f"<span class='role'>Tim {escape(config.TEAM_NAME)}</span>", unsafe_allow_html=True)
            members = config.TEAM
            per_row = 2
            for i in range(0, len(members), per_row):
                cols = st.columns(per_row)
                for col, m in zip(cols, members[i:i + per_row]):
                    col.markdown(_person(m["foto"], m["nama"], f"NIM {m['nim']}"), unsafe_allow_html=True)
    with lead:
        s = config.SUPERVISOR
        st.markdown(f"<div class='person lead'><span class='role'>{escape(s['peran'])}</span>"
                    f"<img src='{_photo(s['foto'])}' alt='Foto {escape(s['nama'])}'>"
                    f"<div class='nm'>{escape(s['nama'])}</div></div>", unsafe_allow_html=True)
    st.markdown(f"<div class='copy'>© 2026 Tim {escape(config.TEAM_NAME)}. Seluruh hak dilindungi.<br>"
                "Data pada contoh dan mode demo adalah data simulasi, bukan data donor sebenarnya.</div>", unsafe_allow_html=True)

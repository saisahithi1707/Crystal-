import os
import base64
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

st.set_page_config(
    page_title="CRYSTAL VOLTAGE",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent


def load_img_data_uri(candidates: list[str]) -> str | None:
    search_roots = [BASE_DIR / "assets", BASE_DIR]
    for name in candidates:
        for root in search_roots:
            p_img = root / name
            if p_img.exists() and p_img.is_file():
                ext = p_img.suffix.lower().lstrip(".")
                mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext or 'png'}"
                encoded = base64.b64encode(p_img.read_bytes()).decode("ascii")
                return f"data:{mime};base64,{encoded}"
    return None


GREEN_BATTERY_URI = load_img_data_uri([
    "battery_green.png",
    "green_battery.png",
    "image_287f5e.png",
    "image_287f5e.jpg",
])

TWIN_BATTERY_URI = load_img_data_uri([
    "battery_twin.png",
    "twin_batteries.png",
    "batteries_twin.png",
    "image_2882a2.png",
    "image_2882a2.jpg",
])

# --- SESSION STATE ---
if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "Dark"
if "last_prediction" not in st.session_state:
    st.session_state.last_prediction = None
if "backend_status" not in st.session_state:
    st.session_state.backend_status = ("Ready — click Check Backend or Predict", "info")


def toggle_theme():
    st.session_state.theme_mode = "Light" if st.session_state.theme_mode == "Dark" else "Dark"


is_dark = st.session_state.theme_mode == "Dark"

# --- PALETTES MATCHING THE DASHBOARD STYLE ---
if not is_dark:
    p = {
        "canvas": "linear-gradient(145deg, #EEF2FF 0%, #F8FAFC 50%, #ECFDF5 100%)",
        "sidebar": "linear-gradient(180deg, #FFFFFF 0%, #F1F5FF 100%)",
        "surface": "#FFFFFF",
        "surface_alt": "#F1F5F9",
        "border": "#CBD5E1",
        "border_strong": "#94A3B8",
        "text": "#0F172A",
        "text_sec": "#334155",
        "muted": "#475569",
        "hero_grad": "linear-gradient(120deg, #1E1B4B 0%, #2563EB 52%, #0D9488 100%)",
        "cta_grad": "linear-gradient(90deg, #4F46E5 0%, #6366F1 55%, #8B5CF6 100%)",
        "cta_text": "#FFFFFF",
        "emerald_bg": "#ECFDF5",
        "emerald_bd": "#10B981",
        "emerald_fg": "#065F46",
        "blue_bg": "#EFF6FF",
        "blue_bd": "#3B82F6",
        "blue_fg": "#1E40AF",
        "violet_bg": "#F5F3FF",
        "violet_bd": "#8B5CF6",
        "violet_fg": "#5B21B6",
        "amber_bg": "#FFFBEB",
        "amber_bd": "#F59E0B",
        "amber_fg": "#92400E",
        "rose_bg": "#FFF1F2",
        "rose_bd": "#F43F5E",
        "rose_fg": "#9F1239",
        "chart_tpl": "plotly_white",
        "chart_line": "#2563EB",
        "chart_marker": "#10B981",
        "chart_grid": "#E2E8F0",
    }
else:
    p = {
        "canvas": "radial-gradient(circle at 12% 8%, #132244 0%, #070C16 62%, #05141A 100%)",
        "sidebar": "linear-gradient(180deg, #0B1324 0%, #070C16 100%)",
        "surface": "#0E172A",
        "surface_alt": "#15223B",
        "border": "#243554",
        "border_strong": "#374F7A",
        "text": "#F8FAFC",
        "text_sec": "#E2E8F0",
        "muted": "#94A3B8",
        "hero_grad": "linear-gradient(120deg, #1E1B4B 0%, #1D4ED8 52%, #0F766E 100%)",
        "cta_grad": "linear-gradient(90deg, #4F46E5 0%, #6366F1 55%, #8B5CF6 100%)",
        "cta_text": "#FFFFFF",
        "emerald_bg": "rgba(16, 185, 129, 0.14)",
        "emerald_bd": "#10B981",
        "emerald_fg": "#6EE7B7",
        "blue_bg": "rgba(59, 130, 246, 0.16)",
        "blue_bd": "#60A5FA",
        "blue_fg": "#BFDBFE",
        "violet_bg": "rgba(139, 92, 246, 0.16)",
        "violet_bd": "#A78BFA",
        "violet_fg": "#DDD6FE",
        "amber_bg": "rgba(245, 158, 11, 0.14)",
        "amber_bd": "#FBBF24",
        "amber_fg": "#FDE68A",
        "rose_bg": "rgba(244, 63, 94, 0.16)",
        "rose_bd": "#FB7185",
        "rose_fg": "#FECDD3",
        "chart_tpl": "plotly_dark",
        "chart_line": "#38BDF8",
        "chart_marker": "#34D399",
        "chart_grid": "#1E2D4A",
    }


def render_battery_art(uri: str | None, alt: str, height_px: int = 86, fallback_kind: str = "green") -> str:
    if uri:
        return (
            f'<img src="{uri}" alt="{alt}" '
            f'style="height:{height_px}px;width:auto;max-width:100%;object-fit:contain;'
            f'border-radius:10px;background:{p["surface_alt"]};padding:4px;border:1px solid {p["border"]};" />'
        )
    if fallback_kind == "twin":
        return (
            f'<svg viewBox="0 0 110 76" width="110" height="{height_px}" xmlns="http://www.w3.org/2000/svg">'
            f'<rect x="14" y="16" width="32" height="52" rx="7" fill="#F59E0B"/>'
            f'<rect x="23" y="10" width="14" height="6" rx="2" fill="#94A3B8"/>'
            f'<rect x="58" y="24" width="28" height="44" rx="7" fill="#22D3EE"/>'
            f'<rect x="66" y="19" width="12" height="5" rx="2" fill="#A78BFA"/>'
            f'</svg>'
        )
    return (
        f'<svg viewBox="0 0 64 84" width="64" height="{height_px}" xmlns="http://www.w3.org/2000/svg">'
        f'<rect x="12" y="12" width="40" height="64" rx="7" fill="none" stroke="#94A3B8" stroke-width="3.5"/>'
        f'<rect x="24" y="6" width="16" height="6" rx="2" fill="#94A3B8"/>'
        f'<rect x="17" y="18" width="30" height="8" rx="2" fill="#22C55E"/>'
        f'<rect x="17" y="29" width="30" height="8" rx="2" fill="#22C55E"/>'
        f'<rect x="17" y="40" width="30" height="8" rx="2" fill="#22C55E"/>'
        f'<rect x="17" y="51" width="30" height="8" rx="2" fill="#22C55E"/>'
        f'<rect x="17" y="62" width="30" height="8" rx="2" fill="#22C55E"/>'
        f'</svg>'
    )


# --- GLOBAL STYLES ---
st.markdown(
    f"""
    <style>
        .stApp, [data-testid="stAppViewContainer"], .main {{
            background: {p["canvas"]} !important;
            color: {p["text"]} !important;
        }}
        [data-testid="stHeader"] {{
            background: transparent !important;
        }}
        section[data-testid="stSidebar"], [data-testid="stSidebarContent"] {{
            background: {p["sidebar"]} !important;
            border-right: 1px solid {p["border"]} !important;
        }}

        p, span, label, div, h1, h2, h3, h4, li,
        .stMarkdown, .stMarkdown p, .stMarkdown span, .stMarkdown li,
        [data-testid="stWidgetLabel"] label,
        [data-testid="stWidgetLabel"] p,
        [data-testid="stWidgetLabel"] span {{
            color: {p["text"]} !important;
        }}
        [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {{
            color: {p["muted"]} !important;
        }}

        input::placeholder, textarea::placeholder {{
            color: {p["muted"]} !important;
            opacity: 0.9 !important;
        }}

        .stTextInput input, .stTextArea textarea, .stNumberInput input,
        div[data-baseweb="input"], div[data-baseweb="input"] > div,
        div[data-baseweb="textarea"], div[data-baseweb="textarea"] > div,
        div[data-baseweb="select"], div[data-baseweb="select"] > div {{
            background-color: {p["surface"]} !important;
            color: {p["text"]} !important;
            border-color: {p["border_strong"]} !important;
            border-radius: 8px !important;
        }}
        div[data-baseweb="select"] span,
        div[data-baseweb="select"] div,
        div[data-baseweb="select"] svg {{
            color: {p["text"]} !important;
            fill: {p["text"]} !important;
        }}
        .stNumberInput button {{
            background-color: {p["surface_alt"]} !important;
            color: {p["text"]} !important;
            border-color: {p["border_strong"]} !important;
        }}
        .stNumberInput button * {{
            color: {p["text"]} !important;
            fill: {p["text"]} !important;
        }}

        div[data-baseweb="popover"],
        div[data-baseweb="popover"] > div,
        div[data-baseweb="popover"] ul,
        ul[data-baseweb="menu"] {{
            background-color: {p["surface"]} !important;
            color: {p["text"]} !important;
            border: 1px solid {p["border_strong"]} !important;
        }}
        ul[data-baseweb="menu"] li,
        li[role="option"],
        li[role="option"] * {{
            background-color: {p["surface"]} !important;
            color: {p["text"]} !important;
        }}
        li[role="option"]:hover,
        li[role="option"]:hover *,
        li[role="option"][aria-selected="true"],
        li[role="option"][aria-selected="true"] * {{
            background-color: {p["blue_bg"]} !important;
            color: {p["text"]} !important;
        }}

        div[role="radiogroup"] label,
        div[role="radiogroup"] label * {{
            color: {p["text"]} !important;
        }}
        [data-testid="stSlider"] [data-testid="stTickBarMin"],
        [data-testid="stSlider"] [data-testid="stTickBarMax"],
        [data-testid="stSlider"] div[data-testid="stThumbValue"] {{
            color: {p["text"]} !important;
        }}

        [data-testid="stFileUploader"] section,
        [data-testid="stFileUploader"] section * {{
            background-color: {p["surface_alt"]} !important;
            color: {p["text"]} !important;
            border-color: {p["border_strong"]} !important;
        }}
        [data-testid="stFileUploader"] button {{
            background-color: {p["surface"]} !important;
            color: {p["text"]} !important;
            border: 1px solid {p["border_strong"]} !important;
        }}
        [data-testid="stExpander"],
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary *,
        [data-testid="stExpander"] > div {{
            background-color: {p["surface"]} !important;
            color: {p["text"]} !important;
            border-color: {p["border"]} !important;
        }}

        .stButton > button, .stDownloadButton > button {{
            background-color: {p["surface"]} !important;
            color: {p["text"]} !important;
            border: 1.5px solid {p["border_strong"]} !important;
            border-radius: 8px !important;
            font-weight: 700 !important;
        }}
        .stButton > button *, .stDownloadButton > button * {{
            color: {p["text"]} !important;
        }}
        .stButton > button[kind="primary"] {{
            background: {p["cta_grad"]} !important;
            color: {p["cta_text"]} !important;
            border: none !important;
            padding: 0.72rem 1.35rem !important;
            font-weight: 800 !important;
            box-shadow: 0 8px 20px rgba(79, 70, 229, 0.3) !important;
        }}
        .stButton > button[kind="primary"] * {{
            color: {p["cta_text"]} !important;
        }}

        div[data-baseweb="tab-list"] {{
            gap: 0.55rem !important;
            margin-bottom: 0.7rem !important;
        }}
        button[data-baseweb="tab"] {{
            background-color: {p["surface"]} !important;
            border: 1px solid {p["border"]} !important;
            border-radius: 9px !important;
            padding: 0.4rem 0.9rem !important;
        }}
        button[data-baseweb="tab"] * {{
            color: {p["text_sec"]} !important;
            font-weight: 700 !important;
        }}
        button[data-baseweb="tab"][aria-selected="true"] {{
            background: {p["cta_grad"]} !important;
            border-color: transparent !important;
        }}
        button[data-baseweb="tab"][aria-selected="true"] * {{
            color: #FFFFFF !important;
        }}

        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: {p["surface"]} !important;
            border: 1px solid {p["border"]} !important;
            border-radius: 14px !important;
            padding: 0.4rem 0.55rem !important;
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.14) !important;
        }}

        .cv-hero {{
            background: {p["hero_grad"]};
            border-radius: 14px;
            padding: 1.2rem 1.45rem;
            box-shadow: 0 10px 26px rgba(15, 23, 42, 0.28);
        }}
        .cv-hero, .cv-hero * {{
            color: #FFFFFF !important;
        }}
        .cv-tag {{
            display: inline-block;
            background: rgba(255, 255, 255, 0.16);
            border: 1px solid rgba(255, 255, 255, 0.32);
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            font-size: 0.73rem;
            font-weight: 700;
            letter-spacing: 0.04em;
        }}
        .cv-hero-art {{
            display: flex;
            align-items: center;
            gap: 0.45rem;
            background: rgba(7, 12, 22, 0.28);
            border: 1px solid rgba(255, 255, 255, 0.24);
            border-radius: 12px;
            padding: 0.35rem 0.5rem;
        }}

        .stepper-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 0.65rem;
            margin: 0.65rem 0 0.85rem 0;
        }}
        @media (max-width: 900px) {{
            .stepper-grid {{ grid-template-columns: repeat(2, 1fr); }}
        }}
        .step-tile {{
            background: {p["surface"]};
            border: 1px solid {p["border"]};
            border-top: 3px solid #3B82F6;
            border-radius: 10px;
            padding: 0.55rem 0.75rem;
        }}
        .step-tile.s2 {{ border-top-color: #8B5CF6; }}
        .step-tile.s3 {{ border-top-color: #10B981; }}
        .step-tile.s4 {{ border-top-color: #38BDF8; }}
        .step-num {{
            font-size: 0.68rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: {p["muted"]} !important;
        }}
        .step-title {{
            font-size: 0.88rem;
            font-weight: 800;
            color: {p["text"]} !important;
            margin-top: 0.08rem;
        }}
        .step-sub {{
            font-size: 0.75rem;
            color: {p["text_sec"]} !important;
            margin-top: 0.1rem;
        }}

        .badge-blue {{
            display: inline-block;
            background: {p["blue_bg"]};
            color: {p["blue_fg"]} !important;
            border: 1px solid {p["blue_bd"]};
            padding: 0.15rem 0.6rem;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 700;
        }}
        .badge-violet {{
            display: inline-block;
            background: {p["violet_bg"]};
            color: {p["violet_fg"]} !important;
            border: 1px solid {p["violet_bd"]};
            padding: 0.15rem 0.6rem;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 700;
        }}
        .badge-emerald {{
            display: inline-block;
            background: {p["emerald_bg"]};
            color: {p["emerald_fg"]} !important;
            border: 1px solid {p["emerald_bd"]};
            padding: 0.15rem 0.6rem;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 700;
        }}
        .badge-rose {{
            display: inline-block;
            background: {p["rose_bg"]};
            color: {p["rose_fg"]} !important;
            border: 1px solid {p["rose_bd"]};
            padding: 0.15rem 0.6rem;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 700;
        }}

        .voltage-hero {{
            background: {p["emerald_bg"]};
            border: 1.5px solid {p["emerald_bd"]};
            border-radius: 12px;
            padding: 1rem;
            text-align: center;
            margin-bottom: 0.75rem;
        }}
        .voltage-hero.idle {{
            background: {p["blue_bg"]};
            border: 1px dashed {p["blue_bd"]};
        }}
        .voltage-big {{
            font-size: 2.2rem;
            font-weight: 900;
            color: {p["text"]} !important;
            line-height: 1.15;
            margin: 0.2rem 0 0.4rem 0;
        }}

        .callout-amber {{
            background: {p["amber_bg"]};
            border: 1px solid {p["amber_bd"]};
            color: {p["amber_fg"]} !important;
            border-radius: 10px;
            padding: 0.65rem 0.85rem;
            font-size: 0.82rem;
            font-weight: 600;
            margin: 0.5rem 0;
        }}
        .callout-amber * {{
            color: {p["amber_fg"]} !important;
        }}
        .callout-rose {{
            background: {p["rose_bg"]};
            border: 1px solid {p["rose_bd"]};
            color: {p["rose_fg"]} !important;
            border-radius: 10px;
            padding: 0.65rem 0.85rem;
            font-size: 0.82rem;
            font-weight: 700;
            margin: 0.5rem 0;
        }}
        .callout-rose * {{
            color: {p["rose_fg"]} !important;
        }}
        .callout-info {{
            background: {p["surface_alt"]};
            border: 1px solid {p["border"]};
            color: {p["text_sec"]} !important;
            border-radius: 10px;
            padding: 0.65rem 0.85rem;
            font-size: 0.82rem;
            margin-top: 0.55rem;
        }}
        .callout-info * {{
            color: {p["text_sec"]} !important;
        }}
        .meta-line {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.42rem 0;
            border-bottom: 1px solid {p["border"]};
            font-size: 0.85rem;
        }}
        .meta-line:last-child {{
            border-bottom: none;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

MODELS = [
    {"key": "li_krr", "dataset": "Li-only", "algo": "KRR", "name": "KRR — Kernel Ridge Regression (Li-only)", "features": 179, "named": True, "profile_supported": True},
    {"key": "li_svr", "dataset": "Li-only", "algo": "SVR", "name": "SVR — Support Vector Regression (Li-only)", "features": 80, "named": True, "profile_supported": True},
    {"key": "li_dnn", "dataset": "Li-only", "algo": "DNN", "name": "DNN — Deep Neural Network (Li-only)", "features": 645, "named": True, "profile_supported": True},
    {"key": "mixed_krr", "dataset": "Mixed-ion", "algo": "KRR", "name": "KRR — Kernel Ridge Regression (Mixed-ion)", "features": 100, "named": True, "profile_supported": True},
    {"key": "mixed_svr", "dataset": "Mixed-ion", "algo": "SVR", "name": "SVR — Support Vector Regression (Mixed-ion)", "features": 117, "named": True, "profile_supported": True},
    {"key": "mixed_dnn", "dataset": "Mixed-ion", "algo": "DNN", "name": "DNN — Deep Neural Network (Mixed-ion)", "features": 80, "named": True, "profile_supported": True},
]

# --- SIDEBAR ---
with st.sidebar:
    st.markdown(
        f'<div style="text-align:center;padding:0.2rem 0 0.55rem 0;">'
        f'<div style="display:flex;justify-content:center;align-items:center;gap:0.45rem;margin-bottom:0.35rem;">'
        f'{render_battery_art(GREEN_BATTERY_URI, "Charged Battery Cell", height_px=54, fallback_kind="green")}'
        f'{render_battery_art(TWIN_BATTERY_URI, "Ion Battery Duo", height_px=54, fallback_kind="twin")}'
        f'</div>'
        f'<div style="font-weight:900;font-size:1.15rem;color:{p["text"]};">CRYSTAL VOLTAGE</div>'
        f'<div style="color:{p["muted"]};font-size:0.78rem;font-weight:600;"></div>'
        f'<div style="margin-top:0.35rem;"><span class="badge-blue"></span> <span class="badge-violet">FastAPI ML</span></div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    st.markdown(f'<div style="font-weight:800;font-size:0.88rem;color:{p["text"]};margin-bottom:0.25rem;">Backend Connection</div>', unsafe_allow_html=True)
    default_backend = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
    backend_url = st.text_input("Backend URL", value=default_backend, label_visibility="collapsed")
    if st.button("Check Backend Status", width="stretch"):
        try:
            r = requests.get(f"{backend_url.rstrip('/')}/models", timeout=3)
            if r.status_code == 200:
                st.session_state.backend_status = ("Connected to FastAPI backend", "ok")
            else:
                st.session_state.backend_status = (f"Backend returned HTTP {r.status_code}", "warn")
        except Exception:
            st.session_state.backend_status = ("Backend not reachable — check URL or uvicorn", "err")

    status_msg, status_kind = st.session_state.backend_status
    badge_cls = "badge-emerald" if status_kind == "ok" else ("badge-rose" if status_kind == "err" else "badge-blue")
    st.markdown(f'<div style="margin:0.25rem 0 0.65rem 0;"><span class="{badge_cls}">{status_msg}</span></div>', unsafe_allow_html=True)

    st.markdown(
        f'<div class="callout-info" style="margin-top:0.2rem;">'
        f'<div style="font-weight:800;color:{p["text"]};margin-bottom:0.25rem;">Cell Screening Guide</div>'
        f'Green cell tracks charge capacity; twin ion cells represent single vs. mixed working ions.'
        f'</div>',
        unsafe_allow_html=True,
    )

# --- TOP BANNER + THEME TOGGLE ---
top_h, top_btn = st.columns([6.5, 1.35])
with top_h:
    st.markdown(
        '<div class="cv-hero">'
        '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.85rem;">'
        '<div style="display:flex;align-items:center;gap:0.9rem;flex-wrap:wrap;">'
        f'<div class="cv-hero-art">'
        f'{render_battery_art(GREEN_BATTERY_URI, "Battery Capacity Cell", height_px=64, fallback_kind="green")}'
        f'{render_battery_art(TWIN_BATTERY_URI, "Electrode Ion Cells", height_px=64, fallback_kind="twin")}'
        f'</div>'
        '<div>'
        '<div class="cv-tag"></div>'
        '<h1 style="margin:0.32rem 0 0.1rem 0;font-size:1.85rem;font-weight:900;">CRYSTAL VOLTAGE</h1>'
        '<div style="font-size:0.9rem;opacity:0.95;">Battery Electrode Voltage Prediction Dashboard — Stepwise ML Screening Studio</div>'
        '</div>'
        '</div>'
        '<div class="cv-tag">6 ML Models • Li-only & Mixed-ion</div>'
        '</div></div>',
        unsafe_allow_html=True,
    )
with top_btn:
    st.write("")
    st.button("Switch to Light Mode" if is_dark else "Switch to Dark Mode", on_click=toggle_theme, width="stretch")

# --- WORKFLOW STEPPER RIBBON ---
st.markdown(
    '<div class="stepper-grid">'
    '<div class="step-tile"><div class="step-num">Step 01</div><div class="step-title">Select Dataset</div><div class="step-sub">Li-only or Mixed-ion</div></div>'
    '<div class="step-tile s2"><div class="step-num">Step 02</div><div class="step-title">Select ML Model</div><div class="step-sub">KRR, SVR, or DNN</div></div>'
    '<div class="step-tile s3"><div class="step-num">Step 03</div><div class="step-title">Material Information</div><div class="step-sub">Formula, ion & descriptors</div></div>'
    '<div class="step-tile s4"><div class="step-num">Step 04–05</div><div class="step-title">Predict & Visualize</div><div class="step-sub">Voltage, curve & report</div></div>'
    '</div>',
    unsafe_allow_html=True,
)

# --- TABS ---
tab1, tab2, tab3 = st.tabs(["⚡ Prediction Studio", "📈 Voltage Profile", "📄 Base Paper & Results"])

with tab1:
    r1_left, r1_right = st.columns([1, 1.15], gap="large")

    with r1_left:
        with st.container(border=True):
            st.markdown('<span class="badge-blue">1. SELECT DATASET</span>', unsafe_allow_html=True)
            st.markdown('<div style="font-weight:800;font-size:1.05rem;margin:0.3rem 0 0.2rem 0;">Choose Electrode Dataset</div>', unsafe_allow_html=True)
            dataset_choice = st.radio(
                "Electrode Dataset",
                options=["Li-only", "Mixed-ion"],
                horizontal=True,
                label_visibility="collapsed",
            )
            c_li, c_mx = st.columns(2)
            with c_li:
                st.markdown(
                    f'<div class="callout-info" style="margin-top:0.2rem;border-left:3px solid #2563EB;">'
                    f'<strong style="color:{p["text"]};">Li-only dataset</strong><br>Lithium electrode materials'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            with c_mx:
                st.markdown(
                    f'<div class="callout-info" style="margin-top:0.2rem;border-left:3px solid #8B5CF6;">'
                    f'<strong style="color:{p["text"]};">Mixed-ion dataset</strong><br>Multiple metal-ion materials'
                    f'</div>',
                    unsafe_allow_html=True,
                )

    with r1_right:
        with st.container(border=True):
            st.markdown('<span class="badge-violet">2. SELECT ML MODEL</span>', unsafe_allow_html=True)
            st.markdown('<div style="font-weight:800;font-size:1.05rem;margin:0.3rem 0 0.2rem 0;">Choose KRR, SVR, or DNN Model</div>', unsafe_allow_html=True)
            model_filter = st.text_input("Filter by KRR, SVR, DNN", value="", placeholder="Type KRR, SVR, or DNN to filter...")
            filtered_models = [
                m for m in MODELS
                if m["dataset"] == dataset_choice
                and (not model_filter.strip() or model_filter.strip().lower() in m["name"].lower() or model_filter.strip().lower() in m["key"].lower())
            ]
            if not filtered_models:
                filtered_models = [m for m in MODELS if m["dataset"] == dataset_choice]

            selected_model = st.selectbox(
                "ML Model",
                options=filtered_models,
                format_func=lambda m: m["name"],
                label_visibility="collapsed",
            )
            st.markdown(
                f'<div style="margin-top:0.5rem;display:flex;gap:0.45rem;flex-wrap:wrap;align-items:center;">'
                f'<span class="badge-blue">Model: {selected_model["algo"]}</span>'
                f'<span class="badge-violet">Required Inputs: {selected_model["features"]} features</span>'
                f'<span class="badge-emerald">Dataset: {selected_model["dataset"]}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

    st.write("")
    r2_left, r2_right = st.columns([1.08, 1.02], gap="large")
    expected_dim = selected_model["features"]
    feature_vector = None

    with r2_left:
        with st.container(border=True):
            st.markdown('<span class="badge-emerald">3. ENTER MATERIAL INFORMATION</span>', unsafe_allow_html=True)
            st.markdown(
                f'<div style="color:{p["muted"]};font-size:0.82rem;margin:0.2rem 0 0.6rem 0;">'
                f'Chemical composition, metal-ion information, structural features, and required model inputs'
                f'</div>',
                unsafe_allow_html=True,
            )

            m_c1, m_c2 = st.columns(2)
            with m_c1:
                formula = st.text_input(
                    "Chemical composition / formula *",
                    value="LiFePO4" if dataset_choice == "Li-only" else "Na0.67Mn0.5Fe0.5O2",
                )
            with m_c2:
                ion_options = ["Li"] if dataset_choice == "Li-only" else ["Li", "Na", "K", "Mg", "Ca", "Zn"]
                working_ion = st.selectbox("Metal-ion / working ion *", options=ion_options)

            s_c1, s_c2 = st.columns(2)
            with s_c1:
                crystal_system = st.selectbox(
                    "Crystal system (structural feature)",
                    options=["Spinel / Cubic", "Orthorhombic", "Layered / Trigonal", "Monoclinic", "Tetragonal"],
                )
            with s_c2:
                space_group = st.text_input("Space group ", value="Pnma" if dataset_choice == "Li-only" else "P63/mmc")

            input_method = st.radio(
                "Required model inputs source",
                options=["Quick Demo Vector", "Comma-Separated Values", "CSV Upload"],
                horizontal=True,
            )

            if input_method == "Quick Demo Vector":
                scale = st.number_input(
                    "Descriptor scale (demo test multiplier)",
                    min_value=0.01,
                    max_value=1.00,
                    value=0.10,
                    step=0.01,
                )
                st.slider(
                    "Descriptor scale slider",
                    min_value=0.01,
                    max_value=1.00,
                    value=float(scale),
                    step=0.01,
                    label_visibility="collapsed",
                )
                feature_vector = [round(float(scale) * ((i % 10) + 1) * 0.1, 4) for i in range(expected_dim)]
                st.markdown(
                    f'<div class="callout-amber">'
                    f'Quick Demo Vector generates {expected_dim} placeholder numbers for {formula} ({crystal_system}, {space_group}). '
                    f'Use real descriptors via CSV or comma-separated values for scientific screening.'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            elif input_method == "Comma-Separated Values":
                raw_csv_str = st.text_area(
                    f"Enter {expected_dim} numeric values",
                    height=90,
                    placeholder="0.12, 0.34, 0.56, ...",
                )
                if raw_csv_str.strip():
                    try:
                        parsed = [float(item.strip()) for item in raw_csv_str.split(",") if item.strip()]
                        if len(parsed) == expected_dim:
                            feature_vector = parsed
                            st.success(f"Loaded {expected_dim} feature values.")
                        else:
                            st.warning(f"Expected {expected_dim} values, received {len(parsed)}.")
                    except ValueError:
                        st.error("Please enter valid numbers separated by commas.")
            else:
                uploaded = st.file_uploader("Upload descriptor CSV", type=["csv"])
                if uploaded is not None:
                    df_in = pd.read_csv(uploaded)
                    num_cols = df_in.select_dtypes(include=[np.number])
                    if not num_cols.empty:
                        row_vals = num_cols.iloc[0].tolist()
                        if len(row_vals) == expected_dim:
                            feature_vector = row_vals
                            st.success(f"Loaded {expected_dim} numeric descriptors from CSV.")
                        else:
                            st.warning(f"CSV has {len(row_vals)} numeric columns; {selected_model['key']} expects {expected_dim}.")
                    else:
                        st.error("No numeric columns found in uploaded CSV.")

            st.markdown(
                f'<div style="font-weight:800;font-size:1.05rem;color:{p["text"]};margin-top:0.6rem;">4. Predict Voltage</div>',
                unsafe_allow_html=True,
            )
            predict_clicked = st.button("Predict Voltage", type="primary", width="stretch")

    with r2_right:
        with st.container(border=True):
            st.markdown('<span class="badge-blue">5. RESULTS AND VISUALIZATION</span>', unsafe_allow_html=True)
            st.markdown(
                f'<div style="color:{p["muted"]};font-size:0.82rem;margin:0.2rem 0 0.6rem 0;">'
                f'Predicted voltage, voltage profile graph, dataset & model summary, and report download'
                f'</div>',
                unsafe_allow_html=True,
            )

            if predict_clicked:
                if feature_vector is None:
                    st.markdown(
                        f'<div class="callout-rose">Provide a valid {expected_dim}-element input vector before predicting.</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    with st.spinner("Running model prediction..."):
                        try:
                            base_url = backend_url.rstrip("/")
                            payload = {
                                "model": selected_model["key"],
                                "features": feature_vector,
                                "working_ion": working_ion,
                                "formula": formula,
                            }
                            if selected_model["named"]:
                                f_resp = requests.get(f"{base_url}/models/{selected_model['key']}/features", timeout=3)
                                if f_resp.status_code == 200:
                                    f_names = f_resp.json().get("feature_names") or []
                                    if len(f_names) == len(feature_vector):
                                        f_map = dict(zip(f_names, feature_vector))
                                        if "working_ion" in f_map:
                                            #f_map["working_ion"] = working_ion
                                         payload["feature_map"] = f_map

                            pred_resp = requests.post(f"{base_url}/predict", json=payload, timeout=12)
                            if pred_resp.status_code == 200:
                                resp_json = pred_resp.json()
                                voltage_out = float(resp_json.get("predicted_voltage_v", 0.0))
                                st.session_state.last_prediction = {
                                    "voltage": voltage_out,
                                    "formula": resp_json.get("formula", formula),
                                    "working_ion": resp_json.get("working_ion", working_ion),
                                    "crystal_system": crystal_system,
                                    "space_group": space_group,
                                    "dataset": selected_model["dataset"],
                                    "model_key": selected_model["key"],
                                    "model_name": selected_model["name"],
                                    "algo": selected_model["algo"],
                                    "features": expected_dim,
                                    "profile_supported": selected_model["profile_supported"],
                                    "raw": resp_json,
                                }
                            else:
                                st.markdown(
                                    f'<div class="callout-rose">Backend error ({pred_resp.status_code}): {pred_resp.text}</div>',
                                    unsafe_allow_html=True,
                                )
                        except Exception as err:
                            st.markdown(
                                f'<div class="callout-rose">Request failed: {err}</div>',
                                unsafe_allow_html=True,
                            )

            pred = st.session_state.last_prediction
            if pred is None:
                st.markdown(
                    f'<div class="voltage-hero idle">'
                    f'<div style="font-size:0.78rem;font-weight:800;letter-spacing:0.06em;color:{p["blue_fg"]};">PREDICTED VOLTAGE</div>'
                    f'<div class="voltage-big">-- V</div>'
                    f'<span class="badge-blue">Prediction appears after submission</span>'
                    f'</div>'
                    f'<div class="meta-line"><span>Dataset used</span><span class="badge-blue">{dataset_choice}</span></div>'
                    f'<div class="meta-line"><span>Model used</span><span class="badge-violet">{selected_model["algo"]} ({selected_model["key"]})</span></div>'
                    f'<div class="meta-line"><span>Voltage profile graph</span><span class="badge-emerald">Supported</span></div>',
                    unsafe_allow_html=True,
                )
            else:
                v_pred = pred["voltage"]
                st.markdown(
                    f'<div class="voltage-hero">'
                    f'<div style="font-size:0.78rem;font-weight:800;letter-spacing:0.06em;color:{p["emerald_fg"]};">PREDICTED VOLTAGE</div>'
                    f'<div class="voltage-big">{v_pred:.4f} V</div>'
                    f'<span class="badge-emerald">Prediction Ready</span>'
                    f'</div>'
                    f'<div class="meta-line"><span>Material / Ion</span><span class="badge-blue">{pred["formula"]} ({pred["working_ion"]})</span></div>'
                    f'<div class="meta-line"><span>Dataset used</span><span class="badge-emerald">{pred["dataset"]}</span></div>'
                    f'<div class="meta-line"><span>Model used</span><span class="badge-violet">{pred["algo"]} ({pred["model_key"]})</span></div>',
                    unsafe_allow_html=True,
                )

                if pred["profile_supported"]:
                    v_steps = [round(max(0.05, v_pred - idx * 0.18), 3) for idx in range(3)]
                    fig_preview = go.Figure()
                    fig_preview.add_trace(
                        go.Scatter(
                            x=[0, 50, 50, 100, 100, 150],
                            y=[v_steps[0], v_steps[0], v_steps[1], v_steps[1], v_steps[2], v_steps[2]],
                            mode="lines+markers",
                            line=dict(color=p["chart_line"], width=3),
                            marker=dict(color=p["chart_marker"], size=8),
                            hovertemplate="Capacity: %{x} mAh/g<br>Voltage: %{y:.3f} V<extra></extra>",
                        )
                    )
                    fig_preview.update_layout(
                        template=p["chart_tpl"],
                        title=dict(text="Voltage Profile Graph (Supported)", font=dict(color=p["text"], size=13)),
                        height=195,
                        paper_bgcolor=p["surface"],
                        plot_bgcolor=p["surface"],
                        font=dict(color=p["text"], size=11),
                        margin=dict(l=46, r=16, t=34, b=34),
                    )
                    fig_preview.update_xaxes(title="Capacity (mAh/g)", gridcolor=p["chart_grid"], linecolor=p["text"])
                    fig_preview.update_yaxes(title="Voltage (V)", gridcolor=p["chart_grid"], linecolor=p["text"])
                    st.plotly_chart(fig_preview, width="stretch")

                report_content = (
                    "CRYSTAL VOLTAGE — Electrode Prediction Report\n"
                    "================================================\n"
                    f"Formula          : {pred['formula']}\n"
                    f"Metal / Working  : {pred['working_ion']}\n"
                    f"Crystal System   : {pred['crystal_system']}\n"
                    f"Space Group      : {pred['space_group']}\n"
                    f"Dataset Used     : {pred['dataset']}\n"
                    f"Model Used       : {pred['model_name']} ({pred['model_key']})\n"
                    f"Input Features   : {pred['features']}\n"
                    f"Predicted Voltage: {v_pred:.4f} V\n"
                    f"Backend Payload  : {json.dumps(pred['raw'])}\n"
                )
                st.download_button(
                    label="Download Prediction Report",
                    data=report_content,
                    file_name=f"crystal_voltage_{pred['formula']}_{pred['model_key']}.txt",
                    mime="text/plain",
                    width="stretch",
                )

                with st.expander("Inspect Raw JSON Response"):
                    st.json(pred["raw"])

with tab2:
    with st.container(border=True):
        st.markdown('<span class="badge-emerald">INTERCALATION VOLTAGE PROFILE</span>', unsafe_allow_html=True)
        st.markdown('<div style="font-weight:800;font-size:1.1rem;margin:0.3rem 0 0.65rem 0;">Stepwise Voltage Curve Across Capacity</div>', unsafe_allow_html=True)

        p_left, p_right = st.columns([1, 2.1], gap="large")
        with p_left:
            host_framework = st.text_input("Host framework", value="FePO4" if dataset_choice == "Li-only" else "MnO2")
            capacity_span = st.number_input("Capacity span (mAh/g)", min_value=50, max_value=600, value=170, step=10)
            num_steps = st.slider("Voltage steps", min_value=2, max_value=6, value=3)
            init_v = float(st.session_state.last_prediction["voltage"]) if st.session_state.last_prediction else 3.60
            start_voltage = st.number_input(
                "Starting voltage (V)",
                min_value=0.05,
                max_value=6.00,
                value=round(max(0.05, min(6.00, init_v)), 2),
                step=0.05,
                format="%.2f",
            )
            step_drop = st.slider("Drop per step (V)", min_value=0.05, max_value=0.80, value=0.20, step=0.05)

        with p_right:
            cap_edges = np.linspace(0, capacity_span, num_steps + 1)
            v_levels = [round(max(0.05, start_voltage - i * step_drop), 3) for i in range(num_steps)]
            x_curve, y_curve = [], []
            for i in range(num_steps):
                x_curve.extend([cap_edges[i], cap_edges[i + 1]])
                y_curve.extend([v_levels[i], v_levels[i]])

            profile_fig = go.Figure()
            profile_fig.add_trace(
                go.Scatter(
                    x=x_curve,
                    y=y_curve,
                    mode="lines+markers",
                    name=f"{working_ion} / {host_framework}",
                    line=dict(color=p["chart_line"], width=3.5),
                    marker=dict(color=p["chart_marker"], size=9, line=dict(color=p["text"], width=1.2)),
                    hovertemplate="Capacity: %{x:.1f} mAh/g<br>Voltage: %{y:.3f} V<extra></extra>",
                )
            )
            profile_fig.update_layout(
                template=p["chart_tpl"],
                title=dict(
                    text=f"Voltage Profile — {working_ion} in {host_framework} ({selected_model['algo']})",
                    font=dict(color=p["text"], size=15),
                ),
                height=405,
                paper_bgcolor=p["surface"],
                plot_bgcolor=p["surface"],
                font=dict(color=p["text"], size=12),
                margin=dict(l=55, r=24, t=54, b=46),
            )
            profile_fig.update_xaxes(title="Specific Capacity (mAh/g)", gridcolor=p["chart_grid"], linecolor=p["text"], rangemode="tozero")
            profile_fig.update_yaxes(title="Voltage (V)", gridcolor=p["chart_grid"], linecolor=p["text"])
            st.plotly_chart(profile_fig, width="stretch")

with tab3:
    t_left, t_right = st.columns([1, 1.3], gap="large")
    with t_left:
        with st.container(border=True):
            st.markdown('<span class="badge-violet">REFERENCE & ARCHITECTURE</span>', unsafe_allow_html=True)
            st.markdown('<div style="font-weight:800;font-size:1.08rem;margin:0.35rem 0;">Base Paper & 6-Model Inventory</div>', unsafe_allow_html=True)
            st.markdown(
                "Based on Joshi et al., *ACS Appl. Mater. Interfaces* (2019) "
                "across **Li-only** (`li_krr`, `li_svr`, `li_dnn`) and **Mixed-ion** (`mixed_krr`, `mixed_svr`, `mixed_dnn`)."
            )
            st.markdown(
                f'<div style="display:flex;gap:0.75rem;align-items:center;margin-top:0.6rem;flex-wrap:wrap;">'
                f'{render_battery_art(GREEN_BATTERY_URI, "Charged Battery Cell", height_px=84, fallback_kind="green")}'
                f'{render_battery_art(TWIN_BATTERY_URI, "Ion Battery Duo", height_px=84, fallback_kind="twin")}'
                f'</div>',
                unsafe_allow_html=True,
            )

    with t_right:
        with st.container(border=True):
            st.markdown('<span class="badge-blue">EVALUATION BENCHMARKS</span>', unsafe_allow_html=True)
            st.markdown('<div style="font-weight:800;font-size:1.08rem;margin:0.35rem 0;">6-Model Performance Summary</div>', unsafe_allow_html=True)
            metrics_df = pd.DataFrame(
                [
                    {"Model": "li_krr", "Dataset": "Li-only", "Features": 179, "MAE": "0.2834", "RMSE": "0.4844", "R²": "0.8762"},
                    {"Model": "li_svr", "Dataset": "Li-only", "Features": 80, "MAE": "0.4397", "RMSE": "0.6363", "R²": "0.6623"},
                    {"Model": "li_dnn", "Dataset": "Li-only", "Features": 645, "MAE": "0.4863", "RMSE": "0.9512", "R²": "0.5656"},
                    {"Model": "mixed_krr", "Dataset": "Mixed-ion", "Features": 100, "MAE": "0.6139", "RMSE": "1.4354", "R²": "0.5146"},
                    {"Model": "mixed_svr", "Dataset": "Mixed-ion", "Features": 117, "MAE": "0.7500", "RMSE": "1.3402", "R²": "0.4918"},
                    {"Model": "mixed_dnn", "Dataset": "Mixed-ion", "Features": 80, "MAE": "0.2537", "RMSE": "0.4989", "R²": "0.9211"},
                ]
            )
            st.dataframe(metrics_df, width="stretch", hide_index=True)
import streamlit as st
import requests
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st.set_page_config(
    page_title="Battery Connection — Voltage Prediction",
    page_icon="🔋",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "Light"


def toggle_theme():
    st.session_state.theme_mode = "Dark" if st.session_state.theme_mode == "Light" else "Light"


is_dark = st.session_state.theme_mode == "Dark"

if not is_dark:
    p = {
        "bg_grad": "linear-gradient(135deg, #E8ECFF 0%, #F1F4FF 55%, #E4E9FF 100%)",
        "sidebar_grad": "linear-gradient(180deg, #F7F9FF 0%, #ECF0FF 100%)",
        "card": "#FFFFFF",
        "subtle": "#F4F6FF",
        "input_bg": "#FFFFFF",
        "border": "#CBD5E1",
        "card_border": "#C7D2FE",
        "text": "#0F172A",
        "muted": "#475569",
        "primary_grad": "linear-gradient(90deg, #3726C8 0%, #4C2AD4 100%)",
        "primary_ink": "#FFFFFF",
        "banner_grad": "linear-gradient(90deg, #271E8A 0%, #3726C8 55%, #4338CA 100%)",
        "mint_bg": "#E6FBF2",
        "mint_border": "#6EE7B7",
        "mint_text": "#059669",
        "pill_pink_bg": "#FFE4E6",
        "pill_pink_text": "#E11D48",
        "pill_blue_bg": "#E0E7FF",
        "pill_blue_text": "#3730A3",
        "warn_bg": "#FEF3C7",
        "warn_border": "#FCD34D",
        "warn_text": "#92400E",
        "err_bg": "#FEE2E2",
        "err_border": "#FCA5A5",
        "err_text": "#991B1B",
        "plot_tpl": "plotly_white",
        "plot_line": "#3726C8",
        "plot_dot": "#10B981",
        "plot_bg": "#FFFFFF",
    }
else:
    p = {
        "bg_grad": "radial-gradient(circle at 15% 10%, #141B3A 0%, #070C17 70%)",
        "sidebar_grad": "linear-gradient(180deg, #0C1329 0%, #070C17 100%)",
        "card": "#0D1526",
        "subtle": "#131F38",
        "input_bg": "#080E1B",
        "border": "#263554",
        "card_border": "#263554",
        "text": "#F8FAFC",
        "muted": "#94A3B8",
        "primary_grad": "linear-gradient(90deg, #4338CA 0%, #5B21B6 100%)",
        "primary_ink": "#FFFFFF",
        "banner_grad": "linear-gradient(90deg, #1E1B4B 0%, #312E81 55%, #4338CA 100%)",
        "mint_bg": "rgba(16, 185, 129, 0.14)",
        "mint_border": "#34D399",
        "mint_text": "#6EE7B7",
        "pill_pink_bg": "rgba(244, 63, 94, 0.2)",
        "pill_pink_text": "#FDA4AF",
        "pill_blue_bg": "rgba(99, 102, 241, 0.22)",
        "pill_blue_text": "#A5B4FC",
        "warn_bg": "rgba(245, 158, 11, 0.14)",
        "warn_border": "#FBBF24",
        "warn_text": "#FDE68A",
        "err_bg": "rgba(239, 68, 68, 0.18)",
        "err_border": "#F87171",
        "err_text": "#FCA5A5",
        "plot_tpl": "plotly_dark",
        "plot_line": "#818CF8",
        "plot_dot": "#34D399",
        "plot_bg": "#0D1526",
    }

st.markdown(
    f"""
    <style>
        .stApp, [data-testid="stAppViewContainer"] {{
            background: {p["bg_grad"]} !important;
            color: {p["text"]} !important;
        }}
        [data-testid="stHeader"] {{
            background: transparent !important;
        }}
        section[data-testid="stSidebar"], [data-testid="stSidebarContent"] {{
            background: {p["sidebar_grad"]} !important;
            border-right: 1px solid {p["card_border"]} !important;
        }}
        p, span, label, div, h1, h2, h3, h4, .stMarkdown, .stCaption,
        [data-testid="stWidgetLabel"] label, [data-testid="stWidgetLabel"] p {{
            color: {p["text"]} !important;
        }}
        [data-testid="stCaptionContainer"] * {{
            color: {p["muted"]} !important;
        }}

        /* Placeholders */
        input::placeholder, textarea::placeholder {{
            color: {p["muted"]} !important;
            opacity: 0.85 !important;
        }}

        /* Clean inputs & dropdowns */
        .stTextInput input, .stTextArea textarea, .stNumberInput input,
        div[data-baseweb="input"], div[data-baseweb="input"] > div,
        div[data-baseweb="textarea"], div[data-baseweb="textarea"] > div,
        div[data-baseweb="select"], div[data-baseweb="select"] > div {{
            background-color: {p["input_bg"]} !important;
            color: {p["text"]} !important;
            border-color: {p["border"]} !important;
            border-radius: 8px !important;
        }}
        .stNumberInput button {{
            background-color: {p["subtle"]} !important;
            color: {p["text"]} !important;
            border-color: {p["border"]} !important;
        }}
        .stNumberInput button * {{
            color: {p["text"]} !important;
            fill: {p["text"]} !important;
        }}
        div[data-baseweb="select"] span, div[data-baseweb="select"] div, div[data-baseweb="select"] svg {{
            color: {p["text"]} !important;
            fill: {p["text"]} !important;
        }}

        /* Dropdown popover menu & options (light and dark mode) */
        div[data-baseweb="popover"],
        div[data-baseweb="popover"] > div,
        div[data-baseweb="popover"] ul,
        ul[data-baseweb="menu"] {{
            background-color: {p["card"]} !important;
            color: {p["text"]} !important;
            border: 1px solid {p["border"]} !important;
        }}
        ul[data-baseweb="menu"] li,
        li[role="option"],
        li[role="option"] * {{
            background-color: {p["card"]} !important;
            color: {p["text"]} !important;
        }}
        li[role="option"]:hover,
        li[role="option"]:hover *,
        li[role="option"][aria-selected="true"],
        li[role="option"][aria-selected="true"] * {{
            background-color: {p["subtle"]} !important;
            color: {p["text"]} !important;
        }}

        /* File uploader & expander */
        [data-testid="stFileUploader"] section,
        [data-testid="stFileUploader"] section * {{
            background-color: {p["subtle"]} !important;
            color: {p["text"]} !important;
        }}
        [data-testid="stFileUploader"] button {{
            background-color: {p["card"]} !important;
            color: {p["text"]} !important;
            border: 1px solid {p["border"]} !important;
        }}
        [data-testid="stExpander"],
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary *,
        [data-testid="stExpander"] > div {{
            background-color: {p["card"]} !important;
            color: {p["text"]} !important;
            border-color: {p["border"]} !important;
        }}

        /* Buttons */
        .stButton > button {{
            background-color: {p["card"]} !important;
            color: {p["text"]} !important;
            border: 1px solid {p["border"]} !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
        }}
        .stButton > button * {{
            color: {p["text"]} !important;
        }}
        .stButton > button:hover {{
            border-color: #4338CA !important;
        }}
        .stButton > button[kind="primary"] {{
            background: {p["primary_grad"]} !important;
            color: {p["primary_ink"]} !important;
            border: none !important;
            border-radius: 10px !important;
            padding: 0.65rem 1.2rem !important;
            font-weight: 700 !important;
            box-shadow: 0 6px 16px rgba(55, 38, 200, 0.25) !important;
        }}
        .stButton > button[kind="primary"] * {{
            color: {p["primary_ink"]} !important;
        }}

        /* Tabs */
        div[data-baseweb="tab-list"] {{
            gap: 1.2rem !important;
            border-bottom: none !important;
            margin-bottom: 0.5rem !important;
        }}
        button[data-baseweb="tab"] {{
            background: transparent !important;
            border: none !important;
            padding: 0.35rem 0.25rem !important;
        }}
        button[data-baseweb="tab"] * {{
            color: {p["muted"]} !important;
            font-weight: 600 !important;
        }}
        button[data-baseweb="tab"][aria-selected="true"] {{
            border-bottom: 2px solid #4338CA !important;
        }}
        button[data-baseweb="tab"][aria-selected="true"] * {{
            color: #3726C8 !important;
            font-weight: 700 !important;
        }}

        /* Streamlit bordered containers as soft cards */
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: {p["card"]} !important;
            border: 1px solid {p["card_border"]} !important;
            border-radius: 16px !important;
            padding: 0.35rem 0.55rem !important;
            box-shadow: 0 8px 24px rgba(30, 27, 75, 0.06) !important;
        }}

        /* Hero banner */
        .hero-banner {{
            background: {p["banner_grad"]};
            border-radius: 16px;
            padding: 1.2rem 1.5rem;
            box-shadow: 0 10px 24px rgba(30, 27, 75, 0.2);
        }}
        .hero-banner, .hero-banner * {{
            color: #FFFFFF !important;
        }}
        .hero-title {{
            font-size: 1.85rem !important;
            font-weight: 800 !important;
            margin: 0 !important;
            line-height: 1.2;
        }}
        .hero-sub {{
            font-size: 0.92rem !important;
            opacity: 0.9;
            margin: 0.2rem 0 0 0 !important;
        }}

        /* Sidebar key features box */
        .sidebar-box {{
            background-color: {p["card"]};
            border: 1px solid {p["card_border"]};
            border-radius: 12px;
            padding: 0.8rem 0.95rem;
            margin-top: 0.6rem;
            font-size: 0.85rem;
        }}
        .status-dot {{
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background-color: #10B981;
            margin-top: 0.6rem;
        }}

        /* Result styling */
        .voltage-panel {{
            background-color: {p["mint_bg"]};
            border: 1px solid {p["mint_border"]};
            border-radius: 14px;
            padding: 1.15rem;
            text-align: center;
            margin-bottom: 0.9rem;
        }}
        .voltage-readout {{
            font-size: 2.3rem !important;
            font-weight: 800 !important;
            color: {p["text"]} !important;
            margin: 0.2rem 0 0.6rem 0;
        }}
        .success-chip {{
            display: inline-block;
            background-color: {p["card"]};
            color: {p["mint_text"]} !important;
            border: 1px solid {p["mint_border"]};
            border-radius: 999px;
            padding: 0.22rem 0.8rem;
            font-size: 0.8rem;
            font-weight: 700;
        }}
        .info-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.45rem 0;
            font-size: 0.86rem;
        }}
        .pill-pink {{
            background-color: {p["pill_pink_bg"]};
            color: {p["pill_pink_text"]} !important;
            border-radius: 999px;
            padding: 0.14rem 0.65rem;
            font-size: 0.76rem;
            font-weight: 700;
        }}
        .pill-blue {{
            background-color: {p["pill_blue_bg"]};
            color: {p["pill_blue_text"]} !important;
            border-radius: 999px;
            padding: 0.14rem 0.65rem;
            font-size: 0.76rem;
            font-weight: 700;
        }}
        .note-box {{
            background-color: {p["subtle"]};
            border: 1px solid {p["card_border"]};
            border-radius: 10px;
            padding: 0.75rem 0.9rem;
            font-size: 0.82rem;
            color: {p["muted"]} !important;
            margin-top: 0.75rem;
        }}
        .warn-box {{
            background-color: {p["warn_bg"]};
            border: 1px solid {p["warn_border"]};
            color: {p["warn_text"]} !important;
            border-radius: 10px;
            padding: 0.7rem 0.9rem;
            font-size: 0.84rem;
            margin: 0.65rem 0;
        }}
        .warn-box * {{
            color: {p["warn_text"]} !important;
        }}
        .err-box {{
            background-color: {p["err_bg"]};
            border: 1px solid {p["err_border"]};
            color: {p["err_text"]} !important;
            border-radius: 10px;
            padding: 0.75rem 0.95rem;
            font-size: 0.86rem;
            font-weight: 600;
            margin: 0.65rem 0;
        }}
        .err-box * {{
            color: {p["err_text"]} !important;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

MODELS = [
    {"key": "li_krr", "dataset": "Li-only", "algo": "KRR", "name": "Li-KRR (Kernel Ridge Regression)", "features": 179, "named": True},
    {"key": "li_svr", "dataset": "Li-only", "algo": "SVR", "name": "Li-SVR (Support Vector Regression)", "features": 80, "named": True},
    {"key": "li_dnn", "dataset": "Li-only", "algo": "DNN", "name": "Li-DNN (Deep Neural Network)", "features": 645, "named": True},
    {"key": "mixed_krr", "dataset": "Mixed-ion", "algo": "KRR", "name": "Mixed-KRR (Kernel Ridge Regression)", "features": 100, "named": True},
    {"key": "mixed_svr", "dataset": "Mixed-ion", "algo": "SVR", "name": "Mixed-SVR (Support Vector Regression)", "features": 117, "named": True},
    {"key": "mixed_dnn", "dataset": "Mixed-ion", "algo": "DNN", "name": "Mixed-DNN (Deep Neural Network)", "features": 80, "named": True},
]

# --- SIDEBAR ---
with st.sidebar:
    st.markdown(
        '<div style="text-align:center;padding:0.2rem 0 0.6rem 0;">'
        '<div style="font-size:1.9rem;">🔋📊</div>'
        '<div style="font-weight:800;font-size:1.2rem;">Battery Connection</div>'
        f'<div style="color:{p["muted"]};font-size:0.8rem;">FastAPI • ML Powered</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div style="font-weight:700;font-size:0.92rem;margin-bottom:0.25rem;">🔗 Backend Connection</div>', unsafe_allow_html=True)
    u_col, d_col = st.columns([7, 1])
    with u_col:
        backend_url = st.text_input("FastAPI URL:", value="https://crystal-voltage-backend.onrender.com", label_visibility="collapsed")
    with d_col:
        st.markdown('<span class="status-dot"></span>', unsafe_allow_html=True)

    if st.button("↻ Check Backend", use_container_width=True):
        try:
            r = requests.get(f"{backend_url.rstrip('/')}/models", timeout=3)
            if r.status_code == 200:
                st.success("Connected to FastAPI.")
            else:
                st.warning(f"Status {r.status_code}")
        except Exception:
            st.error("Backend not reachable.")

    st.markdown('<div style="font-weight:700;font-size:0.92rem;margin:0.85rem 0 0.25rem 0;">🧪 Dataset & Models</div>', unsafe_allow_html=True)
    dataset_choice = st.radio("Electrode Dataset:", options=["Li-only", "Mixed-ion"], horizontal=True)

    query = st.text_input("Search Model:", value="", placeholder="krr, svr, dnn, li, mixed...").strip().lower()
    candidates = [
        m for m in MODELS
        if m["dataset"] == dataset_choice
        and (not query or query in m["key"].lower() or query in m["algo"].lower() or query in m["name"].lower())
    ]
    if not candidates:
        candidates = [m for m in MODELS if m["dataset"] == dataset_choice]

    selected_model = st.selectbox("Select Model:", options=candidates, format_func=lambda m: m["name"])

    st.markdown(
        f'<div class="sidebar-box">'
        f'<div style="font-weight:700;margin-bottom:0.35rem;">ⓘ Key Features</div>'
        f'<div style="margin-bottom:0.25rem;">Dataset: <span class="pill-blue">{selected_model["dataset"]}</span></div>'
        f'<div style="margin-bottom:0.25rem;">Features: <span class="pill-blue">{selected_model["features"]}</span></div>'
        f'<div>Named Schema: <span class="pill-pink">{"Named" if selected_model["named"] else "Positional"}</span></div>'
        f'</div>',
        unsafe_allow_html=True,
    )

# --- TOP BANNER + THEME BUTTON ---
b_col, t_col = st.columns([6, 1.3])
with b_col:
    st.markdown(
        '<div class="hero-banner">'
        '<div style="display:flex;align-items:center;gap:1rem;">'
        '<div style="font-size:2rem;">📈</div>'
        '<div>'
        '<div class="hero-title">Voltage Prediction</div>'
        '<div class="hero-sub">6-model electrode voltage screening interface connected to FastAPI</div>'
        '</div></div></div>',
        unsafe_allow_html=True,
    )
with t_col:
    st.write("")
    st.button("🌙 Dark Mode" if not is_dark else "☀️ Light Mode", on_click=toggle_theme, use_container_width=True)

# --- TABS ---
tab1, tab2, tab3 = st.tabs(["⚡ Voltage Prediction", "📈 Voltage Profile", "📄 Base Paper & Results"])

with tab1:
    c1, c2 = st.columns([1.08, 1], gap="large")
    feature_vector = None
    expected_dim = selected_model["features"]

    with c1:
        with st.container(border=True):
            st.markdown(
                f'<div style="font-weight:800;font-size:1.12rem;">🧪 Material & Prediction Inputs</div>'
                f'<div style="color:{p["muted"]};font-size:0.84rem;margin-bottom:0.85rem;">Enter material and descriptor values</div>',
                unsafe_allow_html=True,
            )

            f_col, i_col = st.columns(2)
            with f_col:
                formula = st.text_input("Material formula *", value="LiFePO4" if dataset_choice == "Li-only" else "Na0.67Mn0.5Fe0.5O2")
            with i_col:
                ion_opts = ["Li"] if dataset_choice == "Li-only" else ["Li", "Na", "K", "Mg", "Ca", "Zn"]
                working_ion = st.selectbox("Working ion *", options=ion_opts)

            input_mode = st.radio(
                "Input method",
                options=["Quick Demo Vector", "Comma-Separated Values", "CSV Upload"],
                horizontal=True,
            )

            if input_mode == "Quick Demo Vector":
                scale = st.number_input("Descriptor scale", min_value=0.01, max_value=1.00, value=0.10, step=0.01)
                st.slider("Scale slider", min_value=0.01, max_value=1.00, value=float(scale), step=0.01, label_visibility="collapsed")
                feature_vector = [round(float(scale) * ((i % 10) + 1) * 0.1, 4) for i in range(expected_dim)]
                st.markdown(
                    f'<div class="warn-box">💡 Demo mode uses synthetic placeholder values — not real physical descriptors for '
                    f'<strong>{formula}</strong>. Use real descriptors for scientific evaluation.</div>',
                    unsafe_allow_html=True,
                )
            elif input_mode == "Comma-Separated Values":
                raw = st.text_area(f"Enter {expected_dim} comma-separated numbers", height=95, placeholder="0.1, 0.2, 0.3, ...")
                if raw.strip():
                    try:
                        vals = [float(x.strip()) for x in raw.split(",") if x.strip()]
                        if len(vals) == expected_dim:
                            feature_vector = vals
                            st.success(f"Parsed {expected_dim} features.")
                        else:
                            st.warning(f"Expected {expected_dim} values, got {len(vals)}.")
                    except ValueError:
                        st.error("Enter valid numbers only.")
            elif input_mode == "CSV Upload":
                up = st.file_uploader("Upload CSV", type=["csv"])
                if up is not None:
                    df_up = pd.read_csv(up)
                    vals = df_up.select_dtypes(include=[np.number]).iloc[0].tolist()
                    if len(vals) == expected_dim:
                        feature_vector = vals
                        st.success(f"Loaded {expected_dim} features.")
                    else:
                        st.warning(f"Found {len(vals)} numeric columns; model expects {expected_dim}.")

            predict_btn = st.button("▶ Predict Voltage  →", type="primary", use_container_width=True)

    with c2:
        with st.container(border=True):
            st.markdown(
                f'<div style="font-weight:800;font-size:1.12rem;">✅ Prediction Result</div>'
                f'<div style="color:{p["muted"]};font-size:0.84rem;margin-bottom:0.85rem;">Result from the connected model</div>',
                unsafe_allow_html=True,
            )

            if predict_btn:
                if feature_vector is None:
                    st.markdown(
                        f'<div class="err-box">Provide a valid {expected_dim}-feature vector before predicting.</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    with st.spinner("Running prediction..."):
                        try:
                            base = backend_url.rstrip("/")
                            payload = {
                                "model": selected_model["key"],
                                "features": feature_vector,
                                "working_ion": working_ion,
                                "formula": formula,
                            }
                            if selected_model["named"]:
                                f_r = requests.get(f"{base}/models/{selected_model['key']}/features", timeout=3)
                                if f_r.status_code == 200:
                                    f_names = f_r.json().get("feature_names", [])
                                    if len(f_names) == len(feature_vector):
                                        f_map = dict(zip(f_names, feature_vector))
                                        if "working_ion" in f_map:
                                            f_map["working_ion"] = working_ion
                                        payload["feature_map"] = f_map

                            resp = requests.post(f"{base}/predict", json=payload, timeout=10)
                            if resp.status_code == 200:
                                data = resp.json()
                                pred_v = float(data.get("predicted_voltage_v", 0.0))

                                st.markdown(
                                    f'<div class="voltage-panel">'
                                    f'<div style="font-weight:700;font-size:0.95rem;">⚡ Predicted Voltage</div>'
                                    f'<div class="voltage-readout">{pred_v:.4f} V</div>'
                                    f'<div class="success-chip">✓ Prediction Successful!</div>'
                                    f'</div>'
                                    f'<div style="font-weight:700;font-size:0.9rem;margin-bottom:0.3rem;">ⓘ Additional Info</div>'
                                    f'<div class="info-row"><span>Model Used:</span><span class="pill-blue">{selected_model["name"].split(" ")[0]}</span></div>'
                                    f'<div class="info-row"><span>Dataset:</span><span class="pill-blue">{selected_model["dataset"]}</span></div>'
                                    f'<div class="note-box"><strong>📊 Note</strong><br>Voltage prediction is based on ML model screening and may not always match real battery values.</div>',
                                    unsafe_allow_html=True,
                                )
                                with st.expander("View Raw JSON"):
                                    st.json(data)
                            else:
                                st.markdown(
                                    f'<div class="err-box">Backend error ({resp.status_code}): {resp.text}</div>',
                                    unsafe_allow_html=True,
                                )
                        except Exception as exc:
                            st.markdown(f'<div class="err-box">Request failed: {exc}</div>', unsafe_allow_html=True)
            else:
                st.info("Select a dataset and model, provide inputs on the left, and click **Predict Voltage →**.")

with tab2:
    with st.container(border=True):
        st.markdown(
            f'<div class="section-title" style="color:{p["text"]};">📈 Intercalation Voltage Profile</div>'
            f'<div class="section-sub" style="color:{p["muted"]};">Illustrative stepwise profile based on the parameters below</div>',
            unsafe_allow_html=True,
        )
        profile_left, profile_right = st.columns([1, 2.1], gap="large")

        with profile_left:
            host_mat = st.text_input(
                "Host framework",
                value="FePO4" if dataset_choice == "Li-only" else "MnO2",
            )
            cap_span = st.number_input(
                "Capacity span (mAh/g)", min_value=50, max_value=600,
                value=170, step=10,
            )
            steps = st.slider("Voltage steps", min_value=2, max_value=6, value=3)
            v_start = st.number_input(
                "Starting voltage (V)", min_value=0.5, max_value=5.0,
                value=3.60, step=0.05, format="%.2f",
            )
            v_drop = st.slider(
                "Drop per step (V)", min_value=0.05, max_value=0.80,
                value=0.20, step=0.05,
            )

        with profile_right:
            edges = np.linspace(0, cap_span, steps + 1)
            levels = [
                round(max(0.05, v_start - i * v_drop), 3)
                for i in range(steps)
            ]
            x_values, y_values = [], []
            for idx in range(steps):
                x_values.extend([edges[idx], edges[idx + 1]])
                y_values.extend([levels[idx], levels[idx]])

            ink_dark = "#F8FAFC" if is_dark else "#0F172A"
            grid_color = "#283A5C" if is_dark else "#CBD5E1"
            plot_tpl = p.get("plot_template", p.get("plot_tpl", "plotly_white"))

            profile = go.Figure()
            profile.add_trace(
                go.Scatter(
                    x=x_values,
                    y=y_values,
                    mode="lines+markers",
                    name=f"{working_ion} in {host_mat}",
                    line=dict(color=p["plot_line"], width=3.5),
                    marker=dict(
                        color=p["plot_dot"],
                        size=9,
                        line=dict(color=ink_dark, width=1.2),
                    ),
                    hovertemplate="Capacity: %{x:.1f} mAh/g<br>Voltage: %{y:.3f} V<extra></extra>",
                )
            )
            profile.update_layout(
                template=plot_tpl,
                title=dict(
                    text=f"Illustrative Voltage Profile — {working_ion} / {host_mat}",
                    font=dict(color=ink_dark, size=16),
                ),
                height=420,
                paper_bgcolor=p["card"],
                plot_bgcolor=p["card"],
                font=dict(color=ink_dark, size=12),
                margin=dict(l=55, r=25, t=60, b=45),
                hovermode="x",
            )
            profile.update_xaxes(
                title=dict(text="Specific Capacity (mAh/g)", font=dict(color=ink_dark, size=13)),
                tickfont=dict(color=ink_dark, size=12),
                showgrid=True,
                gridcolor=grid_color,
                showline=True,
                linecolor=ink_dark,
                rangemode="tozero",
            )
            profile.update_yaxes(
                title=dict(text="Voltage (V)", font=dict(color=ink_dark, size=13)),
                tickfont=dict(color=ink_dark, size=12),
                showgrid=True,
                gridcolor=grid_color,
                showline=True,
                linecolor=ink_dark,
            )
            st.plotly_chart(profile, use_container_width=True)

            st.markdown(
                f'<div style="color:{p["text"]};font-size:0.86rem;font-weight:500;'
                f'background:{p["subtle"]};border:1px solid {p["border"]};'
                f'border-radius:8px;padding:0.55rem 0.85rem;margin-top:0.35rem;">'
                f'Metrics compiled across the 6-model inventory (<code>li_krr</code>, <code>li_svr</code>, '
                f'<code>li_dnn</code>, <code>mixed_krr</code>, <code>mixed_svr</code>, and <code>mixed_dnn</code>) '
                f'from your recorded evaluation outputs and CSV logs.'
                f'</div>',
                unsafe_allow_html=True,
            )

with tab3:
    t1, t2 = st.columns([1, 1.25], gap="large")
    with t1:
        with st.container(border=True):
            st.subheader("Base Paper & 6-Model Setup")
            st.caption("Joshi et al., ACS Appl. Mater. Interfaces (2019)")
            st.markdown(
                "Screens metal-ion battery electrode voltages using ML models trained on Materials Project "
                "descriptors across **Li-only** (`li_krr`, `li_svr`, `li_dnn`) "
                "and **Mixed-ion** (`mixed_krr`, `mixed_svr`, `mixed_dnn`)."
            )
    with t2:
        with st.container(border=True):
            st.subheader("Verified Metrics & 6-Model Inventory")
            res_df = pd.DataFrame(
                [
                    {"Model": "li_krr", "Dataset": "Li-only", "Features": 179, "MAE": "0.2834", "RMSE": "0.4844", "R²": "0.8762"},
                    {"Model": "li_svr", "Dataset": "Li-only", "Features": 80, "MAE": "0.4397", "RMSE": "0.6363", "R²": "0.6623"},
                    {"Model": "li_dnn", "Dataset": "Li-only", "Features": 645, "MAE": "0.4863", "RMSE": "0.9512", "R²": "0.5656"},
                    {"Model": "mixed_krr", "Dataset": "Mixed-ion", "Features": 100, "MAE": "0.6139", "RMSE": "1.4354", "R²": "0.5146"},
                    {"Model": "mixed_svr", "Dataset": "Mixed-ion", "Features": 117, "MAE": "0.7500", "RMSE": "1.3402", "R²": "0.4918"},
                    {"Model": "mixed_dnn", "Dataset": "Mixed-ion", "Features": 80, "MAE": "0.2537", "RMSE": "0.4989", "R²": "0.9211"},
                ]
            )
            st.dataframe(res_df, use_container_width=True, hide_index=True)
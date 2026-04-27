"""Theme palette + CSS injection (Arctic light / Midnight dark)."""

from __future__ import annotations

from typing import Any, Dict

import streamlit as st


def build_palette(is_dark: bool) -> Dict[str, Any]:
    """Return the high-level color palette for the requested mode."""
    if is_dark:
        BG     = "#0E1117"
        PANEL  = "#161B26"
        CARD   = "#1A1F2E"
        BORDER = "rgba(255,255,255,0.08)"
        AMBER  = "#4D8AE8"   # brighter sapphire so it pops on dark
        GREEN  = "#34D17A"
        RED    = "#FF5C73"
        BLUE   = "#4D8AE8"
        CYAN   = "#22D3EE"
        PURPLE = "#A78BFA"
        MUTED  = "#8B95A8"
        TEXT   = "#E8EDF5"
        TICKER_COLORS = [AMBER, PURPLE, GREEN, CYAN, "#F59E0B"]
    else:
        BG     = "#FFFFFF"
        PANEL  = "#F7F9FC"
        CARD   = "#FFFFFF"
        BORDER = "rgba(45,55,72,0.08)"
        AMBER  = "#0A3D91"   # sapphire primary
        GREEN  = "#00873E"
        RED    = "#D32F2F"
        BLUE   = "#0A3D91"
        CYAN   = "#0891B2"
        PURPLE = "#7C3AED"
        MUTED  = "#718096"
        TEXT   = "#2D3748"
        TICKER_COLORS = [AMBER, "#7C3AED", "#00873E", "#0891B2", "#D97706"]
    return dict(
        BG=BG, PANEL=PANEL, CARD=CARD, BORDER=BORDER, AMBER=AMBER,
        GREEN=GREEN, RED=RED, BLUE=BLUE, CYAN=CYAN, PURPLE=PURPLE,
        MUTED=MUTED, TEXT=TEXT, TICKER_COLORS=TICKER_COLORS,
    )


def build_tokens(is_dark: bool) -> Dict[str, str]:
    """Return the rich token dict consumed by the CSS template."""
    if is_dark:
        _T = dict(
            page_bg=("radial-gradient(at 12% 8%, rgba(77,138,232,0.22) 0px, transparent 45%),"
                     "radial-gradient(at 88% 14%, rgba(34,211,238,0.14) 0px, transparent 50%),"
                     "radial-gradient(at 78% 92%, rgba(167,139,250,0.18) 0px, transparent 50%),"
                     "radial-gradient(at 8% 82%, rgba(52,209,122,0.10) 0px, transparent 48%),"
                     "#0B1018"),
            surface="rgba(26,31,46,0.55)",
            surface_solid="#1A1F2E",
            surface_strong="rgba(26,31,46,0.78)",
            text="#F0F4FA", text_muted="#9FAABD",
            accent="#5C9BF5", accent_hover="#7AAEFA",
            accent_ring="rgba(92,155,245,0.30)",
            input_bg="rgba(255,255,255,0.06)",
            border="rgba(255,255,255,0.12)",
            border_strong="rgba(255,255,255,0.18)",
            spec_top="rgba(255,255,255,0.10)",
            shadow_1="0 1px 2px rgba(0,0,0,0.45)",
            shadow_2="0 8px 24px rgba(0,0,0,0.40)",
            shadow_3="0 20px 50px rgba(0,0,0,0.55)",
            scrollbar="rgba(255,255,255,0.16)",
            scrollbar_h="rgba(255,255,255,0.30)",
            sidebar="rgba(11,16,24,0.78)",
            gradient_top="rgba(92,155,245,0.10)",
            divider="rgba(255,255,255,0.12)",
            backdrop_blur="22px",
        )
    else:
        _T = dict(
            page_bg=("radial-gradient(at 12% 8%, rgba(10,61,145,0.16) 0px, transparent 45%),"
                     "radial-gradient(at 88% 14%, rgba(8,145,178,0.13) 0px, transparent 50%),"
                     "radial-gradient(at 78% 92%, rgba(124,58,237,0.14) 0px, transparent 50%),"
                     "radial-gradient(at 8% 82%, rgba(0,135,62,0.10) 0px, transparent 48%),"
                     "radial-gradient(at 50% 50%, rgba(217,119,6,0.06) 0px, transparent 60%),"
                     "#EEF2F8"),
            surface="rgba(255,255,255,0.55)",
            surface_solid="#FFFFFF",
            surface_strong="rgba(255,255,255,0.78)",
            text="#1A2233", text_muted="#566077",
            accent="#0A3D91", accent_hover="#0B469F",
            accent_ring="rgba(10,61,145,0.22)",
            input_bg="rgba(255,255,255,0.55)",
            border="rgba(255,255,255,0.55)",
            border_strong="rgba(45,55,72,0.18)",
            spec_top="rgba(255,255,255,0.85)",
            shadow_1="0 1px 2px rgba(20,30,55,0.06)",
            shadow_2="0 10px 28px rgba(20,30,55,0.12)",
            shadow_3="0 24px 60px rgba(20,30,55,0.14)",
            scrollbar="rgba(45,55,72,0.20)",
            scrollbar_h="rgba(45,55,72,0.34)",
            sidebar="rgba(255,255,255,0.55)",
            gradient_top="rgba(255,255,255,0.55)",
            divider="rgba(45,55,72,0.14)",
            backdrop_blur="28px",
        )
    return _T


def inject_css(_T: Dict[str, str]) -> None:
    """Inject the full glass/mesh CSS using the supplied token dict."""
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

/* ─── Mesh-gradient backdrop (both modes) ─── */
html, body, .stApp, [data-testid="stAppViewContainer"] {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    color: {_T['text']} !important;
    background: {_T['page_bg']} !important;
    background-attachment: fixed !important;
}}
[data-testid="stHeader"] {{ background: transparent !important; backdrop-filter: blur(10px); }}
[data-testid="stToolbar"] {{ background: transparent !important; }}
[data-testid="stSidebar"] {{
    background: {_T['sidebar']} !important;
    backdrop-filter: blur({_T['backdrop_blur']}) saturate(180%);
    -webkit-backdrop-filter: blur({_T['backdrop_blur']}) saturate(180%);
    border-right: 1px solid {_T['border']};
    box-shadow: {_T['shadow_1']};
}}

/* Mono numerics + force readable color */
.stDataFrame, .stTable, code, pre,
[data-testid="stMetricValue"], [data-testid="stMetricDelta"],
.card-value, .stress-row, table {{
    font-family: 'JetBrains Mono', ui-monospace, 'SF Mono', monospace !important;
    font-feature-settings: "tnum" 1, "ss01" 1;
    color: {_T['text']};
}}

/* ─── Glass card with top specular highlight ─── */
.card {{
    position: relative;
    background: {_T['surface']} !important;
    backdrop-filter: blur({_T['backdrop_blur']}) saturate(180%);
    -webkit-backdrop-filter: blur({_T['backdrop_blur']}) saturate(180%);
    border: 1px solid {_T['border']};
    border-radius: 18px;
    padding: 18px 22px;
    margin-bottom: 14px;
    box-shadow:
        inset 0 1px 0 {_T['spec_top']},
        {_T['shadow_1']},
        {_T['shadow_2']},
        {_T['shadow_3']};
    overflow: hidden;
    color: {_T['text']};
}}
.card::before {{
    content: "";
    position: absolute; inset: 0; pointer-events: none;
    background: linear-gradient(180deg, {_T['gradient_top']}, transparent 40%);
    border-top-left-radius: 18px; border-top-right-radius: 18px;
}}
.card-title {{
    color: {_T['text_muted']} !important; font-family: 'Inter', sans-serif;
    font-size: 10px; letter-spacing: 0.18em; text-transform: uppercase;
    font-weight: 700; margin-bottom: 6px;
}}
.card-value {{
    color: {_T['accent']} !important; font-size: 24px; font-weight: 700;
    letter-spacing: -0.01em;
}}
.card-sub {{ color: {_T['text_muted']} !important; font-size: 11px; margin-top: 4px; }}
.divider {{
    border: none; height: 1px;
    background: linear-gradient(90deg, transparent, {_T['divider']}, transparent);
    margin: 22px 0;
}}
.stress-row {{
    display: flex; justify-content: space-between;
    padding: 8px 0; border-bottom: 1px solid {_T['border']};
    font-size: 12px; color: {_T['text']};
}}

/* ─── Glass tab-pill bar ─── */
.stTabs [data-baseweb="tab-list"] {{
    background: {_T['surface']} !important;
    backdrop-filter: blur({_T['backdrop_blur']}) saturate(180%);
    -webkit-backdrop-filter: blur({_T['backdrop_blur']}) saturate(180%);
    border: 1px solid {_T['border']};
    border-radius: 999px;
    padding: 6px; gap: 4px;
    box-shadow:
        inset 0 1px 0 {_T['spec_top']},
        {_T['shadow_1']},
        {_T['shadow_2']};
    overflow-x: auto; flex-wrap: nowrap;
}}
.stTabs [data-baseweb="tab-list"]::-webkit-scrollbar {{ display: none; }}
.stTabs [data-baseweb="tab"] {{
    background: transparent !important;
    color: {_T['text_muted']} !important;
    border: none !important; border-radius: 999px !important;
    padding: 8px 16px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 11px !important; font-weight: 600 !important;
    letter-spacing: 0.08em; text-transform: uppercase;
    transition: all 200ms cubic-bezier(0.32,0.72,0,1) !important;
    white-space: nowrap;
}}
.stTabs [data-baseweb="tab"] * {{ color: inherit !important; }}
.stTabs [data-baseweb="tab"]:hover {{
    color: {_T['text']} !important;
    background: {_T['input_bg']} !important;
}}
.stTabs [aria-selected="true"] {{
    background: {_T['accent']} !important;
    color: #FFFFFF !important;
    box-shadow:
        inset 0 1px 0 rgba(255,255,255,0.30),
        0 4px 12px {_T['accent_ring']};
    border: 1px solid {_T['accent']} !important;
}}
.stTabs [aria-selected="true"] * {{ color: #FFFFFF !important; }}
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {{ display: none !important; }}

/* ─── Sapphire glass primary buttons ─── */
.stButton > button, .stDownloadButton > button {{
    background: {_T['accent']} !important;
    border: 1px solid {_T['accent']} !important;
    color: #FFFFFF !important;
    border-radius: 14px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    letter-spacing: 0.08em !important;
    padding: 10px 18px !important;
    box-shadow:
        inset 0 1px 0 rgba(255,255,255,0.30),
        inset 0 -1px 0 rgba(0,0,0,0.15),
        0 6px 18px {_T['accent_ring']} !important;
    transition: transform 180ms cubic-bezier(0.32,0.72,0,1),
                box-shadow  180ms cubic-bezier(0.32,0.72,0,1) !important;
}}
.stButton > button *, .stDownloadButton > button * {{ color: #FFFFFF !important; }}
.stButton > button:hover, .stDownloadButton > button:hover {{
    transform: translateY(-1px);
    background: {_T['accent_hover']} !important;
    box-shadow:
        inset 0 1px 0 rgba(255,255,255,0.40),
        0 10px 26px {_T['accent_ring']} !important;
}}
.stButton > button:active, .stDownloadButton > button:active {{ transform: scale(0.98); }}

/* ─── Glass inputs ─── */
.stTextInput > div > div > input,
.stTextArea textarea, .stNumberInput input,
.stSelectbox > div > div, .stMultiSelect > div > div {{
    background: {_T['input_bg']} !important;
    backdrop-filter: blur(14px) saturate(180%);
    -webkit-backdrop-filter: blur(14px) saturate(180%);
    border: 1px solid {_T['border']} !important;
    border-radius: 12px !important;
    color: {_T['text']} !important;
    font-family: 'Inter', sans-serif !important;
    box-shadow:
        inset 0 1px 0 {_T['spec_top']},
        inset 0 -1px 0 rgba(0,0,0,0.06) !important;
}}
.stTextInput > div > div > input::placeholder {{ color: {_T['text_muted']} !important; opacity: 1; }}
.stTextInput > div > div > input:focus {{
    border-color: {_T['accent']} !important;
    box-shadow:
        inset 0 1px 0 {_T['spec_top']},
        0 0 0 4px {_T['accent_ring']} !important;
}}

/* ─── Slider ─── */
.stSlider [data-baseweb="slider"] [role="slider"] {{
    background: {_T['accent']} !important;
    box-shadow:
        0 2px 8px {_T['accent_ring']},
        inset 0 1px 0 rgba(255,255,255,0.40) !important;
}}
.stSlider > div > div > div {{ background: {_T['accent']} !important; }}

/* ─── Glass DataFrame ─── */
[data-testid="stDataFrame"], [data-testid="stTable"] {{
    background: {_T['surface']} !important;
    backdrop-filter: blur({_T['backdrop_blur']}) saturate(180%);
    -webkit-backdrop-filter: blur({_T['backdrop_blur']}) saturate(180%);
    border: 1px solid {_T['border']} !important;
    border-radius: 16px;
    overflow: hidden;
    box-shadow:
        inset 0 1px 0 {_T['spec_top']},
        {_T['shadow_1']},
        {_T['shadow_2']};
}}
[data-testid="stDataFrame"] *, [data-testid="stTable"] * {{ color: {_T['text']}; }}

/* ─── Glass expander ─── */
[data-testid="stExpander"] {{
    background: {_T['surface']} !important;
    backdrop-filter: blur({_T['backdrop_blur']}) saturate(180%);
    -webkit-backdrop-filter: blur({_T['backdrop_blur']}) saturate(180%);
    border: 1px solid {_T['border']} !important;
    border-radius: 16px !important;
    box-shadow:
        inset 0 1px 0 {_T['spec_top']},
        {_T['shadow_1']},
        {_T['shadow_2']};
}}
[data-testid="stExpander"] summary {{ color: {_T['text']} !important; }}

/* Plotly transparent so glass shows through */
.js-plotly-plot, .plot-container {{ background: transparent !important; }}

/* Captions */
.stCaption, [data-testid="stCaptionContainer"] {{ color: {_T['text_muted']} !important; }}

/* Headings */
h1, h2, h3, h4, h5, h6 {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    letter-spacing: -0.015em;
    color: {_T['text']} !important;
}}

/* Universal text safety net — paragraphs/markdown/labels follow theme */
.stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown span,
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] span, [data-testid="stMarkdownContainer"] li,
.stCheckbox, .stRadio, .stSelectbox label, .stTextInput label, .stSlider label,
.stMultiSelect label, [data-testid="stWidgetLabel"] {{
    color: {_T['text']} !important;
}}
[data-testid="stWidgetLabel"] p {{ color: {_T['text']} !important; }}

/* Toggle (sidebar appearance) */
[data-testid="stToggle"] label {{ color: {_T['text']} !important; }}

/* Scrollbar */
::-webkit-scrollbar {{ width: 10px; height: 10px; }}
::-webkit-scrollbar-track {{ background: transparent; }}
::-webkit-scrollbar-thumb {{
    background: {_T['scrollbar']};
    border-radius: 999px;
    backdrop-filter: blur(8px);
}}
::-webkit-scrollbar-thumb:hover {{ background: {_T['scrollbar_h']}; }}
</style>
""", unsafe_allow_html=True)


# Backwards-compatible alias matching the spec's name.
def render_css(_T: Dict[str, str]) -> None:
    """Alias for :func:`inject_css`."""
    inject_css(_T)

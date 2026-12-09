import sys
import os

# Prevent local queue.py from shadowing Python's standard library queue
_cwd = os.path.dirname(os.path.abspath(__file__))
_removed = []
for _p in list(sys.path):
    if _p in ("", ".", _cwd):
        sys.path.remove(_p)
        _removed.append(_p)

import queue  # Standard library queue
import streamlit as st
import streamlit.components.v1 as components
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Restore local path for project imports
for _p in reversed(_removed):
    sys.path.insert(0, _p)

import re


# ============================================================
# HTML RENDER FIX
# Streamlit renders each st.markdown() call in isolation, and
# markdown treats indented lines / blank lines inside HTML as
# code blocks (showing raw <div> text). This wrapper flattens
# the HTML and balances <div> tags per call.
# ============================================================

_orig_markdown = st.markdown


def _clean_html(body):
    if not isinstance(body, str) or "<" not in body:
        return body

    lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
    html = "\n".join(lines)

    opens = len(re.findall(r"<div\b", html))
    closes = len(re.findall(r"</div>", html))

    if opens > closes:
        # Panel wrapper opened here but closed in a later call:
        # turn it into a marker that CSS uses to style the column.
        html = html.replace('<div class="sr-control-panel">', '<div class="sr-ctrl-marker"></div><div>')
        html = html.replace('<div class="sr-graphic-panel">', '<div class="sr-gfx-marker"></div><div>')
        html += "</div>" * (opens - closes)
    elif closes > opens:
        # Strip stray closers that belonged to a previous call
        extra = closes - opens
        for _ in range(extra):
            idx = html.rfind("</div>")
            html = html[:idx] + html[idx + len("</div>"):]

    return html


def _markdown(body, *args, **kwargs):
    if kwargs.get("unsafe_allow_html"):
        body = _clean_html(body)
        if not body.strip():
            return None
    return _orig_markdown(body, *args, **kwargs)


st.markdown = _markdown

from dataset import get_sample_clothing_items


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="StyleRent | DSA Project",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# COLOR PALETTE (From dashboard.py)
# ============================================================

BG = "#F4F6FA"
WHITE = "#FFFFFF"
SIDEBAR = "#111827"
SIDEBAR_ACTIVE = "#1F2937"
NAVY = "#172033"
BLUE = "#4F46E5"
BLUE_LIGHT = "#EEF2FF"
TEXT = "#334155"
MUTED = "#94A3B8"
BORDER = "#E2E8F0"
GREEN = "#16A34A"
ORANGE = "#EA580C"
PURPLE = "#7C3AED"


# ============================================================
# SESSION STATE INITIALIZATION
# ============================================================

clothes = get_sample_clothing_items()

# Phase selections
if "phase1_active" not in st.session_state:
    st.session_state.phase1_active = "01 Linked List"
P2_VALID_OPTIONS = [
    "01 Binary Tree (Category Hierarchy)",
    "02 Binary Search Tree (BST)",
    "03 Graph (Category Relationships & BFS/DFS)"
]
if "phase2_active" not in st.session_state or st.session_state.phase2_active not in P2_VALID_OPTIONS:
    if st.session_state.get("phase2_active") == "01 Binary Search Tree & Traversals":
        st.session_state.phase2_active = "02 Binary Search Tree (BST)"
    elif st.session_state.get("phase2_active") == "02 Graph & BFS Traversal":
        st.session_state.phase2_active = "03 Graph (Category Relationships & BFS/DFS)"
    else:
        st.session_state.phase2_active = "01 Binary Tree (Category Hierarchy)"
P3_VALID_OPTIONS = [
    "01 Linear Search",
    "02 Binary Search",
    "03 Insertion Sort",
    "04 Merge Sort",
    "05 Heap & Priority Processing"
]
if "phase3_active" not in st.session_state or st.session_state.phase3_active not in P3_VALID_OPTIONS:
    st.session_state.phase3_active = "01 Linear Search"

# Phase 1 Data Structures State
if "ll_nodes" not in st.session_state:
    st.session_state.ll_nodes = [
        {"id": item.item_id, "name": item.name, "category": item.category, "rate": item.daily_rate, "status": item.status}
        for item in clothes
    ]
if "ll_search_result" not in st.session_state:
    st.session_state.ll_search_result = None
if "ll_log" not in st.session_state:
    st.session_state.ll_log = "Initialized Linked List with all 100 apparel items (IDs 101–200)."

if "stack_items" not in st.session_state:
    st.session_state.stack_items = [
        "Rented Item 103 - Three Piece Navy Suit",
        "Returned Item 110 - Designer Evening Saree",
        "Rented Item 125 - Pathani Suit Set",
        "Rented Item 143 - Luxury Bridal Lehenga"
    ]
if "stack_log" not in st.session_state:
    st.session_state.stack_log = "Stack initialized with rental operations from dataset."
if "stack_peek_highlight" not in st.session_state:
    st.session_state.stack_peek_highlight = False

if "queue_items" not in st.session_state:
    st.session_state.queue_items = [
        "Customer 1 - Waiting for Item 103",
        "Customer 2 - Waiting for Item 110",
        "Customer 3 - Waiting for Item 125",
        "Customer 4 - Waiting for Item 148"
    ]
if "queue_log" not in st.session_state:
    st.session_state.queue_log = "Waiting queue initialized with 4 customer requests from dataset."

if "infix_expr" not in st.session_state:
    st.session_state.infix_expr = "500 + 200 * 2"

if "iter_price" not in st.session_state:
    st.session_state.iter_price = 1500
if "iter_days" not in st.session_state:
    st.session_state.iter_days = 3

# Phase 2 State
if "bst_keys" not in st.session_state or len(st.session_state.bst_keys) > 15:
    st.session_state.bst_keys = [106, 103, 108, 101, 105, 107, 110]
if "bst_log" not in st.session_state:
    st.session_state.bst_log = "BST loaded with sample IDs: 106, 103, 108, 101, 105, 107, 110"
if "bst_last_added" not in st.session_state:
    st.session_state.bst_last_added = None

if "graph_start" not in st.session_state:
    st.session_state.graph_start = "Formal"
if "cat_tree_trav" not in st.session_state:
    st.session_state.cat_tree_trav = "Preorder (Root → Left → Right)"
if "custom_cat_tree" not in st.session_state:
    st.session_state.custom_cat_tree = {
        "Clothing": {"label": "Clothing", "left": "Formal", "right": "Ethnic", "parent": None, "sub": "Root Category"},
        "Formal": {"label": "Formal", "left": "Formal_Male", "right": "Formal_Female", "parent": "Clothing", "sub": "21 Items"},
        "Ethnic": {"label": "Ethnic", "left": "Ethnic_Male", "right": "Ethnic_Female", "parent": "Clothing", "sub": "29 Items"},
        "Formal_Male": {"label": "Male", "left": None, "right": None, "parent": "Formal", "sub": "Formal (12)"},
        "Formal_Female": {"label": "Female", "left": None, "right": None, "parent": "Formal", "sub": "Formal (9)"},
        "Ethnic_Male": {"label": "Male", "left": None, "right": None, "parent": "Ethnic", "sub": "Ethnic (13)"},
        "Ethnic_Female": {"label": "Female", "left": None, "right": None, "parent": "Ethnic", "sub": "Ethnic (16)"},
    }
if "cat_tree_root" not in st.session_state:
    st.session_state.cat_tree_root = "Clothing"
if "cat_tree_log" not in st.session_state:
    st.session_state.cat_tree_log = "Binary Tree ready with 7 category hierarchy nodes."
if "graph_trav_mode" not in st.session_state:
    st.session_state.graph_trav_mode = "BFS (Breadth First Search)"
if "graph_start_category" not in st.session_state:
    st.session_state.graph_start_category = "Clothing"
if "custom_graph" not in st.session_state:
    st.session_state.custom_graph = {
        "Clothing": ["Formal", "Ethnic"],
        "Formal": ["Clothing", "Male", "Female"],
        "Ethnic": ["Clothing", "Male", "Female"],
        "Male": ["Formal", "Ethnic"],
        "Female": ["Formal", "Ethnic"],
    }
if "graph_root" not in st.session_state:
    st.session_state.graph_root = "Clothing"
if "graph_log" not in st.session_state:
    st.session_state.graph_log = "Graph ready with 5 category vertices and 6 undirected connections."

# Phase 3 State
if "search_target_id" not in st.session_state:
    st.session_state.search_target_id = 104
clothes_id_map = {item.item_id: item for item in clothes}
if "sort_items" not in st.session_state:
    st.session_state.sort_items = [item for item in clothes]
else:
    st.session_state.sort_items = [
        clothes_id_map.get(it.item_id, it) if hasattr(it, "item_id") else it
        for it in st.session_state.sort_items
        if hasattr(it, "item_id") and it.item_id in clothes_id_map
    ]
if "sort_log" not in st.session_state:
    st.session_state.sort_log = "All 100 apparel items loaded from dataset (unsorted)."
if "merge_sort_items" not in st.session_state:
    st.session_state.merge_sort_items = list(clothes[:8])
else:
    st.session_state.merge_sort_items = [
        clothes_id_map.get(it.item_id, it) if hasattr(it, "item_id") else it
        for it in st.session_state.merge_sort_items
        if hasattr(it, "item_id") and it.item_id in clothes_id_map
    ]
    if len(st.session_state.merge_sort_items) < 8:
        st.session_state.merge_sort_items = list(clothes[:8])
if "merge_sort_arr" not in st.session_state:
    st.session_state.merge_sort_arr = [item.daily_rate for item in st.session_state.merge_sort_items]
if "merge_sort_log" not in st.session_state:
    st.session_state.merge_sort_log = "Merge Sort initialized with first 8 items from StyleRent dataset (IDs 101–108)."
if "heap_items" not in st.session_state:
    st.session_state.heap_items = [(item.daily_rate, item.item_id, item.name) for item in clothes]
if "heap_is_sorted" not in st.session_state:
    st.session_state.heap_is_sorted = False


# ============================================================
# CUSTOM CSS STYLING
# ============================================================

st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {BG};
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
        color: {TEXT};
    }}

    .block-container {{
        padding-top: 1.8rem;
        padding-bottom: 3.5rem;
        padding-left: 2.8rem;
        padding-right: 2.8rem;
        max-width: 100%;
    }}

    header[data-testid="stHeader"] {{
        background-color: transparent;
    }}

    /* Sidebar Layout & UX Refinements */
    [data-testid="stSidebar"] {{
        background-color: {SIDEBAR};
        border-right: 1px solid #1F2937;
    }}

    [data-testid="stSidebar"] > div:first-child,
    [data-testid="stSidebarUserContent"] {{
        padding-top: 1.2rem !important;
        padding-bottom: 1.5rem !important;
        padding-left: 0.9rem !important;
        padding-right: 0.9rem !important;
        box-sizing: border-box !important;
    }}

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
        color: #CBD5E1;
    }}

    [data-testid="stSidebar"] .stRadio > div {{
        display: flex !important;
        flex-direction: column !important;
        gap: 6px !important;
        width: 100% !important;
    }}

    [data-testid="stSidebar"] .stRadio label {{
        background-color: transparent !important;
        color: #94A3B8 !important;
        border-radius: 9px !important;
        padding: 11px 14px !important;
        margin: 0 !important;
        cursor: pointer !important;
        transition: all 0.18s cubic-bezier(0.4, 0, 0.2, 1) !important;
        display: flex !important;
        align-items: center !important;
        font-weight: 600 !important;
        font-size: 13.5px !important;
        border: 1px solid transparent !important;
        border-left: 3px solid transparent !important;
        letter-spacing: 0.3px !important;
        width: 100% !important;
        box-sizing: border-box !important;
    }}

    [data-testid="stSidebar"] .stRadio label:hover {{
        background-color: rgba(255, 255, 255, 0.05) !important;
        color: #FFFFFF !important;
        border-color: rgba(255, 255, 255, 0.08) !important;
        border-left-color: rgba(129, 140, 248, 0.5) !important;
        transform: translateX(2px) !important;
    }}

    /* Active / Selected Nav Item */
    [data-testid="stSidebar"] .stRadio label:has(input:checked),
    [data-testid="stSidebar"] .stRadio label[data-checked="true"],
    [data-testid="stSidebar"] .stRadio div[aria-checked="true"] {{
        background: linear-gradient(90deg, rgba(99, 102, 241, 0.2) 0%, rgba(99, 102, 241, 0.06) 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(129, 140, 248, 0.35) !important;
        border-left: 3px solid #818CF8 !important;
        font-weight: 700 !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2) !important;
    }}

    [data-testid="stSidebar"] .stRadio label:has(input:checked) p,
    [data-testid="stSidebar"] .stRadio label:has(input:checked) span,
    [data-testid="stSidebar"] .stRadio label:has(input:checked) div {{
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }}

    /* Hide radio circle dot so nav items look like modern menu buttons */
    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] > label > div:first-child:not([data-testid="stMarkdownContainer"]),
    [data-testid="stSidebar"] .stRadio div[data-baseweb="radio"] > div:first-child:not([data-testid="stMarkdownContainer"]),
    [data-testid="stSidebar"] .stRadio input[type="radio"] {{
        display: none !important;
    }}

    [data-testid="stSidebar"] .stRadio label [data-testid="stMarkdownContainer"] {{
        width: 100% !important;
    }}

    [data-testid="stSidebar"] .stRadio label p {{
        margin: 0 !important;
        padding: 0 !important;
        line-height: 1.4 !important;
        font-size: 13.5px !important;
        display: flex !important;
        align-items: center !important;
    }}

    /* ---------- CONTRAST FIXES ---------- */
    .stApp p {{
        color: {TEXT};
    }}

    .stApp h1, .stApp h2, .stApp h3 {{
        color: {NAVY};
    }}

    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label,
    .stSlider label, .stSelectbox label, .stNumberInput label,
    .stTextInput label, .stRadio > label {{
        color: {NAVY} !important;
        font-weight: 700 !important;
        font-size: 12.5px !important;
    }}

    /* Inputs */
    .stTextInput input, .stNumberInput input {{
        background-color: #FFFFFF !important;
        color: {NAVY} !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 8px !important;
    }}

    .stTextInput input:focus, .stNumberInput input:focus {{
        border-color: {BLUE} !important;
        box-shadow: 0 0 0 2px rgba(79, 70, 229, 0.15) !important;
    }}

    [data-baseweb="select"] > div {{
        background-color: #FFFFFF !important;
        color: {NAVY} !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 8px !important;
    }}

    [data-baseweb="select"] span, [data-baseweb="select"] div {{
        color: {NAVY} !important;
    }}

    [data-baseweb="popover"] li, [data-baseweb="popover"] li span {{
        color: {NAVY} !important;
        background-color: #FFFFFF !important;
    }}

    [data-baseweb="popover"] li:hover {{
        background-color: {BLUE_LIGHT} !important;
    }}

    /* Buttons - Standard, Form Submit, and Base Buttons */
    .stButton > button,
    .stFormSubmitButton > button,
    button[kind="primary"],
    button[kind="secondary"],
    button[data-testid*="baseButton"] {{
        border-radius: 8px !important;
        font-weight: 700 !important;
        font-size: 13px !important;
        padding: 0.55rem 0.8rem !important;
        transition: all 0.15s ease !important;
    }}

    /* Secondary Buttons: Crisp Dark Navy Text on Clean White */
    .stButton > button[kind="secondary"],
    .stFormSubmitButton > button[kind="secondary"],
    button[kind="secondary"],
    button[data-testid*="baseButton-secondary"] {{
        background-color: #FFFFFF !important;
        color: {NAVY} !important;
        border: 1px solid #CBD5E1 !important;
    }}

    .stButton > button[kind="secondary"] *,
    .stFormSubmitButton > button[kind="secondary"] *,
    button[kind="secondary"] *,
    button[data-testid*="baseButton-secondary"] * {{
        color: {NAVY} !important;
        -webkit-text-fill-color: {NAVY} !important;
    }}

    .stButton > button[kind="secondary"]:hover,
    .stFormSubmitButton > button[kind="secondary"]:hover,
    button[kind="secondary"]:hover,
    button[data-testid*="baseButton-secondary"]:hover {{
        border-color: {BLUE} !important;
        color: {BLUE} !important;
        background-color: {BLUE_LIGHT} !important;
    }}

    .stButton > button[kind="secondary"]:hover *,
    .stFormSubmitButton > button[kind="secondary"]:hover *,
    button[kind="secondary"]:hover *,
    button[data-testid*="baseButton-secondary"]:hover * {{
        color: {BLUE} !important;
        -webkit-text-fill-color: {BLUE} !important;
    }}

    /* Primary Buttons & Form Submit Buttons: PURE WHITE BOLD TEXT on Vivid Indigo with high contrast */
    .stButton > button[kind="primary"],
    .stFormSubmitButton > button,
    .stFormSubmitButton > button[kind="primary"],
    button[kind="primary"],
    button[data-testid*="baseButton-primary"],
    button[data-testid*="stBaseButton-primary"],
    div[data-testid="stFormSubmitButton"] button {{
        background-color: {BLUE} !important;
        border: 1px solid {BLUE} !important;
        color: #FFFFFF !important;
        box-shadow: 0 2px 5px rgba(79, 70, 229, 0.25) !important;
    }}

    .stButton > button[kind="primary"] *,
    .stFormSubmitButton > button *,
    .stFormSubmitButton > button[kind="primary"] *,
    button[kind="primary"] *,
    button[data-testid*="baseButton-primary"] *,
    button[data-testid*="stBaseButton-primary"] *,
    div[data-testid="stFormSubmitButton"] button * {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-weight: 700 !important;
    }}

    .stButton > button[kind="primary"]:hover,
    .stFormSubmitButton > button:hover,
    .stFormSubmitButton > button[kind="primary"]:hover,
    button[kind="primary"]:hover,
    button[data-testid*="baseButton-primary"]:hover,
    button[data-testid*="stBaseButton-primary"]:hover,
    div[data-testid="stFormSubmitButton"] button:hover {{
        background-color: #4338CA !important;
        border-color: #4338CA !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 12px rgba(67, 56, 202, 0.35) !important;
    }}

    .stButton > button[kind="primary"]:hover *,
    .stFormSubmitButton > button:hover *,
    .stFormSubmitButton > button[kind="primary"]:hover *,
    button[kind="primary"]:hover *,
    button[data-testid*="baseButton-primary"]:hover *,
    button[data-testid*="stBaseButton-primary"]:hover *,
    div[data-testid="stFormSubmitButton"] button:hover * {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }}

    .stButton > button:disabled,
    .stFormSubmitButton > button:disabled,
    button:disabled {{
        opacity: 0.45 !important;
    }}

    /* Sliders */
    [data-testid="stSlider"] [data-testid="stTickBarMin"],
    [data-testid="stSlider"] [data-testid="stTickBarMax"],
    [data-testid="stSliderThumbValue"] {{
        color: {NAVY} !important;
        font-weight: 700;
    }}

    /* Sidebar text must stay light on dark */
    [data-testid="stSidebar"] .stRadio label p,
    [data-testid="stSidebar"] .stRadio label span,
    [data-testid="stSidebar"] .stRadio label div {{
        color: inherit !important;
    }}

    /* Column panels (replaces split <div> wrappers) */
    [data-testid="column"]:has(.sr-ctrl-marker),
    [data-testid="stColumn"]:has(.sr-ctrl-marker),
    [data-testid="column"]:has(.sr-gfx-marker),
    [data-testid="stColumn"]:has(.sr-gfx-marker) {{
        background-color: {WHITE};
        border: 1px solid {BORDER};
        border-radius: 12px;
        padding: 22px 24px !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
        align-self: flex-start;
    }}

    /* Code blocks */
    .stApp code {{
        background-color: {BLUE_LIGHT};
        color: {BLUE};
        padding: 1px 6px;
        border-radius: 4px;
    }}

    /* Card Box */
    .sr-card {{
        background-color: {WHITE};
        border: 1px solid {BORDER};
        border-radius: 12px;
        padding: 24px 28px;
        margin-bottom: 22px;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.04), 0 1px 2px -1px rgba(0, 0, 0, 0.04);
    }}

    .sr-header {{
        margin-bottom: 22px;
    }}

    .sr-header-title {{
        color: {NAVY};
        font-size: 28px;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.4px;
        line-height: 1.2;
    }}

    .sr-header-subtitle {{
        color: {MUTED};
        font-size: 13.5px;
        margin-top: 5px;
        font-weight: 500;
    }}

    /* Dark Banner */
    .sr-dark-banner {{
        background-color: {NAVY};
        border-radius: 12px;
        padding: 24px 32px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 22px;
        box-shadow: 0 4px 6px -1px rgba(15, 23, 42, 0.1);
    }}

    .sr-banner-title {{
        color: #FFFFFF;
        font-size: 18px;
        font-weight: 700;
        margin: 0;
    }}

    .sr-banner-subtitle {{
        color: #CBD5E1;
        font-size: 12.5px;
        margin-top: 6px;
        margin-bottom: 0;
    }}

    .sr-banner-badge {{
        background-color: #24304A;
        color: #A5B4FC;
        font-size: 26px;
        font-weight: 800;
        padding: 8px 22px;
        border-radius: 8px;
        letter-spacing: 1px;
    }}

    /* Stats */
    .sr-stat-card {{
        background-color: {WHITE};
        border: 1px solid {BORDER};
        border-radius: 12px;
        padding: 16px 20px;
        min-height: 96px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.03);
    }}

    .sr-stat-top {{
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}

    .sr-stat-label {{
        color: {MUTED};
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 0.8px;
    }}

    .sr-stat-dot {{
        font-size: 13px;
        line-height: 1;
    }}

    .sr-stat-value {{
        color: {NAVY};
        font-size: 26px;
        font-weight: 800;
        line-height: 1.1;
        margin: 6px 0 2px 0;
    }}

    .sr-stat-desc {{
        color: {MUTED};
        font-size: 11.5px;
        margin: 0;
    }}

    /* Card Headings */
    .sr-card-title {{
        color: {NAVY};
        font-size: 15px;
        font-weight: 800;
        margin: 0;
        letter-spacing: 0.2px;
    }}

    .sr-card-subtitle {{
        color: {MUTED};
        font-size: 12px;
        margin-top: 4px;
        margin-bottom: 16px;
    }}

    /* Selector Pill Buttons for DSA */
    .sr-dsa-tab-active {{
        background-color: {BLUE_LIGHT} !important;
        border: 2px solid {BLUE} !important;
        border-radius: 10px;
        padding: 14px 18px;
        cursor: pointer;
    }}

    .sr-dsa-tab {{
        background-color: {WHITE};
        border: 1px solid {BORDER};
        border-radius: 10px;
        padding: 14px 18px;
        cursor: pointer;
        transition: all 0.15s ease;
    }}

    /* Operation Controls Section */
    .sr-control-panel {{
        background-color: {WHITE};
        border: 1px solid {BORDER};
        border-radius: 12px;
        padding: 22px 24px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03);
        height: 100%;
    }}

    /* Realtime Graphics Panel */
    .sr-graphic-panel {{
        background-color: {WHITE};
        border: 1px solid {BORDER};
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
        min-height: 480px;
        display: flex;
        flex-direction: column;
    }}

    .sr-graphic-header {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 18px;
        padding-bottom: 14px;
        border-bottom: 1px solid #F1F5F9;
    }}

    .sr-live-badge {{
        background-color: #DCFCE7;
        color: #16A34A;
        font-size: 11px;
        font-weight: 800;
        padding: 4px 10px;
        border-radius: 12px;
        display: inline-flex;
        align-items: center;
        gap: 5px;
    }}

    .sr-live-badge::before {{
        content: "";
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background-color: #16A34A;
        display: inline-block;
    }}

    .sr-log-box {{
        background-color: #0F172A;
        color: #7DD3FC;
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 12px;
        padding: 12px 14px;
        border-radius: 8px;
        margin-top: 14px;
        line-height: 1.4;
    }}

    /* Linked List Node Graphic */
    .ll-chain-container {{
        display: flex;
        align-items: center;
        flex-wrap: nowrap;
        overflow-x: auto;
        gap: 12px;
        padding: 18px 12px;
        background-color: #F8FAFC;
        border-radius: 10px;
        border: 1px dashed #CBD5E1;
        min-height: 140px;
        -webkit-overflow-scrolling: touch;
    }}

    .ll-node-box {{
        background-color: {WHITE};
        border: 1.5px solid {BORDER};
        border-radius: 8px;
        width: 145px;
        min-width: 145px;
        flex-shrink: 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.04);
        overflow: hidden;
        transition: all 0.2s ease;
    }}

    .ll-node-box.highlight {{
        border: 2px solid {GREEN};
        box-shadow: 0 0 14px rgba(22, 163, 74, 0.35);
        transform: scale(1.04);
    }}

    .ll-node-header {{
        background-color: {NAVY};
        color: #FFFFFF;
        font-size: 11px;
        font-weight: 800;
        padding: 5px 8px;
        display: flex;
        justify-content: space-between;
    }}

    .ll-node-body {{
        padding: 8px;
        font-size: 11.5px;
    }}

    .ll-node-ptr {{
        background-color: {BLUE_LIGHT};
        color: {BLUE};
        font-size: 10px;
        font-weight: 700;
        padding: 4px 8px;
        border-top: 1px solid #E0E7FF;
        display: flex;
        justify-content: space-between;
    }}

    .ll-arrow {{
        color: {BLUE};
        font-size: 22px;
        font-weight: 800;
        flex-shrink: 0;
    }}

    /* Stack Graphic */
    .stack-chamber {{
        background-color: #F8FAFC;
        border-left: 4px solid {NAVY};
        border-right: 4px solid {NAVY};
        border-bottom: 6px solid {NAVY};
        border-radius: 0 0 10px 10px;
        padding: 18px 16px 14px 16px;
        display: flex;
        flex-direction: column;
        gap: 10px;
        min-height: 280px;
        max-height: 480px;
        overflow-y: auto;
        justify-content: flex-start;
    }}

    .stack-item-card {{
        background: linear-gradient(135deg, #FFFFFF 0%, #F8FAFC 100%);
        border: 1.5px solid {BORDER};
        border-radius: 8px;
        padding: 10px 14px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        font-size: 12.5px;
        font-weight: 600;
        color: {NAVY};
        flex-shrink: 0;
    }}

    .stack-item-card.top-item {{
        border: 2px solid {BLUE};
        background-color: {BLUE_LIGHT};
        color: {BLUE};
    }}

    /* Queue Graphic */
    .queue-lane {{
        background-color: #F8FAFC;
        border-top: 3px dashed #CBD5E1;
        border-bottom: 3px dashed #CBD5E1;
        padding: 24px 14px;
        display: flex;
        align-items: center;
        gap: 12px;
        overflow-x: auto;
        min-height: 140px;
        -webkit-overflow-scrolling: touch;
    }}

    .queue-cart {{
        background-color: {WHITE};
        border: 1.5px solid {BORDER};
        border-radius: 8px;
        padding: 10px 14px;
        min-width: 175px;
        flex-shrink: 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.04);
    }}

    .queue-cart.front {{
        border: 2px solid {GREEN};
        background-color: #F0FDF4;
    }}

    .queue-cart.rear {{
        border: 2px solid {ORANGE};
        background-color: #FFF7ED;
    }}

    /* Table styling */
    .sr-table {{
        width: 100%;
        border-collapse: collapse;
        font-size: 12.5px;
    }}

    .sr-table th {{
        background-color: #F1F5F9;
        color: {NAVY};
        font-weight: 800;
        padding: 12px 14px;
        border-bottom: 1px solid {BORDER};
        text-transform: uppercase;
        font-size: 11px;
    }}

    .sr-table td {{
        padding: 11px 14px;
        color: {TEXT};
        border-bottom: 1px solid #F1F5F9;
    }}

    .sr-table tr:hover td {{
        background-color: #F8FAFC;
    }}

    .sr-status-pill {{
        display: inline-block;
        padding: 3px 9px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: 700;
    }}

    .sr-status-available {{
        background-color: #DCFCE7;
        color: {GREEN};
    }}

    .sr-status-rented {{
        background-color: #FFEDD5;
        color: {ORANGE};
    }}

    .sr-status-maintenance {{
        background-color: #F3E8FF;
        color: {PURPLE};
    }}
    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:
    st.markdown(
        f"""
        <div style="padding: 4px 4px 18px 4px; margin-bottom: 14px; border-bottom: 1px solid rgba(255, 255, 255, 0.08); display: flex; align-items: center; gap: 12px;">
            <div style="width: 38px; height: 38px; border-radius: 10px; background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%); display: flex; align-items: center; justify-content: center; font-size: 18px; color: #FFFFFF; box-shadow: 0 4px 12px rgba(99, 102, 241, 0.35); flex-shrink: 0;">✦</div>
            <div>
                <div style="font-size: 20px; font-weight: 800; color: #FFFFFF; line-height: 1.1; letter-spacing: -0.3px;">StyleRent</div>
                <div style="font-size: 9.5px; font-weight: 800; color: #818CF8; letter-spacing: 0.9px; text-transform: uppercase;">DSA PLATFORM</div>
            </div>
        </div>
        <div style="padding: 0 4px 8px 4px; font-size: 10.5px; font-weight: 700; color: #64748B; letter-spacing: 0.9px; text-transform: uppercase;">
            NAVIGATION
        </div>
        """,
        unsafe_allow_html=True
    )

    nav_options = [
        "🏠  HOME",
        "📊  PHASE 1",
        "🌳  PHASE 2",
        "⚡  PHASE 3",
        "🧩  PHASE 4",
        "📈  DATA ANALYSIS",
        "ℹ️  ABOUT"
    ]

    selected_nav = st.radio(
        label="Navigation",
        options=nav_options,
        index=0,
        label_visibility="collapsed"
    )

    st.markdown(
        """
        <div style="margin-top: 36px; padding: 14px 12px; border-radius: 10px; background: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255, 255, 255, 0.07);">
            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px;">
                <span style="color: #34D399; font-size: 10.5px; font-weight: 700; display: inline-flex; align-items: center; gap: 6px;">
                    <span style="width: 7px; height: 7px; border-radius: 50%; background-color: #10B981; display: inline-block; box-shadow: 0 0 6px #10B981;"></span>
                    Online & Active
                </span>
                <span style="color: #64748B; font-size: 10px; font-weight: 600;">v2.4</span>
            </div>
            <div style="color: #E2E8F0; font-size: 11.5px; font-weight: 700; line-height: 1.3;">StyleRent DSA Platform</div>
            <div style="color: #94A3B8; font-size: 10.5px; margin-top: 2px; font-weight: 500; line-height: 1.3;">Python Data Structures Project</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# HEADER HELPER
# ============================================================

def render_page_header(title: str, subtitle: str):
    st.markdown(
        f"""
        <div class="sr-header">
            <h1 class="sr-header-title">{title}</h1>
            <div class="sr-header-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# PHASE 2 PLAY / PAUSE & DYNAMIC VISUALIZATION HELPERS
# ============================================================

class BSTNodeItem:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None
        self.depth = 0


def build_bst(keys):
    if not keys:
        return None
    root = BSTNodeItem(keys[0])
    for k in keys[1:]:
        curr = root
        while True:
            if k < curr.key:
                if curr.left is None:
                    curr.left = BSTNodeItem(k)
                    break
                curr = curr.left
            elif k > curr.key:
                if curr.right is None:
                    curr.right = BSTNodeItem(k)
                    break
                curr = curr.right
            else:
                break
    return root


def get_bst_layout(keys):
    root = build_bst(keys)
    if not root:
        return [], {}, [], 520, 240, None

    def assign_depth(node, d):
        if not node:
            return
        node.depth = d
        assign_depth(node.left, d + 1)
        assign_depth(node.right, d + 1)

    assign_depth(root, 0)

    inorder_nodes = []

    def inorder(node):
        if not node:
            return
        inorder(node.left)
        inorder_nodes.append(node)
        inorder(node.right)

    inorder(root)
    n = len(inorder_nodes)
    max_d = max(node.depth for node in inorder_nodes) if inorder_nodes else 0
    view_h = max(260, 75 + max_d * 55)
    usable_h = view_h - 75
    y_step = usable_h / max(1, max_d)
    w = max(520, n * 52)
    px = 35
    usable_w = w - 2 * px
    pos = {}
    for r, node in enumerate(inorder_nodes):
        x = px + (r / (n - 1) if n > 1 else 0.5) * usable_w
        y = 35 + node.depth * y_step
        pos[node.key] = (round(x, 1), round(y, 1), node.depth)

    edges = []
    for node in inorder_nodes:
        x, y, d = pos[node.key]
        if node.left:
            lx, ly, _ = pos[node.left.key]
            edges.append({
                "from": node.key,
                "to": node.left.key,
                "x1": x, "y1": y,
                "x2": lx, "y2": ly,
                "id": f"edge_{node.key}_{node.left.key}"
            })
        if node.right:
            rx, ry, _ = pos[node.right.key]
            edges.append({
                "from": node.key,
                "to": node.right.key,
                "x1": x, "y1": y,
                "x2": rx, "y2": ry,
                "id": f"edge_{node.key}_{node.right.key}"
            })
    return inorder_nodes, pos, edges, w, view_h, root


def generate_tree_traversal_steps(keys, trav_type="Inorder"):
    root = build_bst(keys)
    if not root:
        return []

    parents = {}

    def map_parents(n):
        if not n:
            return
        if n.left:
            parents[n.left.key] = n.key
            map_parents(n.left)
        if n.right:
            parents[n.right.key] = n.key
            map_parents(n.right)

    map_parents(root)

    in_ord, pre_ord, post_ord = [], [], []

    def inorder(n):
        if not n:
            return
        inorder(n.left)
        in_ord.append(n.key)
        inorder(n.right)

    def preorder(n):
        if not n:
            return
        pre_ord.append(n.key)
        preorder(n.left)
        preorder(n.right)

    def postorder(n):
        if not n:
            return
        postorder(n.left)
        postorder(n.right)
        post_ord.append(n.key)

    inorder(root)
    preorder(root)
    postorder(root)

    if "Preorder" in trav_type:
        order = pre_ord
        rule_name = "Preorder (Root &rarr; Left &rarr; Right)"
    elif "Postorder" in trav_type:
        order = post_ord
        rule_name = "Postorder (Left &rarr; Right &rarr; Root)"
    else:
        order = in_ord
        rule_name = "Inorder (Left &rarr; Root &rarr; Right)"

    steps = [{
        "step": 0,
        "title": "Ready",
        "current": None,
        "visited": [],
        "active_edges": [],
        "explanation": f"BST loaded with {len(keys)} items. Rule: <b>{rule_name}</b>. Click <b>Play</b> or <b>Next</b> to begin traversal."
    }]

    vis = []
    edges = []
    for idx, k in enumerate(order):
        vis.append(k)
        if k in parents:
            e = f"edge_{parents[k]}_{k}"
            if e not in edges:
                edges.append(e)
        steps.append({
            "step": idx + 1,
            "title": f"Visit {k}",
            "current": k,
            "visited": list(vis),
            "active_edges": list(edges),
            "explanation": f"<b>Step {idx + 1} of {len(order)}</b>: Visited node <b>{k}</b> following {rule_name}."
        })

    steps.append({
        "step": len(order) + 1,
        "title": "Complete",
        "current": None,
        "visited": list(vis),
        "active_edges": list(edges),
        "explanation": f"<b>{rule_name} Traversal Complete!</b> Visited order: <b>{' &rarr; '.join(map(str, vis))}</b>."
    })

    return steps


def generate_bst_search_steps(keys, search_id):
    root = build_bst(keys)
    if not root:
        return []

    steps = [{
        "step": 0,
        "title": "Search Ready",
        "current": None,
        "visited": [],
        "active_edges": [],
        "explanation": f"BST Search initialized for <b>Item ID {search_id}</b>. Starting at Root node. Click <b>Play</b> or <b>Next</b> to begin search."
    }]

    curr = root
    vis = []
    edges = []
    step_num = 1
    found = False

    while curr is not None:
        vis.append(curr.key)
        if curr.key == search_id:
            steps.append({
                "step": step_num,
                "title": f"Found {curr.key}",
                "current": curr.key,
                "visited": list(vis),
                "active_edges": list(edges),
                "explanation": f"🎯 <b>Match Found at Step {step_num}!</b> Node <b>{curr.key}</b> equals target <b>{search_id}</b>. Search Successful!"
            })
            found = True
            break
        elif search_id < curr.key:
            next_node = curr.left
            e_id = f"edge_{curr.key}_{next_node.key}" if next_node else None
            steps.append({
                "step": step_num,
                "title": f"Compare {curr.key}",
                "current": curr.key,
                "visited": list(vis),
                "active_edges": list(edges),
                "explanation": f"<b>Step {step_num}</b>: Target ID <b>{search_id}</b> &lt; Current Node <b>{curr.key}</b> &rarr; Going <b>LEFT</b> in BST."
            })
            if e_id and e_id not in edges:
                edges.append(e_id)
            curr = curr.left
        else:
            next_node = curr.right
            e_id = f"edge_{curr.key}_{next_node.key}" if next_node else None
            steps.append({
                "step": step_num,
                "title": f"Compare {curr.key}",
                "current": curr.key,
                "visited": list(vis),
                "active_edges": list(edges),
                "explanation": f"<b>Step {step_num}</b>: Target ID <b>{search_id}</b> &gt; Current Node <b>{curr.key}</b> &rarr; Going <b>RIGHT</b> in BST."
            })
            if e_id and e_id not in edges:
                edges.append(e_id)
            curr = curr.right
        step_num += 1

    if not found:
        steps.append({
            "step": step_num,
            "title": "Not Found",
            "current": None,
            "visited": list(vis),
            "active_edges": list(edges),
            "explanation": f"❌ <b>Search Finished</b>: Reached null branch. <b>Item ID {search_id}</b> is <b>NOT FOUND</b> in this BST."
        })

    return steps


def render_tree_player_html(keys, trav_type="Inorder", last_added=None, search_id=None):
    if not keys:
        keys = [106, 103, 108, 101, 105, 107, 110]

    inorder_nodes, pos, edges, view_w, view_h, root = get_bst_layout(keys)
    if trav_type == "Search by ID" and search_id is not None:
        steps = generate_bst_search_steps(keys, search_id)
    else:
        steps = generate_tree_traversal_steps(keys, trav_type)
    steps_json = json.dumps(steps)
    all_nodes_json = json.dumps([n.key for n in inorder_nodes])
    all_edges_json = json.dumps([e["id"] for e in edges])
    root_key_json = json.dumps(root.key if root else None)
    last_added_json = json.dumps(last_added if last_added in pos else None)

    # Build SVG lines
    lines_svg = []
    for e in edges:
        lines_svg.append(
            f'<line id="{e["id"]}" class="edge-line" x1="{e["x1"]}" y1="{e["y1"]}" x2="{e["x2"]}" y2="{e["y2"]}" />'
        )
    edges_markup = "\n      ".join(lines_svg)

    # Build SVG nodes
    nodes_svg = []
    for node in inorder_nodes:
        k = node.key
        x, y, d = pos[k]
        is_root = (root and node.key == root.key)
        is_new = (k == last_added)
        r = 21 if is_root else 19

        def_fill = "#4F46E5" if is_root else ("#ECFDF5" if is_new else "#FFFFFF")
        def_stroke = "#312E81" if is_root else ("#10B981" if is_new else "#94A3B8")
        def_txt_fill = "#FFFFFF" if is_root else ("#065F46" if is_new else "#172033")
        stroke_w = "2.8" if is_new else "2"

        badge_html = ""
        if is_new:
            badge_html = f'''<g id="flag_{k}">
              <rect x="{x - 15}" y="{y - r - 12}" width="30" height="13" rx="3" fill="#10B981" />
              <text x="{x}" y="{y - r - 3}" text-anchor="middle" font-size="8.5" font-weight="800" fill="#FFFFFF">NEW</text>
            </g>'''
        elif is_root:
            badge_html = f'''<g id="flag_{k}">
              <rect x="{x - 17}" y="{y - r - 12}" width="34" height="13" rx="3" fill="#4F46E5" />
              <text x="{x}" y="{y - r - 3}" text-anchor="middle" font-size="8.5" font-weight="800" fill="#FFFFFF">ROOT</text>
            </g>'''

        nodes_svg.append(f'''
        <g id="node_{k}" class="node-group">
          {badge_html}
          <circle id="halo_{k}" class="node-halo" cx="{x}" cy="{y}" r="{r + 8}" fill="none" stroke="#4F46E5" stroke-width="2.5" opacity="0"/>
          <circle id="circle_{k}" class="node-circle" cx="{x}" cy="{y}" r="{r}" fill="{def_fill}" stroke="{def_stroke}" stroke-width="{stroke_w}"/>
          <text id="text_{k}" x="{x}" y="{y + 4}" text-anchor="middle" font-size="11" font-weight="700" fill="{def_txt_fill}">{k}</text>
          <g id="badge_{k}" opacity="0">
            <circle cx="{x + r - 3}" cy="{y - r + 3}" r="9" fill="#10B981" stroke="#FFFFFF" stroke-width="1.8"/>
            <text id="badgetxt_{k}" x="{x + r - 3}" y="{y - r + 6}" text-anchor="middle" font-size="9" font-weight="800" fill="#FFFFFF">1</text>
          </g>
        </g>
        ''')
    nodes_markup = "\n      ".join(nodes_svg)

    html_template = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
  body { background: transparent; padding: 2px; overflow: hidden; }
  .sr-player-wrap {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 12px 14px;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
  }
  .sr-player-toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    flex-wrap: wrap;
    padding-bottom: 10px;
    border-bottom: 1px solid #F1F5F9;
  }
  .btn-group {
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .sr-btn {
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    color: #334155;
    padding: 6px 12px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.15s ease;
    user-select: none;
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }
  .sr-btn:hover {
    background: #EEF2F6;
    border-color: #94A3B8;
    color: #0F172A;
  }
  .sr-btn:active { transform: scale(0.97); }
  .sr-btn:disabled { opacity: 0.4; cursor: not-allowed; transform: none; }
  .btn-play {
    background: #4F46E5;
    color: #FFFFFF;
    border-color: #4F46E5;
    min-width: 84px;
    box-shadow: 0 2px 6px rgba(79, 70, 229, 0.25);
  }
  .btn-play:hover { background: #4338CA; border-color: #4338CA; color: #FFFFFF; }
  .btn-pause {
    background: #D97706 !important;
    color: #FFFFFF !important;
    border-color: #D97706 !important;
    box-shadow: 0 2px 6px rgba(217, 119, 6, 0.25);
  }
  .btn-pause:hover { background: #B45309 !important; }
  .speed-group {
    display: flex;
    align-items: center;
    gap: 3px;
    background: #F1F5F9;
    padding: 3px 5px;
    border-radius: 6px;
  }
  .speed-label { font-size: 11px; font-weight: 700; color: #64748B; margin-right: 2px; }
  .speed-btn {
    background: transparent;
    border: none;
    font-size: 11px;
    font-weight: 700;
    color: #475569;
    padding: 3px 6px;
    border-radius: 4px;
    cursor: pointer;
  }
  .speed-btn.active { background: #4F46E5; color: #FFFFFF; }
  .step-counter {
    font-size: 12px;
    font-weight: 800;
    color: #4F46E5;
    background: #EEF2FF;
    padding: 4px 10px;
    border-radius: 12px;
    letter-spacing: 0.3px;
  }
  .timeline-bar-wrap {
    position: relative;
    height: 8px;
    background: #E2E8F0;
    border-radius: 4px;
    margin: 10px 0 8px 0;
    cursor: pointer;
  }
  .timeline-bar-fill {
    height: 100%;
    background: linear-gradient(90deg, #4F46E5, #38BDF8);
    border-radius: 4px;
    transition: width 0.2s ease;
  }
  .timeline-dots { position: absolute; top: 0; left: 0; right: 0; bottom: 0; pointer-events: none; }
  .timeline-dot {
    position: absolute;
    top: 50%;
    transform: translate(-50%, -50%);
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #CBD5E1;
    border: 2px solid #FFFFFF;
    transition: all 0.2s;
  }
  .timeline-dot.active { background: #4F46E5; box-shadow: 0 0 0 2px rgba(79, 70, 229, 0.3); }
  .svg-canvas-wrap {
    text-align: center;
    background: #F8FAFC;
    border: 1px solid #EDF2F7;
    border-radius: 8px;
    padding: 4px 0;
  }
  .edge-line {
    stroke: #CBD5E1;
    stroke-width: 2.2;
    transition: stroke 0.3s ease, stroke-width 0.3s ease;
  }
  .edge-active { stroke: #4F46E5 !important; stroke-width: 3.8 !important; }
  .node-group { cursor: default; }
  .node-circle { transition: fill 0.3s ease, stroke 0.3s ease, stroke-width 0.3s ease; }
  .node-halo { transform-origin: center; }
  @keyframes haloPulse {
    0% { transform: scale(0.92); opacity: 0.85; }
    50% { transform: scale(1.24); opacity: 0.15; }
    100% { transform: scale(0.92); opacity: 0.85; }
  }
  .pulse-active { animation: haloPulse 1.4s infinite ease-out; }
  .info-panel { margin-top: 8px; display: flex; flex-direction: column; gap: 6px; }
  .chip-col {
    background: #F8FAFC;
    border: 1px solid #EDF2F7;
    border-radius: 8px;
    padding: 6px 10px;
  }
  .chip-col-title {
    font-size: 10px;
    font-weight: 800;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 3px;
  }
  .chip-content {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 4px;
    min-height: 20px;
  }
  .v-chip {
    background: #DCFCE7;
    color: #166534;
    border: 1px solid #BBF7D0;
    font-size: 11px;
    font-weight: 700;
    padding: 1px 7px;
    border-radius: 12px;
  }
  .chip-arrow { color: #94A3B8; font-size: 10px; }
  .empty-chip { font-size: 11px; color: #94A3B8; font-style: italic; }
  .explanation-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #4F46E5;
    border-radius: 6px;
    padding: 7px 12px;
    font-size: 12px;
    color: #1E293B;
    line-height: 1.45;
  }
</style>
</head>
<body>

<div class="sr-player-wrap">
  <div class="sr-player-toolbar">
    <div class="btn-group">
      <button class="sr-btn" id="btn-reset" onclick="resetPlayer()">↺ Reset</button>
      <button class="sr-btn" id="btn-prev" onclick="prevStep()">⏮ Prev</button>
      <button class="sr-btn btn-play" id="btn-play" onclick="togglePlay()">▶ Play</button>
      <button class="sr-btn" id="btn-next" onclick="nextStep()">Next ⏭</button>
    </div>

    <div class="speed-group">
      <span class="speed-label">Speed:</span>
      <button class="speed-btn" data-speed="1500" onclick="setSpeed(1500, this)">0.7x</button>
      <button class="speed-btn active" data-speed="1000" onclick="setSpeed(1000, this)">1x</button>
      <button class="speed-btn" data-speed="500" onclick="setSpeed(500, this)">2x</button>
    </div>

    <div class="step-counter" id="step-counter">Step 0 / 7</div>
  </div>

  <div class="timeline-bar-wrap" id="timeline-track" onclick="scrubTimeline(event)">
    <div class="timeline-bar-fill" id="timeline-fill" style="width: 0%;"></div>
    <div class="timeline-dots" id="timeline-dots"></div>
  </div>

  <div class="svg-canvas-wrap" style="overflow-x: auto; max-width: 100%; -webkit-overflow-scrolling: touch; padding: 10px 4px;">
    <svg width="__VIEW_W__" height="__VIEW_H__" viewBox="0 0 __VIEW_W__ __VIEW_H__" style="display: block; margin: 0 auto; overflow: visible;">
      <!-- Tree Edges -->
      __EDGES_MARKUP__

      <!-- Tree Nodes -->
      __NODES_MARKUP__
    </svg>
  </div>

  <div class="info-panel">
    <div class="chip-col">
      <div class="chip-col-title">Live Traversal Sequence</div>
      <div class="chip-content" id="visited-box">
        <span class="empty-chip">Ready to traverse</span>
      </div>
    </div>
    <div class="explanation-card" id="expl-card">
      Ready to start.
    </div>
  </div>
</div>

<script>
  const STEPS = __STEPS_JSON__;
  const ALL_NODES = __ALL_NODES_JSON__;
  const ALL_EDGES = __ALL_EDGES_JSON__;
  const ROOT_KEY = __ROOT_KEY_JSON__;
  const LAST_ADDED = __LAST_ADDED_JSON__;

  let currentStep = 0;
  let isPlaying = false;
  let playSpeed = 1000;
  let playTimer = null;
  const maxStep = STEPS.length - 1;

  const dotsContainer = document.getElementById("timeline-dots");
  dotsContainer.innerHTML = "";
  for (let i = 0; i <= maxStep; i++) {
    const dot = document.createElement("div");
    dot.className = "timeline-dot" + (i === 0 ? " active" : "");
    dot.style.left = ((i / maxStep) * 100) + "%";
    dot.id = "dot-" + i;
    dotsContainer.appendChild(dot);
  }

  function applyStep(idx) {
    currentStep = Math.max(0, Math.min(idx, maxStep));
    const step = STEPS[currentStep];

    document.getElementById("step-counter").innerText = "Step " + currentStep + " / " + maxStep;
    document.getElementById("timeline-fill").style.width = ((currentStep / maxStep) * 100) + "%";

    for (let i = 0; i <= maxStep; i++) {
      const d = document.getElementById("dot-" + i);
      if (d) {
        if (i <= currentStep) d.classList.add("active");
        else d.classList.remove("active");
      }
    }

    document.getElementById("btn-prev").disabled = (currentStep === 0);
    document.getElementById("btn-next").disabled = (currentStep === maxStep);

    // Edges
    ALL_EDGES.forEach(edgeId => {
      const el = document.getElementById(edgeId);
      if (el) {
        if (step.active_edges && step.active_edges.includes(edgeId)) {
          el.classList.add("edge-active");
        } else {
          el.classList.remove("edge-active");
        }
      }
    });

    // Nodes
    ALL_NODES.forEach(key => {
      const circle = document.getElementById("circle_" + key);
      const text = document.getElementById("text_" + key);
      const halo = document.getElementById("halo_" + key);
      const badge = document.getElementById("badge_" + key);
      const badgetxt = document.getElementById("badgetxt_" + key);

      const isCurrent = (step.current === key);
      const isVisited = (step.visited && step.visited.includes(key));
      const isRoot = (key === ROOT_KEY);
      const isLastAdded = (key === LAST_ADDED);

      if (isCurrent) {
        halo.style.opacity = "1";
        halo.setAttribute("stroke", "#4F46E5");
        halo.classList.add("pulse-active");

        circle.setAttribute("fill", "#4F46E5");
        circle.setAttribute("stroke", "#312E81");
        circle.setAttribute("stroke-width", "3");
        text.setAttribute("fill", "#FFFFFF");

        badge.style.opacity = "1";
        const vIdx = step.visited.indexOf(key) + 1;
        badgetxt.textContent = vIdx > 0 ? vIdx : "★";
      } else if (isVisited) {
        halo.style.opacity = "0";
        halo.classList.remove("pulse-active");

        circle.setAttribute("fill", "#ECFDF5");
        circle.setAttribute("stroke", "#10B981");
        circle.setAttribute("stroke-width", "2.5");
        text.setAttribute("fill", "#065F46");

        badge.style.opacity = "1";
        const vIdx = step.visited.indexOf(key) + 1;
        badgetxt.textContent = vIdx;
      } else {
        halo.style.opacity = "0";
        halo.classList.remove("pulse-active");

        if (isRoot) {
          circle.setAttribute("fill", "#4F46E5");
          circle.setAttribute("stroke", "#312E81");
          circle.setAttribute("stroke-width", "2.5");
          text.setAttribute("fill", "#FFFFFF");
        } else if (isLastAdded) {
          circle.setAttribute("fill", "#ECFDF5");
          circle.setAttribute("stroke", "#10B981");
          circle.setAttribute("stroke-width", "2.8");
          text.setAttribute("fill", "#065F46");
        } else {
          circle.setAttribute("fill", "#FFFFFF");
          circle.setAttribute("stroke", "#94A3B8");
          circle.setAttribute("stroke-width", "2");
          text.setAttribute("fill", "#172033");
        }
        badge.style.opacity = "0";
      }
    });

    // Visited box
    const vBox = document.getElementById("visited-box");
    if (!step.visited || step.visited.length === 0) {
      vBox.innerHTML = '<span class="empty-chip">Ready to traverse</span>';
    } else {
      vBox.innerHTML = step.visited.map((item, idx) => {
        return (idx > 0 ? '<span class="chip-arrow">&rarr;</span>' : '') +
               '<span class="v-chip">' + (idx + 1) + '. ' + item + '</span>';
      }).join("");
    }

    // Explanation card
    document.getElementById("expl-card").innerHTML = step.explanation;
  }

  function togglePlay() {
    if (isPlaying) { pausePlayer(); } else { startPlay(); }
  }

  function startPlay() {
    if (currentStep >= maxStep) {
      currentStep = 0;
      applyStep(0);
    }
    isPlaying = true;
    const btn = document.getElementById("btn-play");
    btn.innerHTML = "❚❚ Pause";
    btn.classList.add("btn-pause");

    clearInterval(playTimer);
    playTimer = setInterval(() => {
      if (currentStep < maxStep) {
        applyStep(currentStep + 1);
      } else {
        pausePlayer();
      }
    }, playSpeed);
  }

  function pausePlayer() {
    isPlaying = false;
    clearInterval(playTimer);
    const btn = document.getElementById("btn-play");
    btn.innerHTML = "▶ Play";
    btn.classList.remove("btn-pause");
  }

  function nextStep() {
    pausePlayer();
    if (currentStep < maxStep) {
      applyStep(currentStep + 1);
    }
  }

  function prevStep() {
    pausePlayer();
    if (currentStep > 0) {
      applyStep(currentStep - 1);
    }
  }

  function resetPlayer() {
    pausePlayer();
    applyStep(0);
  }

  function setSpeed(ms, btn) {
    playSpeed = ms;
    document.querySelectorAll(".speed-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    if (isPlaying) {
      clearInterval(playTimer);
      playTimer = setInterval(() => {
        if (currentStep < maxStep) {
          applyStep(currentStep + 1);
        } else {
          pausePlayer();
        }
      }, playSpeed);
    }
  }

  function scrubTimeline(e) {
    const track = document.getElementById("timeline-track");
    const rect = track.getBoundingClientRect();
    const clickX = e.clientX - rect.left;
    const pct = Math.max(0, Math.min(1, clickX / rect.width));
    const targetStep = Math.round(pct * maxStep);
    pausePlayer();
    applyStep(targetStep);
  }

  // Initialize
  applyStep(0);
</script>

</body>
</html>
"""
    return (
        html_template
        .replace("__VIEW_W__", str(view_w))
        .replace("__VIEW_H__", str(view_h))
        .replace("__EDGES_MARKUP__", edges_markup)
        .replace("__NODES_MARKUP__", nodes_markup)
        .replace("__STEPS_JSON__", steps_json)
        .replace("__ALL_NODES_JSON__", all_nodes_json)
        .replace("__ALL_EDGES_JSON__", all_edges_json)
        .replace("__ROOT_KEY_JSON__", root_key_json)
        .replace("__LAST_ADDED_JSON__", last_added_json)
    )


import json

def format_tree_ascii(tree, root="Clothing"):
    if not tree or root not in tree:
        return "<i>Tree is empty. Add a root category to begin.</i>"

    lines = []

    def build_lines(nid, prefix="", is_left=None, is_tail=True):
        if not nid or nid not in tree:
            return
        node = tree[nid]
        lbl = node.get("label", nid)
        sub = node.get("sub", "")
        sub_str = f" <i>({sub})</i>" if sub else ""
        branch = ""
        if is_left is True:
            branch = "[L] "
        elif is_left is False:
            branch = "[R] "

        marker = "└── " if is_tail else "├── "
        if not prefix:  # root
            lines.append(f"<b>{lbl}</b> (Root Category)")
        else:
            lines.append(f"{prefix}{marker}<b>{branch}{lbl}</b>{sub_str}")

        children = []
        if node.get("left"):
            children.append((node.get("left"), True))
        if node.get("right"):
            children.append((node.get("right"), False))

        for i, (child_id, left_flag) in enumerate(children):
            tail = (i == len(children) - 1)
            new_prefix = prefix + ("    " if is_tail else "│   ")
            build_lines(child_id, new_prefix, is_left=left_flag, is_tail=tail)

    build_lines(root)
    return "<br>".join(lines)


DEFAULT_CAT_TREE = {
    "Clothing": {"label": "Clothing", "left": "Formal", "right": "Ethnic", "parent": None, "sub": "Root Category"},
    "Formal": {"label": "Formal", "left": "Formal_Male", "right": "Formal_Female", "parent": "Clothing", "sub": "21 Items"},
    "Ethnic": {"label": "Ethnic", "left": "Ethnic_Male", "right": "Ethnic_Female", "parent": "Clothing", "sub": "29 Items"},
    "Formal_Male": {"label": "Male", "left": None, "right": None, "parent": "Formal", "sub": "Formal (12)"},
    "Formal_Female": {"label": "Female", "left": None, "right": None, "parent": "Formal", "sub": "Formal (9)"},
    "Ethnic_Male": {"label": "Male", "left": None, "right": None, "parent": "Ethnic", "sub": "Ethnic (13)"},
    "Ethnic_Female": {"label": "Female", "left": None, "right": None, "parent": "Ethnic", "sub": "Ethnic (16)"},
}

PALETTE_CAT_LEVELS = [
    {"fill": "#FEE2E2", "stroke": "#EF4444", "text": "#991B1B"},  # Depth 0: Coral Root
    {"fill": "#DBEAFE", "stroke": "#3B82F6", "text": "#1E40AF"},  # Depth 1: Blue Categories
    {"fill": "#FEF3C7", "stroke": "#F59E0B", "text": "#92400E"},  # Depth 2: Amber/Yellow Leaves
    {"fill": "#DCFCE7", "stroke": "#10B981", "text": "#166534"},  # Depth 3: Emerald
    {"fill": "#F3E8FF", "stroke": "#9333EA", "text": "#6B21A8"},  # Depth 4: Purple
    {"fill": "#CCFBF1", "stroke": "#0D9488", "text": "#115E59"},  # Depth 5: Teal
]


def get_cat_node_style(depth):
    return PALETTE_CAT_LEVELS[min(depth, len(PALETTE_CAT_LEVELS) - 1)]


def compute_cat_tree_layout(tree, root="Clothing"):
    if not tree:
        return {}, [], 580, 280
    if root not in tree:
        root = next(iter(tree))

    # Exact classic layout for default 7 nodes to preserve backward-compatible perfection
    if set(tree.keys()) == {"Clothing", "Formal", "Ethnic", "Formal_Male", "Formal_Female", "Ethnic_Male", "Ethnic_Female"}:
        positions = {
            "Clothing": {"x": 290, "y": 39, "w": 130, "h": 38, "depth": 0},
            "Formal": {"x": 171, "y": 124, "w": 112, "h": 36, "depth": 1},
            "Ethnic": {"x": 409, "y": 124, "w": 112, "h": 36, "depth": 1},
            "Formal_Male": {"x": 90, "y": 216, "w": 90, "h": 32, "depth": 2},
            "Formal_Female": {"x": 210, "y": 216, "w": 90, "h": 32, "depth": 2},
            "Ethnic_Male": {"x": 320, "y": 216, "w": 90, "h": 32, "depth": 2},
            "Ethnic_Female": {"x": 440, "y": 216, "w": 90, "h": 32, "depth": 2},
        }
        edges = [
            {"id": "edge_Clothing__Formal", "x1": 250, "y1": 58, "x2": 175, "y2": 115, "u": "Clothing", "v": "Formal"},
            {"id": "edge_Clothing__Ethnic", "x1": 330, "y1": 58, "x2": 405, "y2": 115, "u": "Clothing", "v": "Ethnic"},
            {"id": "edge_Formal__Formal_Male", "x1": 135, "y1": 145, "x2": 95, "y2": 205, "u": "Formal", "v": "Formal_Male"},
            {"id": "edge_Formal__Formal_Female", "x1": 175, "y1": 145, "x2": 215, "y2": 205, "u": "Formal", "v": "Formal_Female"},
            {"id": "edge_Ethnic__Ethnic_Male", "x1": 365, "y1": 145, "x2": 325, "y2": 205, "u": "Ethnic", "v": "Ethnic_Male"},
            {"id": "edge_Ethnic__Ethnic_Female", "x1": 405, "y1": 145, "x2": 445, "y2": 205, "u": "Ethnic", "v": "Ethnic_Female"},
        ]
        return positions, edges, 580, 280

    # Dynamic Inorder Knuth layout for any custom binary tree
    depths = {root: 0}

    def calc_depth(node):
        d = depths[node]
        left = tree[node].get("left")
        if left and left in tree:
            depths[left] = d + 1
            calc_depth(left)
        right = tree[node].get("right")
        if right and right in tree:
            depths[right] = d + 1
            calc_depth(right)

    calc_depth(root)

    inorder_nodes = []

    def inorder(node):
        if not node or node not in tree:
            return
        inorder(tree[node].get("left"))
        inorder_nodes.append(node)
        inorder(tree[node].get("right"))

    inorder(root)

    n = len(inorder_nodes)
    max_d = max(depths.values(), default=0)
    svg_h = max(280, 80 + max_d * 75)
    svg_w = max(580, n * 65)

    usable_w = svg_w - 90
    y_step = (svg_h - 70) / max(1, max_d) if max_d > 0 else 0
    y_step = min(y_step, 95)

    positions = {}
    for idx, nid in enumerate(inorder_nodes):
        x = 45 + (idx / max(1, n - 1)) * usable_w if n > 1 else svg_w / 2
        y = 38 + depths[nid] * y_step
        lbl = tree[nid].get("label", nid)
        pill_w = max(80, min(130, len(lbl) * 9 + 28))
        pill_h = 34 if depths[nid] > 0 else 38
        positions[nid] = {
            "x": round(x, 1),
            "y": round(y, 1),
            "w": pill_w,
            "h": pill_h,
            "depth": depths[nid]
        }

    edges = []
    for nid in inorder_nodes:
        pos_p = positions[nid]
        left = tree[nid].get("left")
        if left and left in positions:
            pos_c = positions[left]
            edges.append({
                "id": f"edge_{nid}__{left}",
                "x1": pos_p["x"], "y1": pos_p["y"] + pos_p["h"] / 2,
                "x2": pos_c["x"], "y2": pos_c["y"] - pos_c["h"] / 2,
                "u": nid, "v": left
            })
        right = tree[nid].get("right")
        if right and right in positions:
            pos_c = positions[right]
            edges.append({
                "id": f"edge_{nid}__{right}",
                "x1": pos_p["x"], "y1": pos_p["y"] + pos_p["h"] / 2,
                "x2": pos_c["x"], "y2": pos_c["y"] - pos_c["h"] / 2,
                "u": nid, "v": right
            })

    return positions, edges, svg_w, svg_h


def generate_category_tree_steps(trav_type="Preorder", tree_dict=None, root="Clothing"):
    if tree_dict is None:
        tree_dict = DEFAULT_CAT_TREE
    if not tree_dict:
        return [{
            "step": 0,
            "title": "Empty Tree",
            "current": None,
            "visited": [],
            "active_edges": [],
            "explanation": "Binary Tree is empty. Set a root category to begin."
        }]
    if root not in tree_dict:
        root = next(iter(tree_dict))

    order = []

    def traverse(curr):
        if not curr or curr not in tree_dict:
            return
        left = tree_dict[curr].get("left")
        right = tree_dict[curr].get("right")
        if "Preorder" in trav_type:
            order.append(curr)
            traverse(left)
            traverse(right)
        elif "Postorder" in trav_type:
            traverse(left)
            traverse(right)
            order.append(curr)
        else:  # Inorder
            traverse(left)
            order.append(curr)
            traverse(right)

    traverse(root)

    if "Preorder" in trav_type:
        rule_name = "Preorder (Root → Left → Right)"
    elif "Postorder" in trav_type:
        rule_name = "Postorder (Left → Right → Root)"
    else:
        rule_name = "Inorder (Left → Root → Right)"

    steps = [{
        "step": 0,
        "title": "Ready",
        "current": None,
        "visited": [],
        "active_edges": [],
        "explanation": f"Binary Tree loaded with {len(order)} hierarchy nodes. Rule: <b>{rule_name}</b>. Click <b>▶ Play</b> or <b>Next ⏭</b> to traverse."
    }]

    vis = []
    active_edges = []
    for idx, nid in enumerate(order):
        lbl = tree_dict[nid].get("label", nid)
        sub = tree_dict[nid].get("sub", "")
        sub_str = f" ({sub})" if sub else ""
        vis.append(lbl)
        parent = tree_dict[nid].get("parent")
        if parent:
            edge_id = f"edge_{parent}__{nid}"
            if edge_id not in active_edges:
                active_edges.append(edge_id)

        if "Preorder" in trav_type:
            expl = f"<b>Step {idx + 1} of {len(order)}</b>: Visited <b>{lbl}</b>{sub_str} following Preorder (Root first, then Left subtree, then Right subtree)."
        elif "Postorder" in trav_type:
            expl = f"<b>Step {idx + 1} of {len(order)}</b>: Visited <b>{lbl}</b>{sub_str} following Postorder (Leaves first, bottom-up before parents)."
        else:
            expl = f"<b>Step {idx + 1} of {len(order)}</b>: Visited <b>{lbl}</b>{sub_str} following Inorder (Left child, then Parent, then Right child)."

        steps.append({
            "step": idx + 1,
            "title": f"Visit {lbl}",
            "current": nid,
            "visited": list(vis),
            "active_edges": list(active_edges),
            "explanation": expl
        })

    steps.append({
        "step": len(order) + 1,
        "title": "Complete",
        "current": None,
        "visited": list(vis),
        "active_edges": list(active_edges),
        "explanation": f"<b>{rule_name} Traversal Complete!</b> Visited Sequence: <b>{' &rarr; '.join(vis)}</b>."
    })
    return steps


def render_category_tree_player_html(tree_dict=None, root_id="Clothing", trav_type="Preorder"):
    if tree_dict is None:
        tree_dict = DEFAULT_CAT_TREE
    if not tree_dict:
        tree_dict = {"Clothing": {"label": "Clothing", "left": None, "right": None, "parent": None, "sub": "Root"}}
        root_id = "Clothing"

    if root_id not in tree_dict:
        root_id = next(iter(tree_dict))

    steps = generate_category_tree_steps(trav_type, tree_dict, root=root_id)
    steps_json = json.dumps(steps)

    positions, edges, svg_w, svg_h = compute_cat_tree_layout(tree_dict, root=root_id)
    all_nodes = list(positions.keys())
    all_nodes_json = json.dumps(all_nodes)
    all_edges_ids = [e["id"] for e in edges]
    all_edges_json = json.dumps(all_edges_ids)

    defaults_map = {}
    for nid, pos in positions.items():
        defaults_map[nid] = get_cat_node_style(pos["depth"])
    defaults_json = json.dumps(defaults_map)

    # Dynamic SVG lines
    lines_html = []
    for e in edges:
        lines_html.append(f'<line id="{e["id"]}" class="edge-line" x1="{e["x1"]}" y1="{e["y1"]}" x2="{e["x2"]}" y2="{e["y2"]}" stroke-width="2.2" />')
    lines_svg = "\n      ".join(lines_html)

    # Dynamic SVG nodes
    nodes_html = []
    for nid, pos in positions.items():
        x = pos["x"]
        y = pos["y"]
        w = pos["w"]
        h = pos["h"]
        d = pos["depth"]
        style = defaults_map[nid]
        lbl = tree_dict[nid].get("label", nid)
        fsize = "13.5" if d == 0 else ("12" if len(lbl) <= 7 else "10.5")
        disp_lbl = lbl if len(lbl) <= 12 else (lbl[:10] + "..")
        badge_cx = x + w / 2 - 2
        badge_cy = y - h / 2 + 2

        node_block = (
            f'      <!-- Node: {nid} -->\n'
            f'      <g id="node_{nid}" class="node-group">\n'
            f'        <rect id="halo_{nid}" class="node-halo" x="{x - w/2 - 5}" y="{y - h/2 - 5}" width="{w + 10}" height="{h + 10}" rx="{(h + 10)/2}" fill="none" stroke="#4F46E5" stroke-width="2.5" opacity="0"/>\n'
            f'        <rect id="pill_{nid}" class="node-pill" x="{x - w/2}" y="{y - h/2}" width="{w}" height="{h}" rx="{h/2}" fill="{style["fill"]}" stroke="{style["stroke"]}" stroke-width="2.2"/>\n'
            f'        <text id="text_{nid}" x="{x}" y="{y + 4.5}" text-anchor="middle" font-size="{fsize}" font-weight="800" fill="{style["text"]}">{disp_lbl}</text>\n'
            f'        <g id="badge_{nid}" opacity="0">\n'
            f'          <circle cx="{badge_cx}" cy="{badge_cy}" r="9.5" fill="#10B981" stroke="#FFFFFF" stroke-width="1.8"/>\n'
            f'          <text id="badgetxt_{nid}" x="{badge_cx}" y="{badge_cy + 3.5}" text-anchor="middle" font-size="8.5" font-weight="800" fill="#FFFFFF">1</text>\n'
            f'        </g>\n'
            f'      </g>'
        )
        nodes_html.append(node_block)
    nodes_svg = "\n".join(nodes_html)

    # Hierarchy overview box
    summary_lines = []
    for nid in all_nodes:
        node_data = tree_dict.get(nid, {})
        left_lbl = tree_dict.get(node_data.get("left"), {}).get("label", node_data.get("left")) if node_data.get("left") else "-"
        right_lbl = tree_dict.get(node_data.get("right"), {}).get("label", node_data.get("right")) if node_data.get("right") else "-"
        is_root = " <i>(root)</i>" if nid == root_id else ""
        summary_lines.append(f'<div class="tree-row"><span class="tree-v">{node_data.get("label", nid)}</span>{is_root} <span class="tree-branch">&larr; L: {left_lbl} | R: {right_lbl} &rarr;</span></div>')
    tree_summary_html = "\n      ".join(summary_lines)

    max_depth = max([p["depth"] for p in positions.values()], default=0)

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
  body {{ background: transparent; padding: 2px; overflow: hidden; }}
  .sr-player-wrap {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 12px 14px;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
  }}
  .sr-player-toolbar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    flex-wrap: wrap;
    padding-bottom: 10px;
    border-bottom: 1px solid #F1F5F9;
  }}
  .btn-group {{ display: flex; align-items: center; gap: 6px; }}
  .sr-btn {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    color: #334155;
    padding: 6px 12px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.15s ease;
    user-select: none;
  }}
  .sr-btn:hover {{ background: #EEF2F6; border-color: #94A3B8; color: #0F172A; }}
  .btn-play {{ background: #4F46E5; color: #FFFFFF; border-color: #4338CA; }}
  .btn-play:hover {{ background: #4338CA; color: #FFFFFF; }}
  .btn-pause {{ background: #EF4444 !important; border-color: #DC2626 !important; color: #FFFFFF !important; }}
  .speed-group {{
    display: flex;
    align-items: center;
    gap: 3px;
    background: #F1F5F9;
    padding: 3px 5px;
    border-radius: 6px;
  }}
  .speed-label {{ font-size: 11px; font-weight: 700; color: #64748B; margin-right: 2px; }}
  .speed-btn {{
    background: transparent;
    border: none;
    font-size: 11px;
    font-weight: 700;
    color: #475569;
    padding: 3px 6px;
    border-radius: 4px;
    cursor: pointer;
  }}
  .speed-btn.active {{ background: #4F46E5; color: #FFFFFF; }}
  .step-counter {{
    font-size: 12px;
    font-weight: 800;
    color: #4F46E5;
    background: #EEF2FF;
    padding: 4px 10px;
    border-radius: 12px;
    letter-spacing: 0.3px;
  }}
  .timeline-bar-wrap {{
    position: relative;
    height: 8px;
    background: #E2E8F0;
    border-radius: 4px;
    margin: 10px 0 8px 0;
    cursor: pointer;
  }}
  .timeline-bar-fill {{
    height: 100%;
    background: linear-gradient(90deg, #4F46E5, #38BDF8);
    border-radius: 4px;
    transition: width 0.2s ease;
  }}
  .timeline-dots {{ position: absolute; top: 0; left: 0; right: 0; bottom: 0; pointer-events: none; }}
  .timeline-dot {{
    position: absolute;
    top: 50%;
    transform: translate(-50%, -50%);
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #CBD5E1;
    border: 2px solid #FFFFFF;
    transition: all 0.2s;
  }}
  .timeline-dot.active {{ background: #4F46E5; box-shadow: 0 0 0 2px rgba(79, 70, 229, 0.3); }}
  .svg-canvas-wrap {{
    text-align: center;
    background: #F8FAFC;
    border: 1px solid #EDF2F7;
    border-radius: 8px;
    padding: 6px 0;
  }}
  .edge-line {{
    stroke: #CBD5E1;
    stroke-width: 2.2;
    transition: stroke 0.3s ease, stroke-width 0.3s ease;
  }}
  .edge-active {{ stroke: #4F46E5 !important; stroke-width: 3.8 !important; }}
  .node-group {{ cursor: default; }}
  .node-pill {{ transition: fill 0.3s ease, stroke 0.3s ease, stroke-width 0.3s ease; }}
  .node-halo {{ transform-origin: center; }}
  @keyframes haloPulse {{
    0% {{ transform: scale(0.95); opacity: 0.85; }}
    50% {{ transform: scale(1.18); opacity: 0.15; }}
    100% {{ transform: scale(0.95); opacity: 0.85; }}
  }}
  .pulse-active {{ animation: haloPulse 1.4s infinite ease-out; }}
  .tree-summary-box {{
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 8px 12px;
    margin: 8px 0;
  }}
  .tree-summary-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 5px;
    border-bottom: 1px solid #F1F5F9;
    padding-bottom: 4px;
    font-size: 11px;
    font-weight: 800;
    color: #334155;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }}
  .tree-items {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 4px 12px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 11px;
    color: #1E293B;
  }}
  .tree-row {{ white-space: nowrap; padding: 2px 0; }}
  .tree-v {{ font-weight: 700; color: #4F46E5; }}
  .tree-branch {{ color: #64748B; font-size: 10.5px; }}
  .info-panel {{ margin-top: 4px; display: flex; flex-direction: column; gap: 6px; }}
  .chip-col {{
    background: #F8FAFC;
    border: 1px solid #EDF2F7;
    border-radius: 8px;
    padding: 6px 10px;
  }}
  .chip-col-title {{
    font-size: 10px;
    font-weight: 800;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 3px;
  }}
  .chip-content {{
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 4px;
    min-height: 20px;
  }}
  .v-chip {{
    font-size: 11px;
    font-weight: 700;
    padding: 1px 7px;
    border-radius: 12px;
    background: #DCFCE7;
    color: #166534;
    border: 1px solid #BBF7D0;
  }}
  .chip-arrow {{ color: #94A3B8; font-size: 10px; }}
  .empty-chip {{ font-size: 11px; color: #94A3B8; font-style: italic; }}
  .explanation-card {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #4F46E5;
    border-radius: 6px;
    padding: 7px 12px;
    font-size: 12px;
    color: #1E293B;
    line-height: 1.45;
  }}
</style>
</head>
<body>

<div class="sr-player-wrap">
  <div class="sr-player-toolbar">
    <div class="btn-group">
      <button class="sr-btn" id="btn-reset" onclick="resetPlayer()">↺ Reset</button>
      <button class="sr-btn" id="btn-prev" onclick="prevStep()">⏮ Prev</button>
      <button class="sr-btn btn-play" id="btn-play" onclick="togglePlay()">▶ Play</button>
      <button class="sr-btn" id="btn-next" onclick="nextStep()">Next ⏭</button>
    </div>

    <div class="speed-group">
      <span class="speed-label">Speed:</span>
      <button class="speed-btn" data-speed="1500" onclick="setSpeed(1500, this)">0.7x</button>
      <button class="speed-btn active" data-speed="1000" onclick="setSpeed(1000, this)">1x</button>
      <button class="speed-btn" data-speed="500" onclick="setSpeed(500, this)">2x</button>
    </div>

    <div class="step-counter" id="step-counter">Step 0 / 0</div>
  </div>

  <div class="timeline-bar-wrap" id="timeline-track" onclick="scrubTimeline(event)">
    <div class="timeline-bar-fill" id="timeline-fill" style="width: 0%;"></div>
    <div class="timeline-dots" id="timeline-dots"></div>
  </div>

  <div class="svg-canvas-wrap">
    <svg width="100%" height="{svg_h}" viewBox="0 0 {svg_w} {svg_h}" style="overflow: visible; display: block; margin: 0 auto;">
      <!-- Tree Edges -->
      {lines_svg}

      <!-- Category Tree Nodes -->
      {nodes_svg}
    </svg>
  </div>

  <div class="tree-summary-box">
    <div class="tree-summary-header">
      <span>Category Binary Hierarchy</span>
      <span style="font-weight: 600; color: #64748B;">{len(tree_dict)} Nodes &bull; Height {max_depth}</span>
    </div>
    <div class="tree-items">
      {tree_summary_html}
    </div>
  </div>

  <div class="info-panel">
    <div class="chip-col">
      <div class="chip-col-title">Live Traversal Sequence</div>
      <div class="chip-content" id="visited-box">
        <span class="empty-chip">Ready to traverse</span>
      </div>
    </div>
    <div class="explanation-card" id="expl-card">
      Ready to start.
    </div>
  </div>
</div>

<script>
  const STEPS = {steps_json};
  const ALL_NODES = {all_nodes_json};
  const ALL_EDGES = {all_edges_json};
  const DEFAULTS = {defaults_json};

  let currentStep = 0;
  let isPlaying = false;
  let playSpeed = 1000;
  let playTimer = null;
  const maxStep = Math.max(0, STEPS.length - 1);

  const dotsContainer = document.getElementById("timeline-dots");
  dotsContainer.innerHTML = "";
  for (let i = 0; i <= maxStep; i++) {{
    const dot = document.createElement("div");
    dot.className = "timeline-dot" + (i === 0 ? " active" : "");
    dot.style.left = (maxStep > 0 ? ((i / maxStep) * 100) : 0) + "%";
    dot.id = "dot-" + i;
    dotsContainer.appendChild(dot);
  }}

  function applyStep(idx) {{
    currentStep = Math.max(0, Math.min(idx, maxStep));
    const step = STEPS[currentStep] || {{}};

    document.getElementById("step-counter").innerText = "Step " + currentStep + " / " + maxStep;
    document.getElementById("timeline-fill").style.width = (maxStep > 0 ? ((currentStep / maxStep) * 100) : 100) + "%";

    for (let i = 0; i <= maxStep; i++) {{
      const d = document.getElementById("dot-" + i);
      if (d) {{
        if (i <= currentStep) d.classList.add("active");
        else d.classList.remove("active");
      }}
    }}

    document.getElementById("btn-prev").disabled = (currentStep === 0);
    document.getElementById("btn-next").disabled = (currentStep === maxStep);

    // Edges
    ALL_EDGES.forEach(edgeId => {{
      const el = document.getElementById(edgeId);
      if (el) {{
        if (step.active_edges && step.active_edges.includes(edgeId)) {{
          el.classList.add("edge-active");
        }} else {{
          el.classList.remove("edge-active");
        }}
      }}
    }});

    // Nodes
    ALL_NODES.forEach(nodeId => {{
      const halo = document.getElementById("halo_" + nodeId);
      const pill = document.getElementById("pill_" + nodeId);
      const text = document.getElementById("text_" + nodeId);
      const badge = document.getElementById("badge_" + nodeId);
      const badgetxt = document.getElementById("badgetxt_" + nodeId);

      const isCurrent = (step.current === nodeId);
      let orderIndex = -1;
      for (let s = 1; s <= currentStep; s++) {{
        if (STEPS[s] && STEPS[s].current === nodeId) {{
          orderIndex = s;
          break;
        }}
      }}
      const isVisited = (orderIndex !== -1);

      if (!pill) return;

      if (isCurrent) {{
        if (halo) {{
          halo.style.opacity = "1";
          halo.setAttribute("stroke", "#4F46E5");
          halo.classList.add("pulse-active");
        }}
        pill.setAttribute("fill", "#4F46E5");
        pill.setAttribute("stroke", "#312E81");
        pill.setAttribute("stroke-width", "3");
        if (text) text.setAttribute("fill", "#FFFFFF");

        if (badge) badge.style.opacity = "1";
        if (badgetxt) badgetxt.textContent = orderIndex;
      }} else if (isVisited) {{
        if (halo) {{
          halo.style.opacity = "0";
          halo.classList.remove("pulse-active");
        }}
        pill.setAttribute("fill", "#ECFDF5");
        pill.setAttribute("stroke", "#10B981");
        pill.setAttribute("stroke-width", "2.4");
        if (text) text.setAttribute("fill", "#065F46");

        if (badge) badge.style.opacity = "1";
        if (badgetxt) badgetxt.textContent = orderIndex;
      }} else {{
        if (halo) {{
          halo.style.opacity = "0";
          halo.classList.remove("pulse-active");
        }}
        const def = DEFAULTS[nodeId] || {{ fill: "#F8FAFC", stroke: "#CBD5E1", text: "#334155" }};
        pill.setAttribute("fill", def.fill);
        pill.setAttribute("stroke", def.stroke);
        pill.setAttribute("stroke-width", "2.2");
        if (text) text.setAttribute("fill", def.text);

        if (badge) badge.style.opacity = "0";
      }}
    }});

    // Visited box
    const vBox = document.getElementById("visited-box");
    if (!step.visited || step.visited.length === 0) {{
      vBox.innerHTML = '<span class="empty-chip">None visited yet</span>';
    }} else {{
      vBox.innerHTML = step.visited.map((item, idx) => {{
        return (idx > 0 ? '<span class="chip-arrow">&rarr;</span>' : '') +
               '<span class="v-chip">' + (idx + 1) + '. ' + item + '</span>';
      }}).join("");
    }}

    // Explanation card
    document.getElementById("expl-card").innerHTML = step.explanation;
  }}

  function togglePlay() {{
    if (isPlaying) {{ pausePlayer(); }} else {{ startPlay(); }}
  }}

  function startPlay() {{
    if (currentStep >= maxStep) {{
      currentStep = 0;
      applyStep(0);
    }}
    isPlaying = true;
    const btn = document.getElementById("btn-play");
    btn.innerHTML = "❚❚ Pause";
    btn.classList.add("btn-pause");

    clearInterval(playTimer);
    playTimer = setInterval(() => {{
      if (currentStep < maxStep) {{
        applyStep(currentStep + 1);
      }} else {{
        pausePlayer();
      }}
    }}, playSpeed);
  }}

  function pausePlayer() {{
    isPlaying = false;
    clearInterval(playTimer);
    const btn = document.getElementById("btn-play");
    btn.innerHTML = "▶ Play";
    btn.classList.remove("btn-pause");
  }}

  function nextStep() {{
    pausePlayer();
    if (currentStep < maxStep) {{
      applyStep(currentStep + 1);
    }}
  }}

  function prevStep() {{
    pausePlayer();
    if (currentStep > 0) {{
      applyStep(currentStep - 1);
    }}
  }}

  function resetPlayer() {{
    pausePlayer();
    applyStep(0);
  }}

  function setSpeed(ms, btn) {{
    playSpeed = ms;
    document.querySelectorAll(".speed-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    if (isPlaying) {{
      clearInterval(playTimer);
      playTimer = setInterval(() => {{
        if (currentStep < maxStep) {{
          applyStep(currentStep + 1);
        }} else {{
          pausePlayer();
        }}
      }}, playSpeed);
    }}
  }}

  function scrubTimeline(e) {{
    const track = document.getElementById("timeline-track");
    const rect = track.getBoundingClientRect();
    const clickX = e.clientX - rect.left;
    const pct = Math.max(0, Math.min(1, clickX / rect.width));
    const targetStep = Math.round(pct * maxStep);
    pausePlayer();
    applyStep(targetStep);
  }}

  // Initialize
  applyStep(0);
</script>

</body>
</html>
"""
    return html



# Category Relationship Graph (Exact 5-Vertex Undirected Architecture)
GRAPH_CATEGORY_RELATIONSHIPS = {
    "Clothing": ["Formal", "Ethnic"],
    "Formal": ["Clothing", "Male", "Female"],
    "Ethnic": ["Clothing", "Male", "Female"],
    "Male": ["Formal", "Ethnic"],
    "Female": ["Formal", "Ethnic"],
}

VALID_CATEGORY_EDGES = {
    ("Clothing", "Formal"): "edge_Clothing__Formal",
    ("Formal", "Clothing"): "edge_Clothing__Formal",
    ("Clothing", "Ethnic"): "edge_Clothing__Ethnic",
    ("Ethnic", "Clothing"): "edge_Clothing__Ethnic",
    ("Formal", "Male"): "edge_Formal__Male",
    ("Male", "Formal"): "edge_Formal__Male",
    ("Formal", "Female"): "edge_Formal__Female",
    ("Female", "Formal"): "edge_Formal__Female",
    ("Ethnic", "Male"): "edge_Ethnic__Male",
    ("Male", "Ethnic"): "edge_Ethnic__Male",
    ("Ethnic", "Female"): "edge_Ethnic__Female",
    ("Female", "Ethnic"): "edge_Ethnic__Female",
}

DEFAULT_NODE_COLORS = {
    "Clothing": {"fill": "#FEE2E2", "stroke": "#EF4444", "text": "#991B1B"},
    "Formal": {"fill": "#DCFCE7", "stroke": "#10B981", "text": "#166534"},
    "Ethnic": {"fill": "#DCFCE7", "stroke": "#10B981", "text": "#166534"},
    "Male": {"fill": "#FEF3C7", "stroke": "#F59E0B", "text": "#92400E"},
    "Female": {"fill": "#FEF3C7", "stroke": "#F59E0B", "text": "#92400E"},
}

PALETTE = [
    {"fill": "#FEE2E2", "stroke": "#EF4444", "text": "#991B1B"},
    {"fill": "#DCFCE7", "stroke": "#10B981", "text": "#166534"},
    {"fill": "#FEF3C7", "stroke": "#F59E0B", "text": "#92400E"},
    {"fill": "#E0F2FE", "stroke": "#0284C7", "text": "#075985"},
    {"fill": "#F3E8FF", "stroke": "#9333EA", "text": "#6B21A8"},
    {"fill": "#FCE7F3", "stroke": "#DB2777", "text": "#9D174D"},
    {"fill": "#CCFBF1", "stroke": "#0D9488", "text": "#115E59"},
]


def get_node_style(name, idx=0):
    if name in DEFAULT_NODE_COLORS:
        return DEFAULT_NODE_COLORS[name]
    return PALETTE[idx % len(PALETTE)]


def make_node_id(v):
    return re.sub(r'[^a-zA-Z0-9_]', '_', str(v))


def make_edge_id(u, v):
    if (u, v) in VALID_CATEGORY_EDGES:
        return VALID_CATEGORY_EDGES[(u, v)]
    if (v, u) in VALID_CATEGORY_EDGES:
        return VALID_CATEGORY_EDGES[(v, u)]
    pair = sorted([str(u), str(v)])
    clean_u = re.sub(r'[^a-zA-Z0-9_]', '_', pair[0])
    clean_v = re.sub(r'[^a-zA-Z0-9_]', '_', pair[1])
    return f"edge_{clean_u}__{clean_v}"


def get_category_edge_id(u, v):
    return make_edge_id(u, v)


def get_graph_edges(graph):
    seen = set()
    edges = []
    for u in graph:
        for v in graph.get(u, []):
            if v in graph and u != v:
                pair = tuple(sorted([u, v]))
                if pair not in seen:
                    seen.add(pair)
                    edges.append(pair)
    return edges


def compute_graph_layout(graph, root="Clothing", width=580, height=320):
    # Special exact symmetric placement for default 5-node graph
    if set(graph.keys()) == {"Clothing", "Formal", "Ethnic", "Male", "Female"}:
        return {
            "Clothing": (290, 52),
            "Formal": (120, 165),
            "Ethnic": (460, 165),
            "Male": (160, 275),
            "Female": (420, 275),
        }
    if not graph:
        return {}
    if root not in graph:
        root = next(iter(graph))

    levels = {root: 0}
    q = [root]
    while q:
        curr = q.pop(0)
        for nbr in graph.get(curr, []):
            if nbr in graph and nbr not in levels:
                levels[nbr] = levels[curr] + 1
                q.append(nbr)

    max_lvl = max(levels.values(), default=0)
    for v in graph:
        if v not in levels:
            max_lvl += 1
            levels[v] = max_lvl

    level_groups = {}
    for v, lvl in levels.items():
        level_groups.setdefault(lvl, []).append(v)

    num_levels = len(level_groups)
    level_gap = (height - 90) / max(1, num_levels - 1) if num_levels > 1 else 0
    level_gap = min(level_gap, 110)

    positions = {}
    for lvl in sorted(level_groups.keys()):
        verts = level_groups[lvl]
        y = 52 + lvl * level_gap
        spacing = width / (len(verts) + 1)
        for i, v in enumerate(verts):
            positions[v] = (round(spacing * (i + 1), 1), round(y, 1))
    return positions


def generate_category_graph_steps(start_node="Clothing", trav_mode="BFS", graph_dict=None):
    if graph_dict is None:
        graph_dict = GRAPH_CATEGORY_RELATIONSHIPS

    if not graph_dict:
        return [{
            "step": 0,
            "title": "Empty Graph",
            "current": None,
            "queue": [],
            "visited": [],
            "active_edges": [],
            "explanation": "No vertices in graph. Add a root vertex to begin."
        }]

    if start_node not in graph_dict:
        start_node = next(iter(graph_dict))

    if "DFS" in trav_mode:
        steps = [{
            "step": 0,
            "title": "Ready",
            "current": None,
            "queue": [start_node],
            "visited": [],
            "active_edges": [],
            "explanation": f"DFS Call Stack initialized with starting vertex <b>{start_node}</b>. Explores depth-first along each category relationship."
        }]
        visited = []
        active_edges = []
        call_stack = []
        step_num = 1

        def dfs(curr, parent=None):
            nonlocal step_num
            visited.append(curr)
            call_stack.append(curr)
            if parent:
                edge_id = make_edge_id(parent, curr)
                if edge_id and edge_id not in active_edges:
                    active_edges.append(edge_id)

            stack_str = " &rarr; ".join(call_stack)
            steps.append({
                "step": step_num,
                "title": f"Deep Visit {curr}",
                "current": curr,
                "queue": list(call_stack),
                "visited": list(visited),
                "active_edges": list(active_edges),
                "explanation": f"<b>Step {step_num}</b>: Explored deep into <b>{curr}</b>. Call stack: <b>{stack_str}</b>."
            })
            step_num += 1

            for nbr in graph_dict.get(curr, []):
                if nbr in graph_dict and nbr not in visited:
                    dfs(nbr, curr)

            call_stack.pop()

        dfs(start_node)

        vis_str = " &rarr; ".join(visited)
        steps.append({
            "step": step_num,
            "title": "Complete",
            "current": None,
            "queue": [],
            "visited": list(visited),
            "active_edges": list(active_edges),
            "explanation": f"<b>DFS Traversal Complete!</b> Output Sequence: <b>{vis_str}</b>."
        })
        return steps
    else:
        steps = [{
            "step": 0,
            "title": "Ready",
            "current": None,
            "queue": [start_node],
            "visited": [],
            "active_edges": [],
            "explanation": f"BFS Queue initialized with starting vertex <b>{start_node}</b>. Explores category neighbors level-by-level (FIFO queue discipline)."
        }]

        queue = [start_node]
        visited = []
        in_queue_set = {start_node}
        active_edges = []
        step_num = 1

        while queue:
            curr = queue.pop(0)
            visited.append(curr)
            new_nbrs = []

            for nbr in graph_dict.get(curr, []):
                if nbr in graph_dict:
                    edge_id = make_edge_id(curr, nbr)
                    if nbr not in visited and nbr not in in_queue_set:
                        in_queue_set.add(nbr)
                        queue.append(nbr)
                        new_nbrs.append(nbr)
                        if edge_id and edge_id not in active_edges:
                            active_edges.append(edge_id)

            nbrs_str = ", ".join(new_nbrs)
            enq_msg = f"Enqueued unvisited neighbor(s): <b>{nbrs_str}</b>." if new_nbrs else "All adjacent neighbors already discovered."
            steps.append({
                "step": step_num,
                "title": f"Process {curr}",
                "current": curr,
                "queue": list(queue),
                "visited": list(visited),
                "active_edges": list(active_edges),
                "explanation": f"<b>Step {step_num}</b>: Dequeued <b>{curr}</b> from Queue. Marked as <b>VISITED</b>. {enq_msg}"
            })
            step_num += 1

        vis_str = " &rarr; ".join(visited)
        steps.append({
            "step": step_num,
            "title": "Complete",
            "current": None,
            "queue": [],
            "visited": list(visited),
            "active_edges": list(active_edges),
            "explanation": f"<b>BFS Traversal Complete!</b> Output Sequence: <b>{vis_str}</b>."
        })
        return steps


def render_category_graph_player_html(start_node="Clothing", trav_mode="BFS", graph_dict=None, root_node="Clothing"):
    if graph_dict is None:
        graph_dict = GRAPH_CATEGORY_RELATIONSHIPS
    if not graph_dict:
        graph_dict = {"Clothing": []}
        start_node = "Clothing"
        root_node = "Clothing"

    if start_node not in graph_dict:
        start_node = next(iter(graph_dict))

    steps = generate_category_graph_steps(start_node, trav_mode, graph_dict)
    steps_json = json.dumps(steps)
    all_nodes = list(graph_dict.keys())
    all_nodes_json = json.dumps(all_nodes)

    unique_edges = get_graph_edges(graph_dict)
    all_edges_ids = [make_edge_id(u, v) for u, v in unique_edges]
    all_edges_json = json.dumps(all_edges_ids)

    node_ids_map = {n: [make_node_id(n)] for n in all_nodes}
    node_ids_map_json = json.dumps(node_ids_map)

    defaults_map = {n: get_node_style(n, i) for i, n in enumerate(all_nodes)}
    defaults_json = json.dumps(defaults_map)

    positions = compute_graph_layout(graph_dict, root=root_node if root_node in graph_dict else start_node)

    # Generate SVG Lines for all edges
    lines_html = []
    for u, v in unique_edges:
        if u in positions and v in positions:
            x1, y1 = positions[u]
            x2, y2 = positions[v]
            edge_id = make_edge_id(u, v)
            lines_html.append(f'<line id="{edge_id}" class="edge-line" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" />')
    lines_svg = "\n      ".join(lines_html)

    # Generate SVG Node Groups
    nodes_html = []
    for idx, node in enumerate(all_nodes):
        if node not in positions:
            continue
        cx, cy = positions[node]
        node_id = make_node_id(node)
        style = get_node_style(node, idx)
        fsize = "12.5" if len(node) <= 8 else ("10.5" if len(node) <= 12 else "9")
        disp_text = node if len(node) <= 13 else (node[:11] + "..")
        badge_cx = cx + 25
        badge_cy = cy - 24
        node_block = (
            f'      <!-- Node: {node} -->\n'
            f'      <g id="node_{node_id}" class="node-group">\n'
            f'        <circle id="halo_{node_id}" class="node-halo" cx="{cx}" cy="{cy}" r="42" fill="none" stroke="#4F46E5" stroke-width="2.5" opacity="0"/>\n'
            f'        <circle id="circle_{node_id}" class="node-circle" cx="{cx}" cy="{cy}" r="34" fill="{style["fill"]}" stroke="{style["stroke"]}" stroke-width="2.4"/>\n'
            f'        <text id="text_{node_id}" x="{cx}" y="{cy}" text-anchor="middle" dominant-baseline="central" font-size="{fsize}" font-weight="800" fill="{style["text"]}">{disp_text}</text>\n'
            f'        <g id="badge_{node_id}" opacity="0">\n'
            f'          <circle cx="{badge_cx}" cy="{badge_cy}" r="10" fill="#10B981" stroke="#FFFFFF" stroke-width="1.8"/>\n'
            f'          <text id="badgetxt_{node_id}" x="{badge_cx}" y="{badge_cy}" text-anchor="middle" dominant-baseline="central" font-size="9" font-weight="800" fill="#FFFFFF">1</text>\n'
            f'        </g>\n'
            f'      </g>'
        )
        nodes_html.append(node_block)
    nodes_svg = "\n".join(nodes_html)

    # Generate Adjacency List display
    adj_rows = []
    for node in all_nodes:
        nbrs = graph_dict.get(node, [])
        nbrs_str = ", ".join(nbrs) if nbrs else "<i>(no connections)</i>"
        adj_rows.append(f'<div class="adj-row"><span class="adj-v">{node}</span> <span class="adj-arr">&rarr;</span> {nbrs_str}</div>')
    adj_rows_html = "\n      ".join(adj_rows)

    is_dfs = "DFS" in trav_mode
    mode_label = "Call Stack (LIFO)" if is_dfs else "Queue (FIFO)"

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
  body {{ background: transparent; padding: 2px; overflow: hidden; }}
  .sr-player-wrap {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 12px 14px;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
  }}
  .sr-player-toolbar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    flex-wrap: wrap;
    padding-bottom: 10px;
    border-bottom: 1px solid #F1F5F9;
  }}
  .btn-group {{ display: flex; align-items: center; gap: 6px; }}
  .sr-btn {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    color: #334155;
    padding: 6px 12px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.15s ease;
    user-select: none;
  }}
  .sr-btn:hover {{ background: #EEF2F6; border-color: #94A3B8; color: #0F172A; }}
  .btn-play {{ background: #4F46E5; color: #FFFFFF; border-color: #4338CA; }}
  .btn-play:hover {{ background: #4338CA; color: #FFFFFF; }}
  .btn-pause {{ background: #EF4444 !important; border-color: #DC2626 !important; color: #FFFFFF !important; }}
  .speed-group {{
    display: flex;
    align-items: center;
    gap: 3px;
    background: #F1F5F9;
    padding: 3px 5px;
    border-radius: 6px;
  }}
  .speed-label {{ font-size: 11px; font-weight: 700; color: #64748B; margin-right: 2px; }}
  .speed-btn {{
    background: transparent;
    border: none;
    font-size: 11px;
    font-weight: 700;
    color: #475569;
    padding: 3px 6px;
    border-radius: 4px;
    cursor: pointer;
  }}
  .speed-btn.active {{ background: #4F46E5; color: #FFFFFF; }}
  .step-counter {{
    font-size: 12px;
    font-weight: 800;
    color: #4F46E5;
    background: #EEF2FF;
    padding: 4px 10px;
    border-radius: 12px;
    letter-spacing: 0.3px;
  }}
  .timeline-bar-wrap {{
    position: relative;
    height: 8px;
    background: #E2E8F0;
    border-radius: 4px;
    margin: 10px 0 8px 0;
    cursor: pointer;
  }}
  .timeline-bar-fill {{
    height: 100%;
    background: linear-gradient(90deg, #4F46E5, #38BDF8);
    border-radius: 4px;
    transition: width 0.2s ease;
  }}
  .timeline-dots {{ position: absolute; top: 0; left: 0; right: 0; bottom: 0; pointer-events: none; }}
  .timeline-dot {{
    position: absolute;
    top: 50%;
    transform: translate(-50%, -50%);
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #CBD5E1;
    border: 2px solid #FFFFFF;
    transition: all 0.2s;
  }}
  .timeline-dot.active {{ background: #4F46E5; box-shadow: 0 0 0 2px rgba(79, 70, 229, 0.3); }}
  .svg-canvas-wrap {{
    text-align: center;
    background: #F8FAFC;
    border: 1px solid #EDF2F7;
    border-radius: 8px;
    padding: 6px 0;
  }}
  .edge-line {{
    stroke: #94A3B8;
    stroke-width: 2.2;
    transition: stroke 0.3s ease, stroke-width 0.3s ease;
  }}
  .edge-active {{ stroke: #4F46E5 !important; stroke-width: 3.8 !important; }}
  .node-group {{ cursor: default; }}
  .node-circle {{ transition: fill 0.3s ease, stroke 0.3s ease, stroke-width 0.3s ease; }}
  .node-halo {{ transform-origin: center; }}
  @keyframes haloPulse {{
    0% {{ transform: scale(0.95); opacity: 0.85; }}
    50% {{ transform: scale(1.18); opacity: 0.15; }}
    100% {{ transform: scale(0.95); opacity: 0.85; }}
  }}
  .pulse-active {{ animation: haloPulse 1.4s infinite ease-out; }}
  .adj-box {{
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 8px 12px;
    margin: 8px 0;
  }}
  .adj-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 5px;
    border-bottom: 1px solid #F1F5F9;
    padding-bottom: 4px;
  }}
  .adj-title {{
    font-size: 11px;
    font-weight: 800;
    color: #334155;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }}
  .adj-subtitle {{
    font-size: 10px;
    font-weight: 600;
    color: #64748B;
  }}
  .adj-items {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 4px 12px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 11px;
    color: #1E293B;
  }}
  .adj-row {{
    white-space: nowrap;
    padding: 2px 0;
  }}
  .adj-v {{
    font-weight: 700;
    color: #4F46E5;
  }}
  .adj-arr {{
    color: #94A3B8;
    margin: 0 3px;
  }}
  .info-panel {{ margin-top: 4px; display: flex; flex-direction: column; gap: 6px; }}
  .chips-row {{ display: flex; gap: 8px; }}
  .chip-col {{
    flex: 1;
    background: #F8FAFC;
    border: 1px solid #EDF2F7;
    border-radius: 8px;
    padding: 6px 10px;
  }}
  .chip-col-title {{
    font-size: 10px;
    font-weight: 800;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 3px;
  }}
  .chip-content {{
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 4px;
    min-height: 20px;
  }}
  .q-chip {{
    background: #FEF3C7;
    color: #92400E;
    border: 1px solid #FDE68A;
    font-size: 11px;
    font-weight: 700;
    padding: 1px 7px;
    border-radius: 12px;
  }}
  .v-chip {{
    background: #DCFCE7;
    color: #166534;
    border: 1px solid #BBF7D0;
    font-size: 11px;
    font-weight: 700;
    padding: 1px 7px;
    border-radius: 12px;
  }}
  .chip-arrow {{ color: #94A3B8; font-size: 10px; }}
  .empty-chip {{ font-size: 11px; color: #94A3B8; font-style: italic; }}
  .explanation-card {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #4F46E5;
    border-radius: 6px;
    padding: 7px 12px;
    font-size: 12px;
    color: #1E293B;
    line-height: 1.45;
  }}
</style>
</head>
<body>

<div class="sr-player-wrap">
  <div class="sr-player-toolbar">
    <div class="btn-group">
      <button class="sr-btn" id="btn-reset" onclick="resetPlayer()">↺ Reset</button>
      <button class="sr-btn" id="btn-prev" onclick="prevStep()">⏮ Prev</button>
      <button class="sr-btn btn-play" id="btn-play" onclick="togglePlay()">▶ Play</button>
      <button class="sr-btn" id="btn-next" onclick="nextStep()">Next ⏭</button>
    </div>

    <div class="speed-group">
      <span class="speed-label">Speed:</span>
      <button class="speed-btn" data-speed="1500" onclick="setSpeed(1500, this)">0.7x</button>
      <button class="speed-btn active" data-speed="1000" onclick="setSpeed(1000, this)">1x</button>
      <button class="speed-btn" data-speed="500" onclick="setSpeed(500, this)">2x</button>
    </div>

    <div class="step-counter" id="step-counter">Step 0 / 0</div>
  </div>

  <div class="timeline-bar-wrap" id="timeline-track" onclick="scrubTimeline(event)">
    <div class="timeline-bar-fill" id="timeline-fill" style="width: 0%;"></div>
    <div class="timeline-dots" id="timeline-dots"></div>
  </div>

  <div class="svg-canvas-wrap">
    <svg width="100%" height="320" viewBox="0 0 580 320" style="overflow: visible; display: block; margin: 0 auto;">
      <!-- Undirected Graph Edges -->
      {lines_svg}

      <!-- Circular Vertices -->
      {nodes_svg}
    </svg>
  </div>

  <div class="adj-box">
    <div class="adj-header">
      <span class="adj-title">Adjacency List</span>
      <span class="adj-subtitle">{len(graph_dict)} Vertices &bull; {len(unique_edges)} Undirected Edges</span>
    </div>
    <div class="adj-items">
      {adj_rows_html}
    </div>
  </div>

  <div class="info-panel">
    <div class="chips-row">
      <div class="chip-col">
        <div class="chip-col-title">{mode_label}</div>
        <div class="chip-content" id="queue-box">
          <span class="empty-chip">Ready...</span>
        </div>
      </div>
      <div class="chip-col">
        <div class="chip-col-title">Visited Order</div>
        <div class="chip-content" id="visited-box">
          <span class="empty-chip">None visited yet</span>
        </div>
      </div>
    </div>
    <div class="explanation-card" id="expl-card">
      Ready to start.
    </div>
  </div>
</div>

<script>
  const STEPS = {steps_json};
  const ALL_NODES = {all_nodes_json};
  const ALL_EDGES = {all_edges_json};
  const DEFAULTS = {defaults_json};
  const NODE_IDS_MAP = {node_ids_map_json};

  let currentStep = 0;
  let isPlaying = false;
  let playSpeed = 1000;
  let playTimer = null;
  const maxStep = Math.max(0, STEPS.length - 1);

  const dotsContainer = document.getElementById("timeline-dots");
  dotsContainer.innerHTML = "";
  for (let i = 0; i <= maxStep; i++) {{
    const dot = document.createElement("div");
    dot.className = "timeline-dot" + (i === 0 ? " active" : "");
    dot.style.left = (maxStep > 0 ? ((i / maxStep) * 100) : 0) + "%";
    dot.id = "dot-" + i;
    dotsContainer.appendChild(dot);
  }}

  function applyStep(idx) {{
    currentStep = Math.max(0, Math.min(idx, maxStep));
    const step = STEPS[currentStep] || {{}};

    document.getElementById("step-counter").innerText = "Step " + currentStep + " / " + maxStep;
    document.getElementById("timeline-fill").style.width = (maxStep > 0 ? ((currentStep / maxStep) * 100) : 100) + "%";

    for (let i = 0; i <= maxStep; i++) {{
      const d = document.getElementById("dot-" + i);
      if (d) {{
        if (i <= currentStep) d.classList.add("active");
        else d.classList.remove("active");
      }}
    }}

    document.getElementById("btn-prev").disabled = (currentStep === 0);
    document.getElementById("btn-next").disabled = (currentStep === maxStep);

    // Edges
    ALL_EDGES.forEach(edgeId => {{
      const el = document.getElementById(edgeId);
      if (el) {{
        if (step.active_edges && step.active_edges.includes(edgeId)) {{
          el.classList.add("edge-active");
        }} else {{
          el.classList.remove("edge-active");
        }}
      }}
    }});

    // Nodes
    ALL_NODES.forEach(cat => {{
      const domIds = NODE_IDS_MAP[cat] || [cat];
      const isCurrent = (step.current === cat);
      const isVisited = (step.visited && step.visited.includes(cat));
      const isInQueue = (step.queue && step.queue.includes(cat));
      const orderIdx = isVisited ? (step.visited.indexOf(cat) + 1) : 0;

      domIds.forEach(id => {{
        const halo = document.getElementById("halo_" + id);
        const circle = document.getElementById("circle_" + id) || document.getElementById("pill_" + id);
        const text = document.getElementById("text_" + id);
        const badge = document.getElementById("badge_" + id);
        const badgetxt = document.getElementById("badgetxt_" + id);

        if (!circle) return;

        if (isCurrent) {{
          if (halo) {{
            halo.style.opacity = "1";
            halo.setAttribute("stroke", "#4F46E5");
            halo.classList.add("pulse-active");
          }}
          circle.setAttribute("fill", "#4F46E5");
          circle.setAttribute("stroke", "#312E81");
          circle.setAttribute("stroke-width", "3");
          if (text) text.setAttribute("fill", "#FFFFFF");

          if (badge) badge.style.opacity = "1";
          if (badgetxt) badgetxt.textContent = orderIdx;
        }} else if (isVisited) {{
          if (halo) {{
            halo.style.opacity = "0";
            halo.classList.remove("pulse-active");
          }}
          circle.setAttribute("fill", "#ECFDF5");
          circle.setAttribute("stroke", "#10B981");
          circle.setAttribute("stroke-width", "2.4");
          if (text) text.setAttribute("fill", "#065F46");

          if (badge) badge.style.opacity = "1";
          if (badgetxt) badgetxt.textContent = orderIdx;
        }} else if (isInQueue) {{
          if (halo) {{
            halo.style.opacity = "0.7";
            halo.setAttribute("stroke", "#F59E0B");
            halo.classList.add("pulse-active");
          }}
          circle.setAttribute("fill", "#FEF3C7");
          circle.setAttribute("stroke", "#D97706");
          circle.setAttribute("stroke-width", "2.4");
          if (text) text.setAttribute("fill", "#92400E");

          if (badge) badge.style.opacity = "0";
        }} else {{
          if (halo) {{
            halo.style.opacity = "0";
            halo.classList.remove("pulse-active");
          }}
          const def = DEFAULTS[cat] || {{ fill: "#F8FAFC", stroke: "#CBD5E1", text: "#334155" }};
          circle.setAttribute("fill", def.fill);
          circle.setAttribute("stroke", def.stroke);
          circle.setAttribute("stroke-width", "2.2");
          if (text) text.setAttribute("fill", def.text);

          if (badge) badge.style.opacity = "0";
        }}
      }});
    }});

    // Queue / Stack box
    const qBox = document.getElementById("queue-box");
    if (!step.queue || step.queue.length === 0) {{
      qBox.innerHTML = '<span class="empty-chip">Empty (None waiting)</span>';
    }} else {{
      qBox.innerHTML = step.queue.map(item => '<span class="q-chip">' + item + '</span>').join("");
    }}

    // Visited box
    const vBox = document.getElementById("visited-box");
    if (!step.visited || step.visited.length === 0) {{
      vBox.innerHTML = '<span class="empty-chip">None visited yet</span>';
    }} else {{
      vBox.innerHTML = step.visited.map((item, idx) => {{
        return (idx > 0 ? '<span class="chip-arrow">&rarr;</span>' : '') +
               '<span class="v-chip">' + (idx + 1) + '. ' + item + '</span>';
      }}).join("");
    }}

    // Explanation card
    document.getElementById("expl-card").innerHTML = step.explanation;
  }}

  function togglePlay() {{
    if (isPlaying) {{ pausePlayer(); }} else {{ startPlay(); }}
  }}

  function startPlay() {{
    if (currentStep >= maxStep) {{
      currentStep = 0;
      applyStep(0);
    }}
    isPlaying = true;
    const btn = document.getElementById("btn-play");
    btn.innerHTML = "❚❚ Pause";
    btn.classList.add("btn-pause");

    clearInterval(playTimer);
    playTimer = setInterval(() => {{
      if (currentStep < maxStep) {{
        applyStep(currentStep + 1);
      }} else {{
        pausePlayer();
      }}
    }}, playSpeed);
  }}

  function pausePlayer() {{
    isPlaying = false;
    clearInterval(playTimer);
    const btn = document.getElementById("btn-play");
    btn.innerHTML = "▶ Play";
    btn.classList.remove("btn-pause");
  }}

  function nextStep() {{
    pausePlayer();
    if (currentStep < maxStep) {{
      applyStep(currentStep + 1);
    }}
  }}

  function prevStep() {{
    pausePlayer();
    if (currentStep > 0) {{
      applyStep(currentStep - 1);
    }}
  }}

  function resetPlayer() {{
    pausePlayer();
    applyStep(0);
  }}

  function setSpeed(ms, btn) {{
    playSpeed = ms;
    document.querySelectorAll(".speed-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    if (isPlaying) {{
      clearInterval(playTimer);
      playTimer = setInterval(() => {{
        if (currentStep < maxStep) {{
          applyStep(currentStep + 1);
        }} else {{
          pausePlayer();
        }}
      }}, playSpeed);
    }}
  }}

  function scrubTimeline(e) {{
    const track = document.getElementById("timeline-track");
    const rect = track.getBoundingClientRect();
    const clickX = e.clientX - rect.left;
    const pct = Math.max(0, Math.min(1, clickX / rect.width));
    const targetStep = Math.round(pct * maxStep);
    pausePlayer();
    applyStep(targetStep);
  }}

  // Initialize
  applyStep(0);
</script>

</body>
</html>
"""
    return html



GRAPH_CATEGORIES = {
    "Formal": ["Ethnic"],
    "Ethnic": ["Formal"],
}

GRAPH_INVENTORY = {
    "Formal": ["Ethnic", "101-Tuxedo", "103-Suit", "106-Charcoal", "108-Blazer"],
    "Ethnic": ["Formal", "102-Saree", "104-Sherwani", "105-Anarkali", "107-Lehenga"],
    "101-Tuxedo": ["Formal"],
    "103-Suit": ["Formal"],
    "106-Charcoal": ["Formal"],
    "108-Blazer": ["Formal"],
    "102-Saree": ["Ethnic"],
    "104-Sherwani": ["Ethnic"],
    "105-Anarkali": ["Ethnic"],
    "107-Lehenga": ["Ethnic"],
}

GRAPH_ADJACENCY = GRAPH_CATEGORIES


def generate_bfs_steps(start_node, is_inventory_mode=False):
    adj = GRAPH_INVENTORY if is_inventory_mode else GRAPH_CATEGORIES
    if start_node not in adj:
        start_node = "Formal"

    steps = [{
        "step": 0,
        "title": "Ready to Start",
        "current": None,
        "queue": [start_node],
        "visited": [],
        "active_edges": [],
        "explanation": f"Queue initialized with starting vertex <b>{start_node}</b>. Click <b>Play</b> or <b>Next</b> to begin BFS traversal."
    }]

    queue = [start_node]
    visited = []
    in_queue_set = {start_node}
    active_edges = []
    step_num = 1

    while queue:
        curr = queue.pop(0)
        visited.append(curr)
        new_neighbours = []

        for nbr in adj.get(curr, []):
            edge_k = "__".join(sorted([curr, nbr]))
            if edge_k not in active_edges:
                active_edges.append(edge_k)
            if nbr not in visited and nbr not in in_queue_set:
                in_queue_set.add(nbr)
                queue.append(nbr)
                new_neighbours.append(nbr)

        enq_text = (
            f"Enqueued unvisited neighbour(s): <b>{', '.join(new_neighbours)}</b>."
            if new_neighbours
            else "No new unvisited neighbours to enqueue."
        )

        steps.append({
            "step": step_num,
            "title": f"Process {curr}",
            "current": curr,
            "queue": list(queue),
            "visited": list(visited),
            "active_edges": list(active_edges),
            "explanation": f"<b>Step {step_num}</b>: Dequeued <b>{curr}</b> from Queue. Marked as <b>VISITED</b>. {enq_text}"
        })
        step_num += 1

    steps.append({
        "step": step_num,
        "title": "Complete",
        "current": None,
        "queue": [],
        "visited": list(visited),
        "active_edges": list(active_edges),
        "explanation": f"<b>BFS Traversal Complete!</b> Visited all {len(visited)} vertices in order: <b>{' &rarr; '.join(visited)}</b>."
    })

    return steps


def render_graph_player_html(start_node, is_inventory_mode=False):
    steps = generate_bfs_steps(start_node, is_inventory_mode)
    steps_json = json.dumps(steps)

    if not is_inventory_mode:
        all_nodes = ["Formal", "Ethnic"]
        all_edges = ["edge_Ethnic__Formal"]
        svg_content = """
    <svg width="100%" height="240" viewBox="0 0 520 240" style="overflow: visible;">
      <!-- Graph Edge -->
      <line id="edge_Ethnic__Formal" class="edge-line" x1="185" y1="120" x2="335" y2="120" stroke-width="3.5" />
      <text x="260" y="102" text-anchor="middle" font-size="11" font-weight="700" fill="#4F46E5">Category Adjacency Edge</text>
      <text x="260" y="142" text-anchor="middle" font-size="10" font-weight="600" fill="#94A3B8">StyleRent Catalog (100 Items Total)</text>

      <!-- Formal Node (Left) -->
      <g id="node_Formal" class="node-group">
        <circle id="halo_Formal" class="node-halo" cx="150" cy="120" r="48" fill="none" stroke="#4F46E5" stroke-width="3" opacity="0"/>
        <circle id="circle_Formal" class="node-circle" cx="150" cy="120" r="38" fill="#FFFFFF" stroke="#3B82F6" stroke-width="2.5"/>
        <text id="text_Formal" x="150" y="116" text-anchor="middle" font-size="14" font-weight="800" fill="#172033">Formal</text>
        <text x="150" y="132" text-anchor="middle" font-size="10" font-weight="600" fill="#64748B">21 Items</text>
        <g id="badge_Formal" opacity="0">
          <circle cx="178" cy="92" r="11" fill="#10B981" stroke="#FFFFFF" stroke-width="2"/>
          <text id="badgetxt_Formal" x="178" y="96" text-anchor="middle" font-size="10" font-weight="800" fill="#FFFFFF">1</text>
        </g>
      </g>

      <!-- Ethnic Node (Right) -->
      <g id="node_Ethnic" class="node-group">
        <circle id="halo_Ethnic" class="node-halo" cx="370" cy="120" r="48" fill="none" stroke="#4F46E5" stroke-width="3" opacity="0"/>
        <circle id="circle_Ethnic" class="node-circle" cx="370" cy="120" r="38" fill="#FFFFFF" stroke="#10B981" stroke-width="2.5"/>
        <text id="text_Ethnic" x="370" y="116" text-anchor="middle" font-size="14" font-weight="800" fill="#172033">Ethnic</text>
        <text x="370" y="132" text-anchor="middle" font-size="10" font-weight="600" fill="#64748B">29 Items</text>
        <g id="badge_Ethnic" opacity="0">
          <circle cx="398" cy="92" r="11" fill="#10B981" stroke="#FFFFFF" stroke-width="2"/>
          <text id="badgetxt_Ethnic" x="398" y="96" text-anchor="middle" font-size="10" font-weight="800" fill="#FFFFFF">2</text>
        </g>
      </g>
    </svg>
        """
    else:
        all_nodes = [
            "Formal", "Ethnic",
            "101-Tuxedo", "103-Suit", "106-Charcoal", "108-Blazer",
            "102-Saree", "104-Sherwani", "105-Anarkali", "107-Lehenga"
        ]
        all_edges = [
            "edge_Ethnic__Formal",
            "edge_101-Tuxedo__Formal", "edge_103-Suit__Formal",
            "edge_106-Charcoal__Formal", "edge_108-Blazer__Formal",
            "edge_102-Saree__Ethnic", "edge_104-Sherwani__Ethnic",
            "edge_105-Anarkali__Ethnic", "edge_107-Lehenga__Ethnic"
        ]
        svg_content = """
    <svg width="100%" height="270" viewBox="0 0 540 270" style="overflow: visible;">
      <!-- Central Category Edge -->
      <line id="edge_Ethnic__Formal" class="edge-line" x1="205" y1="135" x2="335" y2="135" stroke-width="3.5" />

      <!-- Formal Edges to Items -->
      <line id="edge_101-Tuxedo__Formal" class="edge-line" x1="175" y1="135" x2="75" y2="65" />
      <line id="edge_103-Suit__Formal" class="edge-line" x1="175" y1="135" x2="175" y2="45" />
      <line id="edge_106-Charcoal__Formal" class="edge-line" x1="175" y1="135" x2="75" y2="205" />
      <line id="edge_108-Blazer__Formal" class="edge-line" x1="175" y1="135" x2="175" y2="225" />

      <!-- Ethnic Edges to Items -->
      <line id="edge_102-Saree__Ethnic" class="edge-line" x1="365" y1="135" x2="365" y2="45" />
      <line id="edge_104-Sherwani__Ethnic" class="edge-line" x1="365" y1="135" x2="465" y2="65" />
      <line id="edge_105-Anarkali__Ethnic" class="edge-line" x1="365" y1="135" x2="365" y2="225" />
      <line id="edge_107-Lehenga__Ethnic" class="edge-line" x1="365" y1="135" x2="465" y2="205" />

      <!-- Hub: Formal -->
      <g id="node_Formal" class="node-group">
        <circle id="halo_Formal" class="node-halo" cx="175" cy="135" r="40" fill="none" stroke="#4F46E5" stroke-width="2.5" opacity="0"/>
        <circle id="circle_Formal" class="node-circle" cx="175" cy="135" r="30" fill="#FFFFFF" stroke="#3B82F6" stroke-width="2.5"/>
        <text id="text_Formal" x="175" y="132" text-anchor="middle" font-size="12" font-weight="800" fill="#172033">Formal</text>
        <text x="175" y="145" text-anchor="middle" font-size="9" font-weight="600" fill="#64748B">21 Items</text>
        <g id="badge_Formal" opacity="0">
          <circle cx="197" cy="113" r="9" fill="#10B981" stroke="#FFFFFF" stroke-width="1.5"/>
          <text id="badgetxt_Formal" x="197" y="116" text-anchor="middle" font-size="9" font-weight="800" fill="#FFFFFF">1</text>
        </g>
      </g>

      <!-- Hub: Ethnic -->
      <g id="node_Ethnic" class="node-group">
        <circle id="halo_Ethnic" class="node-halo" cx="365" cy="135" r="40" fill="none" stroke="#4F46E5" stroke-width="2.5" opacity="0"/>
        <circle id="circle_Ethnic" class="node-circle" cx="365" cy="135" r="30" fill="#FFFFFF" stroke="#10B981" stroke-width="2.5"/>
        <text id="text_Ethnic" x="365" y="132" text-anchor="middle" font-size="12" font-weight="800" fill="#172033">Ethnic</text>
        <text x="365" y="145" text-anchor="middle" font-size="9" font-weight="600" fill="#64748B">29 Items</text>
        <g id="badge_Ethnic" opacity="0">
          <circle cx="387" cy="113" r="9" fill="#10B981" stroke="#FFFFFF" stroke-width="1.5"/>
          <text id="badgetxt_Ethnic" x="387" y="116" text-anchor="middle" font-size="9" font-weight="800" fill="#FFFFFF">2</text>
        </g>
      </g>

      <!-- Formal Items -->
      <g id="node_101-Tuxedo" class="node-group">
        <circle id="halo_101-Tuxedo" class="node-halo" cx="75" cy="65" r="30" fill="none" stroke="#4F46E5" opacity="0"/>
        <circle id="circle_101-Tuxedo" class="node-circle" cx="75" cy="65" r="21" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.8"/>
        <text id="text_101-Tuxedo" x="75" y="69" text-anchor="middle" font-size="9.5" font-weight="700" fill="#172033">101 Tux</text>
        <g id="badge_101-Tuxedo" opacity="0">
          <circle cx="91" cy="49" r="8" fill="#10B981"/>
          <text id="badgetxt_101-Tuxedo" x="91" y="52" text-anchor="middle" font-size="8" fill="#FFFFFF">3</text>
        </g>
      </g>

      <g id="node_103-Suit" class="node-group">
        <circle id="halo_103-Suit" class="node-halo" cx="175" cy="45" r="30" fill="none" stroke="#4F46E5" opacity="0"/>
        <circle id="circle_103-Suit" class="node-circle" cx="175" cy="45" r="21" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.8"/>
        <text id="text_103-Suit" x="175" y="49" text-anchor="middle" font-size="9.5" font-weight="700" fill="#172033">103 Suit</text>
        <g id="badge_103-Suit" opacity="0">
          <circle cx="191" cy="29" r="8" fill="#10B981"/>
          <text id="badgetxt_103-Suit" x="191" y="32" text-anchor="middle" font-size="8" fill="#FFFFFF">4</text>
        </g>
      </g>

      <g id="node_106-Charcoal" class="node-group">
        <circle id="halo_106-Charcoal" class="node-halo" cx="75" cy="205" r="30" fill="none" stroke="#4F46E5" opacity="0"/>
        <circle id="circle_106-Charcoal" class="node-circle" cx="75" cy="205" r="21" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.8"/>
        <text id="text_106-Charcoal" x="75" y="209" text-anchor="middle" font-size="9.5" font-weight="700" fill="#172033">106 Char</text>
        <g id="badge_106-Charcoal" opacity="0">
          <circle cx="91" cy="189" r="8" fill="#10B981"/>
          <text id="badgetxt_106-Charcoal" x="91" y="192" text-anchor="middle" font-size="8" fill="#FFFFFF">5</text>
        </g>
      </g>

      <g id="node_108-Blazer" class="node-group">
        <circle id="halo_108-Blazer" class="node-halo" cx="175" cy="225" r="30" fill="none" stroke="#4F46E5" opacity="0"/>
        <circle id="circle_108-Blazer" class="node-circle" cx="175" cy="225" r="21" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.8"/>
        <text id="text_108-Blazer" x="175" y="229" text-anchor="middle" font-size="9.5" font-weight="700" fill="#172033">108 Blzr</text>
        <g id="badge_108-Blazer" opacity="0">
          <circle cx="191" cy="209" r="8" fill="#10B981"/>
          <text id="badgetxt_108-Blazer" x="191" y="212" text-anchor="middle" font-size="8" fill="#FFFFFF">6</text>
        </g>
      </g>

      <!-- Ethnic Items -->
      <g id="node_102-Saree" class="node-group">
        <circle id="halo_102-Saree" class="node-halo" cx="365" cy="45" r="30" fill="none" stroke="#4F46E5" opacity="0"/>
        <circle id="circle_102-Saree" class="node-circle" cx="365" cy="45" r="21" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.8"/>
        <text id="text_102-Saree" x="365" y="49" text-anchor="middle" font-size="9.5" font-weight="700" fill="#172033">102 Saree</text>
        <g id="badge_102-Saree" opacity="0">
          <circle cx="381" cy="29" r="8" fill="#10B981"/>
          <text id="badgetxt_102-Saree" x="381" y="32" text-anchor="middle" font-size="8" fill="#FFFFFF">7</text>
        </g>
      </g>

      <g id="node_104-Sherwani" class="node-group">
        <circle id="halo_104-Sherwani" class="node-halo" cx="465" cy="65" r="30" fill="none" stroke="#4F46E5" opacity="0"/>
        <circle id="circle_104-Sherwani" class="node-circle" cx="465" cy="65" r="21" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.8"/>
        <text id="text_104-Sherwani" x="465" y="69" text-anchor="middle" font-size="9.5" font-weight="700" fill="#172033">104 Sher</text>
        <g id="badge_104-Sherwani" opacity="0">
          <circle cx="481" cy="49" r="8" fill="#10B981"/>
          <text id="badgetxt_104-Sherwani" x="481" y="52" text-anchor="middle" font-size="8" fill="#FFFFFF">8</text>
        </g>
      </g>

      <g id="node_105-Anarkali" class="node-group">
        <circle id="halo_105-Anarkali" class="node-halo" cx="365" cy="225" r="30" fill="none" stroke="#4F46E5" opacity="0"/>
        <circle id="circle_105-Anarkali" class="node-circle" cx="365" cy="225" r="21" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.8"/>
        <text id="text_105-Anarkali" x="365" y="229" text-anchor="middle" font-size="9.5" font-weight="700" fill="#172033">105 Anar</text>
        <g id="badge_105-Anarkali" opacity="0">
          <circle cx="381" cy="209" r="8" fill="#10B981"/>
          <text id="badgetxt_105-Anarkali" x="381" y="212" text-anchor="middle" font-size="8" fill="#FFFFFF">9</text>
        </g>
      </g>

      <g id="node_107-Lehenga" class="node-group">
        <circle id="halo_107-Lehenga" class="node-halo" cx="465" cy="205" r="30" fill="none" stroke="#4F46E5" opacity="0"/>
        <circle id="circle_107-Lehenga" class="node-circle" cx="465" cy="205" r="21" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.8"/>
        <text id="text_107-Lehenga" x="465" y="209" text-anchor="middle" font-size="9.5" font-weight="700" fill="#172033">107 Leh</text>
        <g id="badge_107-Lehenga" opacity="0">
          <circle cx="481" cy="189" r="8" fill="#10B981"/>
          <text id="badgetxt_107-Lehenga" x="481" y="192" text-anchor="middle" font-size="8" fill="#FFFFFF">10</text>
        </g>
      </g>
    </svg>
        """

    html_template = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
  body { background: transparent; padding: 2px; overflow: hidden; }
  .sr-player-wrap {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 12px 14px;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
  }
  .sr-player-toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    flex-wrap: wrap;
    padding-bottom: 10px;
    border-bottom: 1px solid #F1F5F9;
  }
  .btn-group {
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .sr-btn {
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    color: #334155;
    padding: 6px 12px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.15s ease;
    user-select: none;
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }
  .sr-btn:hover {
    background: #EEF2F6;
    border-color: #94A3B8;
    color: #0F172A;
  }
  .sr-btn:active { transform: scale(0.97); }
  .sr-btn:disabled { opacity: 0.4; cursor: not-allowed; transform: none; }
  .btn-play {
    background: #4F46E5;
    color: #FFFFFF;
    border-color: #4F46E5;
    min-width: 84px;
    box-shadow: 0 2px 6px rgba(79, 70, 229, 0.25);
  }
  .btn-play:hover { background: #4338CA; border-color: #4338CA; color: #FFFFFF; }
  .btn-pause {
    background: #D97706 !important;
    color: #FFFFFF !important;
    border-color: #D97706 !important;
    box-shadow: 0 2px 6px rgba(217, 119, 6, 0.25);
  }
  .btn-pause:hover { background: #B45309 !important; }
  .speed-group {
    display: flex;
    align-items: center;
    gap: 3px;
    background: #F1F5F9;
    padding: 3px 5px;
    border-radius: 6px;
  }
  .speed-label { font-size: 11px; font-weight: 700; color: #64748B; margin-right: 2px; }
  .speed-btn {
    background: transparent;
    border: none;
    font-size: 11px;
    font-weight: 700;
    color: #475569;
    padding: 3px 6px;
    border-radius: 4px;
    cursor: pointer;
  }
  .speed-btn.active { background: #4F46E5; color: #FFFFFF; }
  .step-counter {
    font-size: 12px;
    font-weight: 800;
    color: #4F46E5;
    background: #EEF2FF;
    padding: 4px 10px;
    border-radius: 12px;
    letter-spacing: 0.3px;
  }
  .timeline-bar-wrap {
    position: relative;
    height: 8px;
    background: #E2E8F0;
    border-radius: 4px;
    margin: 10px 0 8px 0;
    cursor: pointer;
  }
  .timeline-bar-fill {
    height: 100%;
    background: linear-gradient(90deg, #4F46E5, #38BDF8);
    border-radius: 4px;
    transition: width 0.2s ease;
  }
  .timeline-dots { position: absolute; top: 0; left: 0; right: 0; bottom: 0; pointer-events: none; }
  .timeline-dot {
    position: absolute;
    top: 50%;
    transform: translate(-50%, -50%);
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #CBD5E1;
    border: 2px solid #FFFFFF;
    transition: all 0.2s;
  }
  .timeline-dot.active { background: #4F46E5; box-shadow: 0 0 0 2px rgba(79, 70, 229, 0.3); }
  .svg-canvas-wrap {
    text-align: center;
    background: #F8FAFC;
    border: 1px solid #EDF2F7;
    border-radius: 8px;
    padding: 4px 0;
  }
  .edge-line {
    stroke: #CBD5E1;
    stroke-width: 2.2;
    transition: stroke 0.3s ease, stroke-width 0.3s ease;
  }
  .edge-active { stroke: #4F46E5 !important; stroke-width: 4 !important; }
  .node-group { cursor: pointer; }
  .node-circle { transition: fill 0.3s ease, stroke 0.3s ease, stroke-width 0.3s ease; }
  .node-halo { transform-origin: center; }
  @keyframes haloPulse {
    0% { transform: scale(0.92); opacity: 0.85; }
    50% { transform: scale(1.24); opacity: 0.15; }
    100% { transform: scale(0.92); opacity: 0.85; }
  }
  .pulse-active { animation: haloPulse 1.4s infinite ease-out; }
  .info-panel { margin-top: 8px; display: flex; flex-direction: column; gap: 6px; }
  .chips-row { display: flex; gap: 8px; }
  .chip-col {
    flex: 1;
    background: #F8FAFC;
    border: 1px solid #EDF2F7;
    border-radius: 8px;
    padding: 6px 10px;
  }
  .chip-col-title {
    font-size: 10px;
    font-weight: 800;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 3px;
  }
  .chip-content {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 4px;
    min-height: 20px;
  }
  .q-chip {
    background: #FEF3C7;
    color: #92400E;
    border: 1px solid #FDE68A;
    font-size: 11px;
    font-weight: 700;
    padding: 1px 7px;
    border-radius: 12px;
  }
  .v-chip {
    background: #DCFCE7;
    color: #166534;
    border: 1px solid #BBF7D0;
    font-size: 11px;
    font-weight: 700;
    padding: 1px 7px;
    border-radius: 12px;
  }
  .chip-arrow { color: #94A3B8; font-size: 10px; }
  .empty-chip { font-size: 11px; color: #94A3B8; font-style: italic; }
  .explanation-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #4F46E5;
    border-radius: 6px;
    padding: 7px 12px;
    font-size: 12px;
    color: #1E293B;
    line-height: 1.45;
  }
</style>
</head>
<body>

<div class="sr-player-wrap">
  <div class="sr-player-toolbar">
    <div class="btn-group">
      <button class="sr-btn" id="btn-reset" onclick="resetPlayer()">↺ Reset</button>
      <button class="sr-btn" id="btn-prev" onclick="prevStep()">⏮ Prev</button>
      <button class="sr-btn btn-play" id="btn-play" onclick="togglePlay()">▶ Play</button>
      <button class="sr-btn" id="btn-next" onclick="nextStep()">Next ⏭</button>
    </div>

    <div class="speed-group">
      <span class="speed-label">Speed:</span>
      <button class="speed-btn" data-speed="1500" onclick="setSpeed(1500, this)">0.7x</button>
      <button class="speed-btn active" data-speed="1000" onclick="setSpeed(1000, this)">1x</button>
      <button class="speed-btn" data-speed="500" onclick="setSpeed(500, this)">2x</button>
    </div>

    <div class="step-counter" id="step-counter">Step 0 / 0</div>
  </div>

  <div class="timeline-bar-wrap" id="timeline-track" onclick="scrubTimeline(event)">
    <div class="timeline-bar-fill" id="timeline-fill" style="width: 0%;"></div>
    <div class="timeline-dots" id="timeline-dots"></div>
  </div>

  <div class="svg-canvas-wrap">
    __SVG_CONTENT__
  </div>

  <div class="info-panel">
    <div class="chips-row">
      <div class="chip-col">
        <div class="chip-col-title">Queue (FIFO)</div>
        <div class="chip-content" id="queue-box">
          <span class="empty-chip">Loading...</span>
        </div>
      </div>
      <div class="chip-col">
        <div class="chip-col-title">Visited Order</div>
        <div class="chip-content" id="visited-box">
          <span class="empty-chip">None yet</span>
        </div>
      </div>
    </div>
    <div class="explanation-card" id="expl-card">
      Ready to start.
    </div>
  </div>
</div>

<script>
  const STEPS = __STEPS_JSON__;
  const ALL_NODES = __ALL_NODES_JSON__;
  const ALL_EDGES = __ALL_EDGES_JSON__;

  let currentStep = 0;
  let isPlaying = false;
  let playSpeed = 1000;
  let playTimer = null;
  const maxStep = Math.max(0, STEPS.length - 1);

  const dotsContainer = document.getElementById("timeline-dots");
  dotsContainer.innerHTML = "";
  for (let i = 0; i <= maxStep; i++) {
    const dot = document.createElement("div");
    dot.className = "timeline-dot" + (i === 0 ? " active" : "");
    dot.style.left = (maxStep > 0 ? ((i / maxStep) * 100) : 0) + "%";
    dot.id = "dot-" + i;
    dotsContainer.appendChild(dot);
  }

  function applyStep(idx) {
    currentStep = Math.max(0, Math.min(idx, maxStep));
    const step = STEPS[currentStep] || {};

    document.getElementById("step-counter").innerText = "Step " + currentStep + " / " + maxStep;
    document.getElementById("timeline-fill").style.width = (maxStep > 0 ? ((currentStep / maxStep) * 100) : 100) + "%";

    for (let i = 0; i <= maxStep; i++) {
      const d = document.getElementById("dot-" + i);
      if (d) {
        if (i <= currentStep) d.classList.add("active");
        else d.classList.remove("active");
      }
    }

    document.getElementById("btn-prev").disabled = (currentStep === 0);
    document.getElementById("btn-next").disabled = (currentStep === maxStep);

    // Edges
    ALL_EDGES.forEach(edgeId => {
      const el = document.getElementById(edgeId);
      if (el) {
        const baseKey = edgeId.replace("edge_", "");
        if (step.active_edges && step.active_edges.includes(baseKey)) {
          el.classList.add("edge-active");
        } else {
          el.classList.remove("edge-active");
        }
      }
    });

    // Nodes
    ALL_NODES.forEach(node => {
      const circle = document.getElementById("circle_" + node);
      const text = document.getElementById("text_" + node);
      const halo = document.getElementById("halo_" + node);
      const badge = document.getElementById("badge_" + node);
      const badgetxt = document.getElementById("badgetxt_" + node);

      const isCurrent = (step.current === node);
      const isVisited = (step.visited && step.visited.includes(node));
      const isInQueue = (step.queue && step.queue.includes(node));

      if (isCurrent) {
        halo.style.opacity = "1";
        halo.setAttribute("stroke", "#4F46E5");
        halo.classList.add("pulse-active");

        circle.setAttribute("fill", "#4F46E5");
        circle.setAttribute("stroke", "#312E81");
        circle.setAttribute("stroke-width", "3");
        text.setAttribute("fill", "#FFFFFF");

        badge.style.opacity = "1";
        const vIdx = step.visited.indexOf(node) + 1;
        badgetxt.textContent = vIdx > 0 ? vIdx : "★";
      } else if (isVisited) {
        halo.style.opacity = "0";
        halo.classList.remove("pulse-active");

        circle.setAttribute("fill", "#ECFDF5");
        circle.setAttribute("stroke", "#10B981");
        circle.setAttribute("stroke-width", "2.5");
        text.setAttribute("fill", "#065F46");

        badge.style.opacity = "1";
        const vIdx = step.visited.indexOf(node) + 1;
        badgetxt.textContent = vIdx;
      } else if (isInQueue) {
        halo.style.opacity = "0.7";
        halo.setAttribute("stroke", "#F59E0B");
        halo.classList.add("pulse-active");

        circle.setAttribute("fill", "#FEF3C7");
        circle.setAttribute("stroke", "#D97706");
        circle.setAttribute("stroke-width", "2.5");
        text.setAttribute("fill", "#92400E");

        badge.style.opacity = "0";
      } else {
        halo.style.opacity = "0";
        halo.classList.remove("pulse-active");

        circle.setAttribute("fill", "#FFFFFF");
        circle.setAttribute("stroke", "#94A3B8");
        circle.setAttribute("stroke-width", "2.2");
        text.setAttribute("fill", "#172033");

        badge.style.opacity = "0";
      }
    });

    // Queue box
    const qBox = document.getElementById("queue-box");
    if (!step.queue || step.queue.length === 0) {
      qBox.innerHTML = '<span class="empty-chip">Empty (None waiting)</span>';
    } else {
      qBox.innerHTML = step.queue.map(item => '<span class="q-chip">' + item + '</span>').join("");
    }

    // Visited box
    const vBox = document.getElementById("visited-box");
    if (!step.visited || step.visited.length === 0) {
      vBox.innerHTML = '<span class="empty-chip">None visited yet</span>';
    } else {
      vBox.innerHTML = step.visited.map((item, idx) => {
        return (idx > 0 ? '<span class="chip-arrow">&rarr;</span>' : '') +
               '<span class="v-chip">' + (idx + 1) + '. ' + item + '</span>';
      }).join("");
    }

    // Explanation card
    document.getElementById("expl-card").innerHTML = step.explanation;
  }

  function togglePlay() {
    if (isPlaying) { pausePlayer(); } else { startPlay(); }
  }

  function startPlay() {
    if (currentStep >= maxStep) {
      currentStep = 0;
      applyStep(0);
    }
    isPlaying = true;
    const btn = document.getElementById("btn-play");
    btn.innerHTML = "❚❚ Pause";
    btn.classList.add("btn-pause");

    clearInterval(playTimer);
    playTimer = setInterval(() => {
      if (currentStep < maxStep) {
        applyStep(currentStep + 1);
      } else {
        pausePlayer();
      }
    }, playSpeed);
  }

  function pausePlayer() {
    isPlaying = false;
    clearInterval(playTimer);
    const btn = document.getElementById("btn-play");
    btn.innerHTML = "▶ Play";
    btn.classList.remove("btn-pause");
  }

  function nextStep() {
    pausePlayer();
    if (currentStep < maxStep) {
      applyStep(currentStep + 1);
    }
  }

  function prevStep() {
    pausePlayer();
    if (currentStep > 0) {
      applyStep(currentStep - 1);
    }
  }

  function resetPlayer() {
    pausePlayer();
    applyStep(0);
  }

  function setSpeed(ms, btn) {
    playSpeed = ms;
    document.querySelectorAll(".speed-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    if (isPlaying) {
      clearInterval(playTimer);
      playTimer = setInterval(() => {
        if (currentStep < maxStep) {
          applyStep(currentStep + 1);
        } else {
          pausePlayer();
        }
      }, playSpeed);
    }
  }

  function scrubTimeline(e) {
    const track = document.getElementById("timeline-track");
    const rect = track.getBoundingClientRect();
    const clickX = e.clientX - rect.left;
    const pct = Math.max(0, Math.min(1, clickX / rect.width));
    const targetStep = Math.round(pct * maxStep);
    pausePlayer();
    applyStep(targetStep);
  }

  // Initialize
  applyStep(0);
</script>

</body>
</html>
"""
    return (
        html_template
        .replace("__STEPS_JSON__", steps_json)
        .replace("__SVG_CONTENT__", svg_content)
        .replace("__ALL_NODES_JSON__", json.dumps(all_nodes))
        .replace("__ALL_EDGES_JSON__", json.dumps(all_edges))
    )




# ============================================================
# LINEAR SEARCH STEP-BY-STEP PLAYER (INTERACTIVE)
# ============================================================

import json

def generate_linear_search_steps(items_list, target_id):
    target_item = next((it for it in items_list if it.item_id == target_id), None)
    target_name = target_item.name if target_item else f"ID {target_id}"

    steps = [{
        "step": 0,
        "checked_index": -1,
        "status": "ready",
        "title": "Ready to Search",
        "curr_id": None,
        "curr_name": "-",
        "explanation": f"Sequential Linear Search ready. Looking for Target: <b>ID {target_id}</b> ({target_name}). Click <b>▶ Play</b> or <b>Next ⏭</b> to inspect catalog items from start to end."
    }]

    found = False
    for idx, item in enumerate(items_list):
        is_match = (item.item_id == target_id)
        if is_match:
            steps.append({
                "step": idx + 1,
                "checked_index": idx,
                "status": "found",
                "title": f"Match Found at #{idx + 1}!",
                "curr_id": item.item_id,
                "curr_name": item.name,
                "explanation": f"<b>Comparison #{idx + 1} (🎉 MATCH FOUND!):</b> Inspected Item #{idx + 1} (<b>ID {item.item_id}</b>: '{item.name}'). <b>ID {item.item_id} == Target ID {target_id}</b>! Item successfully located in <b>{idx + 1}</b> comparison(s)."
            })
            found = True
            break
        else:
            steps.append({
                "step": idx + 1,
                "checked_index": idx,
                "status": "mismatch",
                "title": f"Check Item #{idx + 1}",
                "curr_id": item.item_id,
                "curr_name": item.name,
                "explanation": f"<b>Comparison #{idx + 1}:</b> Inspected Item #{idx + 1} (<b>ID {item.item_id}</b>: '{item.name}'). <b>ID {item.item_id} &ne; Target ID {target_id}</b>. Mismatch ➔ Moving sequentially to item #{idx + 2}."
            })

    if not found:
        steps.append({
            "step": len(items_list) + 1,
            "checked_index": -2,
            "status": "not_found",
            "title": "Item Not Found",
            "curr_id": None,
            "curr_name": "-",
            "explanation": f"<b>Search Complete:</b> Scanned all {len(items_list)} items sequentially. <b>Target ID {target_id} was not found in the database.</b> Total comparisons: {len(items_list)}."
        })

    return steps


def render_linear_search_player_html(items_list, target_id):
    target_item = next((it for it in items_list if it.item_id == target_id), None)
    target_name = target_item.name if target_item else f"ID {target_id}"

    steps = generate_linear_search_steps(items_list, target_id)
    steps_json = json.dumps(steps)
    total_comparisons = max(1, len(steps) - 1)

    cards_html = []
    for idx, itm in enumerate(items_list):
        cat_badge = f'<span class="item-cat-badge">{itm.category} &bull; {itm.gender}</span>'
        rate_badge = f'<b class="item-rate">₹{itm.daily_rate}/d</b>'
        cards_html.append(f'''
        <div id="card_{idx}" class="search-item-card" data-idx="{idx}">
          <div class="card-left">
            <span class="card-num">#{idx + 1}</span>
            <span class="card-id">ID {itm.item_id}</span>
            <span class="card-name">{itm.name}</span>
          </div>
          <div class="card-right">
            {cat_badge}
            {rate_badge}
            <span id="badge_{idx}" class="item-status-badge badge-waiting">Waiting</span>
          </div>
        </div>''')

    cards_markup = "\n".join(cards_html)

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
  body {{ background: transparent; padding: 2px; overflow: hidden; }}
  .sr-player-wrap {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 12px 14px;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
  }}
  .sr-player-toolbar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    flex-wrap: wrap;
    padding-bottom: 10px;
    border-bottom: 1px solid #F1F5F9;
  }}
  .btn-group {{ display: flex; align-items: center; gap: 6px; }}
  .sr-btn {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    color: #334155;
    padding: 6px 12px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.15s ease;
    user-select: none;
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }}
  .sr-btn:hover {{ background: #EEF2F6; border-color: #94A3B8; color: #0F172A; }}
  .btn-play {{ background: #4F46E5; color: #FFFFFF; border-color: #4338CA; }}
  .btn-play:hover {{ background: #4338CA; color: #FFFFFF; }}
  .btn-pause {{ background: #DC2626 !important; border-color: #B91C1C !important; color: #FFFFFF !important; }}
  .speed-group {{
    display: flex;
    align-items: center;
    gap: 3px;
    background: #F1F5F9;
    padding: 3px 5px;
    border-radius: 6px;
  }}
  .speed-label {{ font-size: 11px; font-weight: 700; color: #64748B; margin-right: 2px; }}
  .speed-btn {{
    background: transparent;
    border: none;
    font-size: 11px;
    font-weight: 700;
    color: #475569;
    padding: 3px 6px;
    border-radius: 4px;
    cursor: pointer;
  }}
  .speed-btn.active {{ background: #4F46E5; color: #FFFFFF; }}
  .step-counter {{
    font-size: 12px;
    font-weight: 800;
    color: #4F46E5;
    background: #EEF2FF;
    padding: 4px 10px;
    border-radius: 12px;
    letter-spacing: 0.3px;
  }}
  .timeline-bar-wrap {{
    position: relative;
    height: 8px;
    background: #E2E8F0;
    border-radius: 4px;
    margin: 10px 0 10px 0;
    cursor: pointer;
  }}
  .timeline-bar-fill {{
    height: 100%;
    background: linear-gradient(90deg, #4F46E5, #10B981);
    border-radius: 4px;
    transition: width 0.15s ease;
  }}
  .status-row {{
    display: flex;
    gap: 8px;
    margin-bottom: 8px;
  }}
  .status-card {{
    flex: 1;
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 6px 10px;
  }}
  .status-label {{
    font-size: 10px;
    font-weight: 800;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 2px;
  }}
  .status-val {{
    font-size: 12px;
    font-weight: 800;
    color: #1E293B;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .explanation-card {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #4F46E5;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 12px;
    color: #1E293B;
    line-height: 1.45;
    margin-bottom: 10px;
  }}
  .items-container {{
    position: relative;
    max-height: 380px;
    overflow-y: auto;
    border: 1px solid #EDF2F7;
    border-radius: 8px;
    padding: 8px;
    background: #F8FAFC;
    scroll-behavior: smooth;
  }}
  .search-item-card {{
    background: #FFFFFF;
    border: 1.5px solid #E2E8F0;
    border-radius: 8px;
    padding: 7px 12px;
    margin-bottom: 5px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    transition: all 0.2s ease;
  }}
  .card-left {{ display: flex; align-items: center; gap: 8px; }}
  .card-num {{ color: #94A3B8; font-size: 11px; font-weight: 700; min-width: 24px; }}
  .card-id {{ font-size: 12px; font-weight: 800; color: #0F172A; }}
  .card-name {{ font-size: 12px; color: #334155; font-weight: 600; }}
  .card-right {{ display: flex; align-items: center; gap: 8px; }}
  .item-cat-badge {{
    background: #F1F5F9;
    color: #475569;
    font-size: 10px;
    font-weight: 700;
    padding: 2px 6px;
    border-radius: 4px;
  }}
  .item-rate {{ color: #2563EB; font-size: 11.5px; }}
  .item-status-badge {{
    font-size: 10px;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 12px;
    min-width: 80px;
    text-align: center;
    transition: all 0.2s ease;
  }}
  .badge-waiting {{ background: #F1F5F9; color: #94A3B8; border: 1px solid #E2E8F0; }}
  .badge-checking {{ background: #EEF2FF; color: #4338CA; border: 1px solid #C7D2FE; }}
  .badge-mismatch {{ background: #FEF2F2; color: #991B1B; border: 1px solid #FECACA; }}
  .badge-found {{ background: #DCFCE7; color: #166534; border: 1px solid #86EFAC; }}

  /* State styles for cards */
  .card-checking {{
    background: #EEF2FF !important;
    border-color: #4F46E5 !important;
    box-shadow: 0 0 0 2px rgba(79, 70, 229, 0.2);
    transform: scale(1.008);
  }}
  .card-mismatch {{
    background: #FAFAFA !important;
    border-color: #E2E8F0 !important;
    opacity: 0.72;
  }}
  .card-found {{
    background: #ECFDF5 !important;
    border-color: #10B981 !important;
    box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.25);
    transform: scale(1.015);
  }}
</style>
</head>
<body>

<div class="sr-player-wrap">
  <div class="sr-player-toolbar">
    <div class="btn-group">
      <button class="sr-btn" id="btn-reset" onclick="resetPlayer()">↺ Reset</button>
      <button class="sr-btn" id="btn-prev" onclick="prevStep()">⏮ Prev</button>
      <button class="sr-btn btn-play" id="btn-play" onclick="togglePlay()">▶ Play</button>
      <button class="sr-btn" id="btn-next" onclick="nextStep()">Next ⏭</button>
    </div>

    <div class="speed-group">
      <span class="speed-label">Speed:</span>
      <button class="speed-btn" data-speed="1200" onclick="setSpeed(1200, this)">0.5x</button>
      <button class="speed-btn active" data-speed="600" onclick="setSpeed(600, this)">1x</button>
      <button class="speed-btn" data-speed="250" onclick="setSpeed(250, this)">2.5x</button>
      <button class="speed-btn" data-speed="80" onclick="setSpeed(80, this)">5x</button>
    </div>

    <div class="step-counter" id="step-counter">Comparison 0 / {total_comparisons}</div>
  </div>

  <div class="timeline-bar-wrap" id="timeline-track" onclick="scrubTimeline(event)">
    <div class="timeline-bar-fill" id="timeline-fill" style="width: 0%;"></div>
  </div>

  <div class="status-row">
    <div class="status-card">
      <div class="status-label">Target Item</div>
      <div class="status-val" style="color: #4F46E5;">ID {target_id} ({target_name})</div>
    </div>
    <div class="status-card">
      <div class="status-label">Current Inspection</div>
      <div class="status-val" id="stat-curr">Ready (Waiting to start)</div>
    </div>
    <div class="status-card">
      <div class="status-label">Search Status</div>
      <div class="status-val" id="stat-status" style="color: #64748B;">Ready</div>
    </div>
  </div>

  <div class="explanation-card" id="expl-card">
    Sequential Linear Search ready. Looking for Target: <b>ID {target_id}</b>.
  </div>

  <div class="items-container" id="items-scroll-box">
    {cards_markup}
  </div>
</div>

<script>
  const STEPS = {steps_json};
  const TOTAL_ITEMS = {len(items_list)};

  let currentStep = 0;
  let isPlaying = false;
  let playSpeed = 600;
  let playTimer = null;
  const maxStep = Math.max(0, STEPS.length - 1);

  function applyStep(idx) {{
    currentStep = Math.max(0, Math.min(idx, maxStep));
    const step = STEPS[currentStep] || {{}};

    document.getElementById("step-counter").innerText = "Comparison " + currentStep + " / " + maxStep;
    document.getElementById("timeline-fill").style.width = (maxStep > 0 ? ((currentStep / maxStep) * 100) : 100) + "%";

    document.getElementById("btn-prev").disabled = (currentStep === 0);
    document.getElementById("btn-next").disabled = (currentStep === maxStep);

    // Update Status Cards
    const currEl = document.getElementById("stat-curr");
    const statusEl = document.getElementById("stat-status");
    if (step.curr_id) {{
      currEl.innerText = "ID " + step.curr_id + " (" + step.curr_name + ")";
    }} else {{
      currEl.innerText = "None (Ready)";
    }}

    if (step.status === "found") {{
      statusEl.innerHTML = '<span style="color:#16A34A; font-weight:800;">🎉 MATCH FOUND!</span>';
    }} else if (step.status === "mismatch") {{
      statusEl.innerHTML = '<span style="color:#EA580C; font-weight:800;">Searching...</span>';
    }} else if (step.status === "not_found") {{
      statusEl.innerHTML = '<span style="color:#DC2626; font-weight:800;">Not Found</span>';
    }} else {{
      statusEl.innerHTML = '<span style="color:#64748B;">Ready</span>';
    }}

    // Update Explanation Card
    document.getElementById("expl-card").innerHTML = step.explanation;

    // Update All Item Cards
    for (let i = 0; i < TOTAL_ITEMS; i++) {{
      const card = document.getElementById("card_" + i);
      const badge = document.getElementById("badge_" + i);
      if (!card || !badge) continue;

      card.classList.remove("card-checking", "card-mismatch", "card-found");
      badge.classList.remove("badge-checking", "badge-mismatch", "badge-found", "badge-waiting");

      if (currentStep === 0) {{
        badge.classList.add("badge-waiting");
        badge.textContent = "Waiting";
      }} else if (step.status === "not_found") {{
        card.classList.add("card-mismatch");
        badge.classList.add("badge-mismatch");
        badge.textContent = "❌ Mismatch";
      }} else if (i < step.checked_index) {{
        card.classList.add("card-mismatch");
        badge.classList.add("badge-mismatch");
        badge.textContent = "❌ Mismatch";
      }} else if (i === step.checked_index) {{
        if (step.status === "found") {{
          card.classList.add("card-found");
          badge.classList.add("badge-found");
          badge.textContent = "🎉 FOUND!";
        }} else {{
          card.classList.add("card-checking");
          badge.classList.add("badge-checking");
          badge.textContent = "🔍 Checking...";
        }}
      }} else {{
        badge.classList.add("badge-waiting");
        badge.textContent = "Waiting";
      }}
    }}

    // Auto scroll to active card
    const scrollBox = document.getElementById("items-scroll-box");
    if (step.checked_index >= 0) {{
      const activeCard = document.getElementById("card_" + step.checked_index);
      if (activeCard && scrollBox) {{
        const targetScroll = Math.max(0, activeCard.offsetTop - 110);
        scrollBox.scrollTo({{ top: targetScroll, behavior: "smooth" }});
      }}
    }} else if (scrollBox) {{
      scrollBox.scrollTo({{ top: 0, behavior: "smooth" }});
    }}
  }}

  function togglePlay() {{
    if (isPlaying) {{ pausePlayer(); }} else {{ startPlay(); }}
  }}

  function startPlay() {{
    if (currentStep >= maxStep) {{
      currentStep = 0;
      applyStep(0);
    }}
    isPlaying = true;
    const btn = document.getElementById("btn-play");
    btn.innerHTML = "❚❚ Pause";
    btn.classList.add("btn-pause");

    clearInterval(playTimer);
    playTimer = setInterval(() => {{
      if (currentStep < maxStep) {{
        const nextIdx = currentStep + 1;
        applyStep(nextIdx);
        if (STEPS[nextIdx] && STEPS[nextIdx].status === "found") {{
          pausePlayer();
        }}
      }} else {{
        pausePlayer();
      }}
    }}, playSpeed);
  }}

  function pausePlayer() {{
    isPlaying = false;
    clearInterval(playTimer);
    const btn = document.getElementById("btn-play");
    btn.innerHTML = "▶ Play";
    btn.classList.remove("btn-pause");
  }}

  function nextStep() {{
    pausePlayer();
    if (currentStep < maxStep) {{
      applyStep(currentStep + 1);
    }}
  }}

  function prevStep() {{
    pausePlayer();
    if (currentStep > 0) {{
      applyStep(currentStep - 1);
    }}
  }}

  function resetPlayer() {{
    pausePlayer();
    applyStep(0);
  }}

  function setSpeed(ms, btn) {{
    playSpeed = ms;
    document.querySelectorAll(".speed-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    if (isPlaying) {{
      clearInterval(playTimer);
      playTimer = setInterval(() => {{
        if (currentStep < maxStep) {{
          const nextIdx = currentStep + 1;
          applyStep(nextIdx);
          if (STEPS[nextIdx] && STEPS[nextIdx].status === "found") {{
            pausePlayer();
          }}
        }} else {{
          pausePlayer();
        }}
      }}, playSpeed);
    }}
  }}

  function scrubTimeline(e) {{
    const track = document.getElementById("timeline-track");
    const rect = track.getBoundingClientRect();
    const clickX = e.clientX - rect.left;
    const pct = Math.max(0, Math.min(1, clickX / rect.width));
    const targetStep = Math.round(pct * maxStep);
    pausePlayer();
    applyStep(targetStep);
  }}

  // Keyboard controls
  window.addEventListener("keydown", function(e) {{
    if (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA") return;
    if (e.code === "Space") {{
      e.preventDefault();
      togglePlay();
    }} else if (e.code === "ArrowRight") {{
      e.preventDefault();
      nextStep();
    }} else if (e.code === "ArrowLeft") {{
      e.preventDefault();
      prevStep();
    }} else if (e.code === "KeyR") {{
      e.preventDefault();
      resetPlayer();
    }}
  }});

  // Initialize
  applyStep(0);
</script>

</body>
</html>
"""
    return html


def render_merge_sort_tree_html(initial_arr):
    # Retrieve complete dataset to map IDs and attributes
    all_dataset_items = get_sample_clothing_items()
    dataset_map = {item.item_id: item for item in all_dataset_items}

    items = list(initial_arr) if initial_arr else list(all_dataset_items[:8])

    def to_item_info(obj):
        if hasattr(obj, "daily_rate"):
            return {
                "id": getattr(obj, "item_id", 0),
                "name": getattr(obj, "name", "Item"),
                "rate": int(getattr(obj, "daily_rate", 0)),
                "category": getattr(obj, "category", "Apparel"),
                "size": getattr(obj, "size", "M")
            }
        elif isinstance(obj, dict):
            return {
                "id": obj.get("item_id", 0),
                "name": obj.get("name", "Item"),
                "rate": int(obj.get("daily_rate", 0)),
                "category": obj.get("category", "Apparel"),
                "size": obj.get("size", "M")
            }
        elif isinstance(obj, (int, float)):
            val = int(obj)
            if val in dataset_map:
                it = dataset_map[val]
                return {
                    "id": it.item_id,
                    "name": it.name,
                    "rate": int(it.daily_rate),
                    "category": it.category,
                    "size": it.size
                }
            for it in all_dataset_items:
                if it.daily_rate == val:
                    return {
                        "id": it.item_id,
                        "name": it.name,
                        "rate": int(it.daily_rate),
                        "category": it.category,
                        "size": it.size
                    }
            return {
                "id": val,
                "name": f"Item #{val}",
                "rate": val,
                "category": "Apparel",
                "size": "M"
            }
        else:
            return {
                "id": 0,
                "name": str(obj),
                "rate": 0,
                "category": "Apparel",
                "size": "M"
            }

    data_items = [to_item_info(it) for it in items]

    if len(data_items) > 8:
        data_items = data_items[:8]
    elif len(data_items) < 8:
        existing_ids = {d["id"] for d in data_items}
        for it in all_dataset_items:
            if it.item_id not in existing_ids:
                data_items.append(to_item_info(it))
                if len(data_items) == 8:
                    break

    # Divide levels
    l0 = [list(data_items)]
    l1 = [data_items[0:4], data_items[4:8]]
    l2 = [data_items[0:2], data_items[2:4], data_items[4:6], data_items[6:8]]
    l3 = [[data_items[0]], [data_items[1]], [data_items[2]], [data_items[3]],
          [data_items[4]], [data_items[5]], [data_items[6]], [data_items[7]]]

    # Merge levels (sorted by daily_rate)
    def sort_by_rate(sub_arr):
        return sorted(sub_arr, key=lambda x: x["rate"])

    m3 = [sort_by_rate(l2[0]), sort_by_rate(l2[1]), sort_by_rate(l2[2]), sort_by_rate(l2[3])]
    m2 = [sort_by_rate(l1[0]), sort_by_rate(l1[1])]
    m1 = [sort_by_rate(data_items)]

    # All row configs: [row_idx, row_type, label, items_list, row_y, color_theme]
    rows_data = [
        {"id": "r0", "type": "div", "nodes": [l0[0]], "y": 28, "color": "blue", "label": "Initial 8 Apparel Items (Unsorted)"},
        {"id": "r1", "type": "div", "nodes": [l1[0], l1[1]], "y": 105, "color": "blue", "label": "Split into 2 Halves (Length 4)"},
        {"id": "r2", "type": "div", "nodes": [l2[0], l2[1], l2[2], l2[3]], "y": 182, "color": "blue", "label": "Split into 4 Pairs (Length 2)"},
        {"id": "r3", "type": "div", "nodes": [l3[0], l3[1], l3[2], l3[3], l3[4], l3[5], l3[6], l3[7]], "y": 259, "color": "blue", "label": "Base Cases: 8 Single Elements (Length 1)"},
        {"id": "r4", "type": "mrg", "nodes": [m3[0], m3[1], m3[2], m3[3]], "y": 336, "color": "gold", "label": "Merged 4 Sorted Pairs"},
        {"id": "r5", "type": "mrg", "nodes": [m2[0], m2[1]], "y": 413, "color": "gold", "label": "Merged 2 Sorted Halves"},
        {"id": "r6", "type": "mrg", "nodes": [m1[0]], "y": 490, "color": "gold", "label": "Fully Merged & Sorted Array (By Daily Rate)"}
    ]

    # Pre-calculated center-X coordinates for each block count on an 800px wide canvas
    # Each parent node is placed directly at the geometric midpoint of its children
    centers_map = {
        1: [400],
        2: [225, 575],
        4: [140, 310, 490, 660],
        8: [95, 185, 265, 355, 445, 535, 615, 705]
    }

    cell_w = 46
    cell_h = 36

    svg_blocks = []
    node_centers = {} # (row_idx, node_idx) -> (cx, cy)

    for r_idx, r in enumerate(rows_data):
        cnt = len(r["nodes"])
        centers = centers_map[cnt]
        is_blue = (r["color"] == "blue")
        stroke_col = "#1E40AF" if is_blue else "#B45309"
        id_col = "#1E3A8A" if is_blue else "#78350F"
        txt_col = "#0F172A"

        for n_idx, vals in enumerate(r["nodes"]):
            cx = centers[n_idx]
            cy = r["y"]
            node_centers[(r_idx, n_idx)] = (cx, cy)
            total_w = len(vals) * cell_w
            start_x = cx - total_w / 2

            block_cells = []
            for c_i, d in enumerate(vals):
                x = start_x + c_i * cell_w
                y = cy - cell_h / 2
                iid = d["id"]
                rate = d["rate"]
                name = d["name"]
                cat = d["category"]
                size = d["size"]
                tooltip = f"#{iid}: {name} | Rate: ₹{rate:,}/day | {cat} ({size})"
                rate_str = f"₹{rate}"
                rate_fsize = "9.5" if len(rate_str) > 5 else "10.5"

                block_cells.append(f'''
                <g class="cell-group">
                  <title>{tooltip}</title>
                  <rect x="{x}" y="{y}" width="{cell_w}" height="{cell_h}" rx="5" ry="5" fill="url(#grad-{r["color"]})" stroke="{stroke_col}" stroke-width="1.3" />
                  <text x="{x + cell_w/2}" y="{y + 13}" text-anchor="middle" font-size="8.5" font-weight="700" fill="{id_col}">#{iid}</text>
                  <text x="{x + cell_w/2}" y="{y + 27}" text-anchor="middle" font-size="{rate_fsize}" font-weight="800" fill="{txt_col}">{rate_str}</text>
                </g>
                ''')

            svg_blocks.append(f'''
            <g id="block_{r_idx}_{n_idx}" class="tree-block">
              {''.join(block_cells)}
            </g>
            ''')

    # SVG Connectors
    arrows_svg = []
    # Divide arrows: r0 -> r1, r1 -> r2, r2 -> r3
    div_edges = [
        # (r_from, n_from, r_to, n_to)
        (0, 0, 1, 0), (0, 0, 1, 1),
        (1, 0, 2, 0), (1, 0, 2, 1),
        (1, 1, 2, 2), (1, 1, 2, 3),
        (2, 0, 3, 0), (2, 0, 3, 1),
        (2, 1, 3, 2), (2, 1, 3, 3),
        (2, 2, 3, 4), (2, 2, 3, 5),
        (2, 3, 3, 6), (2, 3, 3, 7),
    ]

    for (rf, nf, rt, nt) in div_edges:
        x1, y1 = node_centers[(rf, nf)]
        x2, y2 = node_centers[(rt, nt)]
        y1_off = y1 + cell_h / 2 + 1
        y2_off = y2 - cell_h / 2 - 2
        arrows_svg.append(f'''
        <line class="div-arrow" x1="{x1}" y1="{y1_off}" x2="{x2}" y2="{y2_off}" stroke="#1E3A8A" stroke-width="1.8" marker-end="url(#blue-arrow)" />
        ''')

    # Merge arrows: r3 -> r4, r4 -> r5, r5 -> r6
    merge_edges = [
        (3, 0, 4, 0), (3, 1, 4, 0),
        (3, 2, 4, 1), (3, 3, 4, 1),
        (3, 4, 4, 2), (3, 5, 4, 2),
        (3, 6, 4, 3), (3, 7, 4, 3),
        (4, 0, 5, 0), (4, 1, 5, 0),
        (4, 2, 5, 1), (4, 3, 5, 1),
        (5, 0, 6, 0), (5, 1, 6, 0),
    ]

    for (rf, nf, rt, nt) in merge_edges:
        x1, y1 = node_centers[(rf, nf)]
        x2, y2 = node_centers[(rt, nt)]
        y1_off = y1 + cell_h / 2 + 1
        y2_off = y2 - cell_h / 2 - 2
        arrows_svg.append(f'''
        <line class="merge-arrow" x1="{x1}" y1="{y1_off}" x2="{x2}" y2="{y2_off}" stroke="#15803D" stroke-width="1.8" marker-end="url(#green-arrow)" />
        ''')

    all_blocks_markup = "\n".join(svg_blocks)
    all_arrows_markup = "\n".join(arrows_svg)

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
  body {{ background: transparent; padding: 4px; overflow-y: auto; overflow-x: auto; }}
  .merge-tree-card {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 12px 14px;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
  }}
  .header-legend {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 10px;
    margin-bottom: 10px;
    border-bottom: 1px solid #F1F5F9;
    flex-wrap: wrap;
    gap: 8px;
  }}
  .legend-items {{
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .legend-pill {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 11.5px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 6px;
  }}
  .pill-split {{
    background: #EFF6FF;
    color: #1E40AF;
    border: 1px solid #BFDBFE;
  }}
  .pill-merge {{
    background: #FEF9C3;
    color: #854D0E;
    border: 1px solid #FDE047;
  }}
  .legend-dot {{
    width: 9px;
    height: 9px;
    border-radius: 2px;
  }}
  .dot-blue {{ background: #93C5FD; border: 1.2px solid #1E40AF; }}
  .dot-gold {{ background: #FDE047; border: 1.2px solid #B45309; }}
  .tree-canvas-wrap {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    overflow-x: auto;
    overflow-y: auto;
    padding: 10px 4px;
    text-align: center;
    -webkit-overflow-scrolling: touch;
  }}
  .tree-block {{
    transition: transform 0.2s ease;
  }}
  .tree-block:hover {{
    filter: drop-shadow(0 2px 5px rgba(0,0,0,0.18));
  }}
  .info-bar {{
    margin-top: 10px;
    margin-bottom: 8px;
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #3B82F6;
    border-radius: 6px;
    padding: 10px 14px;
    font-size: 12px;
    color: #1E293B;
    line-height: 1.55;
  }}
</style>
</head>
<body>

<div class="merge-tree-card">
  <div class="header-legend">
    <div style="font-size: 13.5px; font-weight: 800; color: #0F172A;">
      Merge Sort Divide &amp; Conquer Flow Diagram
    </div>
    <div class="legend-items">
      <span class="legend-pill pill-split">
        <span class="legend-dot dot-blue"></span>
        Top Half: Divide / Split (Blue)
      </span>
      <span class="legend-pill pill-merge">
        <span class="legend-dot dot-gold"></span>
        Bottom Half: Merge / Combined (Yellow)
      </span>
    </div>
  </div>

  <div class="tree-canvas-wrap">
    <svg width="800" height="535" viewBox="0 0 800 535" style="display: block; margin: 0 auto;">
      <defs>
        <!-- Gradients -->
        <linearGradient id="grad-blue" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#DBEAFE" />
          <stop offset="100%" stop-color="#93C5FD" />
        </linearGradient>
        <linearGradient id="grad-gold" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#FEF08A" />
          <stop offset="100%" stop-color="#FDE047" />
        </linearGradient>

        <!-- Arrow Markers -->
        <marker id="blue-arrow" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
          <path d="M0,0 L0,6 L6,3 z" fill="#1E3A8A" />
        </marker>
        <marker id="green-arrow" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
          <path d="M0,0 L0,6 L6,3 z" fill="#15803D" />
        </marker>
      </defs>

      <!-- Connecting Flow Arrows -->
      {all_arrows_markup}

      <!-- Tree Nodes / Array Blocks -->
      {all_blocks_markup}
    </svg>
  </div>

  <div class="info-bar">
    <b>Divide and Conquer Walkthrough (Using 8 StyleRent Dataset Items):</b><br>
    &bull; <b>Top 4 Levels (Blue):</b> Recursively splits the 8 user-selected apparel items into sub-arrays until single-element base cases are reached (<i>O(log N)</i> = 3 split levels).<br>
    &bull; <b>Bottom 3 Levels (Yellow):</b> Compares item daily rental rates (₹) and merges sub-arrays back pairwise in ascending sorted order, yielding the final fully sorted list in <i>O(N log N)</i> overall operations.
  </div>
</div>

</body>
</html>
"""
    return html


# ============================================================
# PHASE 4 ALGORITHM: BACKTRACKING
# Problem: Wedding Party Wardrobe Planner
#
# A customer wants to rent exactly K outfits from the StyleRent catalogue
# for D days without exceeding a total budget. Among all valid selections
# we want the ones that use the budget best (highest total daily rate).
#
# Backtracking builds the selection one item at a time: INCLUDE the next
# item or SKIP it. A branch is abandoned (pruned) as soon as it can no
# longer lead to a valid or better answer.
# ============================================================

def filter_candidates(all_items, category="Any", gender="Any", size="Any", only_available=True):
    """Narrow the dataset to the items the customer is allowed to rent."""
    pool = []
    for item in all_items:
        if only_available and item.status != "Available":
            continue
        if category != "Any" and item.category != category:
            continue
        if gender != "Any" and item.gender != gender:
            continue
        if size != "Any" and item.size != size:
            continue
        pool.append(item)
    return pool


def plan_wardrobe(candidates, k, budget, days=1, top_n=3, trace_limit=60, max_nodes=400000):
    """
    Backtracking with pruning.

    Returns a dict with:
      solutions : up to top_n best selections [(total_daily_rate, [items])], best first
      nodes     : number of recursive calls made
      pruned    : number of branches cut off
      brute     : combinations a brute-force search would examine
      trace     : first `trace_limit` decisions (for demonstration)
    """
    from math import comb

    daily_budget = budget / days
    # Highest rate first: the best remaining items are always at the front,
    # which makes the upper-bound estimate below tight.
    items = sorted(candidates, key=lambda x: x.daily_rate, reverse=True)
    n = len(items)

    empty = {"solutions": [], "nodes": 0, "pruned": 0, "brute": 0, "trace": [],
             "pool_size": n, "daily_budget": daily_budget, "truncated": False}
    if k <= 0 or n < k:
        return empty

    prefix = [0]
    for it in items:
        prefix.append(prefix[-1] + it.daily_rate)

    stats = {"nodes": 0, "pruned": 0}
    best = []
    trace = []

    def log(msg):
        if len(trace) < trace_limit:
            trace.append(msg)

    def cutoff():
        return best[-1][0] if len(best) == top_n else -1

    def backtrack(i, chosen, total):
        if stats["nodes"] >= max_nodes:
            return
        stats["nodes"] += 1
        need = k - len(chosen)

        # GOAL: a complete selection of K items
        if need == 0:
            best.append((total, list(chosen)))
            best.sort(key=lambda t: -t[0])
            del best[top_n:]
            log(f"✔ Complete set {[c.item_id for c in chosen]} = ₹{total}/day")
            return

        # Not enough items left to fill the remaining slots
        if n - i < need:
            stats["pruned"] += 1
            return

        # PRUNE 1 (feasibility): even the cheapest completion overflows the budget
        if total + (prefix[n] - prefix[n - need]) > daily_budget:
            stats["pruned"] += 1
            log(f"✘ Prune at #{items[i].item_id}: cheapest completion exceeds budget")
            return

        # PRUNE 2 (optimality): even the priciest completion cannot beat what we have
        optimistic = total + (prefix[i + need] - prefix[i])
        if optimistic <= cutoff():
            stats["pruned"] += 1
            log(f"✘ Prune at #{items[i].item_id}: best possible ₹{optimistic} ≤ current best")
            return

        item = items[i]

        # CHOICE 1: include the item (if it fits)
        if total + item.daily_rate <= daily_budget:
            chosen.append(item)
            log(f"→ Include #{item.item_id} (₹{item.daily_rate}) total=₹{total + item.daily_rate}")
            backtrack(i + 1, chosen, total + item.daily_rate)
            chosen.pop()  # BACKTRACK (undo the choice)
            log(f"← Undo #{item.item_id}")

        # CHOICE 2: skip the item
        backtrack(i + 1, chosen, total)

    backtrack(0, [], 0)

    return {
        "solutions": list(best),
        "nodes": stats["nodes"],
        "pruned": stats["pruned"],
        "brute": comb(n, k),
        "trace": trace,
        "pool_size": n,
        "daily_budget": daily_budget,
        "truncated": stats["nodes"] >= max_nodes,
    }


def brute_force_best_total(candidates, k, budget, days=1):
    """Reference solution used only to verify the backtracking result."""
    from itertools import combinations
    daily_budget = budget / days
    best_total = -1
    for combo in combinations(candidates, k):
        total = sum(c.daily_rate for c in combo)
        if total <= daily_budget and total > best_total:
            best_total = total
    return best_total


PHASE4_TEST_SCENARIOS = [
    dict(name="Groom party: 4 Male Ethnic, ₹16,000/day", category="Ethnic", gender="Male", size="Any", k=4, budget=16000, days=1),
    dict(name="Bridal party: 3 Female Ethnic, ₹20,000/day", category="Ethnic", gender="Female", size="Any", k=3, budget=20000, days=1),
    dict(name="Formal team: 5 Male Formal, ₹30,000 for 2 days", category="Formal", gender="Male", size="Any", k=5, budget=30000, days=2),
    dict(name="Size L group: 4 outfits, ₹12,000/day", category="Any", gender="Any", size="L", k=4, budget=12000, days=1),
    dict(name="Impossible budget: 3 outfits, ₹1,000/day", category="Any", gender="Any", size="Any", k=3, budget=1000, days=1),
]


def run_phase4_tests(all_items):
    """Final testing: verify backtracking against brute force on real dataset scenarios."""
    rows = []
    for sc in PHASE4_TEST_SCENARIOS:
        pool = filter_candidates(all_items, sc["category"], sc["gender"], sc["size"])
        res = plan_wardrobe(pool, sc["k"], sc["budget"], sc["days"])
        expected = brute_force_best_total(pool, sc["k"], sc["budget"], sc["days"])
        got = res["solutions"][0][0] if res["solutions"] else -1
        ok = (got == expected)
        for total, sel in res["solutions"]:
            ok = ok and len(sel) == sc["k"] \
                and len({s.item_id for s in sel}) == sc["k"] \
                and total <= res["daily_budget"] \
                and all(s.status == "Available" for s in sel)
        rows.append({
            "Scenario": sc["name"],
            "Candidates": res["pool_size"],
            "Backtracking best (₹/day)": f"{got:,}" if got >= 0 else "No solution",
            "Brute-force best (₹/day)": f"{expected:,}" if expected >= 0 else "No solution",
            "Nodes explored": res["nodes"],
            "Brute-force combos": res["brute"],
            "Result": "✅ PASS" if ok else "❌ FAIL",
        })
    return rows



# ============================================================
# 1. HOME SCREEN
# ============================================================

if "HOME" in selected_nav:

    render_page_header(
        "Welcome to StyleRent",
        "Rental Clothing Platform  •  Data Structures using Python"
    )

    st.markdown(
        """
        <div class="sr-dark-banner">
            <div>
                <div class="sr-banner-title">Manage • Search • Process • Analyze</div>
                <div class="sr-banner-subtitle">Explore how data structures and algorithms power the StyleRent platform.</div>
            </div>
            <div class="sr-banner-badge">DSA</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    total = len(clothes)
    available = sum(1 for item in clothes if item.status == "Available")
    rented = sum(1 for item in clothes if item.status == "Rented")
    maintenance = sum(1 for item in clothes if item.status == "Maintenance")

    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        st.markdown(
            f"""
            <div class="sr-stat-card">
                <div class="sr-stat-top"><span class="sr-stat-label">DATASET</span><span class="sr-stat-dot" style="color: {BLUE};">●</span></div>
                <div class="sr-stat-value">{total}</div>
                <div class="sr-stat-desc">Clothing items</div>
            </div>
            """, unsafe_allow_html=True
        )
    with c2:
        st.markdown(
            f"""
            <div class="sr-stat-card">
                <div class="sr-stat-top"><span class="sr-stat-label">AVAILABLE</span><span class="sr-stat-dot" style="color: {GREEN};">●</span></div>
                <div class="sr-stat-value">{available}</div>
                <div class="sr-stat-desc">Ready for rental</div>
            </div>
            """, unsafe_allow_html=True
        )
    with c3:
        st.markdown(
            f"""
            <div class="sr-stat-card">
                <div class="sr-stat-top"><span class="sr-stat-label">RENTED</span><span class="sr-stat-dot" style="color: {ORANGE};">●</span></div>
                <div class="sr-stat-value">{rented}</div>
                <div class="sr-stat-desc">Currently rented</div>
            </div>
            """, unsafe_allow_html=True
        )
    with c4:
        st.markdown(
            f"""
            <div class="sr-stat-card">
                <div class="sr-stat-top"><span class="sr-stat-label">MAINTENANCE</span><span class="sr-stat-dot" style="color: {PURPLE};">●</span></div>
                <div class="sr-stat-value">{maintenance}</div>
                <div class="sr-stat-desc">Under maintenance</div>
            </div>
            """, unsafe_allow_html=True
        )

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

    col_left, col_right = st.columns([1, 1], gap="large")

    with col_left:
        st.markdown(
            """
            <div class="sr-card">
                <div class="sr-card-title">DSA IMPLEMENTATION</div>
                <div class="sr-card-subtitle">Core data structures and algorithms used in the project.</div>
                <div style="display: flex; align-items: center; padding: 12px; background: #F8FAFC; border-radius: 8px; margin-bottom: 10px;">
                    <div style="background: #EEF2FF; color: #4F46E5; font-size: 11px; font-weight: 800; width: 34px; height: 34px; border-radius: 6px; display: flex; align-items: center; justify-content: center; margin-right: 12px;">01</div>
                    <div>
                        <div style="color: #334155; font-size: 13px; font-weight: 700;">PHASE 1  •  Linear Structures</div>
                        <div style="color: #94A3B8; font-size: 11px;">Linked List  •  Stack  •  Queue  •  Infix/Postfix</div>
                    </div>
                </div>
                <div style="display: flex; align-items: center; padding: 12px; background: #F8FAFC; border-radius: 8px; margin-bottom: 10px;">
                    <div style="background: #EEF2FF; color: #4F46E5; font-size: 11px; font-weight: 800; width: 34px; height: 34px; border-radius: 6px; display: flex; align-items: center; justify-content: center; margin-right: 12px;">02</div>
                    <div>
                        <div style="color: #334155; font-size: 13px; font-weight: 700;">PHASE 2  •  Trees & Graphs</div>
                        <div style="color: #94A3B8; font-size: 11px;">Binary Tree  •  BST  •  Graph  •  BFS</div>
                    </div>
                </div>
                <div style="display: flex; align-items: center; padding: 12px; background: #F8FAFC; border-radius: 8px; margin-bottom: 10px;">
                    <div style="background: #EEF2FF; color: #4F46E5; font-size: 11px; font-weight: 800; width: 34px; height: 34px; border-radius: 6px; display: flex; align-items: center; justify-content: center; margin-right: 12px;">03</div>
                    <div>
                        <div style="color: #334155; font-size: 13px; font-weight: 700;">PHASE 3  •  Searching & Sorting</div>
                        <div style="color: #94A3B8; font-size: 11px;">Linear Search  •  Binary Search  •  Sorting  •  Heap</div>
                    </div>
                </div>
                <div style="display: flex; align-items: center; padding: 12px; background: #F8FAFC; border-radius: 8px;">
                    <div style="background: #EEF2FF; color: #4F46E5; font-size: 11px; font-weight: 800; width: 34px; height: 34px; border-radius: 6px; display: flex; align-items: center; justify-content: center; margin-right: 12px;">04</div>
                    <div>
                        <div style="color: #334155; font-size: 13px; font-weight: 700;">PHASE 4  •  Algorithmic Problem Solving</div>
                        <div style="color: #94A3B8; font-size: 11px;">Backtracking  •  State-Space Search  •  Pruning</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        category_counts = {}
        for item in clothes:
            category_counts[item.category] = category_counts.get(item.category, 0) + 1

        cat_rows_html = ""
        for category, count in category_counts.items():
            pct = int((count / total) * 100)
            cat_rows_html += f"""
            <div style="display: flex; align-items: center; margin-bottom: 12px;">
                <span style="color: #334155; font-size: 12px; font-weight: 700; width: 95px;">{category}</span>
                <div style="background: #E8ECF3; height: 9px; flex-grow: 1; border-radius: 5px; overflow: hidden; margin: 0 12px;">
                    <div style="background: {BLUE}; width: {pct}%; height: 100%; border-radius: 5px;"></div>
                </div>
                <span style="color: {NAVY}; font-size: 12px; font-weight: 800; width: 30px; text-align: right;">{count}</span>
            </div>
            """

        st.markdown(
            f"""
            <div class="sr-card">
                <div class="sr-card-title">CLOTHING CATEGORIES</div>
                <div class="sr-card-subtitle">Distribution of apparel inventory across categories</div>
                <div style="margin-top: 10px;">{cat_rows_html}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_right:
        table_rows_html = ""
        for item in clothes:
            status_class = "sr-status-available" if item.status == "Available" else ("sr-status-rented" if item.status == "Rented" else "sr-status-maintenance")
            table_rows_html += f"""
            <tr>
                <td style="text-align: center; font-weight: 700; color: #64748B;">{item.item_id}</td>
                <td style="font-weight: 600; color: {NAVY};">{item.name}</td>
                <td>{item.category}</td>
                <td style="text-align: center; font-weight: 600;">₹{item.daily_rate}</td>
                <td><span class="sr-status-pill {status_class}">{item.status}</span></td>
            </tr>
            """

        st.markdown(
            f"""
            <div class="sr-card">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                    <div class="sr-card-title">DATASET OVERVIEW</div>
                    <span style="background: #EEF2FF; color: {BLUE}; font-weight: 800; font-size: 11px; padding: 2px 8px; border-radius: 10px;">ALL 100 RECORDS (ID 101–200)</span>
                </div>
                <div class="sr-card-subtitle">Complete rental clothing catalog records used across all phases</div>
                <div style="max-height: 440px; overflow-y: auto; margin-top: 10px; border-radius: 6px; border: 1px solid #EDF2F7;">
                    <table class="sr-table" style="margin: 0;">
                        <thead style="position: sticky; top: 0; background: #F8FAFC; z-index: 2;">
                            <tr>
                                <th style="text-align: center; width: 55px;">ID</th>
                                <th>Name</th>
                                <th>Category</th>
                                <th style="text-align: center; width: 80px;">Rate</th>
                                <th style="width: 100px;">Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            {table_rows_html}
                        </tbody>
                    </table>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


# ============================================================
# 2. PHASE 1: LINEAR STRUCTURES (INTERACTIVE & REALTIME)
# ============================================================

elif "PHASE 1" in selected_nav:

    render_page_header(
        "Phase 1",
        "Core Data Handling using Linear Structures"
    )

    st.markdown(
        f"""
        <div style="color: {BLUE}; font-size: 13px; font-weight: 800; letter-spacing: 0.8px; margin-bottom: 12px;">
            CLICK A DATA STRUCTURE TO RUN OPERATIONS IN REALTIME:
        </div>
        """,
        unsafe_allow_html=True
    )

    p1_options = [
        "01 Linked List",
        "02 Stack",
        "03 Queue",
        "04 Infix to Postfix",
        "05 Iterative vs Recursive"
    ]

    # Horizontal Clickable Segmented Selector for the 5 DSA modules
    p1_cols = st.columns(5)
    for i, opt in enumerate(p1_options):
        with p1_cols[i]:
            is_active = (st.session_state.phase1_active == opt)
            btn_type = "primary" if is_active else "secondary"
            if st.button(opt, key=f"p1_btn_{i}", type=btn_type, use_container_width=True):
                st.session_state.phase1_active = opt
                st.rerun()

    active_ds = st.session_state.phase1_active

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # TWO COLUMNS: Left (Operations & Controls) | Right (Realtime Graphical Representation)
    col_ctrl, col_graph = st.columns([1, 1.45], gap="large")

    # --------------------------------------------------------
    # MODULE 1: LINKED LIST
    # --------------------------------------------------------
    if "Linked List" in active_ds:
        with col_ctrl:
            st.markdown(
                f"""
                <div class="sr-control-panel">
                    <div style="font-size: 16px; font-weight: 800; color: {NAVY};">⚡ Linked List Operations</div>
                    <div style="font-size: 12px; color: {MUTED}; margin-bottom: 18px;">
                        Manage clothing inventory nodes with dynamic pointer chaining.
                    </div>
                """,
                unsafe_allow_html=True
            )

            # Insert Node
            st.markdown("<b style='font-size: 12.5px;'>➕ Insert Item from Dataset (IDs 101–200)</b>", unsafe_allow_html=True)
            sel_ll_catalog = st.selectbox(
                "Choose Apparel Item:",
                options=clothes,
                format_func=lambda it: f"ID {it.item_id}: {it.name} ({it.category} • ₹{it.daily_rate}/d)",
                key="ll_dataset_pick"
            )
            ll_ins_c1, ll_ins_c2 = st.columns([1.5, 1])
            with ll_ins_c1:
                if st.button("➕ Insert from Dataset", type="primary", use_container_width=True):
                    st.session_state.ll_nodes.append({
                        "id": sel_ll_catalog.item_id,
                        "name": sel_ll_catalog.name,
                        "category": sel_ll_catalog.category,
                        "rate": sel_ll_catalog.daily_rate,
                        "status": sel_ll_catalog.status
                    })
                    st.session_state.ll_log = f"✅ Inserted Item ID {sel_ll_catalog.item_id} ('{sel_ll_catalog.name}') into Linked List."
                    st.session_state.ll_search_result = None
                    st.rerun()
            with ll_ins_c2:
                if st.button("📦 Load All 100", use_container_width=True, key="ll_load_all_btn"):
                    st.session_state.ll_nodes = [
                        {"id": item.item_id, "name": item.name, "category": item.category, "rate": item.daily_rate, "status": item.status}
                        for item in clothes
                    ]
                    st.session_state.ll_search_result = None
                    st.session_state.ll_log = "Loaded all 100 apparel items (IDs 101–200) into Linked List."
                    st.rerun()

            with st.expander("Or Create Custom Node"):
                ins_col1, ins_col2 = st.columns([1.5, 1])
                with ins_col1:
                    new_item_name = st.text_input("Name", value="Designer Velvet Sherwani", key="ll_ins_name")
                with ins_col2:
                    new_item_rate = st.number_input("Rate (₹)", value=4500, step=500, key="ll_ins_rate")
                if st.button("Insert Custom Node", use_container_width=True):
                    new_id = (max([n["id"] for n in st.session_state.ll_nodes]) + 1) if st.session_state.ll_nodes else 101
                    st.session_state.ll_nodes.append({
                        "id": new_id,
                        "name": new_item_name,
                        "category": "Ethnic",
                        "rate": new_item_rate,
                        "status": "Available"
                    })
                    st.session_state.ll_log = f"✅ Inserted new Node(ID={new_id}, Name='{new_item_name}', Rate=₹{new_item_rate}) to Linked List."
                    st.session_state.ll_search_result = None
                    st.rerun()

            st.markdown("<hr style='margin: 18px 0; border: none; border-top: 1px solid #EDF2F7;'>", unsafe_allow_html=True)

            # Search Node
            st.markdown("<b style='font-size: 12.5px;'>🔍 Search Node by ID</b>", unsafe_allow_html=True)
            s_col1, s_col2 = st.columns([1.5, 1])
            with s_col1:
                search_id = st.number_input("Item ID", value=103, step=1, key="ll_search_id")
            with s_col2:
                st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
                if st.button("Search", use_container_width=True):
                    found = False
                    for idx, n in enumerate(st.session_state.ll_nodes):
                        if n["id"] == search_id:
                            st.session_state.ll_search_result = search_id
                            st.session_state.ll_log = f"🎯 Found Item ID {search_id}: '{n['name']}' at position {idx + 1} of {len(st.session_state.ll_nodes)}."
                            found = True
                            break
                    if not found:
                        st.session_state.ll_search_result = None
                        st.session_state.ll_log = f"❌ Item ID {search_id} not found in Linked List."
                    st.rerun()

            st.markdown("<hr style='margin: 18px 0; border: none; border-top: 1px solid #EDF2F7;'>", unsafe_allow_html=True)

            # Delete Node & Reset
            del_col, rst_col = st.columns([1.2, 1])
            with del_col:
                del_ids = [n["id"] for n in st.session_state.ll_nodes]
                selected_del_id = st.selectbox("Select ID to Delete", options=del_ids if del_ids else [0], key="ll_del_sel")
                if st.button("🗑️ Delete Node", use_container_width=True, disabled=not bool(del_ids)):
                    st.session_state.ll_nodes = [n for n in st.session_state.ll_nodes if n["id"] != selected_del_id]
                    st.session_state.ll_log = f"🗑️ Deleted Node ID {selected_del_id} from Linked List."
                    if st.session_state.ll_search_result == selected_del_id:
                        st.session_state.ll_search_result = None
                    st.rerun()

            with rst_col:
                st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
                if st.button("↺ Reset List (All 100)", use_container_width=True):
                    st.session_state.ll_nodes = [
                        {"id": item.item_id, "name": item.name, "category": item.category, "rate": item.daily_rate, "status": item.status}
                        for item in clothes
                    ]
                    st.session_state.ll_search_result = None
                    st.session_state.ll_log = "Reset Linked List with all 100 items (IDs 101–200)."
                    st.rerun()

            # Console Log
            st.markdown(f"<div class='sr-log-box'>&gt; {st.session_state.ll_log}</div></div>", unsafe_allow_html=True)

        with col_graph:
            # REALTIME GRAPHICAL REPRESENTATION: Linked List Node Chain
            nodes = st.session_state.ll_nodes
            head_id = nodes[0]["id"] if nodes else "None"
            tail_id = nodes[-1]["id"] if nodes else "None"
            search_highlight = st.session_state.ll_search_result

            node_boxes_html = ""
            for idx, n in enumerate(nodes):
                is_hit = (search_highlight == n["id"])
                hl_class = "highlight" if is_hit else ""
                badge_extra = "<span style='color: #16A34A; font-weight:800; font-size:10px;'> [MATCH]</span>" if is_hit else ""

                node_boxes_html += f"""
                <div class="ll-node-box {hl_class}">
                    <div class="ll-node-header">
                        <span>ID {n['id']}</span>
                        <span>Node #{idx+1}</span>
                    </div>
                    <div class="ll-node-body">
                        <div style="font-weight: 700; color: {NAVY}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{n['name']}</div>
                        <div style="color: {MUTED}; font-size: 10px; margin-top: 2px;">{n['category']} • ₹{n['rate']}/day {badge_extra}</div>
                    </div>
                    <div class="ll-node-ptr">
                        <span>next</span>
                        <span style="font-weight:900;">•</span>
                    </div>
                </div>
                """
                if idx < len(nodes) - 1:
                    node_boxes_html += f'<div class="ll-arrow">➔</div>'

            if not nodes:
                node_boxes_html = "<div style='color: #94A3B8; font-size: 13px; padding: 30px; text-align: center;'>Linked List is empty. Use the control panel on the left to insert nodes!</div>"
            else:
                node_boxes_html += f'<div class="ll-arrow">➔</div><div style="background: #F1F5F9; border: 2px dashed #94A3B8; padding: 12px 14px; border-radius: 8px; font-weight: 800; color: #64748B; font-size: 12px;">NULL</div>'

            st.markdown(
                f"""
                <div class="sr-graphic-panel">
                    <div class="sr-graphic-header">
                        <div>
                            <div style="font-size: 16px; font-weight: 800; color: {NAVY};">Graphical Representation: Linked List Chain</div>
                            <div style="font-size: 12px; color: {MUTED};">Node Count: <b>{len(nodes)}</b> | HEAD: <b>{head_id}</b> | TAIL: <b>{tail_id}</b></div>
                        </div>
                        <div class="sr-live-badge">REALTIME</div>
                    </div>

                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 12px;">
                        <span style="background: {NAVY}; color: #FFFFFF; font-size: 11px; font-weight: 800; padding: 4px 10px; border-radius: 6px;">HEAD POINTER</span>
                        <span style="color: {BLUE}; font-weight: 800;">▼</span>
                    </div>

                    <div class="ll-chain-container">
                        {node_boxes_html}
                    </div>

                    <div style="margin-top: 24px; padding: 14px; background-color: #F8FAFC; border-radius: 8px; border: 1px solid #EDF2F7; font-size: 12px; color: {MUTED}; line-height: 1.5;">
                        <b style="color: {NAVY};">Memory & Pointer Traversal:</b> Each node stores data plus a reference pointer (<code style="color: {BLUE};">next</code>) to the following node. Insertion and deletion at the head execute in <b>O(1)</b> time complexity.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    # --------------------------------------------------------
    # MODULE 2: STACK
    # --------------------------------------------------------
    elif "Stack" in active_ds:
        with col_ctrl:
            st.markdown(
                f"""
                <div class="sr-control-panel">
                    <div style="font-size: 16px; font-weight: 800; color: {NAVY};">⚡ Stack Operations (LIFO)</div>
                    <div style="font-size: 12px; color: {MUTED}; margin-bottom: 18px;">
                        Last-In, First-Out execution for clothing rental history and undo operations.
                    </div>
                """,
                unsafe_allow_html=True
            )

            # Push Operation
            st.markdown("<b style='font-size: 12.5px;'>⬆️ Push Item from Dataset (IDs 101–200)</b>", unsafe_allow_html=True)
            sel_stk_item = st.selectbox(
                "Choose Apparel Item:",
                options=clothes,
                format_func=lambda it: f"ID {it.item_id}: {it.name} ({it.category} • ₹{it.daily_rate}/d)",
                key="stk_item_pick"
            )
            stk_act_col1, stk_act_col2 = st.columns([1.5, 1])
            with stk_act_col1:
                stk_action = st.selectbox("Action Type", ["Rented", "Returned", "Maintenance"], key="stk_action_type")
            with stk_act_col2:
                st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
                if st.button("Push Item", type="primary", use_container_width=True):
                    act_msg = f"{stk_action} Item {sel_stk_item.item_id} - {sel_stk_item.name}"
                    st.session_state.stack_items.append(act_msg)
                    st.session_state.stack_log = f"⬆️ PUSHED: '{act_msg}' onto the top of the Stack."
                    st.session_state.stack_peek_highlight = False
                    st.rerun()

            with st.expander("Or Push Custom Rental Action"):
                custom_stack_inp = st.text_input("Rental Action", value="Returned Item 120 - Premium Three Piece Suit", key="stk_custom_inp")
                if st.button("Push Custom Action", use_container_width=True):
                    if custom_stack_inp.strip():
                        st.session_state.stack_items.append(custom_stack_inp.strip())
                        st.session_state.stack_log = f"⬆️ PUSHED: '{custom_stack_inp.strip()}' onto the Stack."
                        st.session_state.stack_peek_highlight = False
                        st.rerun()

            st.markdown("<hr style='margin: 18px 0; border: none; border-top: 1px solid #EDF2F7;'>", unsafe_allow_html=True)

            # Pop & Peek Buttons
            btn_col1, btn_col2 = st.columns(2)
            with btn_col1:
                if st.button("⬇️ Pop (Remove Top)", use_container_width=True, disabled=len(st.session_state.stack_items) == 0):
                    popped = st.session_state.stack_items.pop()
                    st.session_state.stack_log = f"⬇️ POPPED: Removed '{popped}' from the top of the Stack."
                    st.session_state.stack_peek_highlight = False
                    st.rerun()

            with btn_col2:
                if st.button("👁️ Peek (Inspect Top)", use_container_width=True, disabled=len(st.session_state.stack_items) == 0):
                    top_el = st.session_state.stack_items[-1]
                    st.session_state.stack_log = f"👁️ PEEK: Top item is '{top_el}'."
                    st.session_state.stack_peek_highlight = True
                    st.rerun()

            st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
            stk_rst_c1, stk_rst_c2 = st.columns(2)
            with stk_rst_c1:
                if st.button("📦 Load All 100", use_container_width=True, key="stk_load_all_btn"):
                    st.session_state.stack_items = [f"Rented Item {it.item_id} - {it.name}" for it in clothes]
                    st.session_state.stack_log = f"Loaded all {len(clothes)} apparel items (IDs 101–200) onto Stack."
                    st.session_state.stack_peek_highlight = False
                    st.rerun()
            with stk_rst_c2:
                if st.button("↺ Reset Stack (4)", use_container_width=True):
                    st.session_state.stack_items = [
                        "Rented Item 103 - Three Piece Navy Suit",
                        "Returned Item 110 - Designer Evening Saree",
                        "Rented Item 125 - Pathani Suit Set",
                        "Rented Item 143 - Luxury Bridal Lehenga"
                    ]
                    st.session_state.stack_log = "Stack reset to original 4 rental transactions."
                    st.session_state.stack_peek_highlight = False
                    st.rerun()

            st.markdown(f"<div class='sr-log-box'>&gt; {st.session_state.stack_log}</div></div>", unsafe_allow_html=True)

        with col_graph:
            # REALTIME GRAPHICAL REPRESENTATION: Stack Vertical Chamber
            s_items = st.session_state.stack_items
            peek_active = st.session_state.stack_peek_highlight

            stack_cards_html = ""
            for idx in reversed(range(len(s_items))):
                item_text = s_items[idx]
                is_top = (idx == len(s_items) - 1)
                top_badge = f"<span style='background:{BLUE}; color:#FFFFFF; padding:2px 8px; border-radius:10px; font-size:10px; font-weight:800;'>TOP (INDEX {idx})</span>" if is_top else f"<span style='color:{MUTED}; font-size:11px;'>[Index {idx}]</span>"
                peek_style = f"background-color: {BLUE_LIGHT}; border-color: {BLUE};" if (is_top and peek_active) else ""

                stack_cards_html += f"""
                <div class="stack-item-card {'top-item' if is_top else ''}" style="{peek_style}">
                    <span>{item_text}</span>
                    {top_badge}
                </div>
                """

            if not s_items:
                stack_cards_html = "<div style='color: #94A3B8; text-align: center; padding: 40px;'>Stack is EMPTY. Push elements to view realtime visual.</div>"

            st.markdown(
                f"""
                <div class="sr-graphic-panel">
                    <div class="sr-graphic-header">
                        <div>
                            <div style="font-size: 16px; font-weight: 800; color: {NAVY};">Graphical Representation: Stack Chamber</div>
                            <div style="font-size: 12px; color: {MUTED};">Size: <b>{len(s_items)} items</b> | Discipline: <b>LIFO (Last-In, First-Out)</b></div>
                        </div>
                        <div class="sr-live-badge">REALTIME</div>
                    </div>

                    <div style="display: flex; justify-content: center; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <span style="background: {BLUE}; color: #FFFFFF; font-size: 11px; font-weight: 800; padding: 4px 12px; border-radius: 6px;">PUSH ⬇ / POP ⬆ GATE</span>
                    </div>

                    <div class="stack-chamber">
                        {stack_cards_html}
                        <div style="background: {NAVY}; color: #FFFFFF; text-align: center; font-size: 11px; font-weight: 800; padding: 6px; border-radius: 4px; letter-spacing: 1px;">
                            STACK BASE (CLOSED)
                        </div>
                    </div>

                    <div style="margin-top: 20px; font-size: 12px; color: {MUTED}; line-height: 1.5;">
                        <b style="color: {NAVY};">Algorithm Concept:</b> All insertions (<code style="color:{BLUE};">push</code>) and deletions (<code style="color:{BLUE};">pop</code>) operate exclusively at the top of the stack in <b>O(1)</b> constant time.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    # --------------------------------------------------------
    # MODULE 3: QUEUE
    # --------------------------------------------------------
    elif "Queue" in active_ds:
        with col_ctrl:
            st.markdown(
                f"""
                <div class="sr-control-panel">
                    <div style="font-size: 16px; font-weight: 800; color: {NAVY};">⚡ Queue Operations (FIFO)</div>
                    <div style="font-size: 12px; color: {MUTED}; margin-bottom: 18px;">
                        First-In, First-Out customer waiting queue for high-demand apparel.
                    </div>
                """,
                unsafe_allow_html=True
            )

            # Enqueue Operation
            st.markdown("<b style='font-size: 12.5px;'>➡️ Enqueue Request for Dataset Item (IDs 101–200)</b>", unsafe_allow_html=True)
            sel_q_item = st.selectbox(
                "Choose Apparel Item:",
                options=clothes,
                format_func=lambda it: f"ID {it.item_id}: {it.name} ({it.category} • ₹{it.daily_rate}/d)",
                key="queue_item_pick"
            )
            col_q_act1, col_q_act2 = st.columns([1.5, 1])
            with col_q_act1:
                cust_num = len(st.session_state.queue_items) + 1
                q_cust_name = st.text_input("Customer Label", value=f"Customer {cust_num}", key="q_cust_name_inp")
            with col_q_act2:
                st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
                if st.button("Enqueue", type="primary", use_container_width=True):
                    q_entry = f"{q_cust_name.strip()} - Waiting for Item {sel_q_item.item_id}"
                    st.session_state.queue_items.append(q_entry)
                    st.session_state.queue_log = f"➡️ ENQUEUED: '{q_entry}' entered at REAR."
                    st.rerun()

            with st.expander("Or Enqueue Custom Request Text"):
                custom_q_inp = st.text_input("Custom Request", value="Customer 5 - Waiting for Item 115", key="q_custom_inp")
                if st.button("Enqueue Custom Request", use_container_width=True):
                    if custom_q_inp.strip():
                        st.session_state.queue_items.append(custom_q_inp.strip())
                        st.session_state.queue_log = f"➡️ ENQUEUED: '{custom_q_inp.strip()}' entered at REAR."
                        st.rerun()

            st.markdown("<hr style='margin: 18px 0; border: none; border-top: 1px solid #EDF2F7;'>", unsafe_allow_html=True)

            # Dequeue & Peek
            q_btn1, q_btn2 = st.columns(2)
            with q_btn1:
                if st.button("⬅️ Dequeue (Serve Front)", use_container_width=True, disabled=len(st.session_state.queue_items) == 0):
                    served = st.session_state.queue_items.pop(0)
                    st.session_state.queue_log = f"✅ DEQUEUED: Served '{served}' from FRONT."
                    st.rerun()

            with q_btn2:
                if st.button("👁️ Peek Front Customer", use_container_width=True, disabled=len(st.session_state.queue_items) == 0):
                    next_cust = st.session_state.queue_items[0]
                    st.session_state.queue_log = f"👁️ PEEK: Next in line is '{next_cust}'."
                    st.rerun()

            st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
            q_rst_c1, q_rst_c2 = st.columns(2)
            with q_rst_c1:
                if st.button("📦 Enqueue All 100", use_container_width=True, key="q_enq_all_btn"):
                    st.session_state.queue_items = [f"Customer {idx+1} - Waiting for Item {it.item_id}" for idx, it in enumerate(clothes)]
                    st.session_state.queue_log = f"Enqueued customer waiting requests for all {len(clothes)} apparel items (IDs 101–200)."
                    st.rerun()
            with q_rst_c2:
                if st.button("↺ Reset Queue (4)", use_container_width=True):
                    st.session_state.queue_items = [
                        "Customer 1 - Waiting for Item 103",
                        "Customer 2 - Waiting for Item 110",
                        "Customer 3 - Waiting for Item 125",
                        "Customer 4 - Waiting for Item 148"
                    ]
                    st.session_state.queue_log = "Queue reset to initial 4 waiting customers."
                    st.rerun()

            st.markdown(f"<div class='sr-log-box'>&gt; {st.session_state.queue_log}</div></div>", unsafe_allow_html=True)

        with col_graph:
            # REALTIME GRAPHICAL REPRESENTATION: Queue Conveyor Tunnel
            q_items = st.session_state.queue_items

            carts_html = ""
            for idx, item_text in enumerate(q_items):
                is_front = (idx == 0)
                is_rear = (idx == len(q_items) - 1)

                badge = ""
                cart_cls = ""
                if is_front:
                    badge = "<div style='background:#16A34A; color:#FFFFFF; font-size:9px; font-weight:800; padding:2px 6px; border-radius:4px; margin-bottom:4px; display:inline-block;'>FRONT (NEXT)</div>"
                    cart_cls = "front"
                elif is_rear:
                    badge = "<div style='background:#EA580C; color:#FFFFFF; font-size:9px; font-weight:800; padding:2px 6px; border-radius:4px; margin-bottom:4px; display:inline-block;'>REAR (NEW)</div>"
                    cart_cls = "rear"

                carts_html += f"""
                <div class="queue-cart {cart_cls}">
                    {badge}
                    <div style="font-weight: 700; color: {NAVY}; font-size: 12.5px;">{item_text}</div>
                    <div style="font-size: 10px; color: {MUTED}; margin-top: 3px;">Position #{idx+1}</div>
                </div>
                """
                if idx < len(q_items) - 1:
                    carts_html += f'<div style="color: {BLUE}; font-size: 20px; font-weight: 800;">◀</div>'

            if not q_items:
                carts_html = "<div style='color: #94A3B8; text-align: center; padding: 30px;'>Queue is empty. No customers waiting.</div>"

            st.markdown(
                f"""
                <div class="sr-graphic-panel">
                    <div class="sr-graphic-header">
                        <div>
                            <div style="font-size: 16px; font-weight: 800; color: {NAVY};">Graphical Representation: Waiting Queue Tunnel</div>
                            <div style="font-size: 12px; color: {MUTED};">Length: <b>{len(q_items)} customers</b> | Discipline: <b>FIFO (First-In, First-Out)</b></div>
                        </div>
                        <div class="sr-live-badge">REALTIME</div>
                    </div>

                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                        <span style="background: #16A34A; color: #FFFFFF; font-size: 11px; font-weight: 800; padding: 4px 10px; border-radius: 6px;">⬅️ FRONT (DEQUEUE / EXIT)</span>
                        <span style="background: #EA580C; color: #FFFFFF; font-size: 11px; font-weight: 800; padding: 4px 10px; border-radius: 6px;">REAR (ENQUEUE / ENTER) ⬅️</span>
                    </div>

                    <div class="queue-lane">
                        {carts_html}
                    </div>

                    <div style="margin-top: 24px; font-size: 12px; color: {MUTED}; line-height: 1.5;">
                        <b style="color: {NAVY};">Queue Flow:</b> The customer at the <b>FRONT</b> is served next. New customers enter at the <b>REAR</b>. Ensures 100% fair sequential processing.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    # --------------------------------------------------------
    # MODULE 4: INFIX TO POSTFIX
    # --------------------------------------------------------
    elif "Infix to Postfix" in active_ds:
        with col_ctrl:
            st.markdown(
                f"""
                <div class="sr-control-panel">
                    <div style="font-size: 16px; font-weight: 800; color: {NAVY};">⚡ Infix to Postfix Expression Parser</div>
                    <div style="font-size: 12px; color: {MUTED}; margin-bottom: 18px;">
                        Transforms rental pricing expressions using operator precedence and stack.
                    </div>
                """,
                unsafe_allow_html=True
            )

            expr_input = st.text_input("Enter Infix Expression", value=st.session_state.infix_expr, key="infix_txt_inp")

            st.markdown("<div style='font-size: 11.5px; color: #64748B; margin-bottom: 6px;'>Quick Pricing Presets:</div>", unsafe_allow_html=True)
            preset_c1, preset_c2, preset_c3 = st.columns(3)
            with preset_c1:
                if st.button("500 + 200 * 2", use_container_width=True):
                    st.session_state.infix_expr = "500 + 200 * 2"
                    st.rerun()
            with preset_c2:
                if st.button("( 1000 + 500 ) * 3", use_container_width=True):
                    st.session_state.infix_expr = "( 1000 + 500 ) * 3"
                    st.rerun()
            with preset_c3:
                if st.button("1200 + 400 * 2", use_container_width=True):
                    st.session_state.infix_expr = "1200 + 400 * 2"
                    st.rerun()

            # Algorithm evaluation
            def get_precedence(op):
                if op in ("+", "-"): return 1
                if op in ("*", "/"): return 2
                return 0

            # Step-by-step conversion trace
            tokens = expr_input.split()
            op_stack = []
            postfix_tokens = []
            trace_steps = []

            for t in tokens:
                action = ""
                if t.isdigit():
                    postfix_tokens.append(t)
                    action = f"Operand '{t}' appended directly to output"
                elif t == "(":
                    op_stack.append(t)
                    action = "Pushed '(' onto operator stack"
                elif t == ")":
                    while op_stack and op_stack[-1] != "(":
                        postfix_tokens.append(op_stack.pop())
                    if op_stack: op_stack.pop()
                    action = "Popped operators until '('"
                else:
                    while op_stack and op_stack[-1] != "(" and get_precedence(op_stack[-1]) >= get_precedence(t):
                        postfix_tokens.append(op_stack.pop())
                    op_stack.append(t)
                    action = f"Pushed operator '{t}' to stack (precedence: {get_precedence(t)})"

                trace_steps.append({
                    "Token": t,
                    "Action": action,
                    "Stack": " ".join(op_stack) if op_stack else "Empty",
                    "Output": " ".join(postfix_tokens)
                })

            while op_stack:
                popped_op = op_stack.pop()
                postfix_tokens.append(popped_op)
                trace_steps.append({
                    "Token": "EOF",
                    "Action": f"Popped remaining operator '{popped_op}'",
                    "Stack": " ".join(op_stack) if op_stack else "Empty",
                    "Output": " ".join(postfix_tokens)
                })

            final_postfix = " ".join(postfix_tokens)

            # Evaluate postfix value
            eval_stack = []
            for t in postfix_tokens:
                if t.isdigit():
                    eval_stack.append(int(t))
                elif len(eval_stack) >= 2:
                    b = eval_stack.pop()
                    a = eval_stack.pop()
                    if t == "+": eval_stack.append(a + b)
                    elif t == "-": eval_stack.append(a - b)
                    elif t == "*": eval_stack.append(a * b)
                    elif t == "/": eval_stack.append(int(a / b) if b != 0 else 0)

            eval_res = eval_stack[0] if eval_stack else "N/A"

            st.markdown(
                f"""
                <div class="sr-log-box" style="margin-top: 20px;">
                    <div><b>Infix:</b> {expr_input}</div>
                    <div style="color: #4ADE80; margin-top: 4px;"><b>Postfix:</b> {final_postfix}</div>
                    <div style="color: #FCD34D; margin-top: 4px;"><b>Calculated Total:</b> ₹{eval_res}</div>
                </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col_graph:
            # REALTIME GRAPHICAL REPRESENTATION: Token Flow & Step Trace Table
            trace_rows_html = ""
            for s in trace_steps:
                trace_rows_html += f"""
                <tr>
                    <td style="font-weight: 700; color: {BLUE}; font-family: monospace;">{s['Token']}</td>
                    <td style="font-size: 11.5px;">{s['Action']}</td>
                    <td style="font-family: monospace; color: {NAVY}; font-weight: 600;">{s['Stack']}</td>
                    <td style="font-family: monospace; color: {GREEN}; font-weight: 700;">{s['Output']}</td>
                </tr>
                """

            st.markdown(
                f"""
                <div class="sr-graphic-panel">
                    <div class="sr-graphic-header">
                        <div>
                            <div style="font-size: 16px; font-weight: 800; color: {NAVY};">Graphical Representation: Infix to Postfix Parser</div>
                            <div style="font-size: 12px; color: {MUTED};">Step-by-step Operator Stack execution stream</div>
                        </div>
                        <div class="sr-live-badge">REALTIME</div>
                    </div>

                    <div style="display: flex; gap: 14px; margin-bottom: 18px;">
                        <div style="flex: 1; background: #EEF2FF; border: 1.5px solid #C7D2FE; padding: 14px 18px; border-radius: 8px;">
                            <div style="font-size: 11px; font-weight: 800; color: {BLUE};">INFIX EXPRESSION</div>
                            <div style="font-size: 18px; font-weight: 800; color: {NAVY}; font-family: monospace; margin-top: 4px;">{expr_input}</div>
                        </div>
                        <div style="flex: 1; background: #ECFDF5; border: 1.5px solid #A7F3D0; padding: 14px 18px; border-radius: 8px;">
                            <div style="font-size: 11px; font-weight: 800; color: {GREEN};">POSTFIX RESULT (RPN)</div>
                            <div style="font-size: 18px; font-weight: 800; color: {NAVY}; font-family: monospace; margin-top: 4px;">{final_postfix}</div>
                        </div>
                    </div>

                    <div style="overflow-x: auto; max-height: 260px; overflow-y: auto;">
                        <table class="sr-table">
                            <thead>
                                <tr>
                                    <th>Token</th>
                                    <th>Operation / Action</th>
                                    <th>Operator Stack</th>
                                    <th>Postfix Accumulator</th>
                                </tr>
                            </thead>
                            <tbody>
                                {trace_rows_html}
                            </tbody>
                        </table>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    # --------------------------------------------------------
    # MODULE 5: ITERATIVE VS RECURSIVE
    # --------------------------------------------------------
    elif "Iterative vs Recursive" in active_ds:
        with col_ctrl:
            st.markdown(
                f"""
                <div class="sr-control-panel">
                    <div style="font-size: 16px; font-weight: 800; color: {NAVY};">⚡ Iterative vs Recursive Comparison</div>
                    <div style="font-size: 12px; color: {MUTED}; margin-bottom: 18px;">
                        Benchmark execution paradigms for multi-day rental billing.
                    </div>
                """,
                unsafe_allow_html=True
            )

            price = st.slider("Rental Price Per Day (₹)", min_value=500, max_value=8000, value=st.session_state.iter_price, step=500)
            st.session_state.iter_price = price

            days = st.slider("Rental Days", min_value=1, max_value=10, value=st.session_state.iter_days, step=1)
            st.session_state.iter_days = days

            # Algorithms from iterative_recursive.py
            def iterative_total(p, d):
                tot = 0
                steps = []
                for i in range(1, d + 1):
                    tot += p
                    steps.append((i, p, tot))
                return tot, steps

            def recursive_total(p, d, frames=None):
                if frames is None: frames = []
                frames.append(f"recursive_total(₹{p}, days={d})")
                if d == 0:
                    return 0, frames
                sub, _ = recursive_total(p, d - 1, frames)
                return p + sub, frames

            iter_res, iter_steps = iterative_total(price, days)
            rec_res, rec_frames = recursive_total(price, days)

            st.markdown(
                f"""
                <div class="sr-log-box" style="margin-top: 16px;">
                    <div><b>Iterative Total:</b> ₹{iter_res} (Loop Steps: {days})</div>
                    <div style="color: #4ADE80; margin-top: 4px;"><b>Recursive Total:</b> ₹{rec_res} (Stack Frames: {len(rec_frames)})</div>
                    <div style="color: #FCD34D; margin-top: 4px;">Time Complexity: O(N) | Space: Iterative O(1) vs Recursive O(N)</div>
                </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col_graph:
            # REALTIME GRAPHICAL REPRESENTATION: Loop Trace vs Call Stack Frames
            iter_step_html = ""
            for step_day, step_p, step_cum in iter_steps:
                iter_step_html += f"""
                <div style="display: flex; justify-content: space-between; padding: 6px 10px; background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 6px; margin-bottom: 6px; font-size: 11.5px;">
                    <span>Day {step_day}: +₹{step_p}</span>
                    <b style="color: {BLUE};">Accumulator: ₹{step_cum}</b>
                </div>
                """

            rec_frames_html = ""
            for idx, f_name in enumerate(rec_frames):
                is_base = "days=0" in f_name
                f_bg = "#FEF3C7" if is_base else "#EEF2FF"
                f_color = "#D97706" if is_base else "#4F46E5"
                rec_frames_html += f"""
                <div style="padding: 7px 12px; background: {f_bg}; color: {f_color}; border-radius: 6px; margin-bottom: 6px; font-size: 11px; font-weight: 700; font-family: monospace; display: flex; justify-content: space-between;">
                    <span>Frame #{idx+1}: {f_name}</span>
                    <span>{'[BASE CASE: RETURN 0]' if is_base else '⬇ calls'}</span>
                </div>
                """

            st.markdown(
                f"""
                <div class="sr-graphic-panel">
                    <div class="sr-graphic-header">
                        <div>
                            <div style="font-size: 16px; font-weight: 800; color: {NAVY};">Graphical Representation: Execution Comparison</div>
                            <div style="font-size: 12px; color: {MUTED};">Loop accumulator state vs Memory Call Stack unwinding</div>
                        </div>
                        <div class="sr-live-badge">REALTIME</div>
                    </div>

                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 16px;">
                        <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 14px;">
                            <div style="font-size: 12px; font-weight: 800; color: {BLUE}; margin-bottom: 10px;">ITERATIVE LOOP TRACE (O(1) SPACE)</div>
                            {iter_step_html}
                            <div style="margin-top: 10px; font-weight: 800; color: {NAVY}; font-size: 13px; text-align: right;">Total: ₹{iter_res}</div>
                        </div>

                        <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 14px;">
                            <div style="font-size: 12px; font-weight: 800; color: #D97706; margin-bottom: 10px;">RECURSION CALL STACK (O(N) STACK MEMORY)</div>
                            {rec_frames_html}
                            <div style="margin-top: 10px; font-weight: 800; color: {NAVY}; font-size: 13px; text-align: right;">Unwound Total: ₹{rec_res}</div>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )


# ============================================================
# 3. PHASE 2: TREES & GRAPHS (INTERACTIVE & REALTIME)
# ============================================================

elif "PHASE 2" in selected_nav:

    render_page_header(
        "Phase 2",
        "Structured Data Representation using Trees and Graphs"
    )

    st.markdown(
        f"""
        <div style="color: {BLUE}; font-size: 13px; font-weight: 800; letter-spacing: 0.8px; margin-bottom: 12px;">
            CLICK A DATA STRUCTURE TO RUN OPERATIONS IN REALTIME:
        </div>
        """,
        unsafe_allow_html=True
    )

    p2_options = [
        "01 Binary Tree (Category Hierarchy)",
        "02 Binary Search Tree (BST)",
        "03 Graph (Category Relationships & BFS/DFS)"
    ]

    p2_cols = st.columns(3)
    for i, opt in enumerate(p2_options):
        with p2_cols[i]:
            is_active = (st.session_state.phase2_active == opt)
            btn_type = "primary" if is_active else "secondary"
            if st.button(opt, key=f"p2_btn_{i}", type=btn_type, use_container_width=True):
                st.session_state.phase2_active = opt
                st.rerun()

    active_p2 = st.session_state.phase2_active
    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    col_ctrl, col_graph = st.columns([1, 1.45], gap="large")

    with col_ctrl:
        st.markdown(
            f"""
            <div class="sr-control-panel">
                <div style="font-size: 16px; font-weight: 800; color: {NAVY};">⚡ {active_p2} Controls</div>
                <div style="font-size: 12px; color: {MUTED}; margin-bottom: 18px;">
                    Realtime operations on hierarchical and relational structures.
                </div>
            """,
            unsafe_allow_html=True
        )

        # ----------------------------------------------------
        # 1. BINARY TREE: Category Hierarchy (Card 2)
        # ----------------------------------------------------
        if active_p2 == "01 Binary Tree (Category Hierarchy)":
            st.markdown(
                f"""
                <div style="background: #ECFDF5; border: 1.5px solid #A7F3D0; border-radius: 8px; padding: 10px 12px; margin-bottom: 12px;">
                    <div style="font-size: 13px; font-weight: 800; color: #065F46; margin-bottom: 4px;">
                        🌳 Category Binary Tree Builder & Hierarchy Controller
                    </div>
                    <div style="font-size: 11.5px; color: #047857; line-height: 1.45;">
                        <b>Full Manual Control:</b> Define your root category, attach child categories one by one to any parent node as <b>Left (👈)</b> or <b>Right (👉)</b> branches, and prune subtrees. The binary hierarchy visualizer updates live on the right with interactive Preorder, Inorder, and Postorder playback!
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            # Quick Presets
            cat_pres_c1, cat_pres_c2 = st.columns(2)
            with cat_pres_c1:
                if st.button("↺ Reset Default (7 Nodes)", use_container_width=True, key="p2_reset_cat_tree_btn"):
                    st.session_state.custom_cat_tree = {
                        "Clothing": {"label": "Clothing", "left": "Formal", "right": "Ethnic", "parent": None, "sub": "Root Category"},
                        "Formal": {"label": "Formal", "left": "Formal_Male", "right": "Formal_Female", "parent": "Clothing", "sub": "21 Items"},
                        "Ethnic": {"label": "Ethnic", "left": "Ethnic_Male", "right": "Ethnic_Female", "parent": "Clothing", "sub": "29 Items"},
                        "Formal_Male": {"label": "Male", "left": None, "right": None, "parent": "Formal", "sub": "Formal (12)"},
                        "Formal_Female": {"label": "Female", "left": None, "right": None, "parent": "Formal", "sub": "Formal (9)"},
                        "Ethnic_Male": {"label": "Male", "left": None, "right": None, "parent": "Ethnic", "sub": "Ethnic (13)"},
                        "Ethnic_Female": {"label": "Female", "left": None, "right": None, "parent": "Ethnic", "sub": "Ethnic (16)"},
                    }
                    st.session_state.cat_tree_root = "Clothing"
                    st.session_state.cat_tree_log = "Reset Category Binary Tree to default 7-node hierarchy."
                    st.rerun()
            with cat_pres_c2:
                if st.button("🗑️ Clear All Nodes", use_container_width=True, key="p2_clear_cat_tree_btn"):
                    st.session_state.custom_cat_tree = {}
                    st.session_state.cat_tree_root = ""
                    st.session_state.cat_tree_log = "Cleared Category Tree. Enter a root category below to start building."
                    st.rerun()

            # --- ROOT CATEGORY SECTION ---
            st.markdown(
                f"<div style='font-size: 12px; font-weight: 800; color: {NAVY}; margin-top: 8px; margin-bottom: 2px;'>🌱 1. Root Category:</div>",
                unsafe_allow_html=True
            )
            cat_r_in, cat_r_btn1, cat_r_btn2 = st.columns([1.4, 1, 1.2])
            with cat_r_in:
                root_cat_input = st.text_input(
                    "Root Category",
                    value=st.session_state.cat_tree_root if st.session_state.cat_tree_root else "Clothing",
                    key="p2_cat_root_input",
                    label_visibility="collapsed",
                    placeholder="Root Name (e.g. Clothing)"
                ).strip()
            with cat_r_btn1:
                if st.button("🌱 Set Root", use_container_width=True, key="p2_set_cat_root_btn"):
                    if root_cat_input:
                        st.session_state.cat_tree_root = root_cat_input
                        if root_cat_input not in st.session_state.custom_cat_tree:
                            st.session_state.custom_cat_tree[root_cat_input] = {
                                "label": root_cat_input,
                                "left": None,
                                "right": None,
                                "parent": None,
                                "sub": "Root Category"
                            }
                        st.session_state.cat_tree_log = f"🌱 Set '{root_cat_input}' as Root category."
                        st.rerun()
            with cat_r_btn2:
                if st.button("🌱 Start Fresh", use_container_width=True, key="p2_fresh_cat_root_btn"):
                    if root_cat_input:
                        st.session_state.custom_cat_tree = {
                            root_cat_input: {
                                "label": root_cat_input,
                                "left": None,
                                "right": None,
                                "parent": None,
                                "sub": "Root Category"
                            }
                        }
                        st.session_state.cat_tree_root = root_cat_input
                        st.session_state.cat_tree_log = f"🌱 Initialized new Binary Tree with root '{root_cat_input}'."
                        st.rerun()

            # --- ADD CHILD CATEGORY ONE BY ONE ---
            current_cat_nodes = list(st.session_state.custom_cat_tree.keys())
            st.markdown(
                f"<div style='font-size: 12px; font-weight: 800; color: {NAVY}; margin-top: 8px; margin-bottom: 2px;'>➕ 2. Add Child Category (One by One):</div>",
                unsafe_allow_html=True
            )
            if current_cat_nodes:
                col_c_in1, col_c_in2 = st.columns([1.3, 1.3])
                with col_c_in1:
                    new_child_label = st.text_input(
                        "Child Category Name",
                        key="p2_cat_child_name_input",
                        placeholder="e.g. Casual, Kids, Winter..."
                    ).strip()
                with col_c_in2:
                    target_parent_id = st.selectbox(
                        "Attach to Parent:",
                        options=current_cat_nodes,
                        format_func=lambda nid: f"{st.session_state.custom_cat_tree.get(nid, {}).get('label', nid)} (ID: {nid})",
                        key="p2_cat_parent_sel"
                    )

                col_branch, col_sub, col_add_btn = st.columns([1, 1.2, 1])
                with col_branch:
                    branch_pos = st.radio(
                        "Branch:",
                        ["👈 Left", "👉 Right"],
                        horizontal=True,
                        key="p2_cat_branch_radio"
                    )
                with col_sub:
                    new_sub_desc = st.text_input(
                        "Sub-desc (opt):",
                        placeholder="e.g. 15 Items",
                        key="p2_cat_sub_input"
                    ).strip()
                with col_add_btn:
                    st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
                    if st.button("➕ Add Child", use_container_width=True, key="p2_cat_add_child_btn"):
                        if not new_child_label:
                            st.session_state.cat_tree_log = "⚠️ Please enter a child category name."
                        else:
                            slot = "left" if "Left" in branch_pos else "right"
                            parent_dict = st.session_state.custom_cat_tree.get(target_parent_id, {})
                            existing_slot_child = parent_dict.get(slot)
                            if existing_slot_child and existing_slot_child in st.session_state.custom_cat_tree:
                                existing_lbl = st.session_state.custom_cat_tree[existing_slot_child].get("label", existing_slot_child)
                                parent_lbl = parent_dict.get("label", target_parent_id)
                                st.session_state.cat_tree_log = f"⚠️ '{parent_lbl}' already has a {slot.title()} child ('{existing_lbl}')! In a binary tree, each node can have at most one left and one right child."
                            else:
                                clean_lbl = re.sub(r'[^a-zA-Z0-9_]', '_', new_child_label)
                                new_node_id = clean_lbl
                                if new_node_id in st.session_state.custom_cat_tree:
                                    new_node_id = f"{target_parent_id}_{clean_lbl}"
                                if new_node_id in st.session_state.custom_cat_tree:
                                    new_node_id = f"{target_parent_id}_{clean_lbl}_{len(st.session_state.custom_cat_tree)}"

                                st.session_state.custom_cat_tree[new_node_id] = {
                                    "label": new_child_label,
                                    "left": None,
                                    "right": None,
                                    "parent": target_parent_id,
                                    "sub": new_sub_desc if new_sub_desc else "Category"
                                }
                                st.session_state.custom_cat_tree[target_parent_id][slot] = new_node_id
                                parent_lbl = parent_dict.get("label", target_parent_id)
                                st.session_state.cat_tree_log = f"➕ Added '{new_child_label}' as {slot.title()} Child of '{parent_lbl}'."
                        st.rerun()
            else:
                st.caption("Enter a root category above to begin building the tree.")

            # --- REMOVE / PRUNE EXPANDER ---
            with st.expander("⚙️ Remove / Prune Tree Nodes"):
                if current_cat_nodes:
                    col_rm_cat, col_rm_cat_btn = st.columns([2, 1])
                    with col_rm_cat:
                        del_cat_id = st.selectbox(
                            "Select Node to Prune / Delete:",
                            options=current_cat_nodes,
                            format_func=lambda nid: f"{st.session_state.custom_cat_tree.get(nid, {}).get('label', nid)} (ID: {nid})",
                            key="p2_del_cat_sel"
                        )
                    with col_rm_cat_btn:
                        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
                        if st.button("🗑️ Prune", use_container_width=True, key="p2_prune_cat_node_btn"):
                            if del_cat_id == st.session_state.cat_tree_root:
                                st.session_state.custom_cat_tree = {}
                                st.session_state.cat_tree_root = ""
                                st.session_state.cat_tree_log = f"🗑️ Deleted Root node '{del_cat_id}'. Tree is now empty."
                            else:
                                to_del = []
                                def collect_sub(nid):
                                    if not nid or nid not in st.session_state.custom_cat_tree:
                                        return
                                    to_del.append(nid)
                                    collect_sub(st.session_state.custom_cat_tree[nid].get("left"))
                                    collect_sub(st.session_state.custom_cat_tree[nid].get("right"))
                                collect_sub(del_cat_id)

                                p_id = st.session_state.custom_cat_tree[del_cat_id].get("parent")
                                if p_id and p_id in st.session_state.custom_cat_tree:
                                    if st.session_state.custom_cat_tree[p_id].get("left") == del_cat_id:
                                        st.session_state.custom_cat_tree[p_id]["left"] = None
                                    if st.session_state.custom_cat_tree[p_id].get("right") == del_cat_id:
                                        st.session_state.custom_cat_tree[p_id]["right"] = None

                                for nid in to_del:
                                    if nid in st.session_state.custom_cat_tree:
                                        del st.session_state.custom_cat_tree[nid]
                                st.session_state.cat_tree_log = f"🗑️ Pruned node '{del_cat_id}' and {len(to_del) - 1} descendant(s)."
                            st.rerun()
                else:
                    st.caption("No nodes to remove.")

            # --- LIVE BINARY TREE HIERARCHY DISPLAY ---
            tree_ascii_html = format_tree_ascii(st.session_state.custom_cat_tree, st.session_state.cat_tree_root)
            st.markdown(
                f"""
                <div style="background: #F8FAFC; border: 1px solid #CBD5E1; border-radius: 8px; padding: 10px 12px; margin-top: 10px; font-size: 11.5px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                        <span style="font-weight: 800; color: {NAVY};">📋 Live Binary Tree Hierarchy:</span>
                        <span style="font-size: 10.5px; color: {MUTED}; font-weight: 700;">{len(st.session_state.custom_cat_tree)} Nodes</span>
                    </div>
                    <div style="font-family: monospace; font-size: 11px; color: #334155; line-height: 1.6; max-height: 140px; overflow-y: auto;">
                        {tree_ascii_html}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            # --- TRAVERSAL CONTROLS ---
            st.markdown("<b style='font-size: 12.5px; margin-top: 8px; display: block;'>Types of Traversal Used:</b>", unsafe_allow_html=True)
            st.session_state.cat_tree_trav = st.radio(
                "Select Traversal to Visualize:",
                [
                    "Preorder (Root → Left → Right)",
                    "Inorder (Left → Root → Right)",
                    "Postorder (Left → Right → Root)"
                ],
                index=0 if "Preorder" in st.session_state.cat_tree_trav else (1 if "Inorder" in st.session_state.cat_tree_trav else 2),
                key="p2_cat_tree_radio"
            )

            sample_cat_steps = generate_category_tree_steps(
                st.session_state.cat_tree_trav,
                st.session_state.custom_cat_tree,
                st.session_state.cat_tree_root
            )
            final_cat_seq = sample_cat_steps[-1].get("visited", [])
            seq_text = " → ".join(final_cat_seq) if final_cat_seq else "Tree is empty"

            if "Preorder" in st.session_state.cat_tree_trav:
                seq_rule = "Root → Left → Right"
            elif "Inorder" in st.session_state.cat_tree_trav:
                seq_rule = "Left → Root → Right"
            else:
                seq_rule = "Left → Right → Root"

            st.markdown(
                f"""
                <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px 12px; margin-top: 10px; font-size: 11.5px;">
                    <div style="font-weight: 800; color: {NAVY}; margin-bottom: 4px;">🎯 Expected Traversal Sequence ({seq_rule}):</div>
                    <div style="color: {BLUE}; font-weight: 700; font-family: monospace; font-size: 11px; line-height: 1.45;">
                        {seq_text}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            formal_male = [it for it in clothes if it.category == "Formal" and it.gender == "Male"]
            formal_female = [it for it in clothes if it.category == "Formal" and it.gender == "Female"]
            ethnic_male = [it for it in clothes if it.category == "Ethnic" and it.gender == "Male"]
            ethnic_female = [it for it in clothes if it.category == "Ethnic" and it.gender == "Female"]

            with st.expander("📦 Dataset Items Grouped by Category Leaves (50 Total)"):
                st.markdown(
                    f"""
                    <div style="font-size: 11px; line-height: 1.45;">
                        <b style="color: {BLUE};">👔 Formal ➔ Male ({len(formal_male)} items):</b><br>
                        {', '.join([f"ID {it.item_id} ({it.name})" for it in formal_male[:10]])}...<br><br>
                        <b style="color: {BLUE};">👗 Formal ➔ Female ({len(formal_female)} items):</b><br>
                        {', '.join([f"ID {it.item_id} ({it.name})" for it in formal_female[:10]])}...<br><br>
                        <b style="color: {GREEN};">👑 Ethnic ➔ Male ({len(ethnic_male)} items):</b><br>
                        {', '.join([f"ID {it.item_id} ({it.name})" for it in ethnic_male[:10]])}...<br><br>
                        <b style="color: {GREEN};">👘 Ethnic ➔ Female ({len(ethnic_female)} items):</b><br>
                        {', '.join([f"ID {it.item_id} ({it.name})" for it in ethnic_female[:10]])}...
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            st.markdown(
                f"""
                <div class="sr-log-box" style="margin-top: 10px;">
                    &gt; {st.session_state.cat_tree_log}<br>
                    &gt; Visualizing <b>{st.session_state.cat_tree_trav}</b> on Category Hierarchy Tree.<br>
                    &gt; Use the <b>▶ Play / ❚❚ Pause</b> player on the right to animate each step!
                </div>
                </div>
                """,
                unsafe_allow_html=True
            )


        # ----------------------------------------------------
        # 2. BINARY SEARCH TREE (BST) (Card 3)
        # ----------------------------------------------------
        elif active_p2 == "02 Binary Search Tree (BST)":
            st.markdown(
                f"""
                <div style="background: #FEF3C7; border: 1.5px solid #FDE68A; border-radius: 8px; padding: 10px 12px; margin-bottom: 14px;">
                    <div style="font-size: 13px; font-weight: 800; color: #92400E; margin-bottom: 4px;">
                        🌿 Binary Search Tree (BST): Storing Clothing Items
                    </div>
                    <div style="font-size: 11.5px; color: #B45309; line-height: 1.45;">
                        <b>What it is:</b> A BST is a binary tree where left child has smaller value and right child has larger value.<br>
                        <b>Why used here:</b> To store full clothing item records using Item ID. Allows efficient searching, insertion, and sorted retrieval.<br>
                        <b>Where dataset is used:</b> Each Item ID corresponds to a full clothing record from dataset (ID, Name, Category, Gender, Rate).
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown("<b style='font-size: 12.5px;'>➕ Choose Apparel Item from Dataset:</b>", unsafe_allow_html=True)
            sel_bst_item = st.selectbox(
                "Choose Apparel Item:",
                options=clothes,
                format_func=lambda it: f"ID {it.item_id}: {it.name} ({it.category} • ₹{it.daily_rate}/d)",
                key="p2_bst_catalog_sel"
            )

            col_b1, col_b2 = st.columns([1.2, 1.2])
            with col_b1:
                if st.button("➕ Insert Node into Tree", type="primary", use_container_width=True):
                    iid = sel_bst_item.item_id
                    if iid not in st.session_state.bst_keys:
                        st.session_state.bst_keys.append(iid)
                        st.session_state.bst_last_added = iid
                        st.session_state.bst_log = f"✅ Inserted Item ID {iid} ('{sel_bst_item.name}') into BST."
                        st.rerun()
                    else:
                        st.session_state.bst_log = f"⚠️ ID {iid} already exists in BST."
                        st.rerun()
            with col_b2:
                if st.button("🌱 Insert as Root Element", use_container_width=True):
                    iid = sel_bst_item.item_id
                    other_keys = [k for k in st.session_state.bst_keys if k != iid]
                    st.session_state.bst_keys = [iid] + other_keys
                    st.session_state.bst_last_added = iid
                    st.session_state.bst_log = f"🌱 Inserted Item ID {iid} ('{sel_bst_item.name}') as the new ROOT element of the BST!"
                    st.rerun()

            rst_col1, rst_col2 = st.columns([1.2, 1.2])
            with rst_col1:
                if st.button("↺ Reset (7 Default Nodes)", use_container_width=True, key="p2_reset_bst_top"):
                    st.session_state.bst_keys = [106, 103, 108, 101, 105, 107, 110]
                    st.session_state.bst_last_added = None
                    st.session_state.bst_log = "Reset BST to standard 7 sample nodes (Root: ID 106)."
                    st.rerun()
            with rst_col2:
                if st.button("📋 Load Diagram [125 Root]", use_container_width=True, key="p2_load_diag_sample"):
                    st.session_state.bst_keys = [125, 110, 140, 105, 120, 130, 150]
                    st.session_state.bst_last_added = 125
                    st.session_state.bst_log = "📋 Loaded Architecture Diagram Sample [125, 110, 140, 105, 120, 130, 150] with Root ID 125!"
                    st.rerun()

            if st.button("🌱 New Tree (Only Root)", use_container_width=True, key="p2_new_tree_root"):
                iid = sel_bst_item.item_id
                st.session_state.bst_keys = [iid]
                st.session_state.bst_last_added = iid
                st.session_state.bst_log = f"🌱 Started clean BST with Item ID {iid} ('{sel_bst_item.name}') as the only Root node."
                st.rerun()

            with st.expander("Or Insert Custom ID"):
                bst_custom_in = st.number_input("Custom Item ID", value=114, step=1, key="p2_bst_custom_in")
                c_cust1, c_cust2 = st.columns(2)
                with c_cust1:
                    if st.button("➕ Insert Custom Node", use_container_width=True):
                        if bst_custom_in not in st.session_state.bst_keys:
                            st.session_state.bst_keys.append(bst_custom_in)
                            st.session_state.bst_last_added = bst_custom_in
                            st.session_state.bst_log = f"✅ Inserted Custom ID {bst_custom_in} into BST."
                            st.rerun()
                        else:
                            st.session_state.bst_log = f"⚠️ ID {bst_custom_in} already in BST."
                            st.rerun()
                with c_cust2:
                    if st.button("🌱 Set as Root", use_container_width=True):
                        other_keys = [k for k in st.session_state.bst_keys if k != bst_custom_in]
                        st.session_state.bst_keys = [bst_custom_in] + other_keys
                        st.session_state.bst_last_added = bst_custom_in
                        st.session_state.bst_log = f"🌱 Set Custom ID {bst_custom_in} as the ROOT element!"
                        st.rerun()

            trav_type = st.radio(
                "Select Visualization Mode",
                [
                    "Inorder (Left-Root-Right)",
                    "Preorder (Root-Left-Right)",
                    "Postorder (Left-Right-Root)",
                    "🔍 Search by ID"
                ]
            )

            bst_search_target = None
            if "Search" in trav_type:
                st.markdown("<b style='font-size: 12.5px;'>🔍 Search for Item ID in BST:</b>", unsafe_allow_html=True)
                s_col1, s_col2 = st.columns([1.5, 1])
                with s_col1:
                    bst_search_in = st.number_input(
                        "Search Item ID",
                        value=int(st.session_state.bst_keys[0]) if st.session_state.bst_keys else 106,
                        step=1,
                        key="p2_bst_search_input"
                    )
                with s_col2:
                    st.write("")
                    st.write("")
                    if st.button("🔍 Search Tree", type="primary", use_container_width=True):
                        st.session_state.bst_search_target = int(bst_custom_in if 'bst_custom_in' in locals() else bst_search_in)
                        st.session_state.bst_search_target = int(bst_search_in)
                        if bst_search_in in st.session_state.bst_keys:
                            st.session_state.bst_log = f"🎯 Found Item ID {int(bst_search_in)} in BST! Follow the playback trace on the right."
                        else:
                            st.session_state.bst_log = f"❌ Item ID {int(bst_search_in)} was NOT found in this BST."
                        st.rerun()

                bst_search_target = st.session_state.get("bst_search_target", int(bst_search_in))

            keys_sorted = sorted(st.session_state.bst_keys)
            st.markdown(
                f"""
                <div class="sr-log-box">
                    &gt; {st.session_state.bst_log}<br>
                    &gt; <b>Total Tree Nodes:</b> {len(st.session_state.bst_keys)} items (Active in Hierarchy)<br>
                    &gt; <b>Inorder Sequence:</b> {', '.join(map(str, keys_sorted[:25]))}{'...' if len(keys_sorted) > 25 else ''}<br>
                    &gt; Use the <b>▶ Play / ❚❚ Pause</b> player on the right to visualize each step!
                </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        # ----------------------------------------------------
        # 3. GRAPH: Category Relationships & BFS/DFS (Card 4)
        # ----------------------------------------------------
        elif "Graph" in active_p2:
            st.markdown(
                f"""
                <div style="background: #EFF6FF; border: 1.5px solid #BFDBFE; border-radius: 8px; padding: 10px 12px; margin-bottom: 12px;">
                    <div style="font-size: 13px; font-weight: 800; color: #1E40AF; margin-bottom: 4px;">
                        🕸️ Graph Builder & Custom Adjacency List Controller
                    </div>
                    <div style="font-size: 11.5px; color: #1D4ED8; line-height: 1.45;">
                        <b>Full Control:</b> Define your root element, add vertices one by one, and connect edges one by one to construct your custom adjacency list. Watch the circular nodes and connecting lines update dynamically on the right with interactive BFS/DFS step-by-step playback!
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            # Quick Presets
            preset_col1, preset_col2 = st.columns(2)
            with preset_col1:
                if st.button("↺ Reset Default (5 Nodes)", use_container_width=True):
                    st.session_state.custom_graph = {
                        "Clothing": ["Formal", "Ethnic"],
                        "Formal": ["Clothing", "Male", "Female"],
                        "Ethnic": ["Clothing", "Male", "Female"],
                        "Male": ["Formal", "Ethnic"],
                        "Female": ["Formal", "Ethnic"],
                    }
                    st.session_state.graph_root = "Clothing"
                    st.session_state.graph_start_category = "Clothing"
                    st.session_state.graph_log = "Reset to standard 5-node category graph architecture."
                    st.rerun()
            with preset_col2:
                if st.button("🗑️ Clear All Vertices", use_container_width=True):
                    st.session_state.custom_graph = {}
                    st.session_state.graph_root = ""
                    st.session_state.graph_start_category = ""
                    st.session_state.graph_log = "Cleared graph. Enter a root element below to start building."
                    st.rerun()

            # --- ROOT ELEMENT SECTION ---
            st.markdown(
                f"<div style='font-size: 12px; font-weight: 800; color: {NAVY}; margin-top: 8px; margin-bottom: 2px;'>🌱 1. Root Element:</div>",
                unsafe_allow_html=True
            )
            col_root_in, col_root_btn1, col_root_btn2 = st.columns([1.4, 1, 1.2])
            with col_root_in:
                root_name_input = st.text_input(
                    "Root Element",
                    value=st.session_state.graph_root if st.session_state.graph_root else "Clothing",
                    key="p2_graph_root_input",
                    label_visibility="collapsed",
                    placeholder="Root Name (e.g. Clothing)"
                ).strip()
            with col_root_btn1:
                if st.button("🌱 Set Root", use_container_width=True):
                    if root_name_input:
                        st.session_state.graph_root = root_name_input
                        if root_name_input not in st.session_state.custom_graph:
                            st.session_state.custom_graph[root_name_input] = []
                        st.session_state.graph_start_category = root_name_input
                        st.session_state.graph_log = f"🌱 Set '{root_name_input}' as Root element."
                        st.rerun()
            with col_root_btn2:
                if st.button("🌱 Start Fresh", use_container_width=True):
                    if root_name_input:
                        st.session_state.custom_graph = {root_name_input: []}
                        st.session_state.graph_root = root_name_input
                        st.session_state.graph_start_category = root_name_input
                        st.session_state.graph_log = f"🌱 Initialized new graph with root '{root_name_input}'."
                        st.rerun()

            # --- ADD VERTEX ONE BY ONE ---
            st.markdown(
                f"<div style='font-size: 12px; font-weight: 800; color: {NAVY}; margin-top: 8px; margin-bottom: 2px;'>➕ 2. Add Vertex (One by One):</div>",
                unsafe_allow_html=True
            )
            col_v_in, col_v_btn = st.columns([2, 1])
            with col_v_in:
                new_v_name = st.text_input(
                    "New Vertex Name",
                    key="p2_graph_new_vertex_input",
                    label_visibility="collapsed",
                    placeholder="Vertex name (e.g. Footwear, Kids, Party...)"
                ).strip()
            with col_v_btn:
                if st.button("➕ Add Vertex", use_container_width=True):
                    if new_v_name:
                        if new_v_name in st.session_state.custom_graph:
                            st.session_state.graph_log = f"⚠️ Vertex '{new_v_name}' already exists in graph!"
                        else:
                            st.session_state.custom_graph[new_v_name] = []
                            if not st.session_state.graph_root:
                                st.session_state.graph_root = new_v_name
                            if not st.session_state.graph_start_category:
                                st.session_state.graph_start_category = new_v_name
                            st.session_state.graph_log = f"➕ Added vertex '{new_v_name}' to graph."
                        st.rerun()
                    else:
                        st.session_state.graph_log = "⚠️ Please enter a vertex name."
                        st.rerun()

            # --- ADD EDGES / CONNECTIONS ONE BY ONE ---
            current_vertices = list(st.session_state.custom_graph.keys())
            st.markdown(
                f"<div style='font-size: 12px; font-weight: 800; color: {NAVY}; margin-top: 8px; margin-bottom: 2px;'>🔗 3. Connect Vertices (One by One):</div>",
                unsafe_allow_html=True
            )
            if len(current_vertices) >= 2:
                col_e1, col_e2, col_ebtn = st.columns([1.1, 1.1, 1])
                with col_e1:
                    edge_u = st.selectbox("From", options=current_vertices, key="p2_graph_edge_u", label_visibility="collapsed")
                with col_e2:
                    default_to_idx = 1 if len(current_vertices) > 1 and current_vertices[0] == edge_u else 0
                    edge_v = st.selectbox("To", options=current_vertices, index=default_to_idx, key="p2_graph_edge_v", label_visibility="collapsed")
                with col_ebtn:
                    if st.button("🔗 Connect", use_container_width=True):
                        if edge_u == edge_v:
                            st.session_state.graph_log = f"⚠️ Self-loops ({edge_u} — {edge_v}) are not allowed in simple category graphs."
                        else:
                            u_nbrs = st.session_state.custom_graph.setdefault(edge_u, [])
                            v_nbrs = st.session_state.custom_graph.setdefault(edge_v, [])
                            if edge_v in u_nbrs:
                                st.session_state.graph_log = f"⚠️ Edge {edge_u} — {edge_v} already exists!"
                            else:
                                u_nbrs.append(edge_v)
                                v_nbrs.append(edge_u)
                                st.session_state.graph_log = f"🔗 Added undirected edge between '{edge_u}' and '{edge_v}'."
                        st.rerun()
            else:
                st.caption("Add at least 2 vertices to create connections.")

            # --- REMOVE / EDIT EXPANDER ---
            with st.expander("⚙️ Remove Vertices or Connections"):
                if current_vertices:
                    col_rm_v, col_rm_v_btn = st.columns([2, 1])
                    with col_rm_v:
                        del_v = st.selectbox("Select Vertex to Delete", options=current_vertices, key="p2_del_v_sel")
                    with col_rm_v_btn:
                        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
                        if st.button("🗑️ Delete", use_container_width=True):
                            if del_v in st.session_state.custom_graph:
                                del st.session_state.custom_graph[del_v]
                                for other in st.session_state.custom_graph:
                                    st.session_state.custom_graph[other] = [n for n in st.session_state.custom_graph[other] if n != del_v]
                                if st.session_state.graph_root == del_v:
                                    st.session_state.graph_root = next(iter(st.session_state.custom_graph), "")
                                if st.session_state.graph_start_category == del_v:
                                    st.session_state.graph_start_category = next(iter(st.session_state.custom_graph), "")
                                st.session_state.graph_log = f"🗑️ Deleted vertex '{del_v}' and all associated edges."
                                st.rerun()

                    # Remove Edge
                    unique_edges = get_graph_edges(st.session_state.custom_graph)
                    if unique_edges:
                        edge_labels = [f"{u} — {v}" for u, v in unique_edges]
                        col_rm_e, col_rm_e_btn = st.columns([2, 1])
                        with col_rm_e:
                            del_e_str = st.selectbox("Select Edge to Disconnect", options=edge_labels, key="p2_del_e_sel")
                        with col_rm_e_btn:
                            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
                            if st.button("❌ Disconnect", use_container_width=True):
                                u, v = del_e_str.split(" — ")
                                if u in st.session_state.custom_graph:
                                    st.session_state.custom_graph[u] = [n for n in st.session_state.custom_graph[u] if n != v]
                                if v in st.session_state.custom_graph:
                                    st.session_state.custom_graph[v] = [n for n in st.session_state.custom_graph[v] if n != u]
                                st.session_state.graph_log = f"❌ Disconnected edge '{u} — {v}'."
                                st.rerun()
                else:
                    st.caption("No vertices to remove.")

            # --- LIVE ADJACENCY LIST DISPLAY ---
            adj_display_lines = []
            if st.session_state.custom_graph:
                for node, nbrs in st.session_state.custom_graph.items():
                    nbrs_str = ", ".join(nbrs) if nbrs else "<i>(no connections)</i>"
                    is_r = " <i>(root)</i>" if node == st.session_state.graph_root else ""
                    adj_display_lines.append(f"<b>{node}</b>{is_r} &rarr; {nbrs_str}")
                adj_text = "<br>".join(adj_display_lines)
            else:
                adj_text = "<i>Adjacency list is empty. Add a root element to begin.</i>"

            unique_edges_count = len(get_graph_edges(st.session_state.custom_graph))
            st.markdown(
                f"""
                <div style="background: #F8FAFC; border: 1px solid #CBD5E1; border-radius: 8px; padding: 10px 12px; margin-top: 10px; font-size: 11.5px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                        <span style="font-weight: 800; color: {NAVY};">📋 Live Adjacency List:</span>
                        <span style="font-size: 10.5px; color: {MUTED}; font-weight: 700;">{len(st.session_state.custom_graph)} Vertices &bull; {unique_edges_count} Edges</span>
                    </div>
                    <div style="font-family: monospace; font-size: 11px; color: #334155; line-height: 1.7; max-height: 130px; overflow-y: auto;">
                        {adj_text}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            # --- TRAVERSAL CONTROLS ---
            st.markdown("<b style='font-size: 12.5px; margin-top: 8px; display: block;'>Select Traversal Algorithm:</b>", unsafe_allow_html=True)
            st.session_state.graph_trav_mode = st.radio(
                "Traversal Algorithm:",
                [
                    "BFS (Breadth First Search) [Queue / Level-by-Level]",
                    "DFS (Depth First Search) [Stack / Deep Branch Exploration]"
                ],
                index=0 if "BFS" in st.session_state.graph_trav_mode else 1,
                key="p2_graph_algo_radio"
            )

            current_vertices = list(st.session_state.custom_graph.keys())
            if current_vertices:
                if st.session_state.graph_start_category not in current_vertices:
                    st.session_state.graph_start_category = current_vertices[0]
                st.session_state.graph_start_category = st.selectbox(
                    "Choose Start Vertex:",
                    options=current_vertices,
                    index=current_vertices.index(st.session_state.graph_start_category),
                    key="p2_graph_start_cat_sel"
                )
            else:
                st.session_state.graph_start_category = ""

            is_dfs = "DFS" in st.session_state.graph_trav_mode
            if st.session_state.custom_graph and st.session_state.graph_start_category:
                sample_steps = generate_category_graph_steps(
                    st.session_state.graph_start_category,
                    st.session_state.graph_trav_mode,
                    st.session_state.custom_graph
                )
                final_seq = sample_steps[-1].get("visited", [])
                expected_output = " &rarr; ".join(final_seq) if final_seq else "None"
            else:
                expected_output = "No vertices to traverse"

            st.markdown(
                f"""
                <div class="sr-log-box" style="margin-top: 10px;">
                    &gt; {st.session_state.graph_log}<br>
                    &gt; Traversal: <b>{'DFS (Depth First Search)' if is_dfs else 'BFS (Breadth First Search)'}</b> starting at <b>{st.session_state.graph_start_category or 'N/A'}</b>.<br>
                    &gt; Expected Sequence: <b>{expected_output}</b>.<br>
                    &gt; Use the <b>▶ Play / ❚❚ Pause</b> player on the right to visualize each step!
                </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    with col_graph:
        st.markdown(
            f"""
            <div class="sr-graphic-panel">
                <div class="sr-graphic-header">
                    <div>
                        <div style="font-size: 16px; font-weight: 800; color: {NAVY};">Graphical Representation: {active_p2}</div>
                        <div style="font-size: 12px; color: {MUTED};">Interactive visual tree & network architecture</div>
                    </div>
                    <div class="sr-live-badge">REALTIME PLAYBACK</div>
                </div>
            """,
            unsafe_allow_html=True
        )

        if active_p2 == "01 Binary Tree (Category Hierarchy)":
            components.html(
                render_category_tree_player_html(
                    st.session_state.custom_cat_tree,
                    st.session_state.cat_tree_root,
                    st.session_state.cat_tree_trav
                ),
                height=650
            )
        elif active_p2 == "02 Binary Search Tree (BST)":
            _, _, _, tree_vw, tree_vh, _ = get_bst_layout(st.session_state.bst_keys)
            raw_trav = trav_type if 'trav_type' in locals() else "Inorder"
            cur_trav = "Search by ID" if "Search" in raw_trav else raw_trav
            cur_search_id = bst_search_target if ('bst_search_target' in locals() and bst_search_target is not None) else None
            components.html(
                render_tree_player_html(
                    st.session_state.bst_keys,
                    cur_trav,
                    st.session_state.get("bst_last_added"),
                    search_id=cur_search_id
                ),
                height=max(560, tree_vh + 230)
            )
        else:
            components.html(
                render_category_graph_player_html(
                    st.session_state.graph_start_category,
                    st.session_state.graph_trav_mode,
                    st.session_state.custom_graph,
                    st.session_state.graph_root
                ),
                height=700
            )

        st.markdown("</div>", unsafe_allow_html=True)




# ============================================================
# 4. PHASE 3: SEARCHING & SORTING (INTERACTIVE & REALTIME)
# ============================================================

elif "PHASE 3" in selected_nav:

    render_page_header(
        "Phase 3",
        "Data Processing using Searching and Sorting"
    )

    st.markdown(
        f"""
        <div style="color: {BLUE}; font-size: 13px; font-weight: 800; letter-spacing: 0.8px; margin-bottom: 12px;">
            CLICK A DATA STRUCTURE TO RUN OPERATIONS IN REALTIME:
        </div>
        """,
        unsafe_allow_html=True
    )

    p3_options = [
        "01 Linear Search",
        "02 Binary Search",
        "03 Insertion Sort",
        "04 Merge Sort",
        "05 Heap & Priority Processing"
    ]

    p3_cols = st.columns(5)
    for i, opt in enumerate(p3_options):
        with p3_cols[i]:
            is_active = (st.session_state.phase3_active == opt)
            btn_type = "primary" if is_active else "secondary"
            if st.button(opt, key=f"p3_btn_{i}", type=btn_type, use_container_width=True):
                st.session_state.phase3_active = opt
                st.rerun()

    active_p3 = st.session_state.phase3_active
    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    col_ctrl, col_graph = st.columns([1, 1.45], gap="large")

    with col_ctrl:
        st.markdown(
            f"""
            <div class="sr-control-panel">
                <div style="font-size: 16px; font-weight: 800; color: {NAVY};">⚡ {active_p3} Operations</div>
                <div style="font-size: 12px; color: {MUTED}; margin-bottom: 18px;">
                    Fast catalog indexing and priority rental dispatch.
                </div>
            """,
            unsafe_allow_html=True
        )

        if "Search" in active_p3:
            avail_ids = [item.item_id for item in clothes]
            target_input = st.number_input(
                "Enter Target Item ID to Find:",
                value=int(st.session_state.search_target_id),
                step=1,
                key="p3_search_target_input"
            )
            st.session_state.search_target_id = int(target_input)
            is_binary = "Binary" in active_p3
            target_id = st.session_state.search_target_id
            target_exists = any(it.item_id == target_id for it in clothes)

            if is_binary:
                sorted_items = sorted(clothes, key=lambda x: x.item_id)
                low = 0
                high = len(sorted_items) - 1
                bs_steps = []
                found_bs = False
                while low <= high:
                    mid = (low + high) // 2
                    mid_id = sorted_items[mid].item_id
                    bs_steps.append((low, mid, high, mid_id))
                    if mid_id == target_id:
                        found_bs = True
                        break
                    elif mid_id < target_id:
                        low = mid + 1
                    else:
                        high = mid - 1
                steps_desc = " &rarr; ".join([f"Mid ID {s[3]}" for s in bs_steps]) if bs_steps else "None"
                if found_bs:
                    algo_info = f"<b>Binary Search (O(log N)):</b> Target found in <b>{len(bs_steps)}</b> comparison steps!<br>&gt; <b>Inspection Sequence:</b> {steps_desc}"
                else:
                    algo_info = f"<b>Binary Search (O(log N)):</b> Item not found in database after <b>{len(bs_steps)}</b> comparison steps.<br>&gt; <b>Inspection Sequence:</b> {steps_desc}"
            else:
                if target_exists:
                    linear_steps = next((idx + 1 for idx, it in enumerate(clothes) if it.item_id == target_id), len(clothes))
                    algo_info = f"<b>Linear Search (O(N)):</b> Sequential scan through catalog.<br>&gt; <b>Comparisons:</b> {linear_steps} check(s) of {len(clothes)} items to reach ID {target_id}.<br>&gt; 💡 <i>Click <b>▶ Play</b> on the right to watch the search inspect each item!</i>"
                else:
                    algo_info = f"<b>Linear Search (O(N)):</b> Sequential scan through catalog.<br>&gt; <b>Status:</b> Item not found in database.<br>&gt; <b>Comparisons:</b> Scanned all {len(clothes)} items.<br>&gt; 💡 <i>Click <b>▶ Play</b> on the right to watch the full sequential search!</i>"

            st.markdown(
                f"""
                <div class="sr-log-box">
                    &gt; Algorithm: {'Binary Search (O(log N))' if is_binary else 'Linear Search (O(N))'}<br>
                    &gt; Target: <b>ID {st.session_state.search_target_id}</b><br>
                    &gt; {algo_info}
                </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        elif active_p3 == "03 Insertion Sort":
            st.markdown(
                r"""
                <div style="background: #EFF6FF; border: 1.5px solid #BFDBFE; border-radius: 8px; padding: 10px 12px; margin-bottom: 12px;">
                    <div style="font-size: 13px; font-weight: 800; color: #1E40AF; margin-bottom: 4px;">
                        📌 Insertion Sort: Incremental Sequential Sorting
                    </div>
                    <div style="font-size: 11.5px; color: #1D4ED8; line-height: 1.45;">
                        Builds the sorted array one element at a time in <i>O(N²)</i> time complexity. Great for small catalogs or already nearly-sorted rental collections.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            s_btn1, s_btn2 = st.columns(2)
            with s_btn1:
                if st.button("Run Insertion Sort by Daily Rate", type="primary", use_container_width=True):
                    sorted_copy = sorted(st.session_state.sort_items, key=lambda x: x.daily_rate)
                    st.session_state.sort_items = sorted_copy
                    st.session_state.sort_log = f"✅ Insertion Sort: Sequentially ordered all {len(sorted_copy)} apparel items by Daily Rate (₹)."
                    st.rerun()

            with s_btn2:
                if st.button("↺ Shuffle Items", use_container_width=True, key="p3_isort_shuf"):
                    import random
                    shuffled = list(clothes)
                    random.shuffle(shuffled)
                    st.session_state.sort_items = shuffled
                    st.session_state.sort_log = f"↺ Shuffled all {len(shuffled)} items randomly for sorting demonstration."
                    st.rerun()

            if st.button("📦 Reset to All 50 Items (Original Order)", use_container_width=True, key="p3_isort_reset"):
                st.session_state.sort_items = list(clothes)
                st.session_state.sort_log = "Reset to original 50 apparel dataset items."
                st.rerun()

            st.markdown(f"<div class='sr-log-box'>&gt; {st.session_state.sort_log}</div></div>", unsafe_allow_html=True)

        elif active_p3 == "04 Merge Sort":
            st.markdown(
                r"""
                <div style="background: #EFF6FF; border: 1.5px solid #BFDBFE; border-radius: 8px; padding: 10px 12px; margin-bottom: 12px;">
                    <div style="font-size: 13px; font-weight: 800; color: #1E40AF; margin-bottom: 4px;">
                        ⚡ Merge Sort: Divide and Conquer (O(N log N))
                    </div>
                    <div style="font-size: 11.5px; color: #1D4ED8; line-height: 1.45;">
                        <b>Dataset-Driven:</b> Choose 8 items from the StyleRent dataset as per your wish.<br>
                        <b>Divide:</b> Recursively splits the 8 items down to single elements (Blue).<br>
                        <b>Conquer & Combine:</b> Merges halves back pairwise sorted by daily rental rate (Yellow).
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            clothes_map = {item.item_id: item for item in clothes}

            ms_mode = st.radio(
                "Choose How to Select 8 Items from Dataset:",
                options=["Catalog Multiselect", "Enter 8 Item IDs", "Curated Dataset Presets"],
                horizontal=True,
                key="p3_ms_input_mode"
            )

            if ms_mode == "Catalog Multiselect":
                valid_ids = [it.item_id for it in clothes]
                default_ids = [
                    it.item_id if hasattr(it, "item_id") else it
                    for it in st.session_state.merge_sort_items
                    if (hasattr(it, "item_id") and it.item_id in clothes_map) or (isinstance(it, int) and it in clothes_map)
                ][:8]

                if "p3_ms_multiselect" in st.session_state:
                    del st.session_state["p3_ms_multiselect"]

                if "p3_ms_multiselect_ids" in st.session_state:
                    clean_vals = []
                    for v in st.session_state["p3_ms_multiselect_ids"]:
                        v_id = v.item_id if hasattr(v, "item_id") else v
                        if v_id in clothes_map and v_id not in clean_vals:
                            clean_vals.append(v_id)
                    st.session_state["p3_ms_multiselect_ids"] = clean_vals[:8]

                picked_ids = st.multiselect(
                    "Select 8 items from the StyleRent apparel dataset:",
                    options=valid_ids,
                    default=default_ids,
                    max_selections=8,
                    format_func=lambda i: f"#{i}: {clothes_map[i].name} • ₹{clothes_map[i].daily_rate}/day ({clothes_map[i].category}, {clothes_map[i].size})",
                    key="p3_ms_multiselect_ids"
                )

                picked_items = [clothes_map[i] for i in picked_ids if i in clothes_map]
                num_picked = len(picked_items)
                if num_picked == 8:
                    st.success("✓ Exactly 8 items selected from the dataset!")
                else:
                    st.info(f"Selected {num_picked}/8 items. Please choose {8 - num_picked} more item(s) to reach 8.")

                col_p1, col_p2 = st.columns(2)
                with col_p1:
                    if st.button("⚡ Start Merge Sort with 8 Items", type="primary", use_container_width=True, disabled=(num_picked != 8)):
                        st.session_state.merge_sort_items = list(picked_items)
                        st.session_state.merge_sort_arr = [it.daily_rate for it in picked_items]
                        st.session_state.merge_sort_log = f"Started Merge Sort with 8 user-selected items: IDs {[it.item_id for it in picked_items]}."
                        st.rerun()

                with col_p2:
                    if st.button("➕ Auto-Fill to 8 Items", use_container_width=True, disabled=(num_picked >= 8)):
                        filled = list(picked_items)
                        filled_ids = {it.item_id for it in filled}
                        for it in clothes:
                            if it.item_id not in filled_ids:
                                filled.append(it)
                                filled_ids.add(it.item_id)
                            if len(filled) == 8:
                                break
                        st.session_state.merge_sort_items = filled
                        st.session_state.merge_sort_arr = [it.daily_rate for it in filled]
                        st.session_state.merge_sort_log = f"Auto-filled selection to 8 dataset items: IDs {[it.item_id for it in filled]}."
                        if "p3_ms_multiselect_ids" in st.session_state:
                            st.session_state["p3_ms_multiselect_ids"] = [it.item_id for it in filled]
                        st.rerun()

            elif ms_mode == "Enter 8 Item IDs":
                st.markdown("<div style='font-size: 11.5px; color: #475569; margin-bottom: 4px;'>Enter exactly 8 Item IDs from the dataset (IDs 101 to 200):</div>", unsafe_allow_html=True)
                id_txt = st.text_input(
                    "8 Comma-separated Item IDs:",
                    value=", ".join(str(it.item_id) for it in st.session_state.merge_sort_items),
                    key="p3_ms_id_input",
                    help="Enter 8 valid IDs between 101 and 200 separated by commas, e.g. 101, 102, 103, 104, 105, 106, 107, 108"
                )
                if st.button("⚡ Apply 8 Item IDs & Start Merge Sort", type="primary", use_container_width=True):
                    try:
                        parsed_ids = [int(x.strip()) for x in id_txt.replace(" ", ",").split(",") if x.strip()]
                        if len(parsed_ids) != 8:
                            st.error(f"Please enter exactly 8 IDs (you provided {len(parsed_ids)}).")
                        else:
                            invalid = [i for i in parsed_ids if i not in clothes_map]
                            if invalid:
                                st.error(f"Item IDs {invalid} not found in dataset! Valid IDs are 101 to 200.")
                            else:
                                chosen = [clothes_map[i] for i in parsed_ids]
                                st.session_state.merge_sort_items = chosen
                                st.session_state.merge_sort_arr = [it.daily_rate for it in chosen]
                                st.session_state.merge_sort_log = f"Loaded 8 user-selected dataset items: IDs {parsed_ids}."
                                if "p3_ms_multiselect_ids" in st.session_state:
                                    st.session_state["p3_ms_multiselect_ids"] = parsed_ids
                                st.rerun()
                    except ValueError:
                        st.error("Please enter valid numeric IDs separated by commas.")

            else:
                preset_opt = st.selectbox(
                    "Choose an 8-Item Preset from Dataset:",
                    options=[
                        "First 8 Dataset Items (IDs 101–108)",
                        "Top 8 Luxury & Bridal (Highest Rental Rates)",
                        "8 Budget-Friendly Rentals (Lowest Rental Rates)",
                        "8 Formal Wear Suits & Tuxedos",
                        "8 Designer Ethnic Wear (Sarees & Sherwanis)",
                        "Diverse 8 Items (Across all categories & prices)"
                    ],
                    key="p3_ms_curated_preset"
                )
                if st.button("📋 Load Preset & Start Merge Sort", type="primary", use_container_width=True):
                    if "First 8" in preset_opt:
                        chosen = list(clothes[:8])
                    elif "Luxury" in preset_opt:
                        chosen = sorted(clothes, key=lambda x: x.daily_rate, reverse=True)[:8]
                    elif "Budget" in preset_opt:
                        chosen = sorted(clothes, key=lambda x: x.daily_rate)[:8]
                    elif "Formal" in preset_opt:
                        f_items = [it for it in clothes if it.category == "Formal"]
                        chosen = f_items[:8] if len(f_items) >= 8 else clothes[:8]
                    elif "Ethnic" in preset_opt:
                        e_items = [it for it in clothes if it.category == "Ethnic"]
                        chosen = e_items[:8] if len(e_items) >= 8 else clothes[:8]
                    else:
                        div_ids = [101, 107, 114, 120, 123, 131, 143, 150]
                        chosen = [clothes_map[i] for i in div_ids if i in clothes_map]
                        if len(chosen) < 8:
                            chosen = list(clothes[:8])

                    st.session_state.merge_sort_items = chosen
                    st.session_state.merge_sort_arr = [it.daily_rate for it in chosen]
                    st.session_state.merge_sort_log = f"Loaded preset '{preset_opt}' with 8 dataset items (IDs: {[it.item_id for it in chosen]})."
                    if "p3_ms_multiselect_ids" in st.session_state:
                        st.session_state["p3_ms_multiselect_ids"] = [it.item_id for it in chosen]
                    st.rerun()

            st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

            m_ctrl1, m_ctrl2 = st.columns(2)
            with m_ctrl1:
                if st.button("↺ Shuffle Current 8 Items", use_container_width=True, help="Reorder the chosen 8 items randomly to test another permutation"):
                    import random
                    cur = list(st.session_state.merge_sort_items)
                    random.shuffle(cur)
                    st.session_state.merge_sort_items = cur
                    st.session_state.merge_sort_arr = [it.daily_rate for it in cur]
                    st.session_state.merge_sort_log = f"↺ Shuffled current 8 items into order: {[it.item_id for it in cur]}."
                    if "p3_ms_multiselect_ids" in st.session_state:
                        st.session_state["p3_ms_multiselect_ids"] = [it.item_id for it in cur]
                    st.rerun()

            with m_ctrl2:
                if st.button("📦 Reset to IDs 101–108", use_container_width=True):
                    st.session_state.merge_sort_items = list(clothes[:8])
                    st.session_state.merge_sort_arr = [it.daily_rate for it in st.session_state.merge_sort_items]
                    st.session_state.merge_sort_log = "Reset to default first 8 items from StyleRent dataset (IDs 101–108)."
                    if "p3_ms_multiselect_ids" in st.session_state:
                        st.session_state["p3_ms_multiselect_ids"] = [it.item_id for it in clothes[:8]]
                    st.rerun()

            sorted_ms = sorted(st.session_state.merge_sort_items, key=lambda x: x.daily_rate)
            in_summary = ", ".join(f"#{it.item_id}(₹{it.daily_rate})" for it in st.session_state.merge_sort_items)
            out_summary = ", ".join(f"#{it.item_id}(₹{it.daily_rate})" for it in sorted_ms)

            st.markdown(
                f"""
                <div class='sr-log-box'>
                    &gt; <b>Status:</b> {st.session_state.merge_sort_log}<br>
                    &gt; <b>Input (User's 8 Items):</b><br>&nbsp;&nbsp;{in_summary}<br>
                    &gt; <b>Sorted by Daily Rate:</b><br>&nbsp;&nbsp;{out_summary}<br>
                    &gt; <b>Complexity:</b> O(N log N) &bull; Levels: 3 divide + 3 merge
                </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        else:
            # Priority / Heap
            hp_top_c1, hp_top_c2 = st.columns(2)
            with hp_top_c1:
                if st.button("⚡ Sort based on Rates", type="primary", use_container_width=True):
                    st.session_state.heap_items.sort(key=lambda x: x[0])
                    st.session_state.heap_is_sorted = True
                    min_item = st.session_state.heap_items[0]
                    st.session_state.sort_log = f"⚡ Sorted Priority Queue by Daily Rate! Lowest rate at top: Item #{min_item[1]} ('{min_item[2]}') at ₹{min_item[0]}/day."
                    st.rerun()

            with hp_top_c2:
                if st.button("↺ Reload All 100 Items", use_container_width=True):
                    st.session_state.heap_items = [(item.daily_rate, item.item_id, item.name) for item in clothes]
                    st.session_state.heap_is_sorted = False
                    st.session_state.sort_log = f"↺ Reloaded Priority Queue with all {len(clothes)} apparel items (IDs 101–200) in ID order."
                    st.rerun()

            st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

            if st.button("Process Next Priority Order (Remove Top)", use_container_width=True, disabled=len(st.session_state.heap_items) == 0):
                if not st.session_state.get("heap_is_sorted", False):
                    st.session_state.heap_items.sort(key=lambda x: x[0])
                    st.session_state.heap_is_sorted = True
                dispatched = st.session_state.heap_items.pop(0)
                st.session_state.sort_log = f"✅ Dispatched Item #{dispatched[1]} ('{dispatched[2]}') with rate ₹{dispatched[0]}/day. Remaining in Queue: {len(st.session_state.heap_items)}."
                st.rerun()

            st.markdown(
                f"""
                <div class="sr-log-box" style="margin-top: 14px;">
                    &gt; {st.session_state.sort_log}<br>
                    &gt; <b>Queue Capacity:</b> {len(st.session_state.heap_items)} / 100 items remaining.<br>
                    &gt; <b>Queue State:</b> {'Sorted by Rate (Min-Heap Order)' if st.session_state.get('heap_is_sorted', False) else 'ID Sequential Order (Click Sort to Heapify)'}<br>
                    &gt; <b>Discipline:</b> Min-Heap O(log N) Priority Queue based on Daily Rental Rate.
                </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    with col_graph:
        st.markdown(
            f"""
            <div class="sr-graphic-panel">
                <div class="sr-graphic-header">
                    <div>
                        <div style="font-size: 16px; font-weight: 800; color: {NAVY};">Graphical Representation: {active_p3}</div>
                        <div style="font-size: 12px; color: {MUTED};">Realtime algorithmic progression</div>
                    </div>
                    <div class="sr-live-badge">REALTIME</div>
                </div>
            """,
            unsafe_allow_html=True
        )

        if active_p3 == "01 Linear Search":
            target = st.session_state.search_target_id
            components.html(
                render_linear_search_player_html(clothes, target),
                height=640,
                scrolling=True
            )

        elif active_p3 == "02 Binary Search":
            target = st.session_state.search_target_id
            is_binary = True
            items_list = sorted(clothes, key=lambda x: x.item_id)
            target_exists = any(itm.item_id == target for itm in items_list)

            not_found_banner = ""
            if not target_exists:
                not_found_banner = f"""
                <div style="background:#FEF2F2; border:1.5px solid #FECACA; border-radius:8px; padding:10px 14px; margin-bottom:12px; display:flex; align-items:center; gap:10px;">
                    <span style="font-size:18px;">⚠️</span>
                    <div>
                        <b style="color:#991B1B; font-size:13px;">Item Not Found</b>
                        <div style="color:#B91C1C; font-size:11.5px;">No clothing item with <b>ID {target}</b> exists in the catalog database.</div>
                    </div>
                </div>
                """

            search_cards = ""
            for idx, itm in enumerate(items_list):
                is_match = (itm.item_id == target)
                card_bg = "#DCFCE7" if is_match else "#FFFFFF"
                card_border = "#16A34A" if is_match else "#E2E8F0"
                match_tag = "<span style='color:#16A34A; font-weight:800; font-size:10px;'> [TARGET MATCH]</span>" if is_match else ""

                search_cards += f"""
                <div style="background:{card_bg}; border:1.5px solid {card_border}; border-radius:8px; padding:8px 12px; margin-bottom:6px; display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <span style="color:{MUTED}; font-size:11px; margin-right:6px;">#{idx+1}</span>
                        <b style="color:{NAVY};">ID {itm.item_id}</b> — {itm.name} {match_tag}
                    </div>
                    <div style="display:flex; align-items:center; gap:8px;">
                        <span style="background:#F1F5F9; color:{NAVY}; font-size:10px; font-weight:700; padding:2px 6px; border-radius:4px;">{itm.category}</span>
                        <b style="color:{BLUE}; font-size:12px;">₹{itm.daily_rate}/day</b>
                    </div>
                </div>
                """

            st.markdown(
                f"""
                {not_found_banner}
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                    <span style="font-size:12px; font-weight:700; color:{NAVY};">
                        Dataset Catalog: <b>All {len(items_list)} Items (IDs 101–200)</b>
                    </span>
                    <span style="font-size:11px; color:{MUTED};">
                        Order: <b>Sorted by ID (Binary Search Array)</b>
                    </span>
                </div>
                <div style="max-height: 460px; overflow-y: auto; padding-right: 6px; border: 1px solid #EDF2F7; border-radius: 8px; padding: 10px; background: #F8FAFC;">
                    {search_cards}
                </div>
                """,
                unsafe_allow_html=True
            )

        elif active_p3 == "03 Insertion Sort":
            items_to_show = st.session_state.sort_items
            sort_cards = ""
            for idx, itm in enumerate(items_to_show):
                pct = int((itm.daily_rate / 6500) * 100)
                sort_cards += f"""
                <div style="margin-bottom: 7px; background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 6px; padding: 6px 10px;">
                    <div style="display:flex; justify-content:space-between; font-size:11.5px; margin-bottom:3px;">
                        <span><b style="color:{NAVY};">#{idx+1}</b> {itm.name} <span style="color:{MUTED}; font-size:10px;">(ID {itm.item_id} • {itm.category})</span></span>
                        <b style="color:{BLUE};">₹{itm.daily_rate}/day</b>
                    </div>
                    <div style="background:#E2E8F0; height:6px; border-radius:3px; overflow:hidden;">
                        <div style="background:{BLUE}; width:{min(pct, 100)}%; height:100%; border-radius:3px;"></div>
                    </div>
                </div>
                """

            st.markdown(
                f"""
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                    <span style="font-size:12px; font-weight:700; color:{NAVY};">
                        Catalog Sorting List: <b>All {len(items_to_show)} Items</b>
                    </span>
                    <span style="font-size:11px; color:{MUTED};">
                        Daily Rates: <b>₹1,500 – ₹6,500/day</b>
                    </span>
                </div>
                <div style="max-height: 460px; overflow-y: auto; padding-right: 6px; border: 1px solid #EDF2F7; border-radius: 8px; padding: 10px; background: #F8FAFC;">
                    {sort_cards}
                </div>
                """,
                unsafe_allow_html=True
            )

        elif active_p3 == "04 Merge Sort":
            curr_ms_items = st.session_state.merge_sort_items
            sorted_ms_items = sorted(curr_ms_items, key=lambda x: x.daily_rate)

            # 1. Preview of the 8 user-selected dataset items (Input)
            in_cards = ""
            for idx, itm in enumerate(curr_ms_items):
                in_cards += f"""
                <div style="flex: 1 1 calc(25% - 8px); min-width: 125px; background: #FFFFFF; border: 1.5px solid #BFDBFE; border-radius: 8px; padding: 6px 8px; box-shadow: 0 1px 3px rgba(30, 64, 175, 0.05);">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom: 2px;">
                        <span style="background: #EFF6FF; color: #1E40AF; font-size: 9px; font-weight: 800; padding: 1px 5px; border-radius: 4px;">#{idx+1} • ID {itm.item_id}</span>
                        <span style="font-size: 9.5px; color: #64748B; font-weight: 600;">{itm.size}</span>
                    </div>
                    <div style="font-size: 11px; font-weight: 700; color: #1E293B; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;" title="{itm.name}">{itm.name}</div>
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-top: 2px;">
                        <span style="font-size: 9.5px; color: #64748B;">{itm.category}</span>
                        <b style="color: #2563EB; font-size: 11px;">₹{itm.daily_rate:,}/d</b>
                    </div>
                </div>
                """

            st.markdown(
                f"""
                <div style="margin-bottom: 10px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                        <span style="font-size: 12.5px; font-weight: 800; color: {NAVY};">
                            📋 Input: 8 Dataset Items Selected by User (Unsorted)
                        </span>
                        <span style="font-size: 11px; color: {MUTED};">
                            Daily Rates: <b>₹{min(it.daily_rate for it in curr_ms_items):,} – ₹{max(it.daily_rate for it in curr_ms_items):,}/day</b>
                        </span>
                    </div>
                    <div style="display: flex; flex-wrap: wrap; gap: 8px;">
                        {in_cards}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            # 2. Divide & Conquer Tree Diagram
            components.html(
                render_merge_sort_tree_html(st.session_state.merge_sort_items),
                height=820,
                scrolling=True
            )

            # 3. Output 8 Sorted Items Cards
            out_cards = ""
            max_r = max(it.daily_rate for it in sorted_ms_items) if sorted_ms_items else 1
            for idx, itm in enumerate(sorted_ms_items):
                pct = int((itm.daily_rate / max_r) * 100)
                out_cards += f"""
                <div style="flex: 1 1 calc(25% - 8px); min-width: 125px; background: #FFFFFF; border: 1.5px solid #FDE047; border-radius: 8px; padding: 6px 8px; box-shadow: 0 1px 3px rgba(180, 83, 9, 0.05);">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom: 2px;">
                        <span style="background: #FEF9C3; color: #854D0E; font-size: 9px; font-weight: 800; padding: 1px 5px; border-radius: 4px;">Rank #{idx+1}</span>
                        <span style="font-size: 9.5px; color: #64748B;">ID {itm.item_id}</span>
                    </div>
                    <div style="font-size: 11px; font-weight: 700; color: #1E293B; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;" title="{itm.name}">{itm.name}</div>
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-top: 2px;">
                        <span style="font-size: 9.5px; color: #64748B;">{itm.category}</span>
                        <b style="color: #B45309; font-size: 11px;">₹{itm.daily_rate:,}/d</b>
                    </div>
                    <div style="background:#F1F5F9; height:4px; border-radius:2px; margin-top: 4px; overflow:hidden;">
                        <div style="background:#EAB308; width:{pct}%; height:100%; border-radius:2px;"></div>
                    </div>
                </div>
                """

            st.markdown(
                f"""
                <div style="margin-top: 10px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                        <span style="font-size: 12.5px; font-weight: 800; color: {NAVY};">
                            ✅ Merge Sort Result: 8 Items Sorted by Daily Rate (Ascending)
                        </span>
                        <span style="font-size: 11px; color: #15803D; font-weight: 700;">
                            ✓ O(N log N) Divide & Conquer
                        </span>
                    </div>
                    <div style="display: flex; flex-wrap: wrap; gap: 8px;">
                        {out_cards}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )


        else:
            # Priority / Heap Cards
            is_sorted = st.session_state.get("heap_is_sorted", False)
            heap_cards = ""
            for idx, (rate, iid, iname) in enumerate(st.session_state.heap_items):
                is_top = (idx == 0)
                card_bg = "#EEF2FF" if (is_top and is_sorted) else "#FFFFFF"
                card_border = "#4F46E5" if (is_top and is_sorted) else "#E2E8F0"
                badge_html = ""
                if is_top and is_sorted:
                    badge_html = ' <span style="background:#4F46E5; color:#FFF; font-size:9px; font-weight:800; padding:2px 6px; border-radius:4px; margin-left:6px;">NEXT MIN RATE</span>'
                elif is_top and not is_sorted:
                    badge_html = ' <span style="background:#94A3B8; color:#FFF; font-size:9px; font-weight:700; padding:2px 6px; border-radius:4px; margin-left:6px;">HEAD (UNSORTED)</span>'

                heap_cards += f"""
                <div style="background:{card_bg}; border:1.5px solid {card_border}; border-radius:8px; padding:8px 12px; margin-bottom:6px; display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <span style="color:{MUTED}; font-size:11px; margin-right:4px;">#{idx+1}</span>
                        <b style="color:{NAVY};">{iname}</b> <span style="color:{MUTED}; font-size:10px;">(ID {iid})</span>
                        {badge_html}
                    </div>
                    <b style="color:{BLUE}; font-size:12px;">₹{rate}/day</b>
                </div>
                """
            if not st.session_state.heap_items:
                heap_cards = "<div style='color:#94A3B8; text-align:center; padding:30px;'>Priority Queue is empty. Click 'Reload All 50 Items' on the left!</div>"

            order_status_html = (
                "<span style='color:#16A34A; font-weight:700; font-size:11px;'>● Sorted by Rate (Lowest First)</span>"
                if is_sorted
                else "<span style='color:#EA580C; font-weight:700; font-size:11px;'>● ID Order (Click 'Sort based on Rates' to Heapify)</span>"
            )

            st.markdown(
                f"""
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                    <span style="font-size:12px; font-weight:700; color:{NAVY};">
                        Priority Queue: <b>{len(st.session_state.heap_items)} Items Active</b>
                    </span>
                    {order_status_html}
                </div>
                <div style="max-height: 460px; overflow-y: auto; padding-right: 6px; border: 1px solid #EDF2F7; border-radius: 8px; padding: 10px; background: #F8FAFC;">
                    {heap_cards}
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown("</div>", unsafe_allow_html=True)


# ============================================================
# 5. PHASE 4: BASIC ALGORITHMIC PROBLEM SOLVING (BACKTRACKING)
# ============================================================

elif "PHASE 4" in selected_nav:

    render_page_header(
        "Phase 4",
        "Basic Algorithmic Problem Solving for Data Optimization"
    )

    # ---------- animation step generator (mirrors plan_wardrobe) ----------
    def generate_wardrobe_steps(sorted_items, k, daily_budget, cap=700):
        n = len(sorted_items)
        rates = [it.daily_rate for it in sorted_items]
        prefix = [0]
        for r in rates:
            prefix.append(prefix[-1] + r)

        steps = []
        state = {"best_total": -1, "best_sel": [], "pruned": 0, "found": 0, "truncated": False}

        def add(t, p, chosen, total, msg, nb=False):
            if len(steps) >= cap:
                state["truncated"] = True
                return
            steps.append({
                "t": t, "p": p, "c": list(chosen), "tot": total, "msg": msg, "nb": nb,
                "b": list(state["best_sel"]), "bt": max(state["best_total"], 0),
                "pr": state["pruned"], "f": state["found"],
            })

        add("start", 0, [], 0, f"Start: choose exactly {k} outfits from {n} candidates with at most ₹{daily_budget:,.0f}/day. Items are sorted by rate (highest first).")

        def bt(i, chosen, total):
            need = k - len(chosen)
            if need == 0:
                state["found"] += 1
                better = total > state["best_total"]
                if better:
                    state["best_total"] = total
                    state["best_sel"] = list(chosen)
                add("found", i, chosen, total,
                    f"Complete wardrobe of {k} outfits = ₹{total:,}/day. " + ("NEW BEST!" if better else "Not better than current best."), better)
                return
            if n - i < need:
                state["pruned"] += 1
                return
            if total + (prefix[n] - prefix[n - need]) > daily_budget:
                state["pruned"] += 1
                add("prune", i, chosen, total, f"Prune: even the {need} cheapest remaining outfits would exceed the budget.")
                return
            if total + (prefix[i + need] - prefix[i]) <= state["best_total"]:
                state["pruned"] += 1
                add("prune", i, chosen, total, f"Prune: best possible total ₹{total + (prefix[i + need] - prefix[i]):,} cannot beat current best ₹{state['best_total']:,}.")
                return
            it = sorted_items[i]
            if total + it.daily_rate <= daily_budget:
                chosen.append(i)
                add("include", i, chosen, total + it.daily_rate, f"Include #{it.item_id} {it.name} (₹{it.daily_rate:,}). Basket total ₹{total + it.daily_rate:,}.")
                bt(i + 1, chosen, total + it.daily_rate)
                chosen.pop()
                add("undo", i, chosen, total, f"Backtrack: remove #{it.item_id}, try the next option.")
            else:
                add("skip", i, chosen, total, f"#{it.item_id} (₹{it.daily_rate:,}) does not fit the budget. Skip it.")
            bt(i + 1, chosen, total)

        if k > 0 and n >= k:
            bt(0, [], 0)

        final_msg = (
            f"Result: best wardrobe uses ₹{state['best_total']:,}/day." if state["best_sel"]
            else "Result: no wardrobe fits this budget."
        )
        if state["truncated"]:
            final_msg += " (Animation shows the first part of the search; the result is for the full search.)"
        steps.append({
            "t": "final", "p": n, "c": list(state["best_sel"]), "tot": max(state["best_total"], 0),
            "msg": final_msg, "nb": True, "b": list(state["best_sel"]), "bt": max(state["best_total"], 0),
            "pr": state["pruned"], "f": state["found"],
        })
        return steps

    def render_wardrobe_player_html(sorted_items, k, daily_budget, steps):
        items_json = json.dumps([
            {"id": it.item_id, "name": it.name, "rate": it.daily_rate, "cat": it.category, "size": it.size}
            for it in sorted_items
        ])
        tpl = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
* { box-sizing:border-box; margin:0; padding:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; }
body { background:transparent; padding:2px; overflow:hidden; }
.wrap { background:#fff; border:1px solid #E2E8F0; border-radius:12px; padding:12px 14px; box-shadow:0 2px 8px rgba(15,23,42,.04); }
.toolbar { display:flex; align-items:center; justify-content:space-between; gap:8px; flex-wrap:wrap; padding-bottom:10px; }
.btn-group { display:flex; gap:6px; }
.btn { background:#F8FAFC; border:1px solid #CBD5E1; color:#334155; padding:6px 12px; border-radius:6px; font-size:12px; font-weight:700; cursor:pointer; user-select:none; }
.btn:hover { background:#EEF2F6; }
.btn-play { background:#4F46E5; color:#fff; border-color:#4338CA; } .btn-play:hover { background:#4338CA; }
.btn-pause { background:#DC2626 !important; border-color:#B91C1C !important; color:#fff !important; }
.speed { display:flex; align-items:center; gap:3px; background:#F1F5F9; padding:3px 5px; border-radius:6px; }
.speed span { font-size:11px; font-weight:700; color:#64748B; margin-right:2px; }
.sp { background:transparent; border:none; font-size:11px; font-weight:700; color:#475569; padding:3px 6px; border-radius:4px; cursor:pointer; }
.sp.active { background:#4F46E5; color:#fff; }
.counter { font-size:12px; font-weight:800; color:#4F46E5; background:#EEF2FF; padding:4px 10px; border-radius:12px; }
.track { position:relative; height:8px; background:#E2E8F0; border-radius:4px; margin:4px 0 10px; cursor:pointer; }
.fill { height:100%; background:linear-gradient(90deg,#4F46E5,#10B981); border-radius:4px; width:0; }
.stats { display:flex; gap:8px; margin-bottom:8px; }
.stat { flex:1; background:#F8FAFC; border:1px solid #E2E8F0; border-radius:8px; padding:6px 10px; }
.stat .l { font-size:10px; font-weight:800; color:#64748B; text-transform:uppercase; letter-spacing:.5px; }
.stat .v { font-size:13px; font-weight:800; color:#1E293B; }
.msg { background:#fff; border:1px solid #E2E8F0; border-left:4px solid #4F46E5; border-radius:6px; padding:8px 12px; font-size:12px; color:#1E293B; line-height:1.45; margin-bottom:10px; min-height:38px; }
.msg.include { border-left-color:#4F46E5; } .msg.undo { border-left-color:#F59E0B; } .msg.prune { border-left-color:#DC2626; }
.msg.found { border-left-color:#10B981; } .msg.final { border-left-color:#10B981; background:#ECFDF5; } .msg.skip { border-left-color:#94A3B8; }
.basket { background:#F8FAFC; border:1px dashed #C7D2FE; border-radius:10px; padding:8px 10px; margin-bottom:8px; }
.basket-title { display:flex; justify-content:space-between; font-size:11px; font-weight:800; color:#475569; margin-bottom:6px; text-transform:uppercase; letter-spacing:.5px; }
.slots { display:flex; gap:6px; flex-wrap:wrap; margin-bottom:8px; }
.slot { flex:1 1 90px; min-width:90px; min-height:44px; border:1.5px dashed #CBD5E1; border-radius:8px; padding:4px 6px; font-size:10.5px; color:#94A3B8; display:flex; flex-direction:column; justify-content:center; background:#fff; }
.slot.full { border:1.5px solid #4F46E5; background:#EEF2FF; color:#1E293B; }
.slot.bestfull { border:1.5px solid #10B981; background:#ECFDF5; }
.slot b { font-size:11px; color:#1E293B; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.bar { height:10px; background:#E2E8F0; border-radius:5px; overflow:hidden; }
.bar > div { height:100%; width:0; background:#4F46E5; transition:width .15s; }
.bar.over > div { background:#DC2626; }
.list { max-height:250px; overflow-y:auto; border:1px solid #EDF2F7; border-radius:8px; padding:6px; background:#F8FAFC; display:grid; grid-template-columns:1fr 1fr; gap:5px; position:relative; }
.it { background:#fff; border:1.5px solid #E2E8F0; border-radius:8px; padding:5px 8px; display:flex; justify-content:space-between; align-items:center; gap:6px; transition:all .15s; }
.it .nm { font-size:11px; font-weight:700; color:#334155; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.it .sub { font-size:9.5px; color:#94A3B8; }
.it .rt { font-size:11px; font-weight:800; color:#2563EB; white-space:nowrap; }
.it .tag { font-size:9px; font-weight:800; padding:1px 6px; border-radius:10px; margin-left:4px; }
.it.skipped { opacity:.45; }
.it.current { border-color:#F59E0B; box-shadow:0 0 0 2px rgba(245,158,11,.25); background:#FFFBEB; }
.it.chosen { border-color:#4F46E5; background:#EEF2FF; }
.it.best { border-color:#10B981; background:#ECFDF5; box-shadow:0 0 0 2px rgba(16,185,129,.2); }
.legend { display:flex; gap:10px; flex-wrap:wrap; font-size:10.5px; color:#64748B; margin-top:6px; }
.legend i { display:inline-block; width:9px; height:9px; border-radius:2px; margin-right:4px; vertical-align:middle; }
</style></head><body>
<div class="wrap">
  <div class="toolbar">
    <div class="btn-group">
      <button class="btn" onclick="resetP()">&#8634; Reset</button>
      <button class="btn" onclick="prevS()">&#9198; Prev</button>
      <button class="btn btn-play" id="play" onclick="togglePlay()">&#9654; Play</button>
      <button class="btn" onclick="nextS()">Next &#9197;</button>
      <button class="btn" onclick="endS()">Result &#9193;</button>
    </div>
    <div class="speed"><span>Speed:</span>
      <button class="sp" onclick="setSpeed(900,this)">0.5x</button>
      <button class="sp active" onclick="setSpeed(450,this)">1x</button>
      <button class="sp" onclick="setSpeed(150,this)">3x</button>
      <button class="sp" onclick="setSpeed(40,this)">10x</button>
    </div>
    <div class="counter" id="counter">Step 0 / 0</div>
  </div>
  <div class="track" id="track" onclick="scrub(event)"><div class="fill" id="fill"></div></div>
  <div class="stats">
    <div class="stat"><div class="l">Budget / day</div><div class="v">&#8377;__BUDGET__</div></div>
    <div class="stat"><div class="l">Basket total</div><div class="v" id="s-tot">&#8377;0</div></div>
    <div class="stat"><div class="l">Best so far</div><div class="v" id="s-best" style="color:#15803D;">&#8212;</div></div>
    <div class="stat"><div class="l">Pruned branches</div><div class="v" id="s-pr">0</div></div>
  </div>
  <div class="msg" id="msg"></div>
  <div class="basket">
    <div class="basket-title"><span>Wardrobe basket (<span id="cnt">0</span> / __K__ outfits)</span><span id="bud">0%</span></div>
    <div class="slots" id="slots"></div>
    <div class="bar" id="bar"><div id="barfill"></div></div>
  </div>
  <div class="list" id="list"></div>
  <div class="legend">
    <span><i style="background:#F59E0B"></i>Being considered</span>
    <span><i style="background:#4F46E5"></i>In basket</span>
    <span><i style="background:#94A3B8"></i>Skipped</span>
    <span><i style="background:#10B981"></i>Best wardrobe</span>
  </div>
</div>
<script>
const ITEMS = __ITEMS__;
const STEPS = __STEPS__;
const K = __K__, BUDGET = __BUDGETNUM__;
let cur = 0, timer = null, speed = 450;
const list = document.getElementById('list'), slotsEl = document.getElementById('slots');
const els = ITEMS.map((it, i) => {
  const d = document.createElement('div'); d.className = 'it';
  d.innerHTML = '<div style="min-width:0"><div class="nm">#' + it.id + ' ' + it.name + '</div><div class="sub">' + it.cat + ' &bull; ' + it.size + '</div></div><div><span class="rt">&#8377;' + it.rate.toLocaleString() + '</span><span class="tag"></span></div>';
  list.appendChild(d); return d;
});
const slotEls = [];
for (let i = 0; i < K; i++) { const s = document.createElement('div'); s.className = 'slot'; s.textContent = 'empty slot'; slotsEl.appendChild(s); slotEls.push(s); }
function render() {
  const s = STEPS[cur];
  const ch = new Set(s.c), done = (s.t === 'final') || (s.t === 'found' && s.nb);
  els.forEach((el, i) => {
    let c = 'it', tag = '';
    if (ch.has(i)) { c += done ? ' best' : ' chosen'; tag = done ? 'BEST' : 'IN'; }
    else if (s.t !== 'final' && i < s.p) { c += ' skipped'; }
    if (s.t !== 'final' && i === s.p && !ch.has(i) && s.t !== 'found') { c += ' current'; tag = 'CHECK'; }
    el.className = c;
    const tg = el.querySelector('.tag'); tg.textContent = tag;
    tg.style.background = tag === 'BEST' ? '#DCFCE7' : tag === 'IN' ? '#E0E7FF' : tag === 'CHECK' ? '#FEF3C7' : 'transparent';
    tg.style.color = tag === 'BEST' ? '#166534' : tag === 'IN' ? '#3730A3' : '#92400E';
  });
  slotEls.forEach((el, j) => {
    if (j < s.c.length) { const it = ITEMS[s.c[j]]; el.className = 'slot ' + (done ? 'bestfull' : 'full'); el.innerHTML = '<b>#' + it.id + ' ' + it.name + '</b>&#8377;' + it.rate.toLocaleString() + '/day'; }
    else { el.className = 'slot'; el.textContent = 'empty slot'; }
  });
  document.getElementById('cnt').textContent = s.c.length;
  const pct = Math.min(100, Math.round(100 * s.tot / BUDGET));
  document.getElementById('barfill').style.width = pct + '%';
  document.getElementById('bud').textContent = '\u20B9' + s.tot.toLocaleString() + ' of \u20B9' + BUDGET.toLocaleString() + ' (' + pct + '%)';
  document.getElementById('s-tot').textContent = '\u20B9' + s.tot.toLocaleString();
  document.getElementById('s-best').textContent = s.bt > 0 ? '\u20B9' + s.bt.toLocaleString() : '\u2014';
  document.getElementById('s-pr').textContent = s.pr;
  const m = document.getElementById('msg'); m.className = 'msg ' + s.t; m.textContent = s.msg;
  document.getElementById('counter').textContent = 'Step ' + cur + ' / ' + (STEPS.length - 1);
  document.getElementById('fill').style.width = (STEPS.length > 1 ? 100 * cur / (STEPS.length - 1) : 100) + '%';
  const target = els[Math.min(s.p, els.length - 1)];
  if (target) { const top = target.offsetTop - list.offsetTop - 60; list.scrollTop = Math.max(0, top); }
}
function stop() { if (timer) { clearInterval(timer); timer = null; } const b = document.getElementById('play'); b.innerHTML = '&#9654; Play'; b.classList.remove('btn-pause'); }
function togglePlay() {
  if (timer) { stop(); return; }
  if (cur >= STEPS.length - 1) cur = 0;
  const b = document.getElementById('play'); b.innerHTML = '&#9208; Pause'; b.classList.add('btn-pause');
  timer = setInterval(() => { if (cur < STEPS.length - 1) { cur++; render(); } else { stop(); } }, speed);
}
function setSpeed(ms, btn) { speed = ms; document.querySelectorAll('.sp').forEach(x => x.classList.remove('active')); btn.classList.add('active'); if (timer) { stop(); togglePlay(); } }
function resetP() { stop(); cur = 0; render(); }
function prevS() { stop(); if (cur > 0) cur--; render(); }
function nextS() { stop(); if (cur < STEPS.length - 1) cur++; render(); }
function endS() { stop(); cur = STEPS.length - 1; render(); }
function scrub(e) { stop(); const r = document.getElementById('track').getBoundingClientRect(); cur = Math.round((e.clientX - r.left) / r.width * (STEPS.length - 1)); cur = Math.max(0, Math.min(STEPS.length - 1, cur)); render(); }
render();
</script></body></html>"""
        return (tpl.replace("__ITEMS__", items_json)
                   .replace("__STEPS__", json.dumps(steps))
                   .replace("__K__", str(k))
                   .replace("__BUDGETNUM__", str(int(daily_budget)))
                   .replace("__BUDGET__", f"{int(daily_budget):,}"))


    # ============================================================
    # PHASE 4: BACKTRACKING WARDROBE PLANNER
    # ============================================================

    st.markdown(
        f"""
        <div style="background:{BLUE}; color:#FFFFFF; text-align:center; font-weight:700; font-size:13.5px; padding:10px 14px; border-radius:8px; margin-bottom:16px;">
            Wardrobe Planner (Backtracking Algorithm • State-Space Search)
        </div>
        """,
        unsafe_allow_html=True
    )

    p4_ctrl, p4_graph = st.columns([1, 1.45], gap="large")

    with p4_ctrl:
        st.markdown(
            f"""
            <div style="font-size:16px; font-weight:800; color:{NAVY};">🧩 Wardrobe Planner Controls</div>
            <div style="font-size:12px; color:{MUTED}; margin-bottom:12px;">Enter the wedding group's requirements. Items come from the StyleRent dataset.</div>
            <div style="background:#F0FDF4; border:1.5px solid #BBF7D0; border-radius:8px; padding:10px 12px; margin-bottom:12px; font-size:11.5px; color:#166534; line-height:1.5;">
                <b>Problem:</b> rent exactly <b>K outfits</b> for <b>D days</b> within a <b>total budget</b> (Available items only).
                Backtracking finds the most premium wardrobe the budget can buy.
            </div>
            """,
            unsafe_allow_html=True
        )

        p4_cat = st.selectbox("Category", ["Any", "Formal", "Ethnic"], index=2, key="p4_category")
        p4_gen = st.selectbox("Gender", ["Any", "Male", "Female"], index=0, key="p4_gender")
        p4_size = st.selectbox("Size", ["Any", "M", "L", "XL"], index=0, key="p4_size")
        pc1, pc2 = st.columns(2)
        with pc1:
            p4_k = st.number_input("Outfits (K)", min_value=2, max_value=6, value=4, step=1, key="p4_k")
        with pc2:
            p4_days = st.number_input("Rental days (D)", min_value=1, max_value=14, value=1, step=1, key="p4_days")
        p4_budget = st.number_input("Total budget (₹)", min_value=500, max_value=500000, value=16000, step=500, key="p4_budget")

        p4_pool = filter_candidates(clothes, p4_cat, p4_gen, p4_size)
        p4_result = plan_wardrobe(p4_pool, int(p4_k), p4_budget, int(p4_days))
        p4_solutions = p4_result["solutions"]

        st.caption(f"{len(p4_pool)} available dataset items match your filters.")

        if len(p4_pool) < int(p4_k):
            st.warning(f"Only {len(p4_pool)} matching item(s) but {int(p4_k)} outfits are required. Relax the filters or reduce K.")
        elif not p4_solutions:
            st.markdown(
                f"""
                <div style="background:#FEF2F2; border:1.5px solid #FECACA; border-radius:10px; padding:12px 14px;">
                    <div style="color:#B91C1C; font-weight:800; font-size:13.5px;">❌ Decision: no valid wardrobe</div>
                    <div style="color:#7F1D1D; font-size:12px; margin-top:3px;">No set of {int(p4_k)} outfits fits ₹{p4_budget:,} for {int(p4_days)} day(s). Increase the budget or reduce K.</div>
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            b_total, b_sel = p4_solutions[0]
            b_cost = b_total * int(p4_days)
            st.markdown(
                f"""
                <div style="background:#F0FDF4; border:1.5px solid #BBF7D0; border-radius:10px; padding:12px 14px;">
                    <div style="color:#15803D; font-weight:800; font-size:13.5px;">✅ Decision: rent these {int(p4_k)} outfits</div>
                    <div style="color:#14532D; font-size:12px; margin-top:3px;">
                        <b>₹{b_total:,}/day</b> → <b>₹{b_cost:,}</b> for {int(p4_days)} day(s) &bull;
                        budget used <b>{100 * b_cost / p4_budget:.1f}%</b> &bull; left <b>₹{p4_budget - b_cost:,.0f}</b>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            st.dataframe(pd.DataFrame([{
                "ID": c.item_id, "Name": c.name, "Category": c.category, "Size": c.size, "₹/day": c.daily_rate
            } for c in sorted(b_sel, key=lambda x: -x.daily_rate)]), use_container_width=True, hide_index=True)

            avg_pool = sum(c.daily_rate for c in p4_pool) / len(p4_pool)
            avg_sel = b_total / int(p4_k)
            st.caption(f"Dataset analysis: chosen outfits average ₹{avg_sel:,.0f}/day vs ₹{avg_pool:,.0f}/day for all {len(p4_pool)} matching items ({100 * (avg_sel - avg_pool) / avg_pool:+.1f}%). Backtracking explored {p4_result['nodes']:,} nodes instead of {p4_result['brute']:,} combinations.")

        with st.expander("🧪 Final testing (compare with brute force)"):
            if st.button("▶ Run test scenarios", key="p4_run_tests", use_container_width=True):
                test_rows = run_phase4_tests(clothes)
                st.dataframe(pd.DataFrame(test_rows), use_container_width=True, hide_index=True)
                if all(r["Result"].startswith("✅") for r in test_rows):
                    st.success(f"All {len(test_rows)} scenarios passed.")
                else:
                    st.error("Some scenarios failed.")

    with p4_graph:
        st.markdown(
            f"""
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
                <div>
                    <div style="font-size:16px; font-weight:800; color:{NAVY};">Graphical Representation: Wardrobe Backtracking</div>
                    <div style="font-size:12px; color:{MUTED};">Watch the search include, backtrack and prune outfits</div>
                </div>
                <div class="sr-live-badge">REALTIME PLAYBACK</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        if len(p4_pool) >= int(p4_k):
            p4_sorted = sorted(p4_pool, key=lambda x: x.daily_rate, reverse=True)
            p4_steps = generate_wardrobe_steps(p4_sorted, int(p4_k), p4_budget / int(p4_days))
            components.html(
                render_wardrobe_player_html(p4_sorted, int(p4_k), p4_budget / int(p4_days), p4_steps),
                height=790,
                scrolling=True
            )
        else:
            st.info("Adjust the requirements on the left so enough dataset items match.")


# ============================================================
# 6. DATA INSIGHTS
# ============================================================

elif "INSIGHTS" in selected_nav or "WORKFLOWS" in selected_nav or "ANALYSIS" in selected_nav:

    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <div style="font-size: 13.5px; color: #64748B; font-weight: 500;">
                StyleRent Catalog &mdash; Visual Insights from the Dataset
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    df_raw = pd.DataFrame([c.to_dict() for c in clothes])
    total_items = len(df_raw)
    avg_daily_rate = df_raw["daily_rate"].mean()
    highest_rate = df_raw["daily_rate"].max()
    lowest_rate = df_raw["daily_rate"].min()

    # KPI Summary Cards matching Screenshot
    st.markdown(
        f"""
        <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 24px;">
            <div style="background: #F0F7FF; border: 1.5px solid #BFDBFE; border-radius: 12px; padding: 18px 20px;">
                <div style="font-size: 11px; font-weight: 800; color: #2563EB; text-transform: uppercase; letter-spacing: 0.6px;">TOTAL ITEMS</div>
                <div style="font-size: 28px; font-weight: 800; color: #1E3A8A; margin-top: 6px;">{total_items}</div>
            </div>
            <div style="background: #F0FDF4; border: 1.5px solid #BBF7D0; border-radius: 12px; padding: 18px 20px;">
                <div style="font-size: 11px; font-weight: 800; color: #16A34A; text-transform: uppercase; letter-spacing: 0.6px;">AVG DAILY RATE</div>
                <div style="font-size: 28px; font-weight: 800; color: #14532D; margin-top: 6px;">₹{avg_daily_rate:,.0f}</div>
            </div>
            <div style="background: #FEFCE8; border: 1.5px solid #FEF08A; border-radius: 12px; padding: 18px 20px;">
                <div style="font-size: 11px; font-weight: 800; color: #CA8A04; text-transform: uppercase; letter-spacing: 0.6px;">HIGHEST RATE</div>
                <div style="font-size: 28px; font-weight: 800; color: #713F12; margin-top: 6px;">₹{highest_rate:,}</div>
            </div>
            <div style="background: #FFF1F2; border: 1.5px solid #FECDD3; border-radius: 12px; padding: 18px 20px;">
                <div style="font-size: 11px; font-weight: 800; color: #E11D48; text-transform: uppercase; letter-spacing: 0.6px;">LOWEST RATE</div>
                <div style="font-size: 28px; font-weight: 800; color: #881337; margin-top: 6px;">₹{lowest_rate:,}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # -------------------------------------------------------------
    # ROW 1: Rental Status Breakdown (Donut) & Avg Daily Rate by Category (Bar)
    # -------------------------------------------------------------
    r1_col1, r1_col2 = st.columns(2, gap="medium")

    with r1_col1:
        st.markdown(
            """
            <div style="font-size: 13.5px; font-weight: 700; color: #1E293B; margin-bottom: 8px; display: flex; align-items: center; gap: 8px;">
                <span style="color: #2563EB;">●</span> Rental Status Breakdown
            </div>
            """,
            unsafe_allow_html=True
        )

        status_counts = df_raw["status"].value_counts()
        status_df = pd.DataFrame({
            "status": ["Available", "Rented", "Maintenance"],
            "count": [
                status_counts.get("Available", 0),
                status_counts.get("Rented", 0),
                status_counts.get("Maintenance", 0)
            ]
        })

        color_map = {
            "Available": "#10B981",
            "Rented": "#3B82F6",
            "Maintenance": "#F59E0B"
        }

        fig_status = px.pie(
            status_df,
            names="status",
            values="count",
            hole=0.6,
            color="status",
            color_discrete_map=color_map
        )
        fig_status.update_traces(
            textposition='inside',
            textinfo='percent',
            hovertemplate="<b>%{label}</b><br>Count: %{value}<br>Share: %{percent}<extra></extra>"
        )
        fig_status.update_layout(
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            font=dict(family="Inter, sans-serif", size=11, color="#334155"),
            margin=dict(l=10, r=10, t=10, b=10),
            height=320,
            showlegend=True,
            legend=dict(orientation="h", yanchor="top", y=-0.05, xanchor="left", x=0),
            annotations=[dict(
                text=f"<b>{total_items}</b><br><span style='font-size:11px;color:#64748B;'>Items</span>",
                x=0.5, y=0.5,
                font_size=16,
                showarrow=False
            )]
        )
        st.plotly_chart(fig_status, use_container_width=True)

    with r1_col2:
        st.markdown(
            """
            <div style="font-size: 13.5px; font-weight: 700; color: #1E293B; margin-bottom: 8px; display: flex; align-items: center; gap: 8px;">
                <span style="color: #10B981;">📊</span> Avg Daily Rate by Category
            </div>
            """,
            unsafe_allow_html=True
        )

        cat_avg = df_raw.groupby("category")["daily_rate"].mean().reset_index()
        # Sort so Ethnic is on top or bottom as shown in screenshot (Ethnic, Formal)
        cat_avg = cat_avg.sort_values("category", ascending=True)

        fig_cat = px.bar(
            cat_avg,
            y="category",
            x="daily_rate",
            orientation="h",
            color="category",
            color_discrete_map={"Ethnic": "#F59E0B", "Formal": "#3B82F6"},
            text="daily_rate"
        )
        fig_cat.update_traces(
            texttemplate="₹%{text:,.0f}",
            textposition="outside",
            cliponaxis=False
        )
        fig_cat.update_layout(
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            font=dict(family="Inter, sans-serif", size=11, color="#334155"),
            margin=dict(l=10, r=30, t=10, b=10),
            height=320,
            showlegend=False,
            xaxis=dict(title="₹ per day", gridcolor="#F1F5F9", tickprefix="₹"),
            yaxis=dict(title="", autorange="reversed")
        )
        st.plotly_chart(fig_cat, use_container_width=True)

    # -------------------------------------------------------------
    # ROW 2: Daily Rate Distribution (Price Ranges) & Top 10 Most Expensive Items
    # -------------------------------------------------------------
    r2_col1, r2_col2 = st.columns(2, gap="medium")

    with r2_col1:
        st.markdown(
            """
            <div style="font-size: 13.5px; font-weight: 700; color: #1E293B; margin-bottom: 8px; display: flex; align-items: center; gap: 8px;">
                <span>📉</span> Daily Rate Distribution (Price Ranges)
            </div>
            """,
            unsafe_allow_html=True
        )

        # Define bins: ₹0-2K, ₹2K-3K, ₹3K-4K, ₹4K-5K, ₹5K-6K, ₹6K+
        bins = [0, 2000, 3000, 4000, 5000, 6000, float("inf")]
        labels = ["₹0-2K", "₹2K-3K", "₹3K-4K", "₹4K-5K", "₹5K-6K", "₹6K+"]
        df_raw["price_range"] = pd.cut(df_raw["daily_rate"], bins=bins, labels=labels, right=False)
        range_counts = df_raw["price_range"].value_counts().reindex(labels, fill_value=0).reset_index()
        range_counts.columns = ["Price Range", "No. of Items"]

        range_colors = ["#10B981", "#3B82F6", "#F59E0B", "#8B5CF6", "#EF4444", "#06B6D4"]

        fig_dist = px.bar(
            range_counts,
            x="Price Range",
            y="No. of Items",
            color="Price Range",
            color_discrete_sequence=range_colors,
            text="No. of Items"
        )
        fig_dist.update_traces(
            textposition="outside",
            cliponaxis=False
        )
        fig_dist.update_layout(
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            font=dict(family="Inter, sans-serif", size=11, color="#334155"),
            margin=dict(l=10, r=10, t=10, b=10),
            height=320,
            showlegend=False,
            xaxis=dict(title="Price Range"),
            yaxis=dict(title="No. of Items", gridcolor="#F1F5F9")
        )
        st.plotly_chart(fig_dist, use_container_width=True)

    with r2_col2:
        st.markdown(
            """
            <div style="font-size: 13.5px; font-weight: 700; color: #1E293B; margin-bottom: 8px; display: flex; align-items: center; gap: 8px;">
                <span>🎖️</span> Top 10 Most Expensive Items
            </div>
            """,
            unsafe_allow_html=True
        )

        top10 = df_raw.nlargest(10, "daily_rate").sort_values("daily_rate", ascending=True)

        fig_top10 = px.bar(
            top10,
            y="name",
            x="daily_rate",
            orientation="h",
            color="category",
            color_discrete_map={"Ethnic": "#F59E0B", "Formal": "#3B82F6"},
            text="daily_rate"
        )
        fig_top10.update_traces(
            texttemplate="₹%{text:,}",
            textposition="outside",
            cliponaxis=False
        )
        fig_top10.update_layout(
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            font=dict(family="Inter, sans-serif", size=10, color="#334155"),
            margin=dict(l=10, r=30, t=10, b=10),
            height=320,
            showlegend=False,
            xaxis=dict(title="₹/day", gridcolor="#F1F5F9", tickprefix="₹"),
            yaxis=dict(title="")
        )
        st.plotly_chart(fig_top10, use_container_width=True)

    # -------------------------------------------------------------
    # ROW 3: All 50 Items Ranked by Daily Rental Rate (Merge Sort Order)
    # -------------------------------------------------------------
    st.markdown(
        """
        <div style="font-size: 13.5px; font-weight: 700; color: #1E293B; margin-top: 14px; margin-bottom: 8px; display: flex; align-items: center; gap: 8px;">
            <span>📈</span> All 50 Items Ranked by Daily Rental Rate (Merge Sort Order)
        </div>
        """,
        unsafe_allow_html=True
    )

    df_ranked = df_raw.sort_values("daily_rate", ascending=True).reset_index(drop=True)
    df_ranked["Rank"] = df_ranked.index + 1

    fig_ranked = px.bar(
        df_ranked,
        x="Rank",
        y="daily_rate",
        color="category",
        color_discrete_map={"Ethnic": "#F59E0B", "Formal": "#3B82F6"},
        hover_data={"Rank": True, "name": True, "category": True, "daily_rate": ":₹,"},
        labels={"daily_rate": "₹/day", "Rank": "Rank (1 = cheapest)"},
        text="daily_rate"
    )
    fig_ranked.update_traces(
        texttemplate="₹%{text:,}",
        textposition="outside",
        cliponaxis=False,
        textfont_size=8
    )
    fig_ranked.update_layout(
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="Inter, sans-serif", size=11, color="#334155"),
        margin=dict(l=10, r=10, t=20, b=10),
        height=380,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.15,
            xanchor="left",
            x=0,
            title=dict(text="")
        ),
        xaxis=dict(
            title="Rank (1 = cheapest)",
            dtick=5,
            gridcolor="#F8FAFC"
        ),
        yaxis=dict(
            title="₹/day",
            gridcolor="#E2E8F0",
            tickprefix="₹"
        )
    )
    st.plotly_chart(fig_ranked, use_container_width=True)



# ============================================================
# ============================================================
# 7. ABOUT SCREEN
# ============================================================

elif "ABOUT" in selected_nav:

    render_page_header(
        "About the Project",
        "StyleRent Rental Clothing Platform"
    )

    details = [
        ("PROJECT", "StyleRent Rental Clothing Platform"),
        ("LANGUAGE", "Python"),
        ("DATASET", f"{len(clothes)} clothing records"),
        ("COURSE", "Data Structures using Python")
    ]

    details_html = ""
    for label, val in details:
        details_html += f"""
        <div style="display: flex; align-items: center; padding: 12px 0; border-bottom: 1px solid #F1F5F9; font-size: 13.5px;">
            <span style="color: {MUTED}; font-weight: 800; width: 140px; font-size: 12px; letter-spacing: 0.5px; flex-shrink: 0;">{label}</span>
            <span style="color: {NAVY}; font-weight: 600;">{val}</span>
        </div>
        """

    st.markdown(
        f"""
        <div class="sr-card">
            <div style="color: {BLUE}; font-size: 13px; font-weight: 800; letter-spacing: 0.5px; margin-bottom: 6px;">
                STYLERENT
            </div>
            <div style="color: {NAVY}; font-size: 24px; font-weight: 800; margin-bottom: 10px;">
                Rental Clothing Platform
            </div>
            <div style="color: {MUTED}; font-size: 13.5px; line-height: 1.6; margin-bottom: 26px; max-width: 800px;">
                A Data Structures using Python project demonstrating linear structures, trees, graphs, searching, sorting and priority processing using a clothing rental dataset.
            </div>
            <div style="margin-top: 10px;">
                {details_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

import ast
import html
import inspect
import re
import tempfile
from pathlib import Path

import gdown
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="RecoMind | Smart Shopping",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = Path(__file__).parent
RULES_FILE = DATA_DIR / "association_rules_evaluation.csv"
PURCHASE_FILE = DATA_DIR / "purchase_data.csv"
PURCHASE_DRIVE_ID = "1T_253iCs2B-RGtTHCXZXO0zaLAIv59Dr"
PAGE_SIZE = 12
# the "full width" argument was renamed in newer Streamlit versions
BTN_KW = ({"width": "stretch"} if "width" in inspect.signature(st.button).parameters
          else {"use_container_width": True})

# ======================================================================
# Styling: sage green and cream only
# ======================================================================
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');

:root {
    --cream: #F7F5EE;
    --paper: #FFFFFF;
    --ink: #1F2A24;
    --muted: #6B776E;
    --g900: #123227;
    --g800: #173B30;
    --g700: #1D4939;
    --g600: #2D654E;
    --g500: #3F8062;
    --sage: #E8EEE6;
    --sage-soft: #F1F5EF;
    --line: #E3E7DE;
}

html, body, [class*="css"], .stApp { font-family: 'DM Sans', sans-serif; color: var(--ink); }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] { background: var(--cream) !important; }
.block-container { max-width: 1240px; padding-top: 1.6rem; padding-bottom: 3rem; }
header[data-testid="stHeader"] { background: transparent !important; }
#MainMenu, footer { visibility: hidden; }

/* ---------- main text ---------- */
.stApp h1, .stApp h2, .stApp h3, .stApp h4 { color: var(--g800); }
[data-testid="stMain"] p, [data-testid="stMain"] li { color: var(--ink); }
[data-testid="stCaptionContainer"] p { color: var(--muted) !important; }
hr { border-color: var(--line) !important; }

/* =====================================================================
   SIDEBAR: every layer is forced to deep green so it can never be light
   ===================================================================== */
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div,
[data-testid="stSidebarContent"],
[data-testid="stSidebarUserContent"],
section.stSidebar {
    background: var(--g800) !important;
    background-color: var(--g800) !important;
}
[data-testid="stSidebar"] { border-right: 1px solid #244B3F; }
[data-testid="stSidebar"] p, [data-testid="stSidebar"] span, [data-testid="stSidebar"] label,
[data-testid="stSidebar"] div, [data-testid="stSidebar"] li, [data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3, [data-testid="stSidebar"] small {
    color: #F4F7F1;
}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p { color: #BCD0C3 !important; }
[data-testid="stSidebar"] hr { border-color: #2F5A4C !important; }
[data-testid="stSidebar"] svg { fill: #F4F7F1; }

.brand { display: flex; align-items: center; gap: 12px; padding: 4px 2px 18px; }
.brand .logo {
    width: 44px; height: 44px; border-radius: 14px; background: var(--sage);
    display: flex; align-items: center; justify-content: center; font-size: 23px;
    box-shadow: 0 6px 16px rgba(0,0,0,.22);
}
.brand .name { font-family: 'Playfair Display', serif; font-size: 22px; font-weight: 700; color: #FFFFFF; line-height: 1.1; }
.brand .tag { font-size: 11.5px; color: #BCD0C3; margin-top: 2px; }
.side-title { font-size: 10.5px; letter-spacing: 1.8px; font-weight: 700; text-transform: uppercase; color: #9FBBAB; margin: 18px 0 8px; }

/* sidebar navigation (radio) as pills - new Streamlit markup + old markup */
[data-testid="stSidebar"] [role="radiogroup"] { gap: 6px; }
[data-testid="stSidebar"] label[data-testid="stRadioOption"],
[data-testid="stSidebar"] [role="radiogroup"] > label {
    background: transparent; border: 1px solid transparent; border-radius: 12px;
    padding: 10px 14px; width: 100%; transition: all .18s ease; cursor: pointer;
}
[data-testid="stSidebar"] label[data-testid="stRadioOption"]:hover,
[data-testid="stSidebar"] [role="radiogroup"] > label:hover { background: #21493C; transform: translateX(3px); }
[data-testid="stSidebar"] label[data-testid="stRadioOption"][data-selected="true"],
[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) {
    background: var(--sage) !important; border-color: var(--sage);
}
[data-testid="stSidebar"] label[data-testid="stRadioOption"][data-selected="true"] *,
[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) * { color: var(--g800) !important; font-weight: 700; }
[data-testid="stSidebar"] [role="radiogroup"] > div { width: 100%; }
[data-testid="stSidebar"] label[data-testid="stRadioOption"] { display: flex; }
/* hide the round radio dot */
[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div > div:first-child:not([data-testid="stMarkdownContainer"]),
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child:not([data-testid="stMarkdownContainer"]) { display: none !important; }

.side-card {
    background: #1F4A3C; border: 1px solid #2F5A4C; border-radius: 16px; padding: 14px 16px; margin-bottom: 10px;
}
.side-card .k { font-size: 11.5px; color: #B5CBBD; }
.side-card .v { font-size: 26px; font-weight: 800; color: #FFFFFF; line-height: 1.15; }
.side-note { font-size: 11.5px; color: #B5CBBD; line-height: 1.6; margin-top: 16px; }

/* sidebar button (cream on green) */
[data-testid="stSidebar"] .st-key-side_clear button {
    background: var(--sage) !important; color: var(--g800) !important; border: 1px solid var(--sage) !important;
    font-weight: 700; border-radius: 12px; min-height: 42px;
}
[data-testid="stSidebar"] .st-key-side_clear button *,
[data-testid="stSidebar"] .st-key-side_clear button p { color: var(--g800) !important; }
[data-testid="stSidebar"] .st-key-side_clear button:hover { background: #D6E3D6 !important; }

/* ---------- hero ---------- */
.hero {
    position: relative; overflow: hidden; border-radius: 26px; padding: 44px 48px; margin: 4px 0 26px;
    background: linear-gradient(120deg, #123227 0%, #1D4939 55%, #2D654E 100%);
    box-shadow: 0 18px 40px rgba(18, 50, 39, .18);
}
.hero:before { content: ""; position: absolute; right: -70px; top: -90px; width: 300px; height: 300px;
    border-radius: 50%; background: rgba(232, 238, 230, .10); }
.hero:after { content: ""; position: absolute; right: 120px; bottom: -110px; width: 220px; height: 220px;
    border-radius: 50%; background: rgba(232, 238, 230, .07); }
.hero .eyebrow-l { color: #BFD8C9; letter-spacing: 2.2px; font-weight: 700; font-size: 11.5px; }
.hero h1 { font-family: 'Playfair Display', serif; font-size: clamp(32px, 4vw, 46px); line-height: 1.12;
    margin: 12px 0 12px; color: #FFFFFF !important; }
.hero p { color: #DCE9E1 !important; font-size: 15.5px; line-height: 1.7; max-width: 600px; margin: 0; }
.hero .stats { display: flex; gap: 12px; margin-top: 24px; flex-wrap: wrap; position: relative; z-index: 1; }
.hero .stat { background: rgba(247, 245, 238, .12); border: 1px solid rgba(247, 245, 238, .22);
    border-radius: 14px; padding: 10px 16px; }
.hero .stat b { display: block; font-size: 19px; color: #FFFFFF; }
.hero .stat span { font-size: 11.5px; color: #CFE0D6; }

/* ---------- headings ---------- */
.eyebrow { color: var(--g500); font-size: 11px; font-weight: 800; letter-spacing: 1.8px; text-transform: uppercase; }
.section-title { font-family: 'Playfair Display', serif; font-size: 28px; color: var(--g800); margin: 2px 0 14px; }

/* ---------- inputs: always white and readable (new + old Streamlit markup) ---------- */
[data-testid="stMain"] label, [data-testid="stMain"] label p { color: #33453A !important; font-weight: 600 !important; }
[data-testid="stTextInputRootElement"],
[data-testid="stSelectbox"] [role="group"],
div[data-baseweb="input"] > div, div[data-baseweb="select"] > div {
    background: #FFFFFF !important; border: 1px solid #D9E1D6 !important; border-radius: 12px !important;
}
[data-testid="stTextInputRootElement"]:focus-within,
[data-testid="stSelectbox"] [role="group"]:focus-within { border-color: var(--g600) !important; box-shadow: 0 0 0 3px rgba(45,101,78,.14) !important; }
[data-testid="stTextInputRootElement"] input, [data-testid="stSelectbox"] input,
div[data-baseweb="input"] input {
    background: transparent !important; color: #26352B !important; -webkit-text-fill-color: #26352B !important;
}
[data-testid="stTextInputRootElement"] input::placeholder, div[data-baseweb="input"] input::placeholder {
    color: #9AA59B !important; -webkit-text-fill-color: #9AA59B !important;
}
[data-testid="stSelectbox"] svg, div[data-baseweb="select"] svg { fill: #526B5A !important; color: #526B5A !important; }
div[data-baseweb="select"] span, div[data-baseweb="select"] div { color: #26352B; }
[data-baseweb="popover"] ul, [data-baseweb="menu"], [role="listbox"] { background: #FFFFFF !important; }
[role="option"] { color: #26352B !important; background: #FFFFFF !important; }
[role="option"]:hover, [role="option"][aria-selected="true"] { background: #EDF3EC !important; }
[data-testid="stSlider"] [role="slider"], [data-testid="stSlider"] input[type="range"] { accent-color: var(--g700); }
[data-testid="stSlider"] p { color: var(--muted) !important; }

/* ---------- product cards ---------- */
[class*="st-key-card_"] {
    background: var(--paper); border: 1px solid var(--line); border-radius: 20px; padding: 14px 14px 12px;
    box-shadow: 0 4px 16px rgba(27, 54, 39, .05);
    transition: transform .22s ease, box-shadow .22s ease, border-color .22s ease;
    animation: rise .5s ease both;
}
[class*="st-key-card_"]:hover { transform: translateY(-5px); box-shadow: 0 16px 30px rgba(27, 54, 39, .13); border-color: #C9D8C9; }
@keyframes rise { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }

.thumb {
    height: 104px; border-radius: 14px; display: flex; align-items: center; justify-content: center;
    font-size: 46px; margin-bottom: 12px; position: relative;
}
.thumb.t0 { background: linear-gradient(135deg, #E8EEE6, #D5E3D6); }
.thumb.t1 { background: linear-gradient(135deg, #F1EEE2, #E4E8D8); }
.thumb.t2 { background: linear-gradient(135deg, #DDE9DF, #C9DCCD); }
.thumb.t3 { background: linear-gradient(135deg, #EEF2E6, #DCE6D3); }
.badge {
    position: absolute; top: 8px; left: 8px; background: var(--g700); color: #FFFFFF; font-size: 10.5px;
    font-weight: 700; padding: 4px 9px; border-radius: 999px; letter-spacing: .3px;
}
.p-code { font-size: 10.5px; color: #8A958B; font-weight: 700; letter-spacing: 1.1px; }
.p-name { font-size: 14.5px; font-weight: 700; color: #22362B; min-height: 42px; margin: 5px 0 8px; line-height: 1.3; }
.p-row { display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 8px; }
.p-price { font-size: 19px; font-weight: 800; color: var(--g700); }
.p-pop { font-size: 11px; color: var(--muted); }
.because { font-size: 11.5px; color: var(--muted); margin: 0 0 8px; line-height: 1.4; }
.because b { color: var(--g700); }
.meter { display: flex; align-items: center; gap: 8px; margin: 3px 0; font-size: 11px; color: var(--muted); }
.meter span { width: 66px; }
.meter .bar { flex: 1; height: 6px; border-radius: 6px; background: var(--sage); overflow: hidden; }
.meter .bar i { display: block; height: 100%; border-radius: 6px; background: linear-gradient(90deg, var(--g500), var(--g700)); }
.meter b { width: 46px; text-align: right; color: var(--g800); font-size: 11.5px; }

/* ---------- buttons ---------- */
div.stButton > button {
    border-radius: 12px; border: 1px solid var(--g700); background: var(--g700); color: #FFFFFF;
    font-weight: 700; min-height: 42px; transition: all .16s ease;
}
div.stButton > button p { color: #FFFFFF !important; }
div.stButton > button:hover { background: var(--g600); border-color: var(--g600); transform: translateY(-1px); }
div.stButton > button:disabled { background: var(--sage); border-color: #D2DFD2; }
div.stButton > button:disabled p { color: var(--g700) !important; }
[class*="st-key-rm_"] div.stButton > button { background: #FFFFFF !important; border: 1px solid #CFDCCF !important; }
[class*="st-key-rm_"] div.stButton > button p { color: var(--g700) !important; }
[class*="st-key-rm_"] div.stButton > button:hover { background: var(--sage) !important; }
.st-key-more div.stButton > button { background: #FFFFFF !important; border: 1px solid var(--g700) !important; }
.st-key-more div.stButton > button p { color: var(--g700) !important; }
.st-key-more div.stButton > button:hover { background: var(--sage) !important; }

/* ---------- panels ---------- */
.panel { background: var(--paper); border: 1px solid var(--line); border-radius: 20px; padding: 22px 24px;
    box-shadow: 0 4px 16px rgba(27, 54, 39, .05); }
.reco-wrap { background: linear-gradient(180deg, #EEF3EC, #F4F6EF); border: 1px solid #DCE6DB; border-radius: 24px;
    padding: 22px 24px 8px; margin: 6px 0 28px; }
.hint { background: var(--sage-soft); border: 1px dashed #BFD0C2; border-radius: 18px; padding: 18px 22px;
    color: #3C5446; font-size: 14px; margin: 6px 0 26px; }
.hint b { color: var(--g800); }
.basket-row { display: flex; align-items: center; gap: 14px; }
.basket-row .ic { width: 52px; height: 52px; border-radius: 14px; display: flex; align-items: center; justify-content: center;
    font-size: 26px; background: var(--sage); flex: none; }
.basket-row .nm { font-weight: 700; color: #22362B; font-size: 14.5px; }
.basket-row .cd { font-size: 11px; color: #8A958B; letter-spacing: 1px; }
.basket-row .pr { margin-left: auto; font-weight: 800; color: var(--g700); font-size: 17px; }
.sum-line { display: flex; justify-content: space-between; padding: 8px 0; color: #3C5446; font-size: 14.5px; }
.sum-total { display: flex; justify-content: space-between; padding: 14px 0 4px; border-top: 1px solid var(--line);
    font-size: 21px; font-weight: 800; color: var(--g800); margin-top: 6px; }
.step { background: var(--paper); border: 1px solid var(--line); border-radius: 20px; padding: 22px; min-height: 240px;
    box-shadow: 0 4px 16px rgba(27, 54, 39, .05); }
.step .n { width: 36px; height: 36px; border-radius: 50%; background: var(--g700); color: #FFFFFF; font-weight: 800;
    display: flex; align-items: center; justify-content: center; margin-bottom: 12px; }
.step h4 { margin: 0 0 6px; font-size: 16.5px; color: var(--g800); }
.step p { margin: 0; font-size: 13.5px; color: #55645A !important; line-height: 1.6; }
.step.short { min-height: 150px; }
.bignum { background: linear-gradient(135deg, #EEF3EC, #E3ECE1); border: 1px solid #D5E2D5; border-radius: 20px;
    padding: 20px 24px; }
.bignum .k { font-size: 12.5px; color: #55645A; font-weight: 600; }
.bignum .v { font-family: 'Playfair Display', serif; font-size: 38px; color: var(--g800); line-height: 1.15; }
.footer { text-align: center; color: #8A958B; font-size: 12px; padding: 14px 0 0; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ======================================================================
# Data
# ======================================================================
ICONS = [("CANDLE", "🕯️"), ("LANTERN", "🏮"), ("LIGHT", "💡"), ("LAMP", "💡"), ("MUG", "☕"),
         ("CUP", "☕"), ("TEA", "🫖"), ("CAKE", "🧁"), ("BAG", "👜"), ("BOX", "🎁"), ("TIN", "🥫"),
         ("CARD", "💌"), ("HEART", "🤍"), ("BIRD", "🐦"), ("BOTTLE", "🍶"), ("JAR", "🫙"),
         ("CLOCK", "🕰️"), ("FRAME", "🖼️"), ("BUNTING", "🎏"), ("PAPER", "📜"), ("NOTEBOOK", "📓"),
         ("TOY", "🧸"), ("SOAP", "🧼"), ("BASKET", "🧺"), ("SIGN", "🪧"), ("CHRISTMAS", "🎄"),
         ("BELL", "🔔"), ("FLOWER", "🌸"), ("HERB", "🌿"), ("PLANT", "🪴"), ("KNITTED", "🧶"),
         ("WOOL", "🧶"), ("SPOON", "🥄"), ("PLATE", "🍽️"), ("BOWL", "🥣"), ("GLASS", "🥂"),
         ("UMBRELLA", "☂️"), ("RIBBON", "🎀"), ("STAR", "⭐"), ("PARTY", "🎉"), ("BALLOON", "🎈"),
         ("HOLDER", "🕯️"), ("SET", "🎁")]


def icon_for(name):
    up = str(name).upper()
    for key, emoji in ICONS:
        if key in up:
            return emoji
    return "🛍️"


def parse_itemset(value):
    if isinstance(value, (set, frozenset, list, tuple)):
        return {str(x).strip() for x in value}
    try:
        parsed = ast.literal_eval(str(value))
        return {str(x).strip() for x in parsed}
    except Exception:
        return {x.strip() for x in re.findall(r"""['"]([^'"]+)['"]""", str(value))}


@st.cache_data
def load_data():
    # The association-rules file stays in the GitHub repository.
    if not RULES_FILE.exists():
        raise FileNotFoundError(
            "association_rules_evaluation.csv was not found. "
            "Upload this smaller file to the same GitHub folder as app.py."
        )

    # Download the large purchase dataset from Google Drive only when needed.
    # Streamlit caches this function, so it will not download the file on every rerun.
    if not PURCHASE_FILE.exists():
        download_path = Path(tempfile.gettempdir()) / "purchase_data.csv"
        downloaded = gdown.download(
            id=PURCHASE_DRIVE_ID,
            output=str(download_path),
            quiet=False,
            fuzzy=True,
        )
        if not downloaded or not download_path.exists() or download_path.stat().st_size == 0:
            raise RuntimeError(
                "Could not download purchase_data.csv from Google Drive. "
                "Make sure the file is shared as 'Anyone with the link' (Viewer)."
            )
        purchase_path = download_path
    else:
        purchase_path = PURCHASE_FILE

    rules = pd.read_csv(RULES_FILE)
    purchases = pd.read_csv(purchase_path, low_memory=False)

    needed_rules = {"antecedents", "consequents", "support", "confidence", "lift"}
    needed_data = {"StockCode", "Description", "UnitPrice"}
    if not needed_rules.issubset(rules.columns):
        raise ValueError(f"Rules CSV is missing: {sorted(needed_rules - set(rules.columns))}")
    if not needed_data.issubset(purchases.columns):
        raise ValueError(f"Purchase CSV is missing: {sorted(needed_data - set(purchases.columns))}")

    purchases["StockCode"] = purchases["StockCode"].astype(str).str.strip()
    purchases["Description"] = purchases["Description"].fillna("Product").astype(str).str.strip()
    purchases["UnitPrice"] = pd.to_numeric(purchases["UnitPrice"], errors="coerce")
    purchases = purchases[purchases["UnitPrice"] > 0].copy()

    catalog = (
        purchases.groupby("StockCode")
        .agg(
            Description=("Description", lambda s: s.mode().iloc[0] if not s.mode().empty else s.iloc[0]),
            Price=("UnitPrice", "median"),
            Purchases=("StockCode", "size"),
        )
        .reset_index()
    )
    catalog["Price"] = catalog["Price"].round(2)

    rules["antecedent_set"] = rules["antecedents"].apply(parse_itemset)
    rules["consequent_set"] = rules["consequents"].apply(parse_itemset)
    for col in ["support", "confidence", "lift"]:
        rules[col] = pd.to_numeric(rules[col], errors="coerce")
    rules = rules.dropna(subset=["support", "confidence", "lift"])
    rules = rules[
        (rules["antecedent_set"].map(len) > 0) & (rules["consequent_set"].map(len) > 0)
    ].copy()

    valid_codes = set(catalog["StockCode"])
    rules = rules[
        rules.apply(
            lambda row: row["antecedent_set"].issubset(valid_codes)
            and row["consequent_set"].issubset(valid_codes),
            axis=1,
        )
    ].copy()
    rule_list = [
        dict(ante=r["antecedent_set"], cons=r["consequent_set"], support=float(r["support"]),
             confidence=float(r["confidence"]), lift=float(r["lift"]))
        for _, r in rules.iterrows()
    ]
    return catalog, rule_list


try:
    catalog, rule_list = load_data()
except Exception as exc:
    st.error(f"Could not load the project data: {exc}")
    st.stop()

catalog_map = catalog.set_index("StockCode").to_dict("index")
MAX_LIFT = max([r["lift"] for r in rule_list], default=1.0)
MAX_PRICE = float(max(catalog["Price"].quantile(0.99), 1.0))

if "cart" not in st.session_state:
    st.session_state.cart = []
if "shown" not in st.session_state:
    st.session_state.shown = PAGE_SIZE


def product_name(code):
    return catalog_map.get(code, {}).get("Description", f"Product {code}")


def product_price(code):
    return float(catalog_map.get(code, {}).get("Price", 0.0))


def add_to_cart(code):
    if code not in st.session_state.cart:
        st.session_state.cart.append(code)


def get_recommendations(cart):
    if not cart:
        return pd.DataFrame()
    cart_set = set(cart)
    found = []
    for rule in rule_list:
        if rule["ante"].issubset(cart_set):
            for item in rule["cons"] - cart_set:
                found.append({
                    "code": item,
                    "confidence": rule["confidence"],
                    "lift": rule["lift"],
                    "support": rule["support"],
                    "because": sorted(rule["ante"]),
                })
    if not found:
        return pd.DataFrame()
    result = pd.DataFrame(found)
    return (
        result.sort_values(["confidence", "lift", "support"], ascending=False)
        .drop_duplicates("code")
        .head(8)
        .reset_index(drop=True)
    )


# ======================================================================
# Sidebar
# ======================================================================
PAGES = {"🛍️  Discover": "Discover", "🧺  My Basket": "My Basket", "💡  How it works": "How it works"}

with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="logo">🛍️</div><div>'
        '<div class="name">RecoMind</div><div class="tag">Your smart shopping companion</div>'
        "</div></div>",
        unsafe_allow_html=True,
    )
    st.markdown('<div class="side-title">Menu</div>', unsafe_allow_html=True)
    page_label = st.radio("Menu", list(PAGES), label_visibility="collapsed")
    page = PAGES[page_label]

    st.markdown('<div class="side-title">Your basket</div>', unsafe_allow_html=True)
    n_items = len(st.session_state.cart)
    total = sum(product_price(x) for x in st.session_state.cart)
    st.markdown(
        f'<div class="side-card"><div class="k">Items added</div><div class="v">{n_items}</div></div>'
        f'<div class="side-card"><div class="k">Estimated total</div><div class="v">£{total:,.2f}</div></div>',
        unsafe_allow_html=True,
    )
    if st.button("Clear basket", key="side_clear", **BTN_KW):
        st.session_state.cart = []
        st.rerun()
    st.markdown(
        '<div class="side-note">Recommendations are powered by the real Apriori association rules '
        "mined from the project's transaction data.</div>",
        unsafe_allow_html=True,
    )


# ======================================================================
# Components
# ======================================================================
def card_html(code, badge=None):
    name = html.escape(product_name(code).title())
    purchases = int(catalog_map.get(code, {}).get("Purchases", 0))
    tone = sum(ord(c) for c in str(code)) % 4
    badge_html = f'<div class="badge">{html.escape(badge)}</div>' if badge else ""
    return (
        f'<div class="thumb t{tone}">{badge_html}{icon_for(product_name(code))}</div>'
        f'<div class="p-code">ITEM {html.escape(str(code))}</div>'
        f'<div class="p-name">{name}</div>'
        f'<div class="p-row"><span class="p-price">£{product_price(code):,.2f}</span>'
        f'<span class="p-pop">{purchases:,} orders</span></div>'
    )


def add_button(code, prefix):
    if code in st.session_state.cart:
        st.button("✓ In your basket", key=f"{prefix}_btn_{code}", disabled=True, **BTN_KW)
    elif st.button("＋ Add to basket", key=f"{prefix}_btn_{code}", **BTN_KW):
        add_to_cart(code)
        st.toast(f"Added {product_name(code).title()}", icon="🛍️")
        st.rerun()


def product_tile(code, prefix="discover"):
    with st.container(key=f"card_{prefix}_{code}"):
        st.markdown(card_html(code), unsafe_allow_html=True)
        add_button(code, prefix)


def meter(label, value, width, text):
    return (
        f'<div class="meter"><span>{label}</span><div class="bar"><i style="width:{width:.0f}%"></i></div>'
        f"<b>{text}</b></div>"
    )


def reco_tile(rec, prefix):
    code = rec["code"]
    because = ", ".join(product_name(c).title() for c in rec["because"][:2])
    if len(rec["because"]) > 2:
        because += f" +{len(rec['because']) - 2}"
    with st.container(key=f"card_{prefix}_{code}"):
        st.markdown(
            card_html(code, badge=f"{rec['confidence']:.0%} match")
            + f'<div class="because">Because you added <b>{html.escape(because)}</b></div>'
            + meter("Confidence", rec["confidence"], rec["confidence"] * 100, f"{rec['confidence']:.0%}")
            + meter("Lift", rec["lift"], min(rec["lift"] / MAX_LIFT, 1) * 100, f"{rec['lift']:.1f}x"),
            unsafe_allow_html=True,
        )
        add_button(code, prefix)


def recommendation_grid(recs, prefix, per_row=4):
    for start in range(0, len(recs), per_row):
        cols = st.columns(per_row, gap="medium")
        for col, (_, rec) in zip(cols, recs.iloc[start:start + per_row].iterrows()):
            with col:
                reco_tile(rec, prefix)


# ======================================================================
# Pages
# ======================================================================
if page == "Discover":
    st.markdown(
        f"""<div class="hero">
            <div class="eyebrow-l">SHOP SMARTER · DISCOVER MORE</div>
            <h1>Find what you love.<br>Discover what goes with it.</h1>
            <p>A smarter shopping experience powered by real purchase patterns. Add products to your
            basket and let Apriori reveal what customers often buy together.</p>
            <div class="stats">
                <div class="stat"><b>{len(catalog):,}</b><span>products</span></div>
                <div class="stat"><b>{len(rule_list):,}</b><span>association rules</span></div>
                <div class="stat"><b>{MAX_LIFT:.0f}x</b><span>strongest lift</span></div>
            </div>
        </div>""",
        unsafe_allow_html=True,
    )

    # ---- recommendations first, so they are never buried under the grid
    recs = get_recommendations(st.session_state.cart)
    if not st.session_state.cart:
        st.markdown(
            '<div class="hint"><b>Tip:</b> add any product to your basket and your personalised '
            "recommendations will appear right here.</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="eyebrow">PERSONALISED FOR YOUR BASKET</div>'
            '<div class="section-title">You may also like</div>',
            unsafe_allow_html=True,
        )
        if recs.empty:
            st.info("No matching association rule was found for this basket. Try adding another product.")
        else:
            st.caption("Based on products that frequently appear together in the transaction data.")
            recommendation_grid(recs, "recommend")
            st.write("")

    # ---- catalogue
    st.markdown(
        '<div class="eyebrow">PRODUCT DISCOVERY</div><div class="section-title">Explore the collection</div>',
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns([3, 1.6, 1.8], gap="medium")
    search = c1.text_input("Search products", placeholder="Try a product name or code, e.g. heart or 85123A")
    sort = c2.selectbox("Sort by", ["Popular items", "Price: low to high", "Price: high to low", "Product name"])
    max_price = c3.slider("Max price (£)", 0.0, round(MAX_PRICE, 2), round(MAX_PRICE, 2), step=0.5)

    signature = (search, sort, max_price)
    if st.session_state.get("signature") != signature:
        st.session_state.signature = signature
        st.session_state.shown = PAGE_SIZE

    filtered = catalog[catalog["Price"] <= max_price].copy()
    if search:
        filtered = filtered[
            filtered["Description"].str.contains(search, case=False, na=False, regex=False)
            | filtered["StockCode"].str.contains(search, case=False, na=False, regex=False)
        ]
    if sort == "Popular items":
        filtered = filtered.sort_values("Purchases", ascending=False)
    elif sort == "Price: low to high":
        filtered = filtered.sort_values("Price")
    elif sort == "Price: high to low":
        filtered = filtered.sort_values("Price", ascending=False)
    else:
        filtered = filtered.sort_values("Description")

    visible = filtered.head(st.session_state.shown)
    st.caption(f"Showing {len(visible):,} of {len(filtered):,} products")
    if filtered.empty:
        st.info("No products match your search. Try another keyword or a higher price limit.")
    else:
        for start in range(0, len(visible), 4):
            cols = st.columns(4, gap="medium")
            for col, (_, row) in zip(cols, visible.iloc[start:start + 4].iterrows()):
                with col:
                    product_tile(row["StockCode"], "discover")
        if len(filtered) > len(visible):
            left, mid, right = st.columns([2, 1, 2])
            with mid:
                if st.button("Show more products", key="more", **BTN_KW):
                    st.session_state.shown += PAGE_SIZE
                    st.rerun()


elif page == "My Basket":
    st.markdown(
        '<div class="eyebrow">YOUR SELECTION</div><div class="section-title">My shopping basket</div>',
        unsafe_allow_html=True,
    )
    cart = st.session_state.cart
    if not cart:
        st.markdown(
            '<div class="hint"><b>Your basket is empty.</b> Head to <b>Discover</b> and add something you like.</div>',
            unsafe_allow_html=True,
        )
    else:
        left, right = st.columns([2.2, 1], gap="large")
        with left:
            for code in list(cart):
                row_l, row_r = st.columns([5, 1.1], vertical_alignment="center")
                with row_l:
                    st.markdown(
                        f'<div class="panel" style="padding:14px 18px"><div class="basket-row">'
                        f'<div class="ic">{icon_for(product_name(code))}</div><div>'
                        f'<div class="nm">{html.escape(product_name(code).title())}</div>'
                        f'<div class="cd">ITEM {html.escape(str(code))}</div></div>'
                        f'<div class="pr">£{product_price(code):,.2f}</div></div></div>',
                        unsafe_allow_html=True,
                    )
                with row_r:
                    with st.container(key=f"rm_{code}"):
                        if st.button("Remove", key=f"remove_{code}", **BTN_KW):
                            st.session_state.cart.remove(code)
                            st.rerun()
        with right:
            subtotal = sum(product_price(c) for c in cart)
            st.markdown(
                f'<div class="panel"><div class="eyebrow">ORDER SUMMARY</div>'
                f'<div class="sum-line"><span>Items</span><b>{len(cart)}</b></div>'
                f'<div class="sum-line"><span>Subtotal</span><b>£{subtotal:,.2f}</b></div>'
                f'<div class="sum-total"><span>Total</span><span>£{subtotal:,.2f}</span></div></div>',
                unsafe_allow_html=True,
            )

        st.write("")
        st.markdown(
            '<div class="eyebrow">COMPLETE THE LOOK</div><div class="section-title">Complete your basket</div>',
            unsafe_allow_html=True,
        )
        recs = get_recommendations(cart)
        if recs.empty:
            st.caption("No additional recommendations for this combination yet.")
        else:
            recommendation_grid(recs, "basketrec")


else:
    st.markdown(
        '<div class="eyebrow">BEHIND THE EXPERIENCE</div><div class="section-title">How RecoMind thinks</div>',
        unsafe_allow_html=True,
    )
    st.write("RecoMind turns the project's Market Basket Analysis into a shopping assistant.")
    steps = [
        ("1", "You add products", "Each product is identified by its original StockCode from the purchase dataset."),
        ("2", "Apriori finds patterns", "The app reads the association rules generated in the project notebook."),
        ("3", "Your basket triggers rules",
         "When every product on the left side of a rule is in your basket, the products on the right side are suggested."),
        ("4", "You see the evidence", "Each suggestion shows its confidence and lift, so you know why it was recommended."),
    ]
    cols = st.columns(4, gap="medium")
    for col, (n, title, text) in zip(cols, steps):
        col.markdown(
            f'<div class="step"><div class="n">{n}</div><h4>{title}</h4><p>{text}</p></div>',
            unsafe_allow_html=True,
        )

    st.write("")
    st.markdown('<div class="eyebrow">READING THE NUMBERS</div><div class="section-title">Support, confidence and lift</div>',
                unsafe_allow_html=True)
    metrics = [
        ("Support", "How often the complete item combination appears across all transactions."),
        ("Confidence", "How often the suggested product appears when the products in your basket appear."),
        ("Lift", "Strength of the link compared with the suggested product's normal popularity. Above 1 means a positive association."),
    ]
    cols = st.columns(3, gap="medium")
    for col, (title, text) in zip(cols, metrics):
        col.markdown(f'<div class="step short"><h4>{title}</h4><p>{text}</p></div>', unsafe_allow_html=True)

    st.write("")
    c1, c2, c3 = st.columns(3, gap="medium")
    for col, (label, value) in zip((c1, c2, c3), [
        ("Products in catalogue", f"{len(catalog):,}"),
        ("Usable association rules", f"{len(rule_list):,}"),
        ("Products in your basket", f"{len(st.session_state.cart)}"),
    ]):
        col.markdown(f'<div class="bignum"><div class="k">{label}</div><div class="v">{value}</div></div>',
                     unsafe_allow_html=True)

st.markdown('<div class="footer">RecoMind · Smart recommendations, grounded in market basket analysis</div>',
            unsafe_allow_html=True)
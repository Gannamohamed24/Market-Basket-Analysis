from pathlib import Path
from textwrap import dedent

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from matplotlib.colors import LinearSegmentedColormap

# PROJECT PATHS
PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_DIR / "output"

ITEMSETS_FILE = OUTPUT_DIR / "frequent_itemsets.csv"
RULES_FILE = OUTPUT_DIR / "association_rules.csv"
PRODUCTS_FILE = OUTPUT_DIR / "product_names.csv"
SUMMARY_FILE = OUTPUT_DIR / "analysis_summary.csv"

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Market Basket Analytics",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# COLORS (VIOLET / PURPLE PALETTE)
BG = "#110D1B"
CARD = "#1D162C"
PURPLE = "#A78BFA"
DEEP_VIOLET = "#7C3AED"
LAVENDER = "#C4B5FD"
TEXT = "#F8FAFC"
MUTED = "#B2A8C9"


# CUSTOM CSS & SCROLLBARS
st.html(dedent(f"""
    <style>

    @import url(
        'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
    );

    /* Smooth & Professional Scrollbars */
    * {{
        scrollbar-width: thin;
        scrollbar-color: rgba(167, 139, 250, 0.55) rgba(26, 19, 41, 0.65);
    }}

    *::-webkit-scrollbar {{
        width: 8px;
        height: 8px;
    }}

    *::-webkit-scrollbar-track {{
        background: rgba(24, 17, 38, 0.75);
        border-radius: 999px;
    }}

    *::-webkit-scrollbar-thumb {{
        background: linear-gradient(180deg, #8B5CF6, #6D28D9);
        border-radius: 999px;
        border: 1px solid rgba(196, 181, 253, 0.25);
    }}

    *::-webkit-scrollbar-thumb:hover {{
        background: linear-gradient(180deg, #A78BFA, #7C3AED);
    }}

    *::-webkit-scrollbar-corner {{
        background: transparent;
    }}

    .stApp {{
        background:
            radial-gradient(
                circle at 12% 6%,
                rgba(124, 58, 237, 0.16),
                transparent 32%
            ),
            radial-gradient(
                circle at 88% 88%,
                rgba(139, 92, 246, 0.11),
                transparent 32%
            ),
            {BG};
        color: {TEXT};
        font-family: 'Inter', sans-serif;
    }}

    header[data-testid="stHeader"] {{
        background: transparent;
    }}

    .app-brand {{
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 14px 4px 20px;
    }}

    .app-brand-icon {{
        width: 58px;
        height: 58px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 18px;
        font-size: 30px;
        background: linear-gradient(135deg, #6D28D9, #9333EA);
        box-shadow: 0 10px 26px rgba(109, 40, 217, 0.35);
    }}

    .app-brand-title {{
        color: #F5EFFF;
        font-size: 25px;
        font-weight: 800;
        letter-spacing: -0.5px;
    }}

    .app-brand-subtitle {{
        color: #B8AFC8;
        font-size: 12px;
        margin-top: 3px;
        letter-spacing: 1.2px;
        text-transform: uppercase;
    }}

    div[role="radiogroup"] {{
        gap: 8px;
        padding: 10px;
        border: 1px solid rgba(196, 181, 253, 0.18);
        border-radius: 18px;
        background: rgba(29, 22, 44, 0.88);
        flex-wrap: wrap;
    }}

    div[role="radiogroup"] label {{
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(196, 181, 253, 0.14);
        border-radius: 12px;
        padding: 9px 14px;
        transition: all 0.2s ease;
    }}

    div[role="radiogroup"] label:hover {{
        background: rgba(139, 92, 246, 0.2);
        border-color: rgba(196, 181, 253, 0.45);
    }}

    div[role="radiogroup"] label > div:first-child {{
        display: none;
    }}

    .nav-divider {{
        height: 1px;
        margin: 15px 0 25px;
        background: linear-gradient(90deg, transparent, rgba(196, 181, 253, 0.35), transparent);
    }}

    section[data-testid="stSidebar"] {{
        background: #161024;
        border-right: 1px solid rgba(196, 181, 253, 0.16);
    }}

    section[data-testid="stSidebar"] * {{
        color: {TEXT};
    }}

    .hero {{
        background: linear-gradient(
            115deg,
            rgba(38, 24, 64, 0.98),
            rgba(76, 39, 122, 0.90),
            rgba(33, 21, 56, 0.97)
        );
        border: 1px solid rgba(196, 181, 253, 0.24);
        border-radius: 24px;
        padding: 35px;
        margin-bottom: 25px;
        box-shadow: 0 16px 42px rgba(8, 4, 18, 0.42);
    }}

    .hero-badge {{
        display: inline-block;
        background: rgba(167, 139, 250, 0.16);
        border: 1px solid rgba(196, 181, 253, 0.34);
        color: #DDD6FE;
        padding: 7px 15px;
        border-radius: 30px;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1px;
    }}

    .hero-title {{
        font-size: 36px;
        font-weight: 800;
        margin-top: 18px;
        color: #FFFFFF;
    }}

    .hero-description {{
        color: #DDD6FE;
        font-size: 15px;
        line-height: 1.8;
        max-width: 760px;
    }}

    .section-title {{
        font-size: 22px;
        font-weight: 800;
        color: #EDE9FE;
        margin-top: 20px;
        margin-bottom: 14px;
    }}

    .metric-card {{
        background: linear-gradient(
            145deg,
            rgba(40, 29, 64, 0.95),
            rgba(25, 18, 42, 0.96)
        );
        border: 1px solid rgba(196, 181, 253, 0.2);
        border-radius: 18px;
        padding: 20px;
        min-height: 125px;
        box-shadow: 0 10px 26px rgba(8, 4, 18, 0.28);
    }}

    .metric-label {{
        color: #C4B5FD;
        font-size: 13px;
        font-weight: 600;
    }}

    .metric-value {{
        color: #F5F3FF;
        font-size: 30px;
        font-weight: 800;
        margin-top: 12px;
    }}

    .metric-icon {{
        font-size: 23px;
    }}

    .info-card {{
        background: rgba(36, 26, 56, 0.88);
        border: 1px solid rgba(196, 181, 253, 0.18);
        border-radius: 18px;
        padding: 22px;
        margin-bottom: 15px;
    }}

    .info-card h3 {{
        color: #EDE9FE;
    }}

    .info-card p {{
        color: #C4B5FD;
        line-height: 1.7;
    }}

    /* Elevated Table Container */
    .table-shell {{
        background: linear-gradient(
            160deg,
            rgba(37, 26, 60, 0.96),
            rgba(22, 15, 38, 0.98)
        );
        border: 1px solid rgba(196, 181, 253, 0.28);
        border-radius: 20px;
        padding: 14px 14px 10px 14px;
        box-shadow:
            0 14px 34px rgba(7, 3, 16, 0.42),
            inset 0 1px 0 rgba(237, 233, 254, 0.08);
        margin-bottom: 18px;
    }}

    .table-meta-bar {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        flex-wrap: wrap;
        padding: 2px 4px 10px 4px;
        border-bottom: 1px solid rgba(196, 181, 253, 0.14);
        margin-bottom: 10px;
    }}

    .table-pill {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(139, 92, 246, 0.18);
        border: 1px solid rgba(196, 181, 253, 0.28);
        color: #EDE9FE;
        font-size: 12px;
        font-weight: 700;
        padding: 5px 12px;
        border-radius: 999px;
    }}

    div[data-testid="stDataFrame"] {{
        border: 1px solid rgba(196, 181, 253, 0.22);
        border-radius: 14px;
        overflow: hidden;
        background: #1B132B;
    }}

    div[data-testid="stDataFrame"] [data-testid="glideDataEditor"],
    div[data-testid="stDataFrame"] > div {{
        border-radius: 14px;
    }}

    div.stButton > button {{
        background: linear-gradient(90deg, #7C3AED, #9333EA);
        color: #FFFFFF;
        border: 1px solid rgba(221, 214, 254, 0.22);
        border-radius: 12px;
        font-weight: 700;
        padding: 12px 22px;
        transition: all 0.2s ease;
    }}

    div.stButton > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 10px 24px rgba(124, 58, 237, 0.35);
        color: #FFFFFF;
    }}

    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div {{
        background-color: #231936;
        border-color: rgba(196, 181, 253, 0.28);
        border-radius: 12px;
        color: #FFFFFF;
    }}

    div[data-baseweb="input"] > div:focus-within,
    div[data-baseweb="select"] > div:focus-within {{
        border-color: #A78BFA;
        box-shadow: 0 0 0 2px rgba(167, 139, 250, 0.2);
    }}

    label {{
        color: #DDD6FE !important;
        font-weight: 600;
    }}

    h1, h2, h3 {{
        color: #EDE9FE !important;
    }}

    .stCaption {{
        color: #B8AFC8;
    }}

    </style>
    """))


# =====================================================
# LOAD DATA
# =====================================================


@st.cache_data
def load_project_data():

    if not ITEMSETS_FILE.exists():
        raise FileNotFoundError("frequent_itemsets.csv was not found in output.")

    if not RULES_FILE.exists():
        raise FileNotFoundError("association_rules.csv was not found in output.")

    if not PRODUCTS_FILE.exists():
        raise FileNotFoundError("product_names.csv was not found in output.")

    itemsets = pd.read_csv(ITEMSETS_FILE)
    rules = pd.read_csv(RULES_FILE)
    products = pd.read_csv(PRODUCTS_FILE)

    if SUMMARY_FILE.exists():
        summary = pd.read_csv(SUMMARY_FILE)
    else:
        summary = pd.DataFrame([{"total_transactions": 0}])

    return itemsets, rules, products, summary


# FORMAT DATA
def normalize_code(value):

    code = str(value).strip()

    if code.endswith(".0") and code[:-2].isdigit():
        code = code[:-2]

    return code


def parse_itemset(value):

    if isinstance(value, (set, frozenset, list, tuple)):
        return frozenset(normalize_code(x) for x in value)

    return frozenset(
        normalize_code(item) for item in str(value).split(",") if item.strip()
    )


def prepare_rules(rules_df):

    rules = rules_df.copy()

    rules["antecedents"] = rules["antecedents"].apply(parse_itemset)

    rules["consequents"] = rules["consequents"].apply(parse_itemset)

    return rules


def prepare_products(products_df):

    products = products_df.copy()

    products["Product Code"] = products["Product Code"].apply(normalize_code)

    products["Product Name"] = (
        products["Product Name"].fillna("").astype(str).str.strip()
    )

    return products


def format_product(code, product_names):

    name = product_names.get(str(code), "")

    if name:
        return f"{code} — {name}"

    return str(code)


def filter_dataframe_by_item(df, query):
    """Search across all columns of a dataframe for a specific item code or name."""
    term = (query or "").strip()
    if not term or df.empty:
        return df

    lowered = term.lower()
    mask = pd.Series(False, index=df.index)

    for col in df.columns:
        series = df[col]
        if isinstance(
            series.iloc[0] if len(series) else None, (set, frozenset, list, tuple)
        ):
            text_series = series.apply(
                lambda val: " ".join(
                    f"{code} {product_names.get(normalize_code(code), '')}"
                    for code in parse_itemset(val)
                )
            )
        else:
            text_series = series.astype(str)

        mask = mask | text_series.str.lower().str.contains(
            lowered, na=False, regex=False
        )

    return df[mask]


def get_recommendations(cart_items, rules_df, top_n=5, product_names=None):

    cart = {normalize_code(item) for item in cart_items}
    product_names = product_names or {}
    best_recommendations = {}

    for _, rule in rules_df.iterrows():
        antecedents = {normalize_code(item) for item in rule["antecedents"]}
        consequents = {normalize_code(item) for item in rule["consequents"]}

        if not antecedents or not antecedents.issubset(cart):
            continue

        confidence = float(rule["confidence"])
        lift = float(rule["lift"])
        support = float(rule["support"])
        score = confidence * lift
        matched_rule = (
            f"{', '.join(sorted(antecedents))} → " f"{', '.join(sorted(consequents))}"
        )

        for code in consequents - cart:
            current = best_recommendations.get(code)
            if current is None or score > current["score"]:
                best_recommendations[code] = {
                    "product_code": code,
                    "product_name": product_names.get(code, ""),
                    "score": score,
                    "confidence": confidence,
                    "lift": lift,
                    "support": support,
                    "matched_rule": matched_rule,
                }

    return sorted(
        best_recommendations.values(),
        key=lambda item: item["score"],
        reverse=True,
    )[:top_n]


def count_matching_rules(cart_items, rules_df):

    cart = {normalize_code(item) for item in cart_items}
    return sum(
        1
        for _, rule in rules_df.iterrows()
        if set(rule["antecedents"]).issubset(cart)
        and bool(set(rule["consequents"]) - cart)
    )


def get_recommendable_products(rules_df, products_df, limit=20):
    """Top products that occur alone on the left side of a usable rule."""

    known_codes = set(products_df["Product Code"].astype(str))
    scores = {}

    for _, rule in rules_df.iterrows():
        left = {normalize_code(item) for item in rule["antecedents"]}
        right = {normalize_code(item) for item in rule["consequents"]}

        if len(left) != 1 or not (right - left):
            continue

        code = next(iter(left))
        if code not in known_codes:
            continue

        score = float(rule["confidence"]) * float(rule["lift"])
        scores[code] = max(scores.get(code, 0), score)

    return sorted(scores, key=lambda code: scores[code], reverse=True)[:limit]


# LOAD APPLICATION DATA
try:

    itemsets_df, rules_df, products_df, summary_df = load_project_data()

    rules = prepare_rules(rules_df)
    products_df = prepare_products(products_df)

    product_names = dict(zip(products_df["Product Code"], products_df["Product Name"]))
    total_transactions = (
        int(summary_df.iloc[0]["total_transactions"]) if not summary_df.empty else 0
    )

except Exception as error:

    st.error(f"Unable to load project data: {error}")

    st.info(
        "Run the analysis pipeline first so that the required CSV files are generated."
    )

    st.stop()

# TOP NAVIGATION
st.html(dedent("""
    <div class="app-brand">
        <div class="app-brand-icon">🛍️</div>
        <div>
            <div class="app-brand-title">Market Basket Analytics</div>
            <div class="app-brand-subtitle">Retail Intelligence Workspace</div>
        </div>
    </div>
"""))

page = st.radio(
    "Navigation",
    [
        "Overview",
        "Data Overview",
        "Frequent Itemsets",
        "Association Rules",
        "Analytics",
        "Recommendations",
        "Custom Basket",
    ],
    horizontal=True,
    label_visibility="collapsed",
    key="main_navigation",
)

st.html("<div class='nav-divider'></div>")

with st.sidebar:
    st.html(dedent("""
        <div style="text-align:center; padding:16px 5px 20px;">
            <div style="font-size:42px;">📊</div>
            <h2 style="margin-bottom:0;">Analytics Studio</h2>
            <p style="color:#C4B5FD;">Project Workspace</p>
        </div>
        <div class="info-card">
            <h3>Project Information</h3>
            <p>Market Basket Analysis using Apriori and Association Rules.</p>
            <p><b>Dataset:</b> Online Retail</p>
            <p><b>Framework:</b> Streamlit</p>
        </div>
    """))


# REUSABLE COMPONENTS
def hero(title, description, badge="MARKET BASKET ANALYTICS"):

    st.html(dedent(f"""
        <div class="hero">

            <div class="hero-badge">
                {badge}
            </div>

            <div class="hero-title">
                {title}
            </div>

            <div class="hero-description">
                {description}
            </div>

        </div>
        """))


def metric_card(title, value, icon):

    st.html(dedent(f"""
        <div class="metric-card">

            <div class="metric-icon">
                {icon}
            </div>

            <div class="metric-label">
                {title}
            </div>

            <div class="metric-value">
                {value}
            </div>

        </div>
        """))


def section_title(title):

    st.html(f'<div class="section-title">{title}</div>')


def render_styled_table(
    df,
    formatters=None,
    height=None,
    table_title="Results Table",
    search_key=None,
    search_placeholder="Search item by code, name, or combination...",
):
    """Render a polished purple-themed table with optional item search and purple-only gradient."""

    working_df = df.copy()

    if search_key is not None:
        query = st.text_input(
            "🔎 Search Item in Table",
            key=search_key,
            placeholder=search_placeholder,
        )
        if query and query.strip():
            term = query.strip().lower()
            # Match either raw values or formatted product strings
            formatted_preview = working_df.copy()
            for col in ["antecedents", "consequents", "itemsets"]:
                if col in formatted_preview.columns:
                    formatted_preview[col] = formatted_preview[col].apply(
                        lambda val: "  +  ".join(
                            format_product(code, product_names)
                            for code in sorted(parse_itemset(val))
                        )
                    )
            row_mask = pd.Series(False, index=working_df.index)
            for col in formatted_preview.columns:
                row_mask = row_mask | formatted_preview[col].astype(
                    str
                ).str.lower().str.contains(term, na=False, regex=False)
            working_df = working_df[row_mask]

    display_df = working_df.copy()
    formatters = dict(formatters or {})

    for column in ["antecedents", "consequents", "itemsets"]:
        if column in display_df.columns:
            display_df[column] = display_df[column].apply(
                lambda value: "  +  ".join(
                    format_product(code, product_names)
                    for code in sorted(parse_itemset(value))
                )
            )

    display_df = display_df.rename(
        columns={
            "itemsets": "Product Combination",
            "antecedents": "If Customer Buys",
            "consequents": "Then May Buy",
            "support": "Support",
            "confidence": "Confidence",
            "lift": "Lift",
        }
    )

    for column in ["Support", "Confidence"]:
        if column in display_df.columns:
            formatters.setdefault(column, "{:.2%}")
    if "Lift" in display_df.columns:
        formatters.setdefault("Lift", "{:.2f}")
    if "Recommendation Score" in display_df.columns:
        formatters.setdefault("Recommendation Score", "{:.2f}")

    # Strictly shades of purple — zero pink
    purple_only_cmap = LinearSegmentedColormap.from_list(
        "market_basket_purple_only",
        ["#24153B", "#3B2163", "#57308F", "#7642BD", "#9A67E5"],
    )

    styled = display_df.style.format(formatters, na_rep="—").set_table_styles(
        [
            {
                "selector": "th",
                "props": [
                    ("background-color", "#2E1B4E"),
                    ("color", "#F5F3FF"),
                    ("font-weight", "800"),
                    ("font-size", "12.5px"),
                    ("letter-spacing", "0.35px"),
                    ("text-transform", "uppercase"),
                    ("border-bottom", "2px solid #8B5CF6"),
                    ("border-right", "1px solid rgba(196, 181, 253, 0.10)"),
                    ("padding", "13px 15px"),
                    ("text-align", "left"),
                    ("white-space", "nowrap"),
                ],
            },
            {
                "selector": "td",
                "props": [
                    ("color", "#F3E8FF"),
                    ("font-size", "12.5px"),
                    ("padding", "11px 15px"),
                    ("border-bottom", "1px solid rgba(196, 181, 253, 0.11)"),
                    ("border-right", "1px solid rgba(196, 181, 253, 0.06)"),
                    ("background-color", "#1B132C"),
                ],
            },
            {
                "selector": "tbody tr:nth-child(even) td",
                "props": [("background-color", "#221836")],
            },
            {
                "selector": "tbody tr:hover td",
                "props": [
                    ("background-color", "#362259"),
                    ("color", "#FFFFFF"),
                ],
            },
            {
                "selector": "table",
                "props": [
                    ("border-collapse", "separate"),
                    ("border-spacing", "0"),
                    ("width", "100%"),
                ],
            },
        ]
    )

    metric_keywords = (
        "support",
        "confidence",
        "lift",
        "score",
        "count",
        "quantity",
        "transactions",
        "orders",
        "frequency",
        "sales",
        "profit",
        "number of rules",
    )
    gradient_columns = [
        column
        for column in display_df.select_dtypes(include="number").columns
        if any(keyword in str(column).lower() for keyword in metric_keywords)
    ]

    if gradient_columns and len(display_df) > 0:
        styled = styled.background_gradient(
            subset=gradient_columns,
            cmap=purple_only_cmap,
            axis=0,
            vmin=None,
            vmax=None,
        ).set_properties(
            subset=gradient_columns,
            **{"color": "#FFFFFF", "font-weight": "700"},
        )

    st.html(dedent(f"""
        <div class="table-shell">
            <div class="table-meta-bar">
                <span class="table-pill">📋 {table_title}</span>
                <span class="table-pill">{len(display_df):,} Rows • {len(display_df.columns)} Columns</span>
            </div>
        </div>
    """))

    st.dataframe(
        styled,
        width="stretch",
        hide_index=True,
        height=height or min(540, 56 + 40 * max(len(display_df), 1)),
    )


def style_dataframe(df, formatters=None, height=None):
    render_styled_table(df, formatters=formatters, height=height)


def display_product_table(df):
    style_dataframe(df)


# CHART STYLE (PURPLE GRADIENT)
def style_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color=TEXT),
        margin=dict(l=15, r=15, t=45, b=15),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )

    return fig


PURPLE_SCALE = ["#4C1D95", "#7C3AED", "#A78BFA"]


# OVERVIEW PAGE
if page == "Overview":

    hero(
        "Discover What Customers Buy Together",
        "Transform retail transactions into meaningful product associations, "
        "discover purchasing patterns, and generate intelligent product recommendations.",
    )

    section_title("📊 Project Performance")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("Total Products", f"{len(products_df):,}", "📦")

    with c2:
        metric_card("Frequent Itemsets", f"{len(itemsets_df):,}", "🛒")

    with c3:
        metric_card("Association Rules", f"{len(rules):,}", "🔗")

    with c4:
        metric_card("Total Transactions", f"{total_transactions:,}", "🧾")

    st.html("<br>")

    left, right = st.columns([1.2, 1])

    with left:

        section_title("✨ Top Association Rules")

        if not rules.empty:

            top_rules = rules.nlargest(10, "lift").copy()

            top_rules["Rule"] = top_rules.apply(
                lambda row: f"{', '.join(sorted(row['antecedents']))} → "
                f"{', '.join(sorted(row['consequents']))}",
                axis=1,
            )

            fig = px.bar(
                top_rules.sort_values("lift"),
                x="lift",
                y="Rule",
                orientation="h",
                color="confidence",
                color_continuous_scale=PURPLE_SCALE,
                title="Top 10 Rules by Lift",
            )

            fig = style_chart(fig)

            st.plotly_chart(fig, width="stretch")

    with right:

        section_title("🛍️ Most Recommended Products")

        if not rules.empty:

            recommended_counts = {}
            for consequent_set in rules["consequents"]:
                for product_code in consequent_set:
                    recommended_counts[product_code] = (
                        recommended_counts.get(product_code, 0) + 1
                    )

            if recommended_counts:
                most_recommended = (
                    pd.DataFrame(
                        [
                            {
                                "Product": format_product(code, product_names),
                                "Recommendation Rules": count,
                            }
                            for code, count in recommended_counts.items()
                        ]
                    )
                    .nlargest(10, "Recommendation Rules")
                    .sort_values("Recommendation Rules", ascending=True)
                )

                fig = px.bar(
                    most_recommended,
                    x="Recommendation Rules",
                    y="Product",
                    orientation="h",
                    color="Recommendation Rules",
                    color_continuous_scale=PURPLE_SCALE,
                    title="Top 10 Most Recommended Products",
                )
                fig.update_layout(coloraxis_showscale=False)
                st.plotly_chart(style_chart(fig), width="stretch")
            else:
                st.info("No recommended products are available in the current rules.")
        else:
            st.info("No association rules are available yet.")


# DATA OVERVIEW PAGE
elif page == "Data Overview":

    hero(
        "Explore Your Retail Dataset",
        "Get an overview of the products, frequent patterns, and generated associations.",
        "DATA EXPLORATION",
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card("Unique Products", f"{len(products_df):,}", "📦")

    with c2:
        metric_card("Frequent Itemsets", f"{len(itemsets_df):,}", "🛒")

    with c3:
        metric_card("Association Rules", f"{len(rules):,}", "🔗")

    section_title("📦 Product Catalog")

    render_styled_table(
        products_df,
        table_title="Product Catalog",
        search_key="search_data_overview_item",
        search_placeholder="Search item by product code or product description...",
    )

# FREQUENT ITEMSETS PAGE
elif page == "Frequent Itemsets":

    hero(
        "Frequent Product Combinations",
        "Identify products that frequently appear together in customer transactions.",
        "APRIORI ALGORITHM",
    )

    section_title("🛒 Frequent Itemsets")

    if "support" in itemsets_df.columns:

        min_support = st.slider(
            "Minimum Support",
            min_value=0.0,
            max_value=float(itemsets_df["support"].max()),
            value=0.01,
            step=0.01,
        )

        filtered = itemsets_df[itemsets_df["support"] >= min_support].copy()

    else:

        filtered = itemsets_df.copy()

    if "itemsets" in filtered.columns:
        filtered["Products"] = filtered["itemsets"].apply(
            lambda value: "  +  ".join(
                product_names.get(code, code) for code in sorted(parse_itemset(value))
            )
        )
        filtered["Product Codes"] = filtered["itemsets"].apply(
            lambda value: "  +  ".join(sorted(parse_itemset(value)))
        )
        filtered = filtered.drop(columns=["itemsets"])

    render_styled_table(
        filtered,
        table_title="Frequent Itemsets",
        search_key="search_frequent_itemsets_item",
        search_placeholder="Search item code or product name inside itemsets...",
    )


# ASSOCIATION RULES PAGE
elif page == "Association Rules":

    hero(
        "Understand Product Relationships",
        "Analyze the relationships between products using Support, Confidence, and Lift.",
        "ASSOCIATION RULE MINING",
    )

    section_title("🔗 Association Rules")

    c1, c2 = st.columns(2)

    with c1:

        confidence_threshold = st.slider("Minimum Confidence", 0.0, 1.0, 0.5, 0.05)

    with c2:

        lift_threshold = st.number_input(
            "Minimum Lift", min_value=0.0, value=1.0, step=0.1
        )

    filtered_rules = (
        rules[
            (rules["confidence"] >= confidence_threshold)
            & (rules["lift"] >= lift_threshold)
        ]
        .sort_values(["lift", "confidence"], ascending=False)
        .copy()
    )

    render_styled_table(
        filtered_rules,
        table_title="Association Rules",
        search_key="search_association_rules_item",
        search_placeholder="Search item in antecedent or consequent rules...",
    )

    section_title("📊 Rule Metrics")

    if not filtered_rules.empty:

        c1, c2, c3 = st.columns(3)

        with c1:

            metric_card(
                "Average Support", f"{filtered_rules['support'].mean():.4f}", "📌"
            )

        with c2:

            metric_card(
                "Average Confidence", f"{filtered_rules['confidence'].mean():.2%}", "🎯"
            )

        with c3:

            metric_card("Average Lift", f"{filtered_rules['lift'].mean():.2f}", "📈")


# ANALYTICS PAGE
elif page == "Analytics":

    hero(
        "Retail Intelligence & Analytics",
        "Explore four complementary views of product associations and recommendation patterns.",
        "INTERACTIVE ANALYTICS",
    )

    if rules.empty:
        st.warning("No association rules are available.")
    else:
        left, right = st.columns(2)

        with left:
            section_title("1. Support vs Confidence")
            fig = px.scatter(
                rules,
                x="support",
                y="confidence",
                size="lift",
                color="lift",
                hover_data=["support", "confidence", "lift"],
                color_continuous_scale=PURPLE_SCALE,
                title="Support vs Confidence",
            )
            st.plotly_chart(style_chart(fig), width="stretch")

        with right:
            section_title("2. Lift Distribution")
            fig = px.histogram(
                rules,
                x="lift",
                nbins=25,
                color_discrete_sequence=[PURPLE],
                title="Distribution of Lift Values",
            )
            st.plotly_chart(style_chart(fig), width="stretch")

        left, right = st.columns(2)

        with left:
            section_title("3. Top Rules Comparison")
            top_rules = rules.nlargest(12, "lift").copy()
            top_rules["Rule"] = top_rules.apply(
                lambda row: (
                    f"{', '.join(sorted(row['antecedents']))} → "
                    f"{', '.join(sorted(row['consequents']))}"
                ),
                axis=1,
            )
            fig = go.Figure()
            fig.add_trace(
                go.Bar(
                    name="Confidence",
                    x=top_rules["Rule"],
                    y=top_rules["confidence"],
                    marker_color="#7C3AED",
                )
            )
            fig.add_trace(
                go.Bar(
                    name="Lift",
                    x=top_rules["Rule"],
                    y=top_rules["lift"],
                    marker_color="#A78BFA",
                )
            )
            fig.update_layout(
                barmode="group",
                title="Top Rules: Confidence vs Lift",
                xaxis_tickangle=-45,
            )
            st.plotly_chart(style_chart(fig), width="stretch")

        with right:
            section_title("4. Most Recommended Products")
            consequent_counts = {}
            for consequent_set in rules["consequents"]:
                for code in consequent_set:
                    consequent_counts[code] = consequent_counts.get(code, 0) + 1

            if consequent_counts:
                top_products = (
                    pd.DataFrame(
                        [
                            {
                                "Product": format_product(code, product_names),
                                "Number of Rules": count,
                            }
                            for code, count in consequent_counts.items()
                        ]
                    )
                    .nlargest(12, "Number of Rules")
                    .sort_values("Number of Rules")
                )
                fig = px.bar(
                    top_products,
                    x="Number of Rules",
                    y="Product",
                    orientation="h",
                    color="Number of Rules",
                    color_continuous_scale=PURPLE_SCALE,
                    title="Products Most Often Recommended",
                )
                st.plotly_chart(style_chart(fig), width="stretch")
            else:
                st.info(
                    "No recommendation products are available in the current rules."
                )


# RECOMMENDATIONS PAGE
elif page == "Recommendations":

    hero(
        "Smart Product Recommendations",
        "Generate suggestions from a complete association-rule basket to guarantee a valid starting match.",
        "INTELLIGENT RECOMMENDATION ENGINE",
    )

    if rules.empty:
        st.warning("No association rules are available.")
    else:
        st.caption(f"{len(rules):,} association rules are available.")

        if st.button("🎲 Generate Random Shopping Basket", width="stretch"):
            usable_rules = rules[
                rules.apply(
                    lambda row: bool(set(row["consequents"]) - set(row["antecedents"])),
                    axis=1,
                )
            ]
            if usable_rules.empty:
                st.warning("No rule can generate a new product recommendation.")
            else:
                selected_rule = usable_rules.sample(n=1).iloc[0]
                cart = sorted(selected_rule["antecedents"])
                st.session_state["random_cart"] = cart
                st.session_state["random_recommendations"] = get_recommendations(
                    cart, rules, top_n=5, product_names=product_names
                )

        if "random_cart" in st.session_state:
            cart = st.session_state["random_cart"]
            recommendations = st.session_state.get("random_recommendations", [])
            section_title("🧺 Generated Shopping Basket")
            st.info("  •  ".join(format_product(code, product_names) for code in cart))
            section_title("🎯 Recommended Products")

            if recommendations:
                rec_df = pd.DataFrame(recommendations).rename(
                    columns={
                        "product_code": "Product Code",
                        "product_name": "Product Name",
                        "score": "Recommendation Score",
                        "confidence": "Confidence",
                        "lift": "Lift",
                        "support": "Support",
                        "matched_rule": "Matched Rule",
                    }
                )
                render_styled_table(
                    rec_df,
                    table_title="Recommended Products",
                    search_key="search_random_rec_item",
                    search_placeholder="Search recommended item code, name, or matched rule...",
                    formatters={
                        "Recommendation Score": "{:.2f}",
                        "Confidence": "{:.2%}",
                        "Lift": "{:.2f}",
                        "Support": "{:.2%}",
                    },
                )
            else:
                st.info(
                    "No new product was returned for this basket. Generate another basket."
                )


# CUSTOM BASKET PAGE
elif page == "Custom Basket":

    hero(
        "Build Your Own Shopping Basket",
        "Choose from the 20 strongest products that already have a direct recommendation match.",
        "PERSONALIZED PRODUCT DISCOVERY",
    )

    matched_products = get_recommendable_products(rules, products_df, limit=20)

    if not matched_products:
        st.warning(
            "There are no one-product antecedent rules in the current results. "
            "Use the Recommendations page to start with a complete valid basket."
        )
    else:
        options = {
            f"{code} | {product_names.get(code, 'Unnamed product')}": code
            for code in matched_products
        }
        st.success(
            f"Showing {len(options)} products. Each one has at least one direct matching rule."
        )

        selected = st.multiselect(
            "🛍️ Select products for your basket",
            options=list(options.keys()),
            placeholder="Search and select one or more matched products...",
            max_selections=10,
        )
        top_n = st.slider("Number of recommendations", 1, 20, 5)

        if st.button("✨ Generate Recommendations", width="stretch"):
            if not selected:
                st.warning("Please select at least one product.")
            else:
                cart = [options[item] for item in selected]
                st.session_state["custom_cart"] = cart
                st.session_state["custom_match_count"] = count_matching_rules(
                    cart, rules
                )
                st.session_state["custom_recommendations"] = get_recommendations(
                    cart, rules, top_n=top_n, product_names=product_names
                )

        if "custom_cart" in st.session_state:
            cart = st.session_state["custom_cart"]
            recommendations = st.session_state.get("custom_recommendations", [])
            section_title("🧺 Your Shopping Basket")
            st.info("  •  ".join(format_product(code, product_names) for code in cart))
            match_count = st.session_state.get("custom_match_count", 0)
            st.caption(f"{match_count:,} applicable rules matched your basket.")
            section_title("🎯 Recommended Products")

            if recommendations:
                rec_df = pd.DataFrame(recommendations).rename(
                    columns={
                        "product_code": "Product Code",
                        "product_name": "Product Name",
                        "score": "Recommendation Score",
                        "confidence": "Confidence",
                        "lift": "Lift",
                        "support": "Support",
                        "matched_rule": "Matched Rule",
                    }
                )
                render_styled_table(
                    rec_df,
                    table_title="Custom Basket Recommendations",
                    search_key="search_custom_rec_item",
                    search_placeholder="Search recommended item code, name, or matched rule...",
                    formatters={
                        "Recommendation Score": "{:.2f}",
                        "Confidence": "{:.2%}",
                        "Lift": "{:.2f}",
                        "Support": "{:.2%}",
                    },
                )
            elif match_count:
                st.info(
                    "Rules matched, but their suggested products are already in your basket. Remove one product and try again."
                )
            else:
                st.warning(
                    "No rule matched this combination. Try another product or add one more matched product."
                )


# FOOTER
st.html(dedent("""
    <br><br>

    <div style="
        text-align:center;
        padding:20px;
        color:#B8AFC8;
        border-top:1px solid rgba(196,181,253,0.16);
    ">

        <h3>🛍️ Market Basket Analytics Studio</h3>

        <p>
            Powered by Python • Pandas • Apriori • Streamlit
        </p>

        <p>
            Turning Retail Transactions into Business Insights.
        </p>

    </div>
    """))

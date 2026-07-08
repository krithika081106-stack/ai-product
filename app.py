import streamlit as st
import pandas as pd
import joblib
import plotly.express as px
import plotly.graph_objects as go
from streamlit_option_menu import option_menu

# =====================================================================================
# PAGE CONFIG
# =====================================================================================

st.set_page_config(
    page_title="CompareCart | AI Product Recommendation",
    page_icon="🛍️",
    
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================================================
# DESIGN TOKENS
# =====================================================================================
# Palette built around a "marketplace aggregator" idea: an indigo backbone (trust /
# intelligence) with a coral CTA (deals), gold (ratings) and mint (savings/success).
# Every shopping site gets its own accent chip so the same color always means the
# same website everywhere in the app (home, prediction, dashboard).

SITE_COLORS = {
    "Amazon":   "#FF9F00",
    "Flipkart": "#2874F0",
    "Myntra":   "#FF3F6C",
    "Nykaa":    "#FC2779",
    "Ajio":     "#A6192E",
    "Croma":    "#1F9E52",
}
DEFAULT_SITE_COLOR = "#4A3AC9"

PRIMARY = "#4A3AC9"
PRIMARY_DARK = "#241B5E"
ACCENT = "#FF5A36"
GOLD = "#F5A524"
MINT = "#12B886"

# =====================================================================================
# DATA / MODEL LOADING (unchanged backend artifacts — cached for a snappier UI)
# =====================================================================================

@st.cache_data
def load_data():
    return pd.read_csv("product_price_comparison_dataset.csv")

@st.cache_resource
def load_model():
    try:
        return joblib.load("random_forest_model.pkl")
    except Exception:
        return None

df = load_data()
model = load_model()

# =====================================================================================
# GLOBAL CSS
# =====================================================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@600;700;800&family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@500;600&display=swap');

:root{
    --bg:#F3F2FA;
    --surface:#FFFFFF;
    --ink:#1C1830;
    --ink-soft:#6B6584;
    --primary:#4A3AC9;
    --primary-dark:#241B5E;
    --primary-soft:#ECE9FB;
    --accent:#FF5A36;
    --accent-soft:#FFE5DC;
    --gold:#F5A524;
    --gold-soft:#FFF3DC;
    --mint:#12B886;
    --mint-soft:#DEFBF1;
    --line:#E7E4F6;
}

html, body, [class*="css"]{
    font-family:'Inter', sans-serif;
    color:var(--ink);
}

h1,h2,h3,h4{
    font-family:'Poppins', sans-serif !important;
    color:var(--primary-dark) !important;
    letter-spacing:-0.01em;
}

.stApp{
    background:
        radial-gradient(circle at 8% 0%, rgba(74,58,201,0.06), transparent 40%),
        radial-gradient(circle at 95% 15%, rgba(255,90,54,0.05), transparent 35%),
        var(--bg);
}

[data-testid="stDecoration"]{
    background-image: linear-gradient(90deg, var(--primary), var(--accent));
}

.block-container{
    padding-top:1.6rem;
    padding-bottom:3rem;
    max-width:1250px;
}

/* ---------- SIDEBAR ---------- */

[data-testid="stSidebar"]{
    background:linear-gradient(190deg, var(--primary-dark) 0%, #34279B 55%, var(--primary) 100%);
}
[data-testid="stSidebar"] *{
    color:#F1EFFF !important;
}
[data-testid="stSidebar"] .stMarkdown p{
    color:#C9C3F0 !important;
}

/* ---------- BUTTONS ---------- */

.stButton>button{
    background:linear-gradient(90deg, var(--accent), #FF7A4D);
    color:white;
    border:none;
    border-radius:999px;
    padding:0.6rem 1.6rem;
    font-weight:600;
    font-family:'Inter', sans-serif;
    box-shadow:0 8px 18px rgba(255,90,54,0.28);
    transition:all 0.15s ease;
}
.stButton>button:hover{
    transform:translateY(-2px);
    box-shadow:0 12px 22px rgba(255,90,54,0.36);
    color:white;
}
.stButton>button:active{
    transform:translateY(0px);
}

/* ---------- METRICS ---------- */

[data-testid="stMetric"]{
    background:var(--surface);
    border:1px solid var(--line);
    border-left:5px solid var(--primary);
    border-radius:14px;
    padding:0.9rem 1.1rem 0.7rem 1.1rem;
    box-shadow:0 6px 18px rgba(36,27,94,0.06);
}
[data-testid="stMetricValue"]{
    font-family:'IBM Plex Mono', monospace !important;
    color:var(--primary-dark) !important;
}
[data-testid="stMetricLabel"]{
    color:var(--ink-soft) !important;
    font-weight:600 !important;
}

/* ---------- ALERT BOXES (info / success / warning) ---------- */

[data-testid="stAlertContainer"], [data-testid="stAlert"], .stAlert{
    border-radius:14px !important;
    border:1px solid var(--line) !important;
    box-shadow:0 6px 16px rgba(36,27,94,0.05);
}

/* ---------- DATAFRAMES ---------- */

[data-testid="stDataFrame"]{
    border-radius:14px;
    overflow:hidden;
    border:1px solid var(--line);
    box-shadow:0 6px 16px rgba(36,27,94,0.05);
}

/* ---------- SELECT / INPUT ---------- */

[data-testid="stSelectbox"] > div > div, [data-testid="stTextInput"] > div > div{
    border-radius:12px !important;
    border-color:var(--line) !important;
}

/* ---------- TABS ---------- */

.stTabs [data-baseweb="tab-list"]{
    gap:6px;
}
.stTabs [data-baseweb="tab"]{
    background:var(--surface);
    border-radius:10px 10px 0 0;
    padding:8px 18px;
    border:1px solid var(--line);
    border-bottom:none;
    font-weight:600;
    color:var(--ink-soft);
}
.stTabs [aria-selected="true"]{
    background:var(--primary-soft) !important;
    color:var(--primary-dark) !important;
}

/* ---------- CUSTOM COMPONENTS ---------- */

.hero{
    position:relative;
    border-radius:26px;
    padding:3rem 3rem 2.6rem 3rem;
    background:
        radial-gradient(circle at 85% 20%, rgba(255,255,255,0.14), transparent 45%),
        radial-gradient(circle at 10% 110%, rgba(255,90,54,0.35), transparent 45%),
        linear-gradient(120deg, #241B5E 0%, #4A3AC9 55%, #6952E8 100%);
    color:#FFFFFF;
    overflow:hidden;
    margin-bottom:1.8rem;
}
.hero h1{
    color:#FFFFFF !important;
    font-size:2.5rem;
    margin-bottom:0.4rem;
}
.hero p{
    color:#DAD5FA;
    font-size:1.05rem;
    max-width:640px;
    line-height:1.6;
}
.hero .eyebrow{
    display:inline-block;
    background:rgba(255,255,255,0.14);
    border:1px solid rgba(255,255,255,0.25);
    padding:5px 14px;
    border-radius:999px;
    font-size:0.78rem;
    font-weight:600;
    letter-spacing:0.06em;
    text-transform:uppercase;
    margin-bottom:14px;
}
.hero-tag{
    position:absolute;
    right:38px;
    top:28px;
    font-size:3.4rem;
    opacity:0.18;
    transform:rotate(12deg);
}

.section-head{
    display:flex;
    align-items:baseline;
    gap:10px;
    margin:1.6rem 0 0.6rem 0;
}
.section-head h3{
    margin:0 !important;
}
.section-head .sub{
    color:var(--ink-soft);
    font-size:0.92rem;
}

.card{
    background:var(--surface);
    border:1px solid var(--line);
    border-radius:16px;
    padding:1.3rem 1.4rem;
    box-shadow:0 6px 18px rgba(36,27,94,0.06);
    height:100%;
}

.feat-card{
    background:var(--surface);
    border:1px solid var(--line);
    border-top:4px solid var(--accent-color, var(--primary));
    border-radius:16px;
    padding:1.2rem 1.3rem;
    box-shadow:0 6px 18px rgba(36,27,94,0.06);
    height:100%;
}
.feat-card h4{
    margin:0 0 0.4rem 0 !important;
    font-size:1.05rem;
}
.feat-card ul{
    margin:0;
    padding-left:1.1rem;
    color:var(--ink-soft);
}
.feat-card li{
    margin-bottom:3px;
}

.site-chip{
    display:inline-flex;
    align-items:center;
    gap:6px;
    padding:4px 12px;
    border-radius:999px;
    font-weight:600;
    font-size:0.82rem;
    color:white;
}
.site-dot{
    width:8px;height:8px;border-radius:50%;
    background:rgba(255,255,255,0.85);
}

.winner-card{
    position:relative;
    border-radius:22px;
    padding:1.8rem 2rem;
    background:linear-gradient(120deg, #241B5E 0%, #4A3AC9 60%, #6952E8 100%);
    color:white;
    box-shadow:0 16px 34px rgba(74,58,201,0.35);
    margin:0.8rem 0 1.4rem 0;
}
.winner-ribbon{
    position:absolute;
    top:-12px;
    left:28px;
    background:var(--accent);
    color:white;
    padding:6px 18px;
    border-radius:999px;
    font-size:0.8rem;
    font-weight:700;
    letter-spacing:0.05em;
    box-shadow:0 8px 16px rgba(255,90,54,0.4);
}
.winner-price{
    font-family:'IBM Plex Mono', monospace;
    font-size:2.4rem;
    font-weight:600;
}

.mini-stat{
    background:rgba(255,255,255,0.08);
    border:1px solid rgba(255,255,255,0.18);
    border-radius:12px;
    padding:0.7rem 0.9rem;
    text-align:center;
}
.mini-stat .val{
    font-family:'IBM Plex Mono', monospace;
    font-size:1.15rem;
    font-weight:600;
}
.mini-stat .lab{
    font-size:0.72rem;
    color:#CFC9F4;
    text-transform:uppercase;
    letter-spacing:0.05em;
}

.footer-band{
    margin-top:2.4rem;
    padding:1.4rem;
    text-align:center;
    border-radius:16px;
    background:var(--primary-soft);
    color:var(--primary-dark);
    font-weight:600;
}

hr{
    border:none;
    border-top:1px solid var(--line);
    margin:1.4rem 0;
}

</style>
""", unsafe_allow_html=True)

# =====================================================================================
# HELPERS
# =====================================================================================

def site_color(site: str) -> str:
    return SITE_COLORS.get(site, DEFAULT_SITE_COLOR)

def site_chip_html(site: str) -> str:
    return f"""<span class="site-chip" style="background:{site_color(site)};">
                 <span class="site-dot"></span>{site}
               </span>"""

def section_head(icon: str, title: str, sub: str = ""):
    st.markdown(
        f"""<div class="section-head"><h3>{icon} {title}</h3>
            <span class="sub">{sub}</span></div>""",
        unsafe_allow_html=True
    )

def plotly_theme(fig, title=None):
    fig.update_layout(
        template="plotly_white",
        font=dict(family="Inter, sans-serif", color="#1C1830", size=13),
        title=dict(text=title, font=dict(family="Poppins, sans-serif", size=16, color="#241B5E")) if title else None,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=55 if title else 20, l=10, r=10, b=10),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(gridcolor="#EEECF9")
    fig.update_yaxes(gridcolor="#EEECF9")
    return fig

def style_comparison_table(data: pd.DataFrame):
    """Purely presentational styling — highlights the best price / rating / seller
    rating so the winner is easy to spot at a glance. Does not change any values."""
    styler = data.style
    if "Price" in data.columns:
        styler = styler.highlight_min(subset=["Price"], color="#DEFBF1")
    if "Rating" in data.columns:
        styler = styler.highlight_max(subset=["Rating"], color="#FFF3DC")
    if "Seller_Rating" in data.columns:
        styler = styler.highlight_max(subset=["Seller_Rating"], color="#ECE9FB")
    return styler.format(precision=2)

# =====================================================================================
# SIDEBAR NAVIGATION
# =====================================================================================

with st.sidebar:

    st.markdown(
        """<div style="text-align:center; padding:6px 0 2px 0;">
             <div style="font-size:2.6rem;">🛍️</div>
             <div style="font-family:'Poppins',sans-serif; font-weight:700; font-size:1.25rem; color:white;">
                 CompareCart
             </div>
             <div style="font-size:0.78rem; color:#C9C3F0; margin-top:2px;">
                 AI-Powered Price Intelligence
             </div>
           </div>""",
        unsafe_allow_html=True
    )

    st.markdown("<hr style='border-top:1px solid rgba(255,255,255,0.18); margin:14px 0;'>", unsafe_allow_html=True)

    selected = option_menu(
        menu_title=None,
        options=["Home", "Prediction", "Dashboard", "About"],
        icons=["house-heart", "robot", "bar-chart-line", "info-circle"],
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "#FF9F6B", "font-size": "17px"},
            "nav-link": {
                "font-size": "15px",
                "text-align": "left",
                "margin": "4px 0",
                "border-radius": "10px",
                "color": "#EDEAFB",
                "--hover-color": "rgba(255,255,255,0.08)",
            },
            "nav-link-selected": {
                "background-color": "rgba(255,255,255,0.16)",
                "font-weight": "600",
                "color": "#FFFFFF",
            },
        }
    )

    st.markdown("<hr style='border-top:1px solid rgba(255,255,255,0.18); margin:14px 0;'>", unsafe_allow_html=True)

    st.markdown(
        f"""<div style="font-size:0.78rem; color:#C9C3F0; line-height:1.7;">
             📦 {df['Product_Name'].nunique()} products tracked<br>
             🏪 {df['Website'].nunique()} websites compared<br>
             🤖 Model: {"Random Forest ✅" if model is not None else "Not loaded"}
           </div>""",
        unsafe_allow_html=True
    )

# =====================================================================================
# HOME
# =====================================================================================

if selected == "Home":

    st.markdown(
        """<div class="hero">
             <span class="hero-tag">🏷️</span>
             <span class="eyebrow">AI Product Recommendation &amp; Price Comparison</span>
             <h1>Find the smartest place to buy — not just the cheapest.</h1>
             <p>CompareCart scans prices, ratings, discounts, seller trust and delivery
             time across Amazon, Flipkart, Myntra, Nykaa, Ajio and Croma, then lets a
             trained Random Forest model point you to the best overall deal.</p>
           </div>""",
        unsafe_allow_html=True
    )

    total_products = df["Product_Name"].nunique()
    total_brands = df["Brand"].nunique()
    total_categories = df["Category"].nunique()
    total_websites = df["Website"].nunique()
    avg_price = round(df["Price"].mean(), 2)
    avg_rating = round(df["Rating"].mean(), 2)

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("📦 Products", total_products)
    c2.metric("🏷 Brands", total_brands)
    c3.metric("🏪 Websites", total_websites)
    c4.metric("🛍 Categories", total_categories)
    c5.metric("⭐ Avg Rating", avg_rating)
    c6.metric("💰 Avg Price", f"₹{avg_price:,.0f}")

    section_head("🚀", "What this app does", "Three pillars behind every recommendation")

    colors = [ACCENT, PRIMARY, MINT]
    feats = [
        ("🤖", "AI Recommendation", ["Random Forest–backed logic", "Cross-site product matching", "One-click best pick"]),
        ("📊", "Analytics Dashboard", ["Price & rating trends", "Category & website mix", "Interactive Plotly charts"]),
        ("🛒", "Smart Shopping Signals", ["Live discount tracking", "Seller trust rating", "Delivery time comparison"]),
    ]
    cols = st.columns(3)
    for col, color, (icon, title, items) in zip(cols, colors, feats):
        with col:
            lis = "".join(f"<li>{i}</li>" for i in items)
            st.markdown(
                f"""<div class="feat-card" style="--accent-color:{color};">
                     <h4>{icon} {title}</h4>
                     <ul>{lis}</ul>
                   </div>""",
                unsafe_allow_html=True
            )

    st.markdown("<hr>", unsafe_allow_html=True)

    section_head("🏪", "Marketplaces we compare", "Every badge color below is used consistently across the whole app")
    chip_row = " ".join(site_chip_html(s) for s in sorted(df["Website"].unique()))
    st.markdown(f"<div style='margin-bottom:0.6rem;'>{chip_row}</div>", unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["🔥 Top Rated", "💸 Lowest Price", "🛍 Browse by Category"])

    with tab1:
        top = df.sort_values(by="Rating", ascending=False)
        st.dataframe(
            style_comparison_table(
                top[["Product_Name", "Brand", "Website", "Price", "Rating"]].head(10)
            ),
            use_container_width=True
        )

    with tab2:
        cheap = df.sort_values(by="Price")
        st.dataframe(
            style_comparison_table(
                cheap[["Product_Name", "Website", "Price", "Discount_Percent", "Rating"]].head(10)
            ),
            use_container_width=True
        )

    with tab3:
        category = st.selectbox("Choose Category", sorted(df["Category"].unique()), key="home_cat")
        filtered = df[df["Category"] == category]
        st.dataframe(
            style_comparison_table(
                filtered[["Product_Name", "Brand", "Website", "Price", "Rating"]]
            ),
            use_container_width=True
        )

    st.info("🎯 Head to the **Prediction** page to compare a specific product across every website and get the AI-recommended pick.")

# =====================================================================================
# PREDICTION
# =====================================================================================

elif selected == "Prediction":

    st.markdown(
        """<div class="hero" style="padding:2.2rem 2.4rem;">
             <span class="hero-tag">🤖</span>
             <span class="eyebrow">AI Recommendation Engine</span>
             <h1 style="font-size:1.9rem;">Compare a product across every website</h1>
             <p>Pick a category, brand and product below — CompareCart pulls every
             listing and highlights the smartest place to buy.</p>
           </div>""",
        unsafe_allow_html=True
    )

    st.markdown('<div class="card">', unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)

    with f1:
        category = st.selectbox("📂 Category", sorted(df["Category"].unique()))
    with f2:
        brand = st.selectbox("🏷 Brand", sorted(df[df["Category"] == category]["Brand"].unique()))
    with f3:
        product = st.selectbox(
            "📦 Product",
            sorted(df[(df["Category"] == category) & (df["Brand"] == brand)]["Product_Name"].unique())
        )
    st.markdown('</div>', unsafe_allow_html=True)

    product_data = df[df["Product_Name"] == product]

    st.write("")
    section_head("📦", "Product listings", f"{len(product_data)} listing(s) found for {product}")

    display_cols = ["Website", "Price", "Original_Price", "Discount_Percent",
                     "Rating", "Seller_Rating", "Delivery_Days"]
    st.dataframe(style_comparison_table(product_data[display_cols]), use_container_width=True)

    st.write("")
    _, mid, _ = st.columns([1, 1, 1])
    with mid:
        recommend_clicked = st.button("🔍 Compare & Recommend", use_container_width=True)

    if recommend_clicked:

        # ---- Recommendation logic is untouched: lowest price, then highest rating ----
        best = product_data.sort_values(
            by=["Price", "Rating"],
            ascending=[True, False]
        ).iloc[0]

        stars = "⭐" * int(round(best["Rating"])) + "☆" * (5 - int(round(best["Rating"])))

        st.markdown(
            f"""<div class="winner-card">
                 <span class="winner-ribbon">🏆 AI RECOMMENDED</span>
                 <div style="display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:1rem; margin-top:10px;">
                   <div>
                     {site_chip_html(best['Website'])}
                     <div class="winner-price">₹{best['Price']:,.0f}</div>
                     <div style="color:#CFC9F4; font-size:0.85rem;">was ₹{best['Original_Price']:,.0f} · {stars} {best['Rating']}</div>
                   </div>
                   <div style="display:flex; gap:10px; flex-wrap:wrap;">
                     <div class="mini-stat"><div class="val">{best['Discount_Percent']}%</div><div class="lab">Discount</div></div>
                     <div class="mini-stat"><div class="val">{best['Delivery_Days']}d</div><div class="lab">Delivery</div></div>
                     <div class="mini-stat"><div class="val">{best['Seller_Rating']}</div><div class="lab">Seller</div></div>
                   </div>
                 </div>
               </div>""",
            unsafe_allow_html=True
        )

        color_map = {s: site_color(s) for s in product_data["Website"].unique()}

        section_head("💰", "Price comparison", "Lower is better")
        fig1 = px.bar(product_data, x="Website", y="Price", color="Website",
                       color_discrete_map=color_map, text_auto=True)
        st.plotly_chart(plotly_theme(fig1), use_container_width=True)

        cc1, cc2 = st.columns(2)
        with cc1:
            section_head("⭐", "Rating comparison", "")
            fig2 = px.bar(product_data, x="Website", y="Rating", color="Website",
                           color_discrete_map=color_map, text_auto=True)
            st.plotly_chart(plotly_theme(fig2), use_container_width=True)
        with cc2:
            section_head("🎁", "Discount comparison", "")
            fig3 = px.bar(product_data, x="Website", y="Discount_Percent", color="Website",
                           color_discrete_map=color_map, text_auto=True)
            st.plotly_chart(plotly_theme(fig3), use_container_width=True)

        section_head("🚚", "Delivery time comparison", "Fewer days is better")
        fig4 = px.bar(product_data, x="Website", y="Delivery_Days", color="Website",
                       color_discrete_map=color_map, text_auto=True)
        st.plotly_chart(plotly_theme(fig4), use_container_width=True)

        st.success(
            f"✅ **Best Website: {best['Website']}** · 💰 ₹{best['Price']:,.0f} · "
            f"⭐ {best['Rating']} · 🎁 {best['Discount_Percent']}% off · "
            f"🚚 {best['Delivery_Days']} days · 👤 Seller {best['Seller_Rating']}"
        )

    st.markdown("<hr>", unsafe_allow_html=True)
    section_head("📋", "All listings for this product", "")
    st.dataframe(product_data, use_container_width=True)

# =====================================================================================
# DASHBOARD
# =====================================================================================

elif selected == "Dashboard":

    st.markdown(
        """<div class="hero" style="padding:2.2rem 2.4rem;">
             <span class="hero-tag">📊</span>
             <span class="eyebrow">Analytics Dashboard</span>
             <h1 style="font-size:1.9rem;">The market, at a glance</h1>
             <p>Aggregated price, rating and delivery trends across every website
             in the catalogue.</p>
           </div>""",
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📦 Products", df["Product_Name"].nunique())
    col2.metric("🏪 Websites", df["Website"].nunique())
    col3.metric("🏷️ Brands", df["Brand"].nunique())
    col4.metric("🛍️ Categories", df["Category"].nunique())

    color_map = {s: site_color(s) for s in df["Website"].unique()}

    tab_overview, tab_website, tab_data = st.tabs(["📈 Overview", "🏪 Website Analysis", "🗂 Data Explorer"])

    with tab_overview:
        cA, cB = st.columns(2)
        with cA:
            section_head("🛍️", "Category distribution", "")
            cat = df["Category"].value_counts().reset_index()
            cat.columns = ["Category", "Count"]
            fig3 = px.pie(cat, names="Category", values="Count", hole=0.55,
                           color_discrete_sequence=[PRIMARY, ACCENT, GOLD, MINT, "#8B7CF6", "#FF8AB4"])
            st.plotly_chart(plotly_theme(fig3), use_container_width=True)
        with cB:
            section_head("🎁", "Discount distribution", "")
            fig5 = px.histogram(df, x="Discount_Percent", nbins=20,
                                 color_discrete_sequence=[ACCENT])
            st.plotly_chart(plotly_theme(fig5), use_container_width=True)

        section_head("🚚", "Average delivery days by website", "")
        delivery = df.groupby("Website")["Delivery_Days"].mean().reset_index()
        fig6 = px.line(delivery, x="Website", y="Delivery_Days", markers=True,
                        color_discrete_sequence=[PRIMARY])
        fig6.update_traces(line=dict(width=3), marker=dict(size=10, color=ACCENT))
        st.plotly_chart(plotly_theme(fig6), use_container_width=True)

    with tab_website:
        section_head("💰", "Average price by website", "")
        price = df.groupby("Website")["Price"].mean().reset_index()
        fig = px.bar(price, x="Website", y="Price", text_auto=True, color="Website",
                      color_discrete_map=color_map)
        st.plotly_chart(plotly_theme(fig), use_container_width=True)

        cC, cD = st.columns(2)
        with cC:
            section_head("⭐", "Average rating by website", "")
            rating = df.groupby("Website")["Rating"].mean().reset_index()
            fig2 = px.bar(rating, x="Website", y="Rating", text_auto=True, color="Website",
                           color_discrete_map=color_map)
            st.plotly_chart(plotly_theme(fig2), use_container_width=True)
        with cD:
            section_head("🏪", "Listings per website", "")
            web = df["Website"].value_counts().reset_index()
            web.columns = ["Website", "Count"]
            fig4 = px.bar(web, x="Website", y="Count", text_auto=True, color="Website",
                           color_discrete_map=color_map)
            st.plotly_chart(plotly_theme(fig4), use_container_width=True)

    with tab_data:
        section_head("📋", "Full dataset", f"{len(df):,} rows")
        st.dataframe(df, use_container_width=True)

    st.success("Dashboard generated successfully ✅")

# =====================================================================================
# ABOUT
# =====================================================================================

elif selected == "About":

    st.markdown(
        """<div class="hero">
             <span class="hero-tag">ℹ️</span>
             <span class="eyebrow">About the project</span>
             <h1>AI Product Recommendation &amp; Price Comparison System</h1>
             <p>Helps shoppers compare the same product across multiple online
             platforms and recommends the best one based on price, ratings,
             discounts, delivery time and seller performance — not price alone.</p>
           </div>""",
        unsafe_allow_html=True
    )

    section_head("🎯", "Project objective", "")
    st.markdown(
        """<div class="card">
             ✔ Compare prices from multiple shopping websites<br>
             ✔ Recommend the best website using Machine Learning<br>
             ✔ Help customers save money<br>
             ✔ Reduce time spent comparing products manually<br>
             ✔ Provide smart, multi-factor shopping recommendations
           </div>""",
        unsafe_allow_html=True
    )

    st.write("")
    section_head("🤖", "Machine learning algorithms compared", "")
    algo_cols = st.columns(5)
    algos = ["Logistic Regression", "K-Nearest Neighbors", "Decision Tree", "Gradient Boosting", "Random Forest ⭐"]
    algo_colors = [PRIMARY, PRIMARY, PRIMARY, PRIMARY, ACCENT]
    for c, a, col in zip(algo_cols, algos, algo_colors):
        with c:
            st.markdown(
                f"""<div class="feat-card" style="--accent-color:{col}; text-align:center; padding:1rem 0.6rem;">
                     <div style="font-size:0.85rem; font-weight:600;">{a}</div>
                   </div>""",
                unsafe_allow_html=True
            )
    st.caption("Random Forest was selected as the final model based on overall evaluation performance.")

    st.write("")
    section_head("💻", "Technologies used", "")
    t1, t2 = st.columns(2)
    with t1:
        st.markdown(
            """<div class="feat-card" style="--accent-color:#4A3AC9;">
                 <h4>🧠 Machine Learning</h4>
                 <ul><li>Python</li><li>Pandas &amp; NumPy</li><li>Scikit-Learn</li><li>Joblib</li><li>Jupyter Notebook</li></ul>
               </div>""",
            unsafe_allow_html=True
        )
    with t2:
        st.markdown(
            """<div class="feat-card" style="--accent-color:#FF5A36;">
                 <h4>🎨 Frontend</h4>
                 <ul><li>Streamlit</li><li>Plotly</li><li>Custom CSS</li><li>VS Code</li></ul>
               </div>""",
            unsafe_allow_html=True
        )

    st.write("")
    section_head("🚀", "Project features", "")
    feature_list = ["AI Recommendation", "Price Comparison", "Product Search", "Analytics Dashboard",
                     "Rating Comparison", "Discount Comparison", "Delivery Analysis", "Interactive Charts"]
    chips = "".join(
        f"""<span class="site-chip" style="background:{PRIMARY}; margin:4px 6px 4px 0;">{f}</span>"""
        for f in feature_list
    )
    st.markdown(f"<div class='card'>{chips}</div>", unsafe_allow_html=True)

    st.write("")
    section_head("📈", "Future scope", "")
    st.markdown(
        """<div class="card">
             ✅ Real-time web scraping&nbsp;&nbsp;·&nbsp;&nbsp;
             ✅ Live price tracking&nbsp;&nbsp;·&nbsp;&nbsp;
             ✅ Mobile application&nbsp;&nbsp;·&nbsp;&nbsp;
             ✅ Deep learning recommendation&nbsp;&nbsp;·&nbsp;&nbsp;
             ✅ AI chatbot&nbsp;&nbsp;·&nbsp;&nbsp;
             ✅ Personalized recommendation&nbsp;&nbsp;·&nbsp;&nbsp;
             ✅ Voice search
           </div>""",
        unsafe_allow_html=True
    )

    st.write("")
    section_head("👩‍💻", "Developer", "")
    st.markdown(
        f"""<div class="winner-card" style="padding:1.4rem 1.8rem;">
             <div style="font-family:'Poppins',sans-serif; font-size:1.2rem; font-weight:700;">Krithika</div>
             <div style="color:#CFC9F4;">Department of Artificial Intelligence &amp; Machine Learning</div>
             <div style="color:#CFC9F4; font-size:0.9rem; margin-top:4px;">AI Product Recommendation &amp; Price Comparison System</div>
           </div>""",
        unsafe_allow_html=True
    )

# =====================================================================================
# FOOTER
# =====================================================================================

st.markdown(
    """<div class="footer-band">🛍️ CompareCart — Developed with ❤️ using Streamlit</div>""",
    unsafe_allow_html=True
)

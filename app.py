"""
========================================================
  E-Commerce Product Recommendation Engine
  File: app.py  —  Streamlit Web Application
  Run:  streamlit run app.py
========================================================
"""

import sys, os, math, html as html_lib
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
from collections import defaultdict
from src.recommendation_engine import RecommendationEngine, jaccard_similarity
from src.dataset import create_product_catalog, create_users

# ─────────────────────────────────────────────────────────
#  Page config  (MUST be first Streamlit call)
# ─────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ShopSense — Recommendation Engine",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────
#  Custom CSS — dark commerce aesthetic
# ─────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

/* ── Global reset ── */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #0d0f14;
    color: #e8e4dc;
}

/* ── Main background ── */
.stApp {
    background: linear-gradient(135deg, #0d0f14 0%, #111520 50%, #0d0f14 100%);
}

/* ── Hide default streamlit chrome ── */
#MainMenu, footer{ visibility: hidden; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #090b10 !important;
    border-right: 1px solid #1e2235;
}
[data-testid="stSidebar"] * { color: #c9c4bc !important; }
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stRadio label { color: #8a8a9a !important; font-size: 0.78rem; letter-spacing: 0.08em; text-transform: uppercase; }

/* ── Hero header ── */
.hero {
    background: linear-gradient(120deg, #1a1f2e 0%, #0f1420 60%, #16111e 100%);
    border: 1px solid #1e2235;
    border-radius: 16px;
    padding: 2.5rem 3rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 220px; height: 220px;
    background: radial-gradient(circle, rgba(255,163,0,0.12) 0%, transparent 70%);
    border-radius: 50%;
}
.hero::after {
    content: '';
    position: absolute;
    bottom: -40px; left: 30%;
    width: 300px; height: 150px;
    background: radial-gradient(ellipse, rgba(99,179,237,0.06) 0%, transparent 70%);
}
.hero h1 {
    font-family: 'Syne', sans-serif;
    font-size: 2.6rem;
    font-weight: 800;
    color: #f0ebe1;
    margin: 0 0 0.4rem 0;
    letter-spacing: -0.02em;
}
.hero h1 span { color: #ffa300; }
.hero p { color: #7a8099; font-size: 1rem; margin: 0; font-weight: 300; }

/* ── Section headers ── */
.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: #ffa300;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin: 2rem 0 1rem 0;
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.section-title::after {
    content: '';
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, #1e2235 0%, transparent 100%);
}

/* ── Product cards ── */
.prod-card {
    background: #13151f;
    border: 1px solid #1e2235;
    border-radius: 12px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 0.8rem;
    position: relative;
    transition: border-color 0.2s;
}
.prod-card:hover { border-color: #ffa300; }
.prod-card .rank {
    position: absolute;
    top: 1rem; right: 1rem;
    font-family: 'Syne', sans-serif;
    font-size: 1.6rem;
    font-weight: 800;
    color: #1e2235;
}
.prod-card .pname {
    font-family: 'Syne', sans-serif;
    font-size: 0.95rem;
    font-weight: 700;
    color: #f0ebe1;
    margin-bottom: 0.25rem;
}
.prod-card .pmeta { font-size: 0.8rem; color: #5a607a; display: flex; gap: 1rem; flex-wrap: wrap; }
.prod-card .pprice { color: #ffa300; font-weight: 600; font-size: 0.9rem; }
.prod-card .pscore {
    display: inline-block;
    background: rgba(255,163,0,0.12);
    color: #ffa300;
    font-size: 0.72rem;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 20px;
    letter-spacing: 0.05em;
}
.prod-card .ptags { margin-top: 0.5rem; display: flex; gap: 0.4rem; flex-wrap: wrap; }
.prod-card .tag {
    background: #1a1f30;
    color: #5a7aaa;
    font-size: 0.68rem;
    padding: 2px 8px;
    border-radius: 20px;
    border: 1px solid #1e2a40;
}

/* ── Stat pill ── */
.stat-pill {
    background: #13151f;
    border: 1px solid #1e2235;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    text-align: center;
}
.stat-pill .sv {
    font-family: 'Syne', sans-serif;
    font-size: 1.8rem;
    font-weight: 800;
    color: #ffa300;
}
.stat-pill .sl { font-size: 0.72rem; color: #5a607a; text-transform: uppercase; letter-spacing: 0.08em; }

/* ── Similarity bar ── */
.sim-bar-wrap { margin: 0.5rem 0; }
.sim-label { font-size: 0.8rem; color: #c9c4bc; display: flex; justify-content: space-between; margin-bottom: 3px; }
.sim-bar-bg { background: #1a1f2e; border-radius: 4px; height: 6px; overflow: hidden; }
.sim-bar-fill { height: 6px; border-radius: 4px; background: linear-gradient(90deg, #ffa300, #ff6b35); }

/* ── User badge ── */
.user-badge {
    background: linear-gradient(135deg, #13151f, #1a1f2e);
    border: 1px solid #1e2235;
    border-radius: 10px;
    padding: 0.8rem 1rem;
    cursor: pointer;
    transition: border-color 0.2s;
}
.user-badge.active { border-color: #ffa300; }
.user-badge .uname { font-family: 'Syne', sans-serif; font-size: 0.88rem; font-weight: 700; color: #f0ebe1; }
.user-badge .uid { font-size: 0.72rem; color: #5a607a; }

/* ── Metric badge ── */
.mbadge {
    display: inline-block;
    background: rgba(99,179,237,0.1);
    color: #63b3ed;
    border: 1px solid rgba(99,179,237,0.2);
    border-radius: 6px;
    font-size: 0.7rem;
    padding: 2px 8px;
    font-weight: 600;
    letter-spacing: 0.04em;
}

/* ── Algorithm info box ── */
.algo-box {
    background: #0d1220;
    border-left: 3px solid #ffa300;
    border-radius: 0 8px 8px 0;
    padding: 1rem 1.2rem;
    margin: 1rem 0;
    font-size: 0.82rem;
    color: #8a90a8;
    line-height: 1.7;
}
.algo-box code {
    background: #1a1f2e;
    color: #ffa300;
    padding: 1px 6px;
    border-radius: 4px;
    font-size: 0.8rem;
}

/* ── Streamlit overrides ── */
.stSelectbox > div > div {
    background: #13151f !important;
    border: 1px solid #1e2235 !important;
    color: #e8e4dc !important;
    border-radius: 8px !important;
}
.stSlider > div { color: #8a90a8; }
.stTabs [data-baseweb="tab"] {
    background: transparent;
    color: #5a607a;
    font-family: 'Syne', sans-serif;
    font-weight: 600;
    font-size: 0.82rem;
    letter-spacing: 0.08em;
    border-bottom: 2px solid transparent;
    padding: 0.6rem 1.2rem;
}
.stTabs [aria-selected="true"] {
    color: #ffa300 !important;
    border-bottom: 2px solid #ffa300 !important;
    background: transparent !important;
}
.stTabs [data-baseweb="tab-list"] {
    background: transparent !important;
    border-bottom: 1px solid #1e2235 !important;
    gap: 0.5rem;
}
div[data-testid="stMetricValue"] { color: #ffa300 !important; font-family: 'Syne', sans-serif; }
div[data-testid="stMetricLabel"] { color: #5a607a !important; font-size: 0.75rem !important; }
.stProgress > div > div { background: #ffa300 !important; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────
#  Engine  (cached — built once per session)
# ─────────────────────────────────────────────────────────
@st.cache_resource
def load_engine():
    engine = RecommendationEngine()
    create_product_catalog(engine)
    users  = create_users(engine)
    engine.build_co_purchase_index()
    return engine, users

engine, users = load_engine()

CATEGORY_EMOJI = {
    "Electronics":   "💻",
    "Fashion":       "👗",
    "Home & Kitchen":"🍳",
    "Books":         "📚",
    "Sports":        "🏋️",
    "Beauty":        "💄",
}


# ─────────────────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────────────────
def stars(rating):
    full  = int(rating)
    half  = 1 if rating - full >= 0.5 else 0
    empty = 5 - full - half
    return "★" * full + "½" * half + "☆" * empty

def product_card(product, rank=None, score=None, score_label="Score"):
    import html as _h
    cat_emoji  = CATEGORY_EMOJI.get(product.category, "📦")
    safe_name  = _h.escape(str(product.name))
    safe_cat   = _h.escape(str(product.category))
    safe_label = _h.escape(str(score_label))
    rank_html  = f'<div class="rank">#{rank}</div>' if rank else ""
    score_html = f'<span class="pscore">{safe_label}: {score}</span>' if score is not None else ""
    
    # Build tags HTML separately — har tag ko escape karo pehle
    tag_parts = []
    for t in sorted(product.tags)[:5]:
        safe_tag = _h.escape(str(t))
        tag_parts.append(f'<span class="tag">{safe_tag}</span>')
    tags_html = "".join(tag_parts)
    
    # Price aur rating alag variables mein
    price_str = f"{product.price:,.0f}"
    rating_str = f"{stars(product.rating)} {product.rating} ({product.review_count:,} reviews)"
    
    html_block = (
        f'<div class="prod-card">'
        f'{rank_html}'
        f'<div class="pname">{cat_emoji} {safe_name}</div>'
        f'<div class="pmeta">'
        f'<span>{safe_cat}</span>'
        f'<span class="pprice">&#8377;{price_str}</span>'
        f'<span>{rating_str}</span>'
        f'{score_html}'
        f'</div>'
        f'<div class="ptags">{tags_html}</div>'
        f'</div>'
    )
    st.markdown(html_block, unsafe_allow_html=True)
def sim_bar(name, sim_value, max_val=1.0):
    pct = int((sim_value / max(max_val, 0.001)) * 100)
    st.markdown(f"""
    <div class="sim-bar-wrap">
        <div class="sim-label"><span>{name}</span><span>{sim_value:.3f}</span></div>
        <div class="sim-bar-bg"><div class="sim-bar-fill" style="width:{pct}%"></div></div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────
#  Sidebar
# ─────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:1.2rem 0 1.5rem 0">
        <div style="font-family:'Syne',sans-serif;font-size:1.3rem;font-weight:800;color:#f0ebe1">
            🛍️ ShopSense
        </div>
        <div style="font-size:0.72rem;color:#5a607a;letter-spacing:0.1em;text-transform:uppercase;margin-top:2px">
            Recommendation Engine
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    page = st.radio(
        "NAVIGATION",
        ["🏠 Dashboard",
         "🎯 Personalised Picks",
         "🔗 Similar Products",
         "🤝 Customers Also Bought",
         "🔍 Search-Based",
         "🏆 Category Top Rated",
         "❄️ Cold Start",
         "👥 User Profiles",
         "📊 Product Explorer",
         "🧠 DSA Visualiser"],
        label_visibility="visible"
    )

    st.markdown("---")
    st.markdown('<div style="font-size:0.72rem;color:#3a3f55;text-transform:uppercase;letter-spacing:0.1em">Engine Stats</div>', unsafe_allow_html=True)
    st.markdown(f'<div style="font-size:0.85rem;color:#5a607a;margin-top:0.5rem">📦 {len(engine.products)} Products</div>', unsafe_allow_html=True)
    st.markdown(f'<div style="font-size:0.85rem;color:#5a607a">👤 {len(engine.users)} Users</div>', unsafe_allow_html=True)
    st.markdown(f'<div style="font-size:0.85rem;color:#5a607a">🔗 {len(engine.co_purchase_map)} Co-purchase Pairs</div>', unsafe_allow_html=True)
    cats = set(p.category for p in engine.products.values())
    st.markdown(f'<div style="font-size:0.85rem;color:#5a607a">🗂️ {len(cats)} Categories</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────
#  Page: Dashboard
# ─────────────────────────────────────────────────────────
if page == "🏠 Dashboard":
    st.markdown("""
    <div class="hero">
        <h1>E-Commerce <span>Recommendation</span> Engine</h1>
        <p>Built with HashMaps · Min-Heap · Jaccard Similarity · Collaborative Filtering · Pure Python DSA</p>
    </div>
    """, unsafe_allow_html=True)

    # Stats row
    c1, c2, c3, c4, c5 = st.columns(5)
    for col, val, label in zip(
        [c1,c2,c3,c4,c5],
        [len(engine.products), len(engine.users), len(engine.co_purchase_map),
         len(set(p.category for p in engine.products.values())), "O(P log N)"],
        ["Products","Users","Co-Purchase Pairs","Categories","Top-N Complexity"]
    ):
        col.markdown(f'<div class="stat-pill"><div class="sv">{val}</div><div class="sl">{label}</div></div>', unsafe_allow_html=True)

    # Algorithm cards
    st.markdown('<div class="section-title">🧠 Algorithms Powering This Engine</div>', unsafe_allow_html=True)
    a1, a2, a3, a4 = st.columns(4)
    algo_cards = [
        ("🗂️", "HashMap Storage", "O(1) product/user lookup. Every product and user stored as key→object mapping for instant retrieval.", "#ffa300"),
        ("⛰️", "Min-Heap (heapq)", "Top-N selection in O(P log N) instead of O(P log P) sorting. Maintains N-size priority queue.", "#63b3ed"),
        ("🔗", "Jaccard Similarity", "|A ∩ B| / |A ∪ B| on product tag sets. Fast set operations for content-based similarity.", "#68d391"),
        ("🤝", "Co-Purchase Graph", "Frequency map of product pairs bought together. Powers 'Customers also bought' signal.", "#f687b3"),
    ]
    for col, (icon, title, desc, color) in zip([a1,a2,a3,a4], algo_cards):
        col.markdown(f"""
        <div style="background:#13151f;border:1px solid #1e2235;border-top:3px solid {color};border-radius:10px;padding:1.2rem;height:160px">
            <div style="font-size:1.5rem;margin-bottom:0.5rem">{icon}</div>
            <div style="font-family:'Syne',sans-serif;font-weight:700;color:#f0ebe1;font-size:0.88rem;margin-bottom:0.4rem">{title}</div>
            <div style="font-size:0.75rem;color:#5a607a;line-height:1.6">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

    # Quick recommendation preview
    st.markdown('<div class="section-title">⚡ Quick Preview — Top Cold-Start Picks</div>', unsafe_allow_html=True)
    cold = engine.cold_start_recommendations(top_n=6)
    cols = st.columns(3)
    for i, (p, score) in enumerate(cold):
        with cols[i % 3]:
            product_card(p, rank=i+1, score=round(score,1), score_label="Wilson")

    # Category breakdown
    st.markdown('<div class="section-title">📦 Catalog by Category</div>', unsafe_allow_html=True)
    cat_counts = defaultdict(int)
    for p in engine.products.values():
        cat_counts[p.category] += 1
    ccols = st.columns(len(cat_counts))
    for col, (cat, cnt) in zip(ccols, sorted(cat_counts.items())):
        emoji = CATEGORY_EMOJI.get(cat, "📦")
        col.markdown(f'<div class="stat-pill"><div class="sv">{emoji}</div><div style="font-family:Syne,sans-serif;font-weight:700;color:#f0ebe1;font-size:0.82rem;margin:4px 0">{cat}</div><div class="sl">{cnt} products</div></div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────
#  Page: Personalised Picks
# ─────────────────────────────────────────────────────────
elif page == "🎯 Personalised Picks":
    st.markdown('<div class="hero"><h1>🎯 <span>Personalised</span> Picks</h1><p>Blended engine: 40% search intent · 35% collaborative · 25% content similarity · rating boost</p></div>', unsafe_allow_html=True)

    user_names = {uid: u.name for uid, u in engine.users.items()}
    selected_uid = st.selectbox("Select User", list(user_names.keys()),
                                 format_func=lambda x: f"{x} — {user_names[x]}")
    top_n = st.slider("Number of Recommendations", 3, 15, 8)

    user = engine.users[selected_uid]

    # User context
    st.markdown('<div class="section-title">👤 User Context</div>', unsafe_allow_html=True)
    uc1, uc2, uc3 = st.columns(3)
    with uc1:
        st.markdown(f'<div class="algo-box"><b style="color:#f0ebe1">Purchased</b><br>{"<br>".join(f"• {engine.products[p].name}" for p in user.purchase_history if p in engine.products) or "None"}</div>', unsafe_allow_html=True)
    with uc2:
        st.markdown(f'<div class="algo-box"><b style="color:#f0ebe1">In Cart</b><br>{"<br>".join(f"• {engine.products[p].name}" for p in user.cart_items if p in engine.products) or "Empty"}</div>', unsafe_allow_html=True)
    with uc3:
        st.markdown(f'<div class="algo-box"><b style="color:#f0ebe1">Search History</b><br>{"<br>".join(f"• {s}" for s in user.search_history) or "No searches"}</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">🎯 Your Recommendations</div>', unsafe_allow_html=True)
    recs = engine.personalised_recommendations(selected_uid, top_n=top_n)
    if recs:
        for rank, (p, score) in enumerate(recs, 1):
            product_card(p, rank=rank, score=round(score,2), score_label="Blend Score")
    else:
        st.info("Not enough interaction data. Try adding more history!")

    st.markdown('<div class="algo-box">⚙️ <b style="color:#f0ebe1">Blending Formula</b><br><code>final_score = 0.40 × search_score + 0.35 × collab_score + 0.25 × content_sim × 100 + 0.50 × rating</code></div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────
#  Page: Similar Products
# ─────────────────────────────────────────────────────────
elif page == "🔗 Similar Products":
    st.markdown('<div class="hero"><h1>🔗 <span>Similar</span> Products</h1><p>Content-based filtering using Jaccard similarity on product tag sets</p></div>', unsafe_allow_html=True)

    prod_names = {pid: p.name for pid, p in engine.products.items()}
    selected_pid = st.selectbox("Select a Product", list(prod_names.keys()),
                                 format_func=lambda x: f"{x} — {prod_names[x]}")
    top_n = st.slider("Top N Similar", 3, 15, 8)

    source = engine.products[selected_pid]

    # Source card
    st.markdown('<div class="section-title">📌 Selected Product</div>', unsafe_allow_html=True)
    product_card(source)

    st.markdown('<div class="section-title">🔗 Most Similar Products</div>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["📋 Cards View", "📊 Similarity Bars"])

    sims = engine.similar_products_by_tags(selected_pid, top_n=top_n)

    with tab1:
        if sims:
            for rank, (p, sim) in enumerate(sims, 1):
                product_card(p, rank=rank, score=sim, score_label="Jaccard")
        else:
            st.info("No similar products found (no tag overlap).")

    with tab2:
        st.markdown('<div class="algo-box">📐 <b style="color:#f0ebe1">Jaccard Formula</b>  <code>J(A,B) = |A ∩ B| / |A ∪ B|</code><br>Source tags: ' + ', '.join(f'<code>{t}</code>' for t in source.tags) + '</div>', unsafe_allow_html=True)
        if sims:
            for p, sim in sims:
                sim_bar(p.name, sim)
        else:
            # Show all products with 0 similarity too
            st.info("All products have 0 tag overlap with this product.")

    # Show tag intersection detail
    if sims:
        st.markdown('<div class="section-title">🔬 Tag Intersection Detail</div>', unsafe_allow_html=True)
        top3 = sims[:3]
        t_cols = st.columns(len(top3))
        for col, (p, sim) in zip(t_cols, top3):
            intersection = source.tags & p.tags
            union        = source.tags | p.tags
            only_source  = source.tags - p.tags
            only_target  = p.tags - source.tags
            col.markdown(f"""
            <div style="background:#13151f;border:1px solid #1e2235;border-radius:10px;padding:1rem;font-size:0.78rem">
                <div style="font-family:'Syne',sans-serif;font-weight:700;color:#f0ebe1;margin-bottom:0.6rem">{p.name}</div>
                <div style="color:#68d391">✅ Shared: {', '.join(intersection) or '—'}</div>
                <div style="color:#fc8181;margin-top:4px">❌ Only in source: {', '.join(only_source) or '—'}</div>
                <div style="color:#63b3ed;margin-top:4px">➕ Only in target: {', '.join(only_target) or '—'}</div>
                <div style="color:#ffa300;margin-top:6px;font-weight:600">J = {len(intersection)}/{len(union)} = {sim:.3f}</div>
            </div>
            """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────
#  Page: Collaborative Filtering
# ─────────────────────────────────────────────────────────
elif page == "🤝 Customers Also Bought":
    st.markdown('<div class="hero"><h1>🤝 Customers <span>Also Bought</span></h1><p>Collaborative filtering via co-purchase frequency analysis</p></div>', unsafe_allow_html=True)

    user_names = {uid: u.name for uid, u in engine.users.items()}
    selected_uid = st.selectbox("Select User", list(user_names.keys()),
                                 format_func=lambda x: f"{x} — {user_names[x]}")
    top_n = st.slider("Top N Results", 3, 15, 6)

    recs = engine.collaborative_recommendations(selected_uid, top_n=top_n)

    # Co-purchase map overview
    st.markdown('<div class="section-title">🗺️ Co-Purchase Network (Top Pairs)</div>', unsafe_allow_html=True)
    top_pairs = sorted(engine.co_purchase_map.items(), key=lambda x: -x[1])[:8]
    for (p1, p2), count in top_pairs:
        n1 = engine.products.get(p1, type('x', (), {'name': p1})()).name
        n2 = engine.products.get(p2, type('x', (), {'name': p2})()).name
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:0.8rem;margin-bottom:0.5rem;background:#13151f;border:1px solid #1e2235;border-radius:8px;padding:0.7rem 1rem">
            <span style="color:#f0ebe1;font-size:0.82rem;flex:1">{n1}</span>
            <span style="color:#ffa300;font-weight:700">⟷ {count}×</span>
            <span style="color:#f0ebe1;font-size:0.82rem;flex:1;text-align:right">{n2}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">🤝 Recommended for You</div>', unsafe_allow_html=True)
    if recs:
        for rank, (p, count) in enumerate(recs, 1):
            product_card(p, rank=rank, score=count, score_label="Co-purchase×")
    else:
        st.info("Not enough co-purchase data. Users need overlapping purchase history.")

    st.markdown('<div class="algo-box">⚙️ <b style="color:#f0ebe1">Algorithm</b><br>For each product the user bought, find all products frequently bought alongside it by other users. Score = co-purchase frequency. Filter already-purchased items. Return top-N via min-heap.</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────
#  Page: Search-Based
# ─────────────────────────────────────────────────────────
elif page == "🔍 Search-Based":
    st.markdown('<div class="hero"><h1>🔍 Search-<span>Based</span> Recs</h1><p>Keyword-to-tag matching — score by hits + rating boost</p></div>', unsafe_allow_html=True)

    user_names = {uid: u.name for uid, u in engine.users.items()}
    selected_uid = st.selectbox("Select User", list(user_names.keys()),
                                 format_func=lambda x: f"{x} — {user_names[x]}")
    top_n = st.slider("Top N Results", 3, 15, 6)

    user = engine.users[selected_uid]
    searches = user.search_history

    if searches:
        st.markdown(f"""
        <div style="background:#13151f;border:1px solid #1e2235;border-radius:10px;padding:1rem 1.2rem;margin-bottom:1rem">
            <div style="font-size:0.75rem;color:#5a607a;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:0.5rem">Search History</div>
            <div style="display:flex;gap:0.5rem;flex-wrap:wrap">
                {"".join(f'<span style="background:#1a2030;color:#63b3ed;border:1px solid #1e3050;border-radius:20px;padding:3px 12px;font-size:0.78rem">🔍 {s}</span>' for s in searches)}
            </div>
        </div>
        """, unsafe_allow_html=True)

    recs = engine.search_based_recommendations(selected_uid, top_n=top_n)

    st.markdown('<div class="section-title">🔍 Recommended Based on Searches</div>', unsafe_allow_html=True)
    if recs:
        for rank, (p, score) in enumerate(recs, 1):
            product_card(p, rank=rank, score=score, score_label="Match Score")
    else:
        st.info("No search history found for this user.")

    st.markdown('<div class="algo-box">⚙️ <b style="color:#f0ebe1">Scoring Formula</b><br><code>score = keyword_hits_in_name_or_tags + rating × 0.2</code><br>Keyword hits count how many of the user\'s searches appear in the product\'s tag set or name tokens.</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────
#  Page: Category Top Rated
# ─────────────────────────────────────────────────────────
elif page == "🏆 Category Top Rated":
    st.markdown('<div class="hero"><h1>🏆 Category <span>Top Rated</span></h1><p>Sorting-based ranking by rating × review count per category</p></div>', unsafe_allow_html=True)

    categories = sorted(set(p.category for p in engine.products.values()))
    selected_cat = st.selectbox(
        "Select Category",
        categories,
        format_func=lambda x: f"{CATEGORY_EMOJI.get(x,'📦')} {x}"
    )
    top_n = st.slider("Top N Products", 3, 10, 5)

    top_products = engine.top_rated_by_category(selected_cat, top_n=top_n)

    st.markdown(f'<div class="section-title">{CATEGORY_EMOJI.get(selected_cat,"📦")} Top {top_n} in {selected_cat}</div>', unsafe_allow_html=True)

    for rank, p in enumerate(top_products, 1):
        product_card(p, rank=rank)

    # Show all categories summary
    st.markdown('<div class="section-title">📦 All Categories — #1 Product</div>', unsafe_allow_html=True)
    cat_cols = st.columns(3)
    for i, cat in enumerate(categories):
        top1 = engine.top_rated_by_category(cat, top_n=1)
        if top1:
            p = top1[0]
            cat_cols[i % 3].markdown(f"""
            <div style="background:#13151f;border:1px solid #1e2235;border-radius:10px;padding:1rem;margin-bottom:0.8rem">
                <div style="font-size:0.7rem;color:#ffa300;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:0.3rem">{CATEGORY_EMOJI.get(cat,'📦')} {cat}</div>
                <div style="font-family:'Syne',sans-serif;font-weight:700;color:#f0ebe1;font-size:0.85rem">{p.name}</div>
                <div style="font-size:0.78rem;color:#5a607a;margin-top:0.3rem">⭐ {p.rating} · ₹{p.price:,.0f}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div class="algo-box">⚙️ <b style="color:#f0ebe1">Algorithm</b><br>Filter all products by category → Sort descending by <code>(rating, review_count)</code> → Return top-N. Time complexity: <code>O(P log P)</code></div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────
#  Page: Cold Start
# ─────────────────────────────────────────────────────────
elif page == "❄️ Cold Start":
    st.markdown('<div class="hero"><h1>❄️ Cold <span>Start</span></h1><p>Wilson Score for brand-new users with no interaction history</p></div>', unsafe_allow_html=True)

    top_n = st.slider("Top N Products", 5, 20, 10)
    recs  = engine.cold_start_recommendations(top_n=top_n)

    st.markdown('<div class="algo-box">📐 <b style="color:#f0ebe1">Wilson Score Approximation</b><br><code>score = rating × log(1 + review_count)</code><br>Balances product quality (rating) with evidence (review count). A 5.0-rated product with 1 review won\'t beat a 4.8-rated product with 10,000 reviews.</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">🌟 Globally Recommended Products</div>', unsafe_allow_html=True)

    c1, c2 = st.columns([3, 1])
    with c2:
        st.markdown('<div style="font-size:0.75rem;color:#5a607a;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:0.5rem">Wilson Scores</div>', unsafe_allow_html=True)
        max_score = recs[0][1] if recs else 1
        for p, score in recs[:10]:
            sim_bar(p.name[:30], score, max_val=max_score)

    with c1:
        for rank, (p, score) in enumerate(recs, 1):
            product_card(p, rank=rank, score=round(score,1), score_label="Wilson")


# ─────────────────────────────────────────────────────────
#  Page: User Profiles
# ─────────────────────────────────────────────────────────
elif page == "👥 User Profiles":
    st.markdown('<div class="hero"><h1>👥 User <span>Profiles</span></h1><p>Interaction histories that power the recommendation engine</p></div>', unsafe_allow_html=True)

    for uid, user in engine.users.items():
        with st.expander(f"👤  {user.name}  ({uid})", expanded=False):
            pc1, pc2, pc3, pc4 = st.columns(4)
            pc1.metric("Purchases", len(user.purchase_history))
            pc2.metric("Cart Items", len(user.cart_items))
            pc3.metric("Searches",   len(user.search_history))
            pc4.metric("Ratings",    len(user.ratings))

            r1, r2, r3 = st.columns(3)
            with r1:
                st.markdown("**🛍️ Purchase History**")
                for pid in user.purchase_history:
                    p = engine.products.get(pid)
                    if p: st.markdown(f"<div style='font-size:0.8rem;color:#c9c4bc;padding:2px 0'>• {p.name}</div>", unsafe_allow_html=True)
            with r2:
                st.markdown("**🛒 Cart Items**")
                for pid in user.cart_items:
                    p = engine.products.get(pid)
                    if p: st.markdown(f"<div style='font-size:0.8rem;color:#c9c4bc;padding:2px 0'>• {p.name}</div>", unsafe_allow_html=True)
                if not user.cart_items: st.caption("Cart is empty")
            with r3:
                st.markdown("**🔍 Search History**")
                for s in user.search_history:
                    st.markdown(f"<div style='font-size:0.8rem;color:#63b3ed;padding:2px 0'>• {s}</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────
#  Page: Product Explorer
# ─────────────────────────────────────────────────────────
elif page == "📊 Product Explorer":
    st.markdown('<div class="hero"><h1>📊 Product <span>Explorer</span></h1><p>Browse and filter the full 30-product catalog</p></div>', unsafe_allow_html=True)

    categories = ["All"] + sorted(set(p.category for p in engine.products.values()))
    f1, f2, f3 = st.columns([2, 2, 2])
    with f1:
        cat_filter = st.selectbox("Category", categories)
    with f2:
        min_rating = st.slider("Minimum Rating", 0.0, 5.0, 0.0, 0.1)
    with f3:
        sort_by = st.selectbox("Sort By", ["Rating ↓", "Price ↑", "Price ↓", "Reviews ↓"])

    products_list = list(engine.products.values())
    if cat_filter != "All":
        products_list = [p for p in products_list if p.category == cat_filter]
    products_list = [p for p in products_list if p.rating >= min_rating]

    sort_map = {
        "Rating ↓":   lambda p: -p.rating,
        "Price ↑":    lambda p:  p.price,
        "Price ↓":    lambda p: -p.price,
        "Reviews ↓":  lambda p: -p.review_count,
    }
    products_list.sort(key=sort_map[sort_by])

    st.markdown(f'<div class="section-title">Showing {len(products_list)} products</div>', unsafe_allow_html=True)

    for i in range(0, len(products_list), 2):
        row = st.columns(2)
        for j, col in enumerate(row):
            if i + j < len(products_list):
                with col:
                    product_card(products_list[i + j], rank=i+j+1)


# ─────────────────────────────────────────────────────────
#  Page: DSA Visualiser
# ─────────────────────────────────────────────────────────
elif page == "🧠 DSA Visualiser":
    st.markdown('<div class="hero"><h1>🧠 DSA <span>Visualiser</span></h1><p>Interactive walkthrough of every data structure powering this engine</p></div>', unsafe_allow_html=True)

    dsa_tab1, dsa_tab2, dsa_tab3, dsa_tab4 = st.tabs(["🗂️ HashMap", "⛰️ Min-Heap", "🔗 Jaccard", "📐 Complexity"])

    with dsa_tab1:
        st.markdown('<div class="section-title">🗂️ HashMap — Product Storage</div>', unsafe_allow_html=True)
        st.markdown('<div class="algo-box"><b style="color:#f0ebe1">How it works:</b> Each product is stored as <code>product_id → Product object</code>. Python\'s dict uses a hash table internally. When we look up <code>engine.products["P001"]</code>, Python hashes "P001", goes directly to the bucket — <b>O(1)</b> average case, no scanning needed.</div>', unsafe_allow_html=True)

        st.markdown("**Live HashMap — first 10 entries:**")
        for i, (pid, p) in enumerate(list(engine.products.items())[:10]):
            h = hash(pid) % 10007
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:1rem;background:#13151f;border:1px solid #1e2235;border-radius:8px;padding:0.6rem 1rem;margin-bottom:4px;font-size:0.8rem">
                <code style="color:#ffa300;min-width:60px">{pid}</code>
                <span style="color:#5a607a">hash={h}</span>
                <span style="color:#c9c4bc;flex:1">{p.name}</span>
                <span style="color:#63b3ed">{p.category}</span>
            </div>
            """, unsafe_allow_html=True)

    with dsa_tab2:
        st.markdown('<div class="section-title">⛰️ Min-Heap — Top-N Selection</div>', unsafe_allow_html=True)
        st.markdown('<div class="algo-box"><b style="color:#f0ebe1">Why heap over sort?</b> Sorting all P products: <code>O(P log P)</code>. Maintaining a min-heap of size N: <code>O(P log N)</code>. When N=8 and P=10,000, that\'s log(10000)≈13.3 vs log(8)=3 operations per product — <b>4.4× faster</b>.</div>', unsafe_allow_html=True)

        st.markdown("**Simulation — finding top 5 by rating:**")
        import heapq as hq
        heap_sim = []
        steps = []
        for p in list(engine.products.values())[:12]:
            hq.heappush(heap_sim, (p.rating, p.product_id, p.name))
            if len(heap_sim) > 5:
                popped = hq.heappop(heap_sim)
                steps.append(f"PUSH {p.name[:25]} ({p.rating}) → POP {popped[2][:25]} ({popped[0]}) [heap={len(heap_sim)}]")
            else:
                steps.append(f"PUSH {p.name[:25]} ({p.rating}) [heap={len(heap_sim)}]")

        for step in steps:
            color = "#fc8181" if "POP" in step else "#68d391"
            st.markdown(f'<div style="font-family:monospace;font-size:0.75rem;color:{color};background:#0d1220;border-radius:4px;padding:4px 8px;margin-bottom:2px">{step}</div>', unsafe_allow_html=True)

        st.markdown("**Final heap contents (top 5):**")
        final_heap = sorted(heap_sim, key=lambda x: -x[0])
        for score, pid, name in final_heap:
            st.markdown(f'<div style="font-size:0.82rem;color:#f0ebe1;background:#13151f;border-left:3px solid #ffa300;padding:4px 10px;margin-bottom:2px">⭐ {score} — {name}</div>', unsafe_allow_html=True)

    with dsa_tab3:
        st.markdown('<div class="section-title">🔗 Jaccard Similarity — Live Demo</div>', unsafe_allow_html=True)

        prod_names = {pid: p.name for pid, p in engine.products.items()}
        j1, j2 = st.columns(2)
        with j1:
            pa_id = st.selectbox("Product A", list(prod_names.keys()), format_func=lambda x: prod_names[x], key="ja")
        with j2:
            pb_id = st.selectbox("Product B", list(prod_names.keys()), index=1, format_func=lambda x: prod_names[x], key="jb")

        pa, pb = engine.products[pa_id], engine.products[pb_id]
        intersection = pa.tags & pb.tags
        union        = pa.tags | pb.tags
        only_a       = pa.tags - pb.tags
        only_b       = pb.tags - pa.tags
        j_score      = len(intersection) / len(union) if union else 0

        st.markdown(f"""
        <div style="background:#13151f;border:1px solid #1e2235;border-radius:12px;padding:1.5rem;margin-top:1rem">
            <div style="display:grid;grid-template-columns:1fr 80px 1fr;gap:1rem;align-items:center;text-align:center">
                <div>
                    <div style="font-family:'Syne',sans-serif;font-weight:700;color:#f0ebe1">{pa.name}</div>
                    <div style="margin-top:0.5rem;display:flex;gap:0.3rem;flex-wrap:wrap;justify-content:center">
                        {"".join(f'<span style="background:{"rgba(99,179,237,0.2)" if t in intersection else "#1a1f30"};color:{"#63b3ed" if t in intersection else "#5a7aaa"};font-size:0.68rem;padding:2px 8px;border-radius:20px;border:1px solid {"rgba(99,179,237,0.3)" if t in intersection else "#1e2a40"}">{t}</span>' for t in pa.tags)}
                    </div>
                </div>
                <div style="font-family:'Syne',sans-serif;font-size:2rem;font-weight:800;color:#ffa300">{j_score:.2f}</div>
                <div>
                    <div style="font-family:'Syne',sans-serif;font-weight:700;color:#f0ebe1">{pb.name}</div>
                    <div style="margin-top:0.5rem;display:flex;gap:0.3rem;flex-wrap:wrap;justify-content:center">
                        {"".join(f'<span style="background:{"rgba(99,179,237,0.2)" if t in intersection else "#1a1f30"};color:{"#63b3ed" if t in intersection else "#5a7aaa"};font-size:0.68rem;padding:2px 8px;border-radius:20px;border:1px solid {"rgba(99,179,237,0.3)" if t in intersection else "#1e2a40"}">{t}</span>' for t in pb.tags)}
                    </div>
                </div>
            </div>
            <div style="margin-top:1rem;text-align:center;font-size:0.82rem;color:#8a90a8">
                Intersection: <b style="color:#68d391">{{{', '.join(intersection) or '∅'}}}</b>  |  
                |A ∩ B| = <b style="color:#ffa300">{len(intersection)}</b>  |  
                |A ∪ B| = <b style="color:#ffa300">{len(union)}</b>  |  
                J = <b style="color:#ffa300">{len(intersection)}/{len(union)} = {j_score:.4f}</b>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with dsa_tab4:
        st.markdown('<div class="section-title">📐 Time & Space Complexity</div>', unsafe_allow_html=True)

        complexity_data = [
            ("Product/User Lookup",       "O(1)",        "O(P + U)",   "HashMap"),
            ("Jaccard (1 pair)",          "O(min(T,T))", "O(1)",       "Set intersection"),
            ("Top-N Similar Products",    "O(P log N)",  "O(N)",       "Min-Heap"),
            ("Build Co-Purchase Index",   "O(U × H²)",   "O(P²)",      "defaultdict"),
            ("Collaborative Filtering",   "O(H × pairs)","O(P)",       "HashMap scan"),
            ("Category Top Rated",        "O(P log P)",  "O(P)",       "Timsort"),
            ("Cold-Start Wilson",         "O(P)",        "O(P)",       "Linear scan"),
            ("Personalised Blend",        "O(P log N)",  "O(P)",       "Heap + dict"),
        ]

        header = "| Operation | Time | Space | Structure |"
        divider= "|---|---|---|---|"
        rows   = "\n".join(f"| {op} | `{t}` | `{s}` | {ds} |" for op, t, s, ds in complexity_data)
        st.markdown(f"{header}\n{divider}\n{rows}")

        st.markdown('<div class="algo-box">📌 <b style="color:#f0ebe1">Legend:</b> P = number of products · U = users · N = top-N · H = avg history length · T = avg tags per product · pairs = co-purchase pairs</div>', unsafe_allow_html=True)
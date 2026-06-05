"""
========================================================
  E-Commerce Product Recommendation Engine
  File: src/report_generator.py
  Description: Generates text-based reports of recommendations
               and saves them to outputs/ folder.
========================================================
"""

import os
from datetime import datetime


def generate_user_report(engine, user_id, output_dir="outputs"):
    """
    Generate a full recommendation report for a given user.
    Saves to outputs/<user_id>_report.txt
    """
    os.makedirs(output_dir, exist_ok=True)

    if user_id not in engine.users:
        print(f"  ❌ User {user_id} not found.")
        return

    user      = engine.users[user_id]
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines     = []

    def h(text):
        lines.append("\n" + "=" * 60)
        lines.append(f"  {text}")
        lines.append("=" * 60)

    def row(label, value):
        lines.append(f"  {label:<35} {value}")

    h(f"RECOMMENDATION REPORT — {user.name} ({user.user_id})")
    lines.append(f"  Generated: {timestamp}")

    # ── User Profile ─────────────────────────────────────
    h("USER PROFILE")
    row("User ID:",            user.user_id)
    row("Name:",               user.name)
    row("Purchases:",          ", ".join(user.purchase_history) or "None")
    row("Cart Items:",         ", ".join(user.cart_items)       or "None")
    row("Search History:",     ", ".join(user.search_history)   or "None")

    # ── Section 1: Personalised Recommendations ──────────
    h("1. PERSONALISED RECOMMENDATIONS  (Blended Algorithm)")
    recs = engine.personalised_recommendations(user_id, top_n=6)
    if recs:
        for rank, (product, score) in enumerate(recs, 1):
            lines.append(f"  #{rank:<3} [{score:>7.2f}]  {product.name:<40} "
                         f"{product.category:<18} ₹{product.price:>8.0f}  ⭐{product.rating}")
    else:
        lines.append("  No recommendations available.")

    # ── Section 2: Search-Based ───────────────────────────
    h("2. SEARCH-BASED RECOMMENDATIONS")
    sb = engine.search_based_recommendations(user_id, top_n=5)
    if sb:
        for rank, (product, score) in enumerate(sb, 1):
            lines.append(f"  #{rank:<3} [score={score}]  {product.name}")
    else:
        lines.append("  No search history found.")

    # ── Section 3: Collaborative Filtering ───────────────
    h("3. COLLABORATIVE FILTERING  (Customers also bought)")
    cf = engine.collaborative_recommendations(user_id, top_n=5)
    if cf:
        for rank, (product, count) in enumerate(cf, 1):
            lines.append(f"  #{rank:<3} [co-purchase×{count}]  {product.name}")
    else:
        lines.append("  Not enough data for collaborative filtering.")

    # ── Section 4: Similar to Cart Items ─────────────────
    h("4. SIMILAR TO CART ITEMS  (Content-Based)")
    if user.cart_items:
        for cart_pid in user.cart_items:
            cart_product = engine.products.get(cart_pid)
            if not cart_product:
                continue
            lines.append(f"\n  Because you added: {cart_product.name}")
            sims = engine.similar_products_by_tags(cart_pid, top_n=3)
            for p, sim in sims:
                lines.append(f"    → {p.name}  (Jaccard={sim})")
    else:
        lines.append("  Cart is empty.")

    lines.append("\n" + "=" * 60)
    lines.append("  END OF REPORT")
    lines.append("=" * 60 + "\n")

    report_text = "\n".join(lines)

    filepath = os.path.join(output_dir, f"{user_id}_report.txt")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(report_text)

    print(report_text)
    print(f"\n  📄 Report saved → {filepath}")
    return filepath


def generate_category_report(engine, output_dir="outputs"):
    """Generate a top-products-per-category report."""
    os.makedirs(output_dir, exist_ok=True)

    categories = set(p.category for p in engine.products.values())
    lines = []
    lines.append("=" * 60)
    lines.append("  CATEGORY-WISE TOP RATED PRODUCTS")
    lines.append(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("=" * 60)

    for cat in sorted(categories):
        lines.append(f"\n  📦 {cat}")
        lines.append("  " + "-" * 55)
        top = engine.top_rated_by_category(cat, top_n=5)
        for rank, p in enumerate(top, 1):
            lines.append(f"  #{rank}  ⭐{p.rating}  {p.name:<40} ₹{p.price:>8.0f}")

    lines.append("\n" + "=" * 60 + "\n")
    report_text = "\n".join(lines)

    filepath = os.path.join(output_dir, "category_report.txt")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(report_text)

    print(report_text)
    print(f"  📄 Report saved → {filepath}")
    return filepath


def generate_similarity_matrix_report(engine, product_id, output_dir="outputs"):
    """Show tag-similarity scores for a given product against all others."""
    os.makedirs(output_dir, exist_ok=True)

    if product_id not in engine.products:
        print("  ❌ Product not found.")
        return

    source = engine.products[product_id]
    lines  = []
    lines.append("=" * 60)
    lines.append(f"  SIMILARITY REPORT — {source.name}")
    lines.append(f"  Tags: {', '.join(source.tags)}")
    lines.append("=" * 60)

    from src.recommendation_engine import jaccard_similarity
    scored = []
    for pid, product in engine.products.items():
        if pid == product_id:
            continue
        score = jaccard_similarity(source.tags, product.tags)
        scored.append((score, product))

    scored.sort(key=lambda x: -x[0])
    for sim, p in scored[:10]:
        bar = "█" * int(sim * 20)
        lines.append(f"  {p.name:<40}  {sim:.3f}  {bar}")

    lines.append("=" * 60 + "\n")
    report_text = "\n".join(lines)

    filepath = os.path.join(output_dir, f"similarity_{product_id}.txt")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(report_text)

    print(report_text)
    print(f"  📄 Report saved → {filepath}")
    return filepath

"""
========================================================
  E-Commerce Product Recommendation Engine
  File: main.py
  Author: Your Name
  Description: CLI entry point — interactive menu to
               explore all recommendation features.

  Run:  python main.py
========================================================
"""

import os
import sys

# Make src/ importable
sys.path.insert(0, os.path.dirname(__file__))

from src.recommendation_engine import RecommendationEngine
from src.dataset                import create_product_catalog, create_users
from src.report_generator       import (generate_user_report,
                                        generate_category_report,
                                        generate_similarity_matrix_report)


# ─────────────────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────────────────

def banner():
    print("""
╔══════════════════════════════════════════════════════════╗
║     🛒  E-Commerce Product Recommendation Engine  🛒    ║
║         Built with DSA: HashMap · Heap · Jaccard        ║
╚══════════════════════════════════════════════════════════╝
""")

def print_menu():
    print("""
  ┌─────────────────────────────────────────────────────┐
  │  MAIN MENU                                          │
  ├─────────────────────────────────────────────────────┤
  │  1.  Show All Products                              │
  │  2.  Show All Users                                 │
  │  3.  Personalised Recommendations  (for a user)     │
  │  4.  Search-Based Recommendations  (for a user)     │
  │  5.  Collaborative Filtering       (for a user)     │
  │  6.  Similar Products              (for a product)  │
  │  7.  Top Rated by Category                          │
  │  8.  Cold-Start Recommendations    (new user)       │
  │  9.  Full Recommendation Report    (for a user)     │
  │  10. Category Report               (all categories) │
  │  11. Similarity Matrix Report      (for a product)  │
  │  0.  Exit                                           │
  └─────────────────────────────────────────────────────┘
""")

def pick_user(engine):
    print("\n  Available Users:")
    for uid, u in engine.users.items():
        print(f"    {uid} — {u.name}")
    return input("  Enter User ID: ").strip()

def pick_product(engine):
    print("\n  Available Products (first 10):")
    for i, (pid, p) in enumerate(engine.products.items()):
        if i >= 10:
            print("    ...")
            break
        print(f"    {pid} — {p.name}")
    return input("  Enter Product ID: ").strip()


# ─────────────────────────────────────────────────────────
#  Menu Handlers
# ─────────────────────────────────────────────────────────

def show_all_products(engine):
    print("\n  {'ID':<8} {'Name':<40} {'Category':<18} {'Price':>10}  Rating")
    print("  " + "-" * 85)
    for p in engine.products.values():
        print(f"  {p.product_id:<8} {p.name:<40} {p.category:<18} ₹{p.price:>8.0f}  ⭐{p.rating}")


def show_all_users(engine):
    for uid, u in engine.users.items():
        print(f"\n  👤 {u.name} ({uid})")
        print(f"     Purchased : {u.purchase_history}")
        print(f"     Cart      : {u.cart_items}")
        print(f"     Searches  : {u.search_history}")


def show_personalised(engine):
    uid = pick_user(engine)
    recs = engine.personalised_recommendations(uid, top_n=8)
    if not recs:
        print("  No recommendations found."); return
    print(f"\n  🎯 Personalised Recommendations for {uid}:")
    print("  " + "-" * 60)
    for rank, (p, score) in enumerate(recs, 1):
        print(f"  #{rank:<3} [{score:>7.2f}]  {p.name:<40}  ₹{p.price:.0f}")


def show_search_based(engine):
    uid = pick_user(engine)
    recs = engine.search_based_recommendations(uid, top_n=5)
    if not recs:
        print("  No search-based recommendations."); return
    u = engine.users[uid]
    print(f"\n  🔍 Based on searches: {u.search_history}")
    for rank, (p, score) in enumerate(recs, 1):
        print(f"  #{rank}  [score={score}]  {p.name}")


def show_collaborative(engine):
    uid = pick_user(engine)
    recs = engine.collaborative_recommendations(uid, top_n=5)
    if not recs:
        print("  Not enough data."); return
    print(f"\n  🤝 Customers Also Bought (for {uid}):")
    for rank, (p, count) in enumerate(recs, 1):
        print(f"  #{rank}  [co-purchase×{count}]  {p.name}")


def show_similar(engine):
    pid = pick_product(engine)
    recs = engine.similar_products_by_tags(pid, top_n=5)
    if not recs:
        print("  No similar products found."); return
    source = engine.products.get(pid)
    print(f"\n  🔗 Similar to: {source.name}  Tags: {source.tags}")
    print("  " + "-" * 50)
    for rank, (p, sim) in enumerate(recs, 1):
        bar = "█" * int(sim * 20)
        print(f"  #{rank}  Jaccard={sim}  {bar}  {p.name}")


def show_top_rated_category(engine):
    cats = sorted(set(p.category for p in engine.products.values()))
    print("\n  Categories:", ", ".join(cats))
    cat = input("  Enter category: ").strip()
    top = engine.top_rated_by_category(cat, top_n=5)
    if not top:
        print("  Category not found."); return
    print(f"\n  🏆 Top Rated in '{cat}':")
    for rank, p in enumerate(top, 1):
        print(f"  #{rank}  ⭐{p.rating}  {p.name:<40} ₹{p.price:.0f}")


def show_cold_start(engine):
    print("\n  ❄️  Cold-Start (New User) Recommendations:")
    recs = engine.cold_start_recommendations(top_n=8)
    for rank, (p, score) in enumerate(recs, 1):
        print(f"  #{rank:<3} [wilson={score}]  {p.name:<40} ₹{p.price:.0f}  ⭐{p.rating}")


# ─────────────────────────────────────────────────────────
#  Main
# ─────────────────────────────────────────────────────────

def main():
    banner()

    # ── Bootstrap engine ────────────────────────────────
    print("  Loading engine...\n")
    engine = RecommendationEngine()
    create_product_catalog(engine)
    create_users(engine)
    engine.build_co_purchase_index()
    print("\n  ✅ Engine ready! Co-purchase index built.\n")

    # ── CLI loop ─────────────────────────────────────────
    while True:
        print_menu()
        choice = input("  Choose option: ").strip()

        if   choice == "1":  show_all_products(engine)
        elif choice == "2":  show_all_users(engine)
        elif choice == "3":  show_personalised(engine)
        elif choice == "4":  show_search_based(engine)
        elif choice == "5":  show_collaborative(engine)
        elif choice == "6":  show_similar(engine)
        elif choice == "7":  show_top_rated_category(engine)
        elif choice == "8":  show_cold_start(engine)
        elif choice == "9":
            uid = pick_user(engine)
            generate_user_report(engine, uid)
        elif choice == "10": generate_category_report(engine)
        elif choice == "11":
            pid = pick_product(engine)
            generate_similarity_matrix_report(engine, pid)
        elif choice == "0":
            print("\n  👋 Goodbye!\n")
            break
        else:
            print("  ❌ Invalid option. Please try again.")


if __name__ == "__main__":
    main()

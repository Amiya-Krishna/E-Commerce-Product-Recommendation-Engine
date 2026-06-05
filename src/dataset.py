"""
========================================================
  E-Commerce Product Recommendation Engine
  File: src/dataset.py
  Description: Creates sample product and user datasets
               that simulate a real e-commerce platform.
========================================================
"""

from src.recommendation_engine import Product, User, RecommendationEngine


# ─────────────────────────────────────────────────────────
#  Product Dataset  (30 products across 6 categories)
# ─────────────────────────────────────────────────────────

PRODUCTS_DATA = [
    # Electronics
    ("P001", "Samsung Galaxy S24",         "Electronics",   79999, ["smartphone","android","samsung","5g","camera"],        4.5, 2340),
    ("P002", "Apple iPhone 15",            "Electronics",   89999, ["smartphone","ios","apple","5g","camera"],               4.7, 5120),
    ("P003", "Sony WH-1000XM5 Headphones", "Electronics",   29999, ["headphones","noise-cancelling","sony","wireless"],      4.6, 1890),
    ("P004", "Dell Inspiron 15 Laptop",    "Electronics",   55000, ["laptop","dell","windows","student","portable"],         4.2, 980),
    ("P005", "Apple MacBook Air M2",       "Electronics",  114900, ["laptop","apple","macos","student","portable","m2"],     4.8, 3210),
    ("P006", "JBL Charge 5 Speaker",       "Electronics",   14999, ["speaker","bluetooth","jbl","portable","waterproof"],    4.4, 760),
    ("P007", "Logitech MX Master 3 Mouse", "Electronics",    7999, ["mouse","wireless","logitech","ergonomic","office"],     4.5, 450),

    # Fashion
    ("P008", "Nike Air Max 270",           "Fashion",       12995, ["shoes","nike","running","sportswear","men"],            4.3, 1540),
    ("P009", "Levi's 511 Slim Jeans",      "Fashion",        3999, ["jeans","levis","men","casual","denim"],                4.4,  890),
    ("P010", "Zara Floral Dress",          "Fashion",        4995, ["dress","zara","women","floral","casual"],              4.1,  330),
    ("P011", "Adidas Ultraboost 22",       "Fashion",       16999, ["shoes","adidas","running","sportswear","men","women"], 4.5, 2100),
    ("P012", "H&M Oversized Hoodie",       "Fashion",        1999, ["hoodie","hm","women","casual","winter"],               4.0,  210),
    ("P013", "Ray-Ban Aviator Sunglasses", "Fashion",        9500, ["sunglasses","rayban","men","women","uv-protection"],   4.6,  780),

    # Home & Kitchen
    ("P014", "Instant Pot Duo 7-in-1",    "Home & Kitchen", 8999, ["cooker","instant-pot","kitchen","pressure-cooker"],    4.7, 4500),
    ("P015", "Dyson V11 Vacuum",          "Home & Kitchen",43999, ["vacuum","dyson","cordless","home","cleaning"],          4.6, 1200),
    ("P016", "Prestige Iron",             "Home & Kitchen", 1899, ["iron","prestige","clothes","home"],                    4.2,  560),
    ("P017", "Milton Water Bottle 1L",    "Home & Kitchen",  699, ["bottle","water","milton","kitchen","sports"],          4.3,  890),
    ("P018", "Philips Air Fryer",         "Home & Kitchen", 7499, ["fryer","air-fryer","philips","kitchen","healthy"],     4.5, 2100),

    # Books
    ("P019", "Clean Code by R.C. Martin", "Books",          2199, ["book","programming","coding","software","clean-code"], 4.7, 6780),
    ("P020", "Atomic Habits",             "Books",           999, ["book","habits","self-help","productivity"],            4.8, 9870),
    ("P021", "DSAL by CLRS",             "Books",          2799, ["book","dsa","algorithms","programming","college"],     4.6, 3400),
    ("P022", "The Psychology of Money",   "Books",           799, ["book","finance","money","self-help"],                  4.7, 8900),
    ("P023", "Harry Potter Box Set",      "Books",          2499, ["book","fiction","fantasy","harry-potter"],             4.9, 12000),

    # Sports & Fitness
    ("P024", "Decathlon Yoga Mat",        "Sports",         1499, ["yoga","mat","fitness","decathlon","exercise"],         4.4, 2300),
    ("P025", "Whey Protein 1kg",          "Sports",         1999, ["protein","supplement","fitness","gym","whey"],         4.3, 1800),
    ("P026", "Resistance Bands Set",      "Sports",          799, ["bands","resistance","fitness","home-workout"],         4.2,  970),
    ("P027", "Boldfit Dumbbell 5kg pair", "Sports",         1299, ["dumbbell","weights","gym","fitness","strength"],       4.3,  540),

    # Beauty & Personal Care
    ("P028", "Mamaearth Vitamin C Serum", "Beauty",          699, ["serum","vitamin-c","skincare","mamaearth","women"],    4.3, 4500),
    ("P029", "Gillette Fusion Razor",     "Beauty",          499, ["razor","gillette","men","grooming","shaving"],         4.4, 3200),
    ("P030", "Lakme Eyeshadow Palette",   "Beauty",          599, ["eyeshadow","makeup","lakme","women","cosmetics"],      4.1,  980),
]


def create_product_catalog(engine: RecommendationEngine):
    """Load all products into the engine's product HashMap."""
    for pid, name, cat, price, tags, rating, reviews in PRODUCTS_DATA:
        p = Product(pid, name, cat, price, tags, rating, reviews)
        engine.add_product(p)
    print(f"  ✅ Loaded {len(PRODUCTS_DATA)} products into catalog.")


# ─────────────────────────────────────────────────────────
#  User Dataset  (5 users with varied interaction histories)
# ─────────────────────────────────────────────────────────

def create_users(engine: RecommendationEngine):
    """Create sample users with purchase/search/cart/rating history."""

    # ── User 1: Tech enthusiast student ─────────────────
    u1 = User("U001", "Arjun Sharma")
    u1.add_purchase("P001")     # bought Galaxy S24
    u1.add_purchase("P004")     # bought Dell Laptop
    u1.add_purchase("P021")     # bought DSA book
    u1.add_to_cart("P005")      # MacBook in cart
    u1.add_to_cart("P007")      # Logitech mouse in cart
    u1.add_search("laptop")
    u1.add_search("coding")
    u1.add_search("headphones")
    u1.add_search("apple")
    u1.rate_product("P001", 4.5)
    u1.rate_product("P004", 4.0)

    # ── User 2: Fitness & sports person ─────────────────
    u2 = User("U002", "Priya Verma")
    u2.add_purchase("P024")     # yoga mat
    u2.add_purchase("P025")     # whey protein
    u2.add_purchase("P011")     # Adidas shoes
    u2.add_to_cart("P026")      # resistance bands
    u2.add_to_cart("P027")      # dumbbells
    u2.add_search("fitness")
    u2.add_search("gym")
    u2.add_search("yoga")
    u2.add_search("running")
    u2.rate_product("P024", 5.0)
    u2.rate_product("P025", 4.0)

    # ── User 3: Book lover & self-improvement ────────────
    u3 = User("U003", "Rahul Gupta")
    u3.add_purchase("P019")     # Clean Code
    u3.add_purchase("P020")     # Atomic Habits
    u3.add_purchase("P022")     # Psychology of Money
    u3.add_to_cart("P023")      # Harry Potter
    u3.add_search("book")
    u3.add_search("programming")
    u3.add_search("self-help")
    u3.add_search("productivity")
    u3.rate_product("P019", 5.0)
    u3.rate_product("P020", 4.5)
    u3.rate_product("P022", 4.0)

    # ── User 4: Fashion shopper ──────────────────────────
    u4 = User("U004", "Sneha Patel")
    u4.add_purchase("P008")     # Nike shoes
    u4.add_purchase("P010")     # Zara dress
    u4.add_purchase("P013")     # Ray-Ban sunglasses
    u4.add_to_cart("P012")      # hoodie
    u4.add_search("shoes")
    u4.add_search("women")
    u4.add_search("casual")
    u4.add_search("skincare")
    u4.rate_product("P008", 4.0)
    u4.rate_product("P013", 5.0)

    # ── User 5: Home & kitchen enthusiast ───────────────
    u5 = User("U005", "Deepak Nair")
    u5.add_purchase("P014")     # Instant Pot
    u5.add_purchase("P018")     # Air Fryer
    u5.add_to_cart("P015")      # Dyson Vacuum
    u5.add_to_cart("P017")      # Milton bottle
    u5.add_search("kitchen")
    u5.add_search("cooking")
    u5.add_search("home")
    u5.rate_product("P014", 5.0)
    u5.rate_product("P018", 4.5)

    for u in [u1, u2, u3, u4, u5]:
        engine.add_user(u)

    print(f"  ✅ Created {5} users with interaction histories.")
    return [u1, u2, u3, u4, u5]

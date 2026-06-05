"""
========================================================
  E-Commerce Product Recommendation Engine
  File: src/recommendation_engine.py
  Author: Your Name
  Description: Core recommendation logic using HashMaps,
               Priority Queues, Cosine Similarity, and Sorting
========================================================
"""

import heapq
import math
from collections import defaultdict


# ─────────────────────────────────────────────────────────
#  Product Class
# ─────────────────────────────────────────────────────────
class Product:
    """Represents a single product in the e-commerce catalog."""

    def __init__(self, product_id, name, category, price, tags, rating=0.0, review_count=0):
        self.product_id    = product_id      # Unique ID  (string)
        self.name          = name            # Product name
        self.category      = category        # Category string
        self.price         = price           # float
        self.tags          = set(tags)       # set of keyword tags → fast intersection
        self.rating        = rating          # avg user rating  (0–5)
        self.review_count  = review_count    # number of reviews

    def __repr__(self):
        return (f"Product({self.product_id} | {self.name} | "
                f"{self.category} | ₹{self.price:.0f} | ⭐{self.rating})")


# ─────────────────────────────────────────────────────────
#  User Class
# ─────────────────────────────────────────────────────────
class User:
    """Represents a registered user with interaction history."""

    def __init__(self, user_id, name):
        self.user_id          = user_id
        self.name             = name
        self.purchase_history = []   # list of product_ids already bought
        self.search_history   = []   # list of search keyword strings
        self.cart_items       = []   # list of product_ids currently in cart
        self.ratings          = {}   # {product_id: rating_given_by_user}

    def add_purchase(self, product_id):
        if product_id not in self.purchase_history:
            self.purchase_history.append(product_id)

    def add_to_cart(self, product_id):
        if product_id not in self.cart_items:
            self.cart_items.append(product_id)

    def add_search(self, keyword):
        self.search_history.append(keyword.lower())

    def rate_product(self, product_id, score):
        self.ratings[product_id] = score

    def __repr__(self):
        return f"User({self.user_id} | {self.name})"


# ─────────────────────────────────────────────────────────
#  Similarity Utilities
# ─────────────────────────────────────────────────────────

def jaccard_similarity(set_a, set_b):
    """
    Jaccard Similarity = |A ∩ B| / |A ∪ B|
    Measures tag overlap between two products.
    Range: 0.0 (no overlap) → 1.0 (identical)
    """
    if not set_a or not set_b:
        return 0.0
    intersection = len(set_a & set_b)
    union        = len(set_a | set_b)
    return intersection / union


def cosine_similarity(vec_a, vec_b):
    """
    Cosine Similarity for feature vectors.
    Used when products are represented as numeric feature arrays.
    """
    dot   = sum(a * b for a, b in zip(vec_a, vec_b))
    mag_a = math.sqrt(sum(a ** 2 for a in vec_a))
    mag_b = math.sqrt(sum(b ** 2 for b in vec_b))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return dot / (mag_a * mag_b)


def product_to_vector(product, all_categories, all_tags_list):
    """
    Convert a Product into a numeric feature vector:
    [price_normalised, rating, category_one_hot..., tag_one_hot...]
    Used for cosine similarity computation.
    """
    # Normalise price to 0-1 (assume max price 100_000)
    price_norm = product.price / 100_000

    # One-hot encode category
    cat_vec = [1 if c == product.category else 0 for c in all_categories]

    # One-hot encode tags
    tag_vec = [1 if t in product.tags else 0 for t in all_tags_list]

    return [price_norm, product.rating / 5.0] + cat_vec + tag_vec


# ─────────────────────────────────────────────────────────
#  Recommendation Engine
# ─────────────────────────────────────────────────────────

class RecommendationEngine:
    """
    Core recommendation engine.
    
    Data Structures used:
      • dict (HashMap)     – O(1) product/user lookup
      • set                – O(1) tag intersection for Jaccard
      • heapq (min-heap)   – O(log k) top-N selection
      • defaultdict        – co-purchase frequency map
    """

    def __init__(self):
        # HashMaps for O(1) lookup
        self.products   = {}   # {product_id: Product}
        self.users      = {}   # {user_id:    User}

        # Co-purchase frequency map  {(p1,p2): count}
        self.co_purchase_map = defaultdict(int)

    # ── Registration ────────────────────────────────────
    def add_product(self, product: Product):
        self.products[product.product_id] = product

    def add_user(self, user: User):
        self.users[user.user_id] = user

    # ── Co-purchase index builder ────────────────────────
    def build_co_purchase_index(self):
        """
        For every user who bought multiple products, increment
        the co-purchase counter for every (pA, pB) pair.
        Algorithm: O(U × H²) where U=users, H=avg history length
        """
        for user in self.users.values():
            hist = user.purchase_history
            for i in range(len(hist)):
                for j in range(i + 1, len(hist)):
                    pair = tuple(sorted([hist[i], hist[j]]))
                    self.co_purchase_map[pair] += 1

    # ── 1. Content-Based (tag Jaccard) ──────────────────
    def similar_products_by_tags(self, product_id, top_n=5):
        """
        Find the top-N most tag-similar products using Jaccard similarity.
        Uses a min-heap of size N for efficient top-N extraction.
        Time: O(P log N)  Space: O(N)
        """
        if product_id not in self.products:
            return []

        source = self.products[product_id]
        heap   = []   # min-heap: (score, product_id)

        for pid, product in self.products.items():
            if pid == product_id:
                continue
            score = jaccard_similarity(source.tags, product.tags)
            if score == 0:
                continue
            # Push to min-heap; if heap exceeds top_n pop smallest
            heapq.heappush(heap, (score, pid))
            if len(heap) > top_n:
                heapq.heappop(heap)

        # Sort descending to return best-first
        results = sorted(heap, key=lambda x: -x[0])
        return [(self.products[pid], round(score, 4)) for score, pid in results]

    # ── 2. Collaborative Filtering (co-purchase) ────────
    def collaborative_recommendations(self, user_id, top_n=5):
        """
        "Customers who bought X also bought Y"
        Uses the co-purchase frequency map.
        Time: O(H × P)  where H = purchase history length
        """
        if user_id not in self.users:
            return []

        user      = self.users[user_id]
        purchased = set(user.purchase_history + user.cart_items)
        scores    = defaultdict(float)

        for pid in purchased:
            for (p1, p2), count in self.co_purchase_map.items():
                if p1 == pid and p2 not in purchased:
                    scores[p2] += count
                elif p2 == pid and p1 not in purchased:
                    scores[p1] += count

        # Use min-heap for top_n selection
        heap = []
        for pid, score in scores.items():
            heapq.heappush(heap, (score, pid))
            if len(heap) > top_n:
                heapq.heappop(heap)

        results = sorted(heap, key=lambda x: -x[0])
        return [(self.products[pid], int(score))
                for score, pid in results if pid in self.products]

    # ── 3. Search-History Based ──────────────────────────
    def search_based_recommendations(self, user_id, top_n=5):
        """
        Score each product by how many of the user's search keywords
        appear in its name or tags.
        Time: O(K × P)  K = unique search keywords
        """
        if user_id not in self.users:
            return []

        user     = self.users[user_id]
        keywords = set(user.search_history)
        if not keywords:
            return []

        purchased = set(user.purchase_history)
        scores    = {}

        for pid, product in self.products.items():
            if pid in purchased:
                continue
            # Count keyword hits in name + tags
            name_tokens = set(product.name.lower().split())
            hits        = sum(1 for kw in keywords
                              if kw in product.tags or kw in name_tokens)
            if hits > 0:
                # Boost by product rating
                scores[pid] = hits + product.rating * 0.2

        # Min-heap top-N
        heap = []
        for pid, score in scores.items():
            heapq.heappush(heap, (score, pid))
            if len(heap) > top_n:
                heapq.heappop(heap)

        results = sorted(heap, key=lambda x: -x[0])
        return [(self.products[pid], round(score, 2))
                for score, pid in results]

    # ── 4. Category-wise Top Rated ───────────────────────
    def top_rated_by_category(self, category, top_n=5):
        """
        Sorting-based: filter by category → sort by (rating, review_count).
        Time: O(P log P)
        """
        cat_products = [p for p in self.products.values()
                        if p.category == category]

        # Sort by rating desc, then review_count desc
        cat_products.sort(key=lambda p: (-p.rating, -p.review_count))
        return cat_products[:top_n]

    # ── 5. Personalised Blended Recommendations ─────────
    def personalised_recommendations(self, user_id, top_n=8):
        """
        Blend multiple signals:
          40% search-based  +  35% collaborative  +  25% content (cart)
        Returns de-duplicated, ranked list.
        """
        if user_id not in self.users:
            return []

        user      = self.users[user_id]
        purchased = set(user.purchase_history)
        blend     = defaultdict(float)

        # Signal 1: search-based
        for product, score in self.search_based_recommendations(user_id, top_n=20):
            if product.product_id not in purchased:
                blend[product.product_id] += score * 0.40

        # Signal 2: collaborative filtering
        for product, score in self.collaborative_recommendations(user_id, top_n=20):
            if product.product_id not in purchased:
                blend[product.product_id] += score * 0.35

        # Signal 3: content similarity from cart items
        for cart_pid in user.cart_items:
            for product, sim in self.similar_products_by_tags(cart_pid, top_n=10):
                if product.product_id not in purchased:
                    blend[product.product_id] += sim * 100 * 0.25

        # Boost by product rating
        for pid in list(blend.keys()):
            if pid in self.products:
                blend[pid] += self.products[pid].rating * 0.5

        # Sort and return top_n
        sorted_items = sorted(blend.items(), key=lambda x: -x[1])
        return [(self.products[pid], round(score, 2))
                for pid, score in sorted_items[:top_n]
                if pid in self.products]

    # ── 6. Cold-Start: New User ──────────────────────────
    def cold_start_recommendations(self, top_n=8):
        """
        For brand new users with no history:
        Return globally top-rated products (sorted by rating × log(reviews)).
        Wilson score approximation: rating × log(1 + review_count)
        """
        scored = []
        for product in self.products.values():
            wilson = product.rating * math.log(1 + product.review_count)
            scored.append((wilson, product))

        scored.sort(key=lambda x: -x[0])
        return [(p, round(s, 2)) for s, p in scored[:top_n]]

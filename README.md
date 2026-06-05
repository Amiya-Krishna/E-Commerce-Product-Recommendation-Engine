# 🛒 E-Commerce Product Recommendation Engine

> A complete, industry-inspired recommendation system built with core DSA concepts — HashMaps, Priority Queues (Heaps), Jaccard Similarity, and Sorting — all in pure Python.

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python)
![DSA](https://img.shields.io/badge/DSA-HashMap%20%7C%20Heap%20%7C%20Graph-green)
![License](https://img.shields.io/badge/License-MIT-orange)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

---

## 📌 Problem Statement

Online platforms like Amazon, Flipkart, and Netflix serve millions of users and thousands of products. Manually curating what to show each user is impossible. A recommendation engine solves this by:

- Learning user preferences from purchase, search, and cart history
- Finding product similarities automatically
- Ranking and surfacing the most relevant products for each user

This project builds exactly that — from scratch, using fundamental data structures.

---

## 🧠 DSA Concepts Used

| Concept | Where Used | Why |
|---|---|---|
| **HashMap / dict** | Product & User storage | O(1) lookup by ID |
| **Set** | Product tags | O(1) tag intersection for Jaccard |
| **Min-Heap (heapq)** | Top-N selection | O(P log N) instead of O(P log P) sort |
| **defaultdict** | Co-purchase frequency map | Clean counter with no key errors |
| **Sorting** | Category ranking | Sort by rating × review_count |
| **Cosine Similarity** | Feature-vector similarity | Captures multi-dimensional product likeness |
| **Jaccard Similarity** | Tag-based similarity | Fast overlap measure for sparse sets |

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                        INPUT LAYER                           │
│   product_list  │  user_history  │  search_log  │  ratings  │
└────────────────────────────┬─────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────┐
│                    DATA STORAGE  (HashMap)                   │
│   products: {pid → Product}    users: {uid → User}          │
│   co_purchase_map: {(p1,p2) → count}                        │
└────────────────────────────┬─────────────────────────────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
     ┌─────────────┐ ┌─────────────┐ ┌──────────────┐
     │  Content-   │ │Collaborative│ │ Search-Based │
     │  Based      │ │ Filtering   │ │              │
     │ (Jaccard    │ │(Co-purchase │ │ (keyword     │
     │  Similarity)│ │  frequency) │ │  matching)   │
     └──────┬──────┘ └──────┬──────┘ └──────┬───────┘
            │               │               │
            └───────────────┼───────────────┘
                            ▼
              ┌─────────────────────────┐
              │   BLENDING + RANKING    │
              │  weighted score merge   │
              │  + min-heap top-N       │
              └────────────┬────────────┘
                           ▼
              ┌─────────────────────────┐
              │        OUTPUT           │
              │  Top-N personalised     │
              │  recommendations        │
              └─────────────────────────┘
```

---

## ✨ Features

- ✅ **Content-Based Filtering** — Jaccard similarity on product tags
- ✅ **Collaborative Filtering** — Co-purchase frequency analysis
- ✅ **Search-History Based** — Keyword-to-tag matching
- ✅ **Category-wise Top Rated** — Sorting by Wilson score
- ✅ **Personalised Blended Engine** — Weighted mix of all signals
- ✅ **Cold-Start Handling** — Wilson score for new users
- ✅ **Interactive CLI Menu** — 11 options to explore all features
- ✅ **Automatic Report Generation** — Saved to `outputs/` folder
- ✅ **30 Products × 5 Users** simulation dataset

---

## 📁 Folder Structure

```
E-Commerce-Product-Recommendation-Engine/
│
├── data/                    # (reserved for external datasets)
├── src/
│   ├── __init__.py
│   ├── recommendation_engine.py   # Core: Product, User, Engine
│   ├── dataset.py                 # Sample data (30 products, 5 users)
│   └── report_generator.py        # Report generation utilities
│
├── outputs/                 # Auto-generated recommendation reports
│   ├── U001_report.txt
│   ├── category_report.txt
│   └── similarity_P001.txt
│
├── images/                  # Screenshots for GitHub proof
├── docs/                    # Architecture diagrams, notes
├── main.py                  # CLI entry point
├── requirements.txt         # No external libraries needed!
├── .gitignore
└── README.md
```

---

## ⚙️ Installation & Running

### Prerequisites
- Python 3.8 or higher
- No external libraries required (pure standard library)

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/E-Commerce-Product-Recommendation-Engine.git
cd E-Commerce-Product-Recommendation-Engine

# 2. (Optional) Create virtual environment
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows

# 3. Run the project
python main.py

# 4. Install library
pip install streamlit

# 5. Run on localhost
streamlit run app.py
```
---

## 🖥️ Sample Terminal Output

```
╔══════════════════════════════════════════════════════════╗
║     🛒  E-Commerce Product Recommendation Engine  🛒    ║
║         Built with DSA: HashMap · Heap · Jaccard        ║
╚══════════════════════════════════════════════════════════╝

  Loading engine...
  ✅ Loaded 30 products into catalog.
  ✅ Created 5 users with interaction histories.
  ✅ Engine ready! Co-purchase index built.

  🎯 Personalised Recommendations for U001 (Arjun Sharma):
  ──────────────────────────────────────────────────────
  #1   [  6.19]  Sony WH-1000XM5 Headphones         ₹29999
  #2   [  5.63]  Apple iPhone 15                    ₹89999
  #3   [  4.70]  JBL Charge 5 Speaker               ₹14999
  #4   [  3.58]  Apple MacBook Air M2               ₹114900
  #5   [  3.13]  Clean Code by R.C. Martin          ₹2199
```

---

## 📊 Algorithm Explanation

### 1. Jaccard Similarity (Tag-Based)
```
Similarity(A, B) = |Tags_A ∩ Tags_B| / |Tags_A ∪ Tags_B|
```
Example: iPhone (smartphone, ios, apple, 5g, camera) vs Samsung (smartphone, android, samsung, 5g, camera)  
Intersection = {smartphone, 5g, camera} = 3  
Union = {smartphone, ios, apple, android, samsung, 5g, camera} = 7  
**Jaccard = 3/7 = 0.429**

### 2. Min-Heap for Top-N Selection
Instead of sorting all P products (O(P log P)), we maintain a min-heap of size N:
- Push each scored product: O(log N)
- Total: O(P log N) — much faster when N << P

### 3. Blended Personalisation
```
final_score = 0.40 × search_score
            + 0.35 × collaborative_score  
            + 0.25 × content_similarity_score
            + 0.50 × product_rating
```

### 4. Cold-Start (Wilson Score Approximation)
```
wilson_score = rating × log(1 + review_count)
```
Balances high ratings with popularity for new users with no history.

---

## 📈 Learning Outcomes

After completing this project, you will understand:

1. How to design a multi-signal recommendation system from scratch
2. How HashMap enables O(1) lookups at scale
3. How min-heap efficiently finds top-N without full sorting
4. How set operations enable fast similarity computation
5. How collaborative filtering works using co-purchase frequency
6. How to combine multiple weak signals into a strong recommendation
7. How to handle the cold-start problem for new users

---

## 🎓 Interview Topics Covered

- HashMap / Dictionary design patterns
- Heap / Priority Queue (heapq in Python)
- Jaccard and Cosine similarity formulas
- Collaborative vs Content-Based filtering
- Cold-start problem in recommendations
- Time & Space complexity analysis
- System design: recommendation at scale

---

## 📸 Screenshots

### 🟢 Project Folder

![Project Folder](images/01_project_folder.png)

### 🟢 Product Catalog

![Product Catalog](images/02_product_catalog.png)

### 🟢 User Profile

![User Profile](images/03_user_profiles.png)

### 🟢 Personalised Recs

![Personalised Recs](images/04_personalised_recs.png)

### 🟢 Similar Products

![Similar Products](images/05_similar_products.png)

### 🟢 Category Report

![Category Report](images/06_category_report.png)

### 🟢 Full Report

![Full Report](images/07_full_report.png)

### 🟢 Cold Start

![Cold Start](images/08_cold_start.png)

---

## 👨‍💼 Author

**Amiya Krishna Chaurasiya**  

B.Tech CSE Student

Aspiring Data Scientist and AI/ML Engineer

- 🔗 [GitHub](https://github.com/Amiya-Krishna)
- 💼 [LinkedIn](https://www.linkedin.com/in/amiya-krishna)
- 🌐 [Portfolio](https://yourportfolio.com)
- ✉️ [Email](amiyakrishna04@gmail.com)

---

## 🤝 Contributing

Feel free to fork this project and extend it:
- Add more users / products to `src/dataset.py`
- Implement matrix factorisation (SVD)
- Add a Flask/FastAPI web API layer
- Add a SQLite database backend

---

## 📄 License

This project is licensed under the **MIT License** – see the [LICENSE](LICENSE) file for details.

### MIT License Summary
You are free to:
- ✅ Use this project for personal and commercial purposes
- ✅ Modify and distribute the code
- ✅ Include the code in proprietary applications

**With the condition that you include the license and copyright notice.**

---

*Built as a DSA course project demonstrating real-world application of fundamental data structures.*

<div align="center">

**Made with ❤️ by [Amiya Krishna Chaurasiya]**

[⬆ Back to top](#E-Commerce-Product-Recommendation-Engine)

</div>

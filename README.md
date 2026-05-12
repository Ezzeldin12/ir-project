# Neural News — News Article Search Engine

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-red)
![TF--IDF](https://img.shields.io/badge/Model-TF--IDF%20%2B%20Cosine%20Similarity-green)
![NLTK](https://img.shields.io/badge/NLP-NLTK%20%7C%20Porter%20Stemmer-yellow)

A full-featured Information Retrieval system that indexes news articles and lets you search them using TF-IDF ranking and Cosine Similarity — wrapped in a custom dark-themed Streamlit UI with CSS animations.

---

## Project Overview

| Item | Detail |
|------|--------|
| **Goal** | Build a ranked search engine for news articles |
| **Dataset** | Wikipedia API — ~300 articles across 10 news topics |
| **Retrieval Model** | TF-IDF + Cosine Similarity |
| **Interface** | Streamlit web app with custom HTML/CSS |
| **Evaluation** | Precision@5, Precision@10, MRR, MAP |

### Topics Covered

| # | Topic | # | Topic |
|---|-------|---|-------|
| 1 | Politics | 6 | Climate Change |
| 2 | Technology | 7 | Artificial Intelligence |
| 3 | Science | 8 | Space Exploration |
| 4 | Sports | 9 | Public Health |
| 5 | Economics | 10 | Cybersecurity |

---

## File Structure

```
ir project/
├── app.py                ← Streamlit UI (custom CSS, HTML cards, tabs)
├── search_engine.py      ← Backend: preprocessing, index, search, evaluation
├── requirements.txt      ← Python dependencies
├── articles.pkl          ← Auto-generated on first run (cached articles)
└── index.pkl             ← Auto-generated on first run (cached index)
```

---

## How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Launch the app
streamlit run app.py
```

> **First launch:** fetches ~300 Wikipedia articles and builds the index — takes about 1–2 minutes.  
> **Every run after that:** loads directly from `articles.pkl` and `index.pkl` in under 2 seconds.

---

## Technical Approach

### Step 1 — Text Preprocessing
**File:** `search_engine.py` → `preprocess(text)`

Every article and every search query goes through the same pipeline:

```
Raw text
  │
  ▼  lowercase
  │  "Machine Learning is..." → "machine learning is..."
  │
  ▼  tokenise (letters only)
  │  re.findall(r"[a-z]+", text)
  │
  ▼  remove stopwords
  │  NLTK English stopwords ("is", "the", "a", ...)
  │
  ▼  stem (Porter Stemmer)
     "learning" → "learn", "running" → "run"
```

Applying the same pipeline to both documents and queries ensures the vocabulary always matches.

---

### Step 2 — Inverted Index
**File:** `search_engine.py` → `_build_inverted_index()`

A hand-built inverted index that stores, for every unique term, the list of documents that contain it along with frequency information:

```python
inverted_index[term] = {
    "df": 12,                    # document frequency — how many docs contain this term
    "postings": {
        0: { "tf": 0.04, "raw": 8 },   # doc 0: TF and raw count
        7: { "tf": 0.02, "raw": 3 },   # doc 7: TF and raw count
        ...
    }
}
```

- **TF (Term Frequency)** = raw count ÷ total tokens in that document
- **DF (Document Frequency)** = number of documents containing the term
- The index is saved to `index.pkl` so it does not need to be rebuilt on every restart

---

### Step 3 — TF-IDF + Cosine Similarity
**File:** `search_engine.py` → `_build_tfidf()` and `search()`

Ranking is done with a TF-IDF matrix (scikit-learn) and Cosine Similarity:

```
TF-IDF weight(t, d) = TF(t,d) × log( N / DF(t) )
```

Where `N` is the total number of documents. Terms that appear in many documents (low DF) get a lower weight — this naturally down-weights common words.

**At search time:**

```
1. Preprocess the query → stemmed token string
2. Transform query using the fitted TfidfVectorizer → query vector
3. Compute cosine_similarity(query_vector, tfidf_matrix)
4. Return top-k articles sorted by score (descending)
```

Configuration: `TfidfVectorizer(min_df=2, max_df=0.95, sublinear_tf=True)`  
- `min_df=2` — ignore terms that appear in only 1 document (noise)  
- `max_df=0.95` — ignore terms that appear in 95%+ of documents (too common)  
- `sublinear_tf=True` — use `1 + log(tf)` instead of raw `tf` to compress the scale

---

### Step 4 — Streamlit UI
**File:** `app.py`

The interface is built with Streamlit enhanced by injected CSS. All standard Streamlit chrome is hidden and replaced with a custom dark "Neural News" theme.

**UI Components:**

| Component | Description |
|-----------|-------------|
| Animated title | Gradient text with rotating hue (`@keyframes gradient-shift`) |
| Search box | Pill-shaped input with neon cyan glow on focus |
| Results slider | Choose top 5 / 10 / 20 results |
| Stats bar | Shows result count and query time in milliseconds |
| Result cards | Glassmorphism cards with fade-in animation, hover lift effect |
| Relevance bar | Animated progress bar per result (cubic-bezier transition) |
| Topic badge | Colour-coded pill label per topic |
| Highlighted snippet | Query words wrapped in a cyan highlight chip |
| Full article | Expandable section below each card |
| Evaluation tab | Metric tiles + per-query table + methodology explanation |

---

## Evaluation

### Metrics
Since no human-labelled relevance judgements exist, the system uses **pseudo-relevance evaluation**:

1. For each topic, compute the centroid of all article TF-IDF vectors
2. Pick the **top-3 TF-IDF terms** of the centroid as a synthetic query
3. Run the search and treat articles with the **same topic tag** as relevant

| Metric | Definition |
|--------|-----------|
| **Precision@5** | Fraction of the top-5 results that are relevant |
| **Precision@10** | Fraction of the top-10 results that are relevant |
| **MRR** | Mean Reciprocal Rank — how high the first relevant result appears |
| **MAP** | Mean Average Precision — average precision across all rank positions |

The Evaluation tab in the app shows both aggregate scores and a per-topic breakdown table.

---

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `streamlit` | ≥ 1.32 | Web UI framework |
| `wikipedia-api` | ≥ 0.6 | Fetch Wikipedia articles |
| `nltk` | ≥ 3.8 | Stopwords, Porter Stemmer |
| `scikit-learn` | ≥ 1.4 | TfidfVectorizer, cosine_similarity |
| `numpy` | ≥ 1.26 | Array operations for ranking |

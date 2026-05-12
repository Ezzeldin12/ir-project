import re
import os
import time
import pickle
from datetime import datetime, timedelta
from collections import defaultdict

import nltk
import numpy as np
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

nltk.download("stopwords", quiet=True)
nltk.download("punkt", quiet=True)

TOPICS = [
    "Politics",
    "Technology",
    "Science",
    "Sports",
    "Economics",
    "Climate change",
    "Artificial intelligence",
    "Space exploration",
    "Public health",
    "Cybersecurity",
]
MAX_PER_TOPIC = 30
INDEX_FILE = "index.pkl"
ARTICLES_FILE = "articles.pkl"


class NewsSearchEngine:
    def __init__(self):
        self.stemmer = PorterStemmer()
        self.stop_words = set(stopwords.words("english"))
        self.articles = {}
        self.titles = []
        self.processed_docs = []
        self.inverted_index = {}
        self.vectorizer = None
        self.tfidf_matrix = None
        self._ensure_index()

    # ── Persistence ───────────────────────────────────────────────

    def _ensure_index(self):
        if os.path.exists(INDEX_FILE) and os.path.exists(ARTICLES_FILE):
            self._load_from_disk()
        else:
            self._fetch_articles()
            self._build_index()
            self._save_to_disk()

    def _save_to_disk(self):
        with open(ARTICLES_FILE, "wb") as f:
            pickle.dump((self.articles, self.titles, self.processed_docs), f)
        with open(INDEX_FILE, "wb") as f:
            pickle.dump((self.inverted_index, self.vectorizer, self.tfidf_matrix), f)

    def _load_from_disk(self):
        with open(ARTICLES_FILE, "rb") as f:
            self.articles, self.titles, self.processed_docs = pickle.load(f)
        with open(INDEX_FILE, "rb") as f:
            self.inverted_index, self.vectorizer, self.tfidf_matrix = pickle.load(f)

    # ── Data Acquisition ──────────────────────────────────────────

    def _fetch_articles(self):
        import wikipediaapi
        wiki = wikipediaapi.Wikipedia(
            language="en",
            user_agent="NeuralNews/1.0 (university project)"
        )
        base_date = datetime.today()
        doc_counter = 0

        for topic in TOPICS:
            count = 0
            # Try category members first
            try:
                category = wiki.page(f"Category:{topic}")
                for title, page in category.categorymembers.items():
                    if count >= MAX_PER_TOPIC:
                        break
                    if page.ns != 0:
                        continue
                    try:
                        p = wiki.page(title)
                        if not p.exists() or len(p.text) < 300:
                            continue
                        pub_date = (base_date - timedelta(days=doc_counter * 7)).strftime("%Y-%m-%d")
                        self.articles[title] = {
                            "title": p.title,
                            "text": p.text[:4000],
                            "summary": p.summary[:400],
                            "url": p.fullurl,
                            "topic": topic,
                            "date": pub_date,
                        }
                        doc_counter += 1
                        count += 1
                    except Exception:
                        continue
            except Exception:
                pass

            # Fallback: use the topic page itself
            if count == 0:
                try:
                    p = wiki.page(topic)
                    if p.exists() and len(p.text) > 300:
                        pub_date = (base_date - timedelta(days=doc_counter * 7)).strftime("%Y-%m-%d")
                        self.articles[topic] = {
                            "title": p.title,
                            "text": p.text[:4000],
                            "summary": p.summary[:400],
                            "url": p.fullurl,
                            "topic": topic,
                            "date": pub_date,
                        }
                        doc_counter += 1
                except Exception:
                    pass

        self.titles = list(self.articles.keys())

    # ── Preprocessing ─────────────────────────────────────────────

    def preprocess(self, text: str) -> str:
        text = text.lower()
        tokens = re.findall(r"[a-z]+", text)
        tokens = [t for t in tokens if t not in self.stop_words]
        tokens = [self.stemmer.stem(t) for t in tokens]
        return " ".join(tokens)

    # ── Index Building ────────────────────────────────────────────

    def _build_inverted_index(self):
        inv = defaultdict(lambda: {"df": 0, "postings": {}})
        for doc_id, title in enumerate(self.titles):
            raw = self.articles[title]["text"]
            tokens = re.findall(r"[a-z]+", raw.lower())
            tokens = [t for t in tokens if t not in self.stop_words]
            stemmed = [self.stemmer.stem(t) for t in tokens]
            total = len(stemmed) or 1
            freq = defaultdict(int)
            for t in stemmed:
                freq[t] += 1
            for term, raw_count in freq.items():
                if doc_id not in inv[term]["postings"]:
                    inv[term]["df"] += 1
                inv[term]["postings"][doc_id] = {
                    "tf": raw_count / total,
                    "raw": raw_count,
                }
        self.inverted_index = {k: dict(v) for k, v in inv.items()}

    def _build_tfidf(self):
        self.processed_docs = [
            self.preprocess(self.articles[t]["text"]) for t in self.titles
        ]
        self.vectorizer = TfidfVectorizer(min_df=2, max_df=0.95, sublinear_tf=True)
        self.tfidf_matrix = self.vectorizer.fit_transform(self.processed_docs)

    def _build_index(self):
        self._build_tfidf()
        self._build_inverted_index()

    # ── Snippet Extraction ────────────────────────────────────────

    def _make_snippet(self, text: str, query_words: list, window: int = 300) -> str:
        text_lower = text.lower()
        best_pos = -1
        for word in query_words:
            pos = text_lower.find(word.lower())
            if pos != -1:
                best_pos = pos
                break
        if best_pos == -1:
            return text[:window]
        start = max(0, best_pos - window // 2)
        end = min(len(text), best_pos + window // 2)
        while start > 0 and text[start] != " ":
            start -= 1
        while end < len(text) - 1 and text[end] != " ":
            end += 1
        snippet = text[start:end].strip()
        if start > 0:
            snippet = "..." + snippet
        if end < len(text) - 1:
            snippet = snippet + "..."
        return snippet

    # ── Search ────────────────────────────────────────────────────

    def search(self, query: str, top_k: int = 10) -> dict:
        t0 = time.perf_counter()
        if not query.strip():
            return {"results": [], "total_found": 0, "elapsed_ms": 0.0, "query": query}

        processed_query = self.preprocess(query)
        query_words = re.findall(r"[a-z]+", query.lower())

        query_vec = self.vectorizer.transform([processed_query])
        scores = cosine_similarity(query_vec, self.tfidf_matrix)[0]

        top_idx = np.argsort(scores)[::-1][: top_k * 3]
        results = []
        for idx in top_idx:
            if scores[idx] <= 0:
                break
            title = self.titles[idx]
            art = self.articles[title]
            results.append({
                "title": art["title"],
                "date": art["date"],
                "url": art["url"],
                "topic": art["topic"],
                "score": float(scores[idx]),
                "snippet": self._make_snippet(art["text"], query_words),
                "full_text": art["text"],
            })
            if len(results) >= top_k:
                break

        elapsed_ms = (time.perf_counter() - t0) * 1000
        total_found = int(np.sum(scores > 0))
        return {
            "results": results,
            "total_found": total_found,
            "elapsed_ms": elapsed_ms,
            "query": query,
        }

    # ── Stats ─────────────────────────────────────────────────────

    def get_index_stats(self) -> dict:
        avg_len = 0.0
        if self.processed_docs:
            avg_len = sum(len(d.split()) for d in self.processed_docs) / len(self.processed_docs)
        return {
            "num_docs": len(self.articles),
            "vocab_size": len(self.inverted_index),
            "topics": TOPICS,
            "avg_doc_length_tokens": round(avg_len, 1),
        }

    # ── Evaluation ────────────────────────────────────────────────

    def evaluate(self) -> dict:
        if not self.titles or self.tfidf_matrix is None:
            return {}

        feature_names = self.vectorizer.get_feature_names_out()
        query_details = []

        for topic in TOPICS:
            topic_indices = [
                i for i, t in enumerate(self.titles)
                if self.articles[t]["topic"] == topic
            ]
            if not topic_indices:
                continue

            # Synthetic query from centroid top-3 TF-IDF terms
            centroid = np.asarray(
                self.tfidf_matrix[topic_indices].mean(axis=0)
            ).flatten()
            top_term_idx = np.argsort(centroid)[::-1][:3]
            synthetic_query = " ".join(feature_names[i] for i in top_term_idx)

            result = self.search(synthetic_query, top_k=10)
            results = result["results"]

            relevant = {topic}

            def p_at_k(k):
                top = results[:k]
                if not top:
                    return 0.0
                return sum(1 for r in top if r["topic"] in relevant) / k

            rr = 0.0
            for rank, r in enumerate(results, 1):
                if r["topic"] in relevant:
                    rr = 1.0 / rank
                    break

            hits, ap = 0, 0.0
            for rank, r in enumerate(results, 1):
                if r["topic"] in relevant:
                    hits += 1
                    ap += hits / rank
            ap = ap / max(len(topic_indices), 1)

            query_details.append({
                "Topic": topic,
                "Query": synthetic_query,
                "P@5": round(p_at_k(5), 3),
                "P@10": round(p_at_k(10), 3),
                "RR": round(rr, 3),
                "AP": round(ap, 3),
            })

        if not query_details:
            return {}

        return {
            "precision_at_5": round(sum(d["P@5"] for d in query_details) / len(query_details), 3),
            "precision_at_10": round(sum(d["P@10"] for d in query_details) / len(query_details), 3),
            "mrr": round(sum(d["RR"] for d in query_details) / len(query_details), 3),
            "map": round(sum(d["AP"] for d in query_details) / len(query_details), 3),
            "num_queries": len(query_details),
            "query_details": query_details,
        }

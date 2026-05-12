import re
import html as html_lib

import streamlit as st

st.set_page_config(
    page_title="Neural News",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Topic badge colours ───────────────────────────────────────────────────────
TOPIC_COLORS = {
    "Politics": "#ef4444",
    "Technology": "#3b82f6",
    "Science": "#22c55e",
    "Sports": "#f59e0b",
    "Economics": "#a855f7",
    "Climate change": "#10b981",
    "Artificial intelligence": "#06b6d4",
    "Space exploration": "#8b5cf6",
    "Public health": "#ec4899",
    "Cybersecurity": "#f97316",
}

SAMPLE_QUERIES = [
    "climate change policy",
    "machine learning model",
    "space mission launch",
    "cybersecurity attack",
    "public health pandemic",
    "economic recession",
]

# ── Global CSS ────────────────────────────────────────────────────────────────
CSS = """
<style>
/* ── Variables & Reset ───────────────────────────── */
:root {
  --bg:      #070b14;
  --bg2:     #0d1220;
  --surface: rgba(255,255,255,0.04);
  --border:  rgba(255,255,255,0.08);
  --accent:  #00d4ff;
  --accent2: #7b2fff;
  --text:    #e2e8f0;
  --muted:   #64748b;
  --glow-c:  rgba(0,212,255,0.35);
  --glow-p:  rgba(123,47,255,0.35);
}

html, body,
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
section[data-testid="stSidebar"] {
  background: var(--bg) !important;
  color: var(--text) !important;
  font-family: 'Segoe UI', system-ui, sans-serif;
}

/* hide Streamlit chrome */
#MainMenu, header, footer,
[data-testid="stToolbar"],
.stDeployButton { visibility: hidden !important; }

/* custom scrollbar */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--accent2); border-radius: 3px; }

/* ── Hero / Title ────────────────────────────────── */
@keyframes gradient-shift {
  0%   { background-position: 0%   50%; }
  50%  { background-position: 100% 50%; }
  100% { background-position: 0%   50%; }
}

.nn-hero { text-align: center; padding: 2.5rem 0 1.2rem; }

.nn-title {
  font-size: clamp(2.4rem, 6vw, 4.8rem);
  font-weight: 900;
  letter-spacing: -2px;
  margin: 0;
  line-height: 1;
  background: linear-gradient(270deg, #00d4ff, #7b2fff, #ff2fff, #00d4ff);
  background-size: 400% 400%;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation: gradient-shift 6s ease infinite;
}

.nn-sub {
  color: var(--muted);
  font-size: 0.9rem;
  margin-top: 0.55rem;
  letter-spacing: 0.06em;
}

/* ── Search input ────────────────────────────────── */
.stTextInput > div > div > input {
  background: rgba(0,212,255,0.04) !important;
  border: 1.5px solid rgba(0,212,255,0.28) !important;
  border-radius: 50px !important;
  color: var(--text) !important;
  padding: 14px 28px !important;
  font-size: 1.05rem !important;
  transition: box-shadow 0.4s ease, border-color 0.4s ease !important;
  caret-color: var(--accent);
}
.stTextInput > div > div > input:focus {
  box-shadow: 0 0 0 2px rgba(0,212,255,0.12),
              0 0 40px rgba(0,212,255,0.22) !important;
  border-color: var(--accent) !important;
  outline: none !important;
}
.stTextInput > div > div > input::placeholder { color: var(--muted) !important; }
.stTextInput > label { display: none !important; }

/* ── Slider ──────────────────────────────────────── */
.stSlider [data-baseweb="slider"] div[role="slider"] {
  background: var(--accent) !important;
  border-color: var(--accent) !important;
}
.stSlider label { color: var(--muted) !important; font-size: 0.8rem !important; }

/* ── Tabs ────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
  gap: 4px;
  background: transparent !important;
  border-bottom: 1px solid var(--border);
}
.stTabs [data-baseweb="tab"] {
  background: transparent !important;
  color: var(--muted) !important;
  border-radius: 8px 8px 0 0 !important;
  padding: 0.5rem 1.5rem !important;
  font-weight: 500;
  transition: color 0.2s, background 0.2s;
}
.stTabs [aria-selected="true"] {
  color: var(--accent) !important;
  border-bottom: 2px solid var(--accent) !important;
  background: rgba(0,212,255,0.05) !important;
}

/* ── Result card ─────────────────────────────────── */
@keyframes card-in {
  from { opacity: 0; transform: translateY(18px); }
  to   { opacity: 1; transform: translateY(0); }
}

.nn-card {
  background: var(--surface);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 1.2rem 1.5rem;
  margin-bottom: 0.3rem;
  animation: card-in 0.45s ease both;
  transition: transform 0.28s ease, box-shadow 0.28s ease, border-color 0.28s ease;
}
.nn-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 24px 60px rgba(0,0,0,0.45), 0 0 28px var(--glow-c);
  border-color: rgba(0,212,255,0.28);
}

.nn-card-rank {
  font-size: 0.68rem;
  font-weight: 700;
  color: var(--muted);
  letter-spacing: 0.12em;
  text-transform: uppercase;
  margin-bottom: 0.3rem;
}
.nn-card-title {
  font-size: 1.08rem;
  font-weight: 700;
  color: var(--accent);
  text-decoration: none;
  line-height: 1.3;
  display: block;
}
.nn-card-title:hover { text-decoration: underline; color: #fff; }

.nn-card-meta {
  font-size: 0.76rem;
  color: var(--muted);
  margin: 0.3rem 0 0.65rem;
  display: flex;
  gap: 0.9rem;
  align-items: center;
  flex-wrap: wrap;
}
.nn-badge {
  font-size: 0.68rem;
  font-weight: 700;
  padding: 2px 10px;
  border-radius: 20px;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}
.nn-snippet {
  font-size: 0.87rem;
  color: #94a3b8;
  line-height: 1.65;
  margin-bottom: 0.75rem;
}
.nn-hl {
  background: rgba(0,212,255,0.18);
  color: var(--accent);
  border-radius: 3px;
  padding: 0 3px;
  font-weight: 600;
}

/* score bar */
.nn-score-row {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-top: 0.2rem;
}
.nn-score-label { font-size: 0.7rem; color: var(--muted); white-space: nowrap; }
.nn-score-track {
  flex: 1;
  height: 4px;
  border-radius: 2px;
  background: rgba(255,255,255,0.08);
  overflow: hidden;
}
.nn-score-fill {
  height: 4px;
  border-radius: 2px;
  background: linear-gradient(90deg, var(--accent2), var(--accent));
  transition: width 0.85s cubic-bezier(0.23, 1, 0.32, 1);
}

/* ── Stats bar ───────────────────────────────────── */
.nn-stats {
  font-size: 0.8rem;
  color: var(--muted);
  padding: 0.5rem 0 0.75rem;
  border-bottom: 1px solid var(--border);
  margin-bottom: 1rem;
  display: flex;
  gap: 0.5rem;
  align-items: center;
}
.nn-stats span { color: var(--accent); font-weight: 600; }

/* ── Empty state ─────────────────────────────────── */
@keyframes float {
  0%, 100% { transform: translateY(0);  }
  50%       { transform: translateY(-8px); }
}
.nn-empty { text-align: center; padding: 3rem 1rem; color: var(--muted); }
.nn-empty-icon {
  font-size: 3rem;
  animation: float 3s ease-in-out infinite;
  display: block;
  margin-bottom: 1rem;
}
.nn-sample-queries {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  justify-content: center;
  margin-top: 1rem;
}
.nn-chip {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 4px 14px;
  font-size: 0.78rem;
  color: var(--muted);
  transition: border-color 0.2s, color 0.2s;
}
.nn-chip:hover { border-color: var(--accent); color: var(--accent); }

/* ── Evaluation metric tiles ─────────────────────── */
.nn-metric-tile {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 1.2rem;
  text-align: center;
  transition: box-shadow 0.25s;
}
.nn-metric-tile:hover { box-shadow: 0 0 22px var(--glow-p); }
.nn-metric-val {
  font-size: 2rem;
  font-weight: 800;
  background: linear-gradient(135deg, var(--accent2), var(--accent));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
.nn-metric-lbl {
  font-size: 0.73rem;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-top: 0.3rem;
}

/* ── Expander ────────────────────────────────────── */
[data-testid="stExpander"] {
  background: rgba(0,0,0,0.2) !important;
  border: 1px solid var(--border) !important;
  border-radius: 10px !important;
  margin-bottom: 1.1rem !important;
}
[data-testid="stExpander"] summary { color: var(--muted) !important; font-size: 0.85rem !important; }
[data-testid="stExpander"] p { color: #94a3b8 !important; font-size: 0.9rem !important; }

/* ── Dataframe ───────────────────────────────────── */
[data-testid="stDataFrame"] {
  border: 1px solid var(--border) !important;
  border-radius: 10px !important;
  overflow: hidden;
}

/* ── Metric widget ───────────────────────────────── */
[data-testid="stMetric"] label { color: var(--muted) !important; }
[data-testid="stMetricValue"] { color: var(--accent) !important; }

/* ── Section divider ─────────────────────────────── */
.nn-divider {
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--border), transparent);
  margin: 1.4rem 0;
}

/* ── Spinner / loading ───────────────────────────── */
[data-testid="stSpinner"] p { color: var(--muted) !important; }
</style>
"""


# ── Helpers ───────────────────────────────────────────────────────────────────

def highlight_query(text: str, query: str) -> str:
    """Wrap query words in the snippet with a highlight span (XSS-safe)."""
    words = sorted(set(re.findall(r"[a-z]+", query.lower())), key=len, reverse=True)
    safe = html_lib.escape(text)
    for word in words:
        if len(word) < 3:
            continue
        pattern = re.compile(r"\b" + re.escape(word) + r"\b", re.IGNORECASE)
        safe = pattern.sub(
            lambda m: f'<span class="nn-hl">{m.group(0)}</span>', safe
        )
    return safe


def render_card(result: dict, rank: int, query: str, delay: float) -> str:
    title_safe = html_lib.escape(result["title"])
    url_safe   = html_lib.escape(result["url"])
    topic      = result["topic"]
    color      = TOPIC_COLORS.get(topic, "#64748b")
    score_pct  = int(result["score"] * 100)
    snippet_hl = highlight_query(result["snippet"], query)
    date_safe  = html_lib.escape(result["date"])

    return f"""
<div class="nn-card" style="animation-delay:{delay:.2f}s">
  <div class="nn-card-rank">#{rank}</div>
  <a class="nn-card-title" href="{url_safe}" target="_blank">{title_safe}</a>
  <div class="nn-card-meta">
    <span>{date_safe}</span>
    <span class="nn-badge"
          style="background:{color}22;color:{color};border:1px solid {color}55">
      {html_lib.escape(topic)}
    </span>
  </div>
  <div class="nn-snippet">{snippet_hl}</div>
  <div class="nn-score-row">
    <div class="nn-score-label">Relevance {score_pct}%</div>
    <div class="nn-score-track">
      <div class="nn-score-fill" style="width:{score_pct}%"></div>
    </div>
  </div>
</div>
"""


@st.cache_resource(show_spinner=False)
def load_engine():
    from search_engine import NewsSearchEngine
    return NewsSearchEngine()


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    st.markdown(CSS, unsafe_allow_html=True)

    # Load engine (cached after first run)
    with st.spinner("Initialising Neural News — this takes ~1 min on first launch..."):
        engine = load_engine()

    stats = engine.get_index_stats()

    # Hero
    st.markdown(f"""
    <div class="nn-hero">
      <h1 class="nn-title">NEURAL NEWS</h1>
      <p class="nn-sub">
        {stats['num_docs']:,}&nbsp;articles &nbsp;·&nbsp;
        {stats['vocab_size']:,}&nbsp;indexed terms &nbsp;·&nbsp;
        {len(stats['topics'])}&nbsp;topics
      </p>
    </div>
    """, unsafe_allow_html=True)

    # Search box
    query = st.text_input(
        "",
        placeholder="Search the news…  e.g. climate change policy",
        label_visibility="collapsed",
    )

    # Results count slider
    _, mid, _ = st.columns([2, 1, 2])
    with mid:
        top_k = st.select_slider(
            "Results",
            options=[5, 10, 20],
            value=10,
            label_visibility="visible",
        )

    st.markdown('<div class="nn-divider"></div>', unsafe_allow_html=True)

    # Tabs
    tab_search, tab_eval = st.tabs(["⚡ Search", "📊 Evaluation"])

    # ── Search tab ────────────────────────────────────────────────────────────
    with tab_search:
        if not query.strip():
            chips = "".join(
                f'<span class="nn-chip">{html_lib.escape(q)}</span>'
                for q in SAMPLE_QUERIES
            )
            st.markdown(f"""
            <div class="nn-empty">
              <span class="nn-empty-icon">⚡</span>
              <p>Start typing to search across {stats['num_docs']:,} articles</p>
              <div class="nn-sample-queries">{chips}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            data    = engine.search(query, top_k)
            results = data["results"]
            total   = data["total_found"]
            ms      = data["elapsed_ms"]

            st.markdown(f"""
            <div class="nn-stats">
              About <span>{total:,}</span> results &nbsp;·&nbsp;
              <span>{ms:.1f} ms</span> &nbsp;·&nbsp;
              showing top <span>{len(results)}</span>
            </div>
            """, unsafe_allow_html=True)

            if not results:
                st.markdown(
                    '<p style="color:var(--muted);text-align:center;padding:2rem">'
                    "No results found. Try a different query.</p>",
                    unsafe_allow_html=True,
                )
            else:
                for i, r in enumerate(results):
                    st.markdown(
                        render_card(r, i + 1, query, i * 0.08),
                        unsafe_allow_html=True,
                    )
                    with st.expander(f"Read full article: {r['title']}"):
                        st.markdown(f"**Source:** [{r['url']}]({r['url']})")
                        st.markdown(
                            f"**Topic:** {r['topic']} &nbsp;·&nbsp; **Date:** {r['date']}"
                        )
                        st.write(r["full_text"])

    # ── Evaluation tab ────────────────────────────────────────────────────────
    with tab_eval:
        if "eval_results" not in st.session_state:
            with st.spinner("Running evaluation (once per session)..."):
                st.session_state.eval_results = engine.evaluate()

        ev = st.session_state.eval_results

        if not ev:
            st.warning("Evaluation unavailable — engine not fully initialised.")
        else:
            # Metric tiles
            c1, c2, c3, c4 = st.columns(4)
            for col, label, val in zip(
                [c1, c2, c3, c4],
                ["Precision@5", "Precision@10", "MRR", "MAP"],
                [ev["precision_at_5"], ev["precision_at_10"], ev["mrr"], ev["map"]],
            ):
                with col:
                    st.markdown(f"""
                    <div class="nn-metric-tile">
                      <div class="nn-metric-val">{val:.2f}</div>
                      <div class="nn-metric-lbl">{label}</div>
                    </div>
                    """, unsafe_allow_html=True)

            st.markdown('<div class="nn-divider"></div>', unsafe_allow_html=True)

            st.markdown("#### Per-topic Query Results")
            st.dataframe(ev["query_details"], use_container_width=True)

            st.markdown('<div class="nn-divider"></div>', unsafe_allow_html=True)

            st.markdown("""
#### Evaluation Methodology

Since no human-labelled relevance judgements are available, we use **pseudo-relevance evaluation**:

- For each topic a synthetic query is generated from the **top-3 TF-IDF terms** of the topic's centroid article
- Articles sharing the same **topic tag** as the seed are treated as relevant
- Metrics computed: **Precision@5**, **Precision@10**, **Mean Reciprocal Rank (MRR)**, **Mean Average Precision (MAP)**

This is a standard approach in IR research when ground-truth labels are unavailable.
""")

            st.markdown('<div class="nn-divider"></div>', unsafe_allow_html=True)

            st.markdown("#### Index Statistics")
            s = engine.get_index_stats()
            ci, cv, cl = st.columns(3)
            ci.metric("Documents", f"{s['num_docs']:,}")
            cv.metric("Vocabulary Size", f"{s['vocab_size']:,}")
            cl.metric("Avg Token Length", str(s["avg_doc_length_tokens"]))


if __name__ == "__main__":
    main()

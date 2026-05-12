**Project 1**

**News Article Search Engine**

_Find the most relevant news articles for any query_

|     |     |
| --- | --- |
| **Topic** | News Articles (politics, sports, technology, world news, etc.) |
| **Dataset** | CC-News, All the News (Kaggle), or BBC/Reuters corpus |
| **Interface** | Streamlit web application |

# 1\. What You Are Building

You will build a search engine for news articles. A user types a topic or question into your Streamlit app — for example, "climate summit 2023" or "tech layoffs" — and your system returns the most relevant articles from your dataset, ranked by relevance.

Think of it as a mini Google News. The goal is not just to return articles that contain the query words, but to rank them so the most relevant one appears first.

# 2\. Your Dataset

You need a collection of news articles to search over. Each article should have at least a title and body text. Recommended free datasets:

- CC-News (available via HuggingFace datasets library) — millions of English news articles
- "All the News" on Kaggle — 200,000+ articles from major US outlets
- BBC News dataset — categorized articles across 5 topics
- Any other news corpus approved by the instructor

You do not need to use all articles — a random sample of 10,000–50,000 is fine. Make sure your sample covers multiple topics so queries are interesting.

# 3\. What Your System Must Do

## Step 1 — Preprocess the Text

Before building the index, clean and normalize your text:

- Convert all text to lowercase
- Tokenize (split text into individual words)
- Remove stopwords (common words like "the", "is", "at" that carry no meaning)
- Apply stemming or lemmatization so "running", "runs", and "ran" all become the same token

## Step 2 — Build an Inverted Index

An inverted index is a lookup table: for each word in your vocabulary, it stores which articles contain that word and how often. This is what makes fast search possible.

Your index must store:

- For each word: the list of article IDs that contain it (called a posting list)
- How many times the word appears in each article (term frequency)
- How many articles contain the word (document frequency)

Save the index to disk so the Streamlit app can load it quickly at startup without rebuilding it every time.

## Step 3 — Implement Retrieval Model

You must implement the following model:

- **Model A —** TF-IDF + Cosine Similarity
    - Score each article based on how often your query words appear (TF) versus how rare those words are across all articles (IDF)
    - Rank articles by cosine similarity between the query vector and the article vector

## Step 4 — Build the Streamlit App

Your Streamlit app is the face of your search engine. It must include:

- A text box where the user types their query
- A slider to choose how many results to show (top-5, top-10, top-20)
- Results displayed as a ranked list showing: article headline, publication date, relevance score, and a short text snippet with query words highlighted
- An expandable section to read the full article text
- A small stats bar showing: number of results found and query processing time in milliseconds

# 4\. Evaluation

You must measure how good your search engine actually is — not just whether it runs.

Show your evaluation results inside the Streamlit app in a dedicated Evaluation tab.
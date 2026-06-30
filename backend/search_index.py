import os, json, re, pickle
from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(BASE, "data", "docs")
import tempfile
INDEX_PATH = os.path.join(tempfile.gettempdir(), "tax_legal_rag_index.pkl")

TOKEN_RE = re.compile(r"[a-zA-Z0-9]+")

def tokenize(text):
    return TOKEN_RE.findall(text.lower())

def load_documents():
    docs = []
    for fname in sorted(os.listdir(DOCS_DIR)):
        if not fname.endswith(".txt"):
            continue
        path = os.path.join(DOCS_DIR, fname)
        with open(path, "r") as f:
            text = f.read()
        meta = {}
        for line in text.splitlines()[:4]:
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        docs.append({
            "filename": fname,
            "doc_id": meta.get("DOCUMENT ID", fname),
            "category": meta.get("CATEGORY", ""),
            "title": meta.get("TITLE", ""),
            "subtitle": meta.get("SUBTITLE", ""),
            "text": text,
        })
    return docs

class HybridIndex:
    def __init__(self):
        self.docs = []
        self.bm25 = None
        self.tfidf = None
        self.svd = None
        self.vectors = None

    def build(self):
        self.docs = load_documents()
        corpus_tokens = [tokenize(d["text"]) for d in self.docs]
        self.bm25 = BM25Okapi(corpus_tokens)

        corpus_text = [d["text"] for d in self.docs]
        self.tfidf = TfidfVectorizer(max_features=4000, stop_words="english")
        tfidf_matrix = self.tfidf.fit_transform(corpus_text)
        n_components = min(80, tfidf_matrix.shape[1] - 1, tfidf_matrix.shape[0] - 1)
        n_components = max(n_components, 2)
        self.svd = TruncatedSVD(n_components=n_components, random_state=42)
        reduced = self.svd.fit_transform(tfidf_matrix)
        self.vectors = normalize(reduced)
        self.save()

    def save(self):
        try:
            with open(INDEX_PATH, "wb") as f:
                pickle.dump({
                    "docs": self.docs,
                    "bm25": self.bm25,
                    "tfidf": self.tfidf,
                    "svd": self.svd,
                    "vectors": self.vectors,
                }, f)
        except OSError:
            pass  # serverless/read-only fs - index just stays in memory for this instance

    def load(self):
        with open(INDEX_PATH, "rb") as f:
            data = pickle.load(f)
        self.docs = data["docs"]
        self.bm25 = data["bm25"]
        self.tfidf = data["tfidf"]
        self.svd = data["svd"]
        self.vectors = data["vectors"]

    def ensure_loaded(self):
        if self.bm25 is None:
            if os.path.exists(INDEX_PATH):
                self.load()
            else:
                self.build()

    def keyword_search(self, query, top_k=10):
        self.ensure_loaded()
        tokens = tokenize(query)
        scores = self.bm25.get_scores(tokens)
        order = np.argsort(scores)[::-1][:top_k]
        maxscore = max(scores[order[0]], 1e-9) if len(order) else 1
        return [(int(i), float(scores[i] / maxscore)) for i in order]

    def vector_search(self, query, top_k=10):
        self.ensure_loaded()
        q_tfidf = self.tfidf.transform([query])
        q_vec = normalize(self.svd.transform(q_tfidf))
        sims = (self.vectors @ q_vec.T).flatten()
        order = np.argsort(sims)[::-1][:top_k]
        return [(int(i), float(sims[i])) for i in order]

    def hybrid_search(self, query, top_k=8, alpha=0.5):
        """alpha weights keyword (BM25) vs vector. 0.5 = equal blend."""
        self.ensure_loaded()
        kw = dict(self.keyword_search(query, top_k=30))
        vec = dict(self.vector_search(query, top_k=30))
        all_ids = set(kw.keys()) | set(vec.keys())
        combined = []
        for i in all_ids:
            score = alpha * kw.get(i, 0.0) + (1 - alpha) * vec.get(i, 0.0)
            combined.append((i, score))
        combined.sort(key=lambda x: x[1], reverse=True)
        results = []
        for i, score in combined[:top_k]:
            d = self.docs[i]
            results.append({
                "doc_id": d["doc_id"],
                "title": d["title"],
                "category": d["category"],
                "subtitle": d["subtitle"],
                "filename": d["filename"],
                "score": round(score, 4),
                "keyword_score": round(kw.get(i, 0.0), 4),
                "vector_score": round(vec.get(i, 0.0), 4),
                "snippet": extract_snippet(d["text"], query),
            })
        return results

def extract_snippet(text, query, window=240):
    body = text.split("-"*70)[-1].strip().replace("\n", " ")
    qtokens = set(tokenize(query))
    best_pos = 0
    best_hits = -1
    words = body.split(" ")
    for i in range(0, max(len(words) - 30, 1), 10):
        chunk = " ".join(words[i:i+40]).lower()
        hits = sum(1 for t in qtokens if t in chunk)
        if hits > best_hits:
            best_hits = hits
            best_pos = i
    snippet = " ".join(words[best_pos:best_pos+40])
    return (snippet[:window] + "...") if len(snippet) > window else snippet

index = HybridIndex()

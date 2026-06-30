import os, json
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import pandas as pd

from search_index import index, DOCS_DIR, BASE

app = FastAPI(title="Tax & Legal Knowledge Assistant (US)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

GOLDEN_SET_PATH = os.path.join(BASE, "data", "golden_set.xlsx")
golden_df = pd.read_excel(GOLDEN_SET_PATH) if os.path.exists(GOLDEN_SET_PATH) else pd.DataFrame()


class SearchRequest(BaseModel):
    query: str
    top_k: int = 8
    alpha: float = 0.5  # weight: 1.0 = pure keyword, 0.0 = pure vector


class ChatRequest(BaseModel):
    message: str
    top_k: int = 5


@app.on_event("startup")
def startup():
    index.ensure_loaded()


@app.get("/api/stats")
def stats():
    index.ensure_loaded()
    cats = {}
    for d in index.docs:
        cats[d["category"]] = cats.get(d["category"], 0) + 1
    return {
        "documents": len(index.docs),
        "categories": cats,
        "golden_set_size": len(golden_df),
        "vector_dims": index.vectors.shape[1] if index.vectors is not None else 0,
        "search_type": "hybrid (BM25 keyword + TF-IDF/SVD vector)",
    }


@app.post("/api/search")
def search(req: SearchRequest):
    index.ensure_loaded()
    results = index.hybrid_search(req.query, top_k=req.top_k, alpha=req.alpha)
    return {"query": req.query, "results": results}


def build_answer(query: str, results: list) -> str:
    """Extractive answer synthesis from top hybrid-search results (no external LLM call needed)."""
    if not results:
        return "I couldn't find any relevant documents for that question. Try rephrasing or using different keywords."
    lines = [f"Based on the top matching documents for: \"{query}\"\n"]
    for r in results[:3]:
        lines.append(f"• **{r['title']}** ({r['category']}, {r['doc_id']}, relevance {r['score']:.2f})\n  {r['snippet']}")
    lines.append(f"\nSources: {', '.join(r['doc_id'] for r in results[:3])}")
    return "\n\n".join(lines)


@app.post("/api/chat")
def chat(req: ChatRequest):
    index.ensure_loaded()
    results = index.hybrid_search(req.message, top_k=req.top_k, alpha=0.5)
    answer = build_answer(req.message, results)
    return {
        "answer": answer,
        "sources": [{"doc_id": r["doc_id"], "title": r["title"], "filename": r["filename"], "score": r["score"]} for r in results],
    }


@app.get("/api/golden-set")
def golden_set(q: str = "", limit: int = 20):
    if golden_df.empty:
        return {"results": []}
    df = golden_df
    if q:
        mask = df["Question"].str.contains(q, case=False, na=False) | df["Expected Answer"].str.contains(q, case=False, na=False)
        df = df[mask]
    return {"count": len(df), "results": df.head(limit).to_dict(orient="records")}


@app.get("/api/docs/{doc_id}")
def get_doc(doc_id: str):
    index.ensure_loaded()
    for d in index.docs:
        if d["doc_id"] == doc_id:
            return d
    raise HTTPException(404, "Document not found")


@app.get("/api/docs")
def list_docs(category: str = None):
    index.ensure_loaded()
    docs = index.docs
    if category:
        docs = [d for d in docs if d["category"] == category]
    return {"count": len(docs), "documents": [{"doc_id": d["doc_id"], "title": d["title"], "category": d["category"]} for d in docs]}


@app.post("/api/upload")
async def upload(file: UploadFile = File(...)):
    if not file.filename.endswith((".txt", ".md")):
        raise HTTPException(400, "Only .txt/.md supported in this MVP. PDF/DOCX parsing can be added.")
    content = (await file.read()).decode("utf-8", errors="ignore")
    next_id = len(index.docs) + 1
    fname = f"DOC{next_id:03d}_UPLOAD_{file.filename.replace(' ', '_')}"
    try:
        path = os.path.join(DOCS_DIR, fname)
        with open(path, "w") as f:
            f.write(f"DOCUMENT ID: DOC{next_id:03d}\nCATEGORY: UPLOAD\nTITLE: {file.filename}\nSUBTITLE: User Upload\n")
            f.write("-"*70 + "\n\n")
            f.write(content)
    except OSError:
        # read-only filesystem (e.g. serverless) - add the doc to the in-memory index only
        text = f"DOCUMENT ID: DOC{next_id:03d}\nCATEGORY: UPLOAD\nTITLE: {file.filename}\nSUBTITLE: User Upload\n" + "-"*70 + "\n\n" + content
        index.docs.append({"filename": fname, "doc_id": f"DOC{next_id:03d}", "category": "UPLOAD", "title": file.filename, "subtitle": "User Upload", "text": text})
        return {"status": "ok (in-memory only, not persisted on this host)", "doc_id": f"DOC{next_id:03d}", "filename": fname, "total_docs": len(index.docs)}
    index.build()  # rebuild index to include new doc
    return {"status": "ok", "doc_id": f"DOC{next_id:03d}", "filename": fname, "total_docs": len(index.docs)}


# Serve frontend
FRONTEND_DIR = os.path.join(BASE, "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

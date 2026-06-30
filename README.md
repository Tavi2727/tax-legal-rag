# US Tax & Legal Knowledge Assistant (Hybrid RAG)

A working chatbot-style knowledge assistant over 100 US tax & legal documents
(Acts/IRC sections, court judgements, practitioner POV notes), with a 100-row
Golden Set for evaluation, using **Hybrid Search (BM25 keyword + TF-IDF/SVD vector)**.

## What's included
- `data/docs/` — 100 source documents (30 Acts, 30 Court Judgements, 40 POV notes)
- `data/golden_set.xlsx` — 100 golden Question → Expected Answer pairs, mapped to source docs
- `backend/` — FastAPI app: hybrid search index + chat/search/upload API
- `frontend/index.html` — single-page chat UI (search modes, golden set lookup, doc library)

## Run it

```bash
cd backend
pip install -r requirements.txt
python -c "from search_index import index; index.build()"   # builds the search index
uvicorn main:app --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000** — the frontend is served by the same FastAPI app.

## API endpoints
- `GET  /api/stats` — doc counts, golden set size, search type
- `POST /api/search` — `{query, top_k, alpha}` → hybrid results (alpha=1 keyword only, alpha=0 vector only, 0.5 hybrid)
- `POST /api/chat` — `{message}` → extractive answer + cited sources (always hybrid)
- `GET  /api/golden-set?q=...` — search the 100 golden Q&A pairs
- `GET  /api/docs` / `GET /api/docs/{doc_id}` — browse the document library
- `POST /api/upload` — add a new `.txt`/`.md` document and rebuild the index

## How hybrid search works
- **Keyword**: BM25Okapi over tokenized full text of every document
- **Vector**: TF-IDF → TruncatedSVD (80-dim) → cosine similarity (a lightweight, dependency-free
  semantic approximation — no external embedding API or model download required)
- **Hybrid score** = `alpha * keyword_score + (1-alpha) * vector_score`

To plug in real embeddings later (OpenAI/Anthropic/sentence-transformers) or an LLM-generated
chat answer instead of the extractive summary, swap the vector functions in `backend/search_index.py`
and the `build_answer()` function in `backend/main.py`.

## Minimum requirement coverage (per spec)
- 100 documents (Acts, Court Judgements, POV)
- Golden set of 100 Q&A (Excel)
- Query to Answer chat flow with citations
- Hybrid search + keyword-only mode (toggle in UI)
- API (FastAPI, documented above) + UI (chat web app)

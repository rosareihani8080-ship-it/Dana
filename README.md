# DANA - A Persian Wikipedia AI Assistant

[فارسی](README.fa.md)

DANA is a Persian question-answering assistant based on RAG (retrieval-augmented generation). It answers questions from Persian Wikipedia articles (the PersianQuAD dataset), grounds every answer in the retrieved text, and says "no answer found" when the sources do not contain the answer.

Features:

- **Hybrid search:** semantic search (`multilingual-e5-small` + ChromaDB) combined with keyword search (BM25) using Reciprocal Rank Fusion (RRF)
- **Tools:** calculator, year-difference calculation, date conversion (Solar Hijri, Gregorian, Lunar Hijri) and full-article lookup; the model picks the right tool on its own
- **Multi-turn chat:** memory of the last few turns, and follow-up questions (such as "tell me more") are rewritten into standalone questions
- **API and UI:** a FastAPI service and a Gradio chat page (right-to-left)
- **Query logging:** every question and answer, together with the retrieved sources, is stored in Postgres and in `logs/queries.jsonl`

## Architecture

```
User ─► Gradio page (ui.py) ─HTTP─► FastAPI (api.py) ─► agent.py
                                                          │
        Rewrite the question using chat history ◄─────────┤
                                                          ▼
              LLM (GapGPT) ◄──── tool selection ────► Tools
                                                     ├─ search_wiki: hybrid search (e5 + BM25 + RRF)
                                                     ├─ calculator / years_between
                                                     ├─ convert_date
                                                     └─ get_article
                                                          │
                     Answer + sources ─► Postgres and logs/queries.jsonl
```

The UI is an independent client that talks to the backend only through the API (`API_URL`), so the two run as separate processes.

## Project structure

```
dana/
├── .env.example         # sample settings (copy it to .env)
├── pyproject.toml       # package definition for dana
├── requirements.txt
├── data/
│   ├── raw/             # train.json (PersianQuAD)
│   ├── processed/       # articles_clean.json, all_chunks.json, chunk_embeddings.npy
│   └── eval/            # evaluation samples (eval_sample_1000.json, judge_set.json, train_shuffled.json)
├── chroma_db/           # vector database (collection: dana_wiki)
├── logs/                # queries.jsonl (logged queries)
├── src/dana/            # core package
│   ├── config.py        # paths and settings
│   ├── rag.py           # retrieval (semantic and hybrid), prompt building, answer generation
│   ├── bm25.py          # BM25 keyword search
│   ├── tools.py         # calculator, years_between, convert_date, get_article
│   ├── tool_schemas.py  # tool definitions given to the model (including search_wiki)
│   ├── agent.py         # the assistant: tool selection, chat memory, question rewriting
│   ├── api.py           # FastAPI (/health and /chat)
│   ├── ui.py            # Gradio chat page
│   └── logger.py        # logging queries to file and Postgres
├── scripts/             # data building and evaluation runs
│   ├── ingest.py            # build the ChromaDB collection
│   ├── build_collection.py  # build a collection with a custom chunk size
│   ├── build_eval.py        # build the retrieval evaluation sample
│   ├── build_judge_set.py   # build the 70-question set (in and out of the knowledge base)
│   ├── run_judge_set.py     # run DANA on that set
│   ├── judge_answers.py     # judge answer faithfulness to sources (LLM-as-judge)
│   ├── sanity_judge.py      # judge sanity check (answers swapped between questions)
│   ├── make_batches.py      # prepare and shuffle the train questions
│   ├── run_train_eval.py    # run DANA on train questions
│   ├── judge_train.py       # judge the train answers
│   ├── final_report.py      # final error-rate report
│   └── test_pg.py           # Postgres connection test
├── evaluation/
│   ├── search_eval.py   # Hit@k and MRR for retrieval (semantic or hybrid mode)
│   └── results/         # evaluation outputs
└── notebooks/
```

## Installation

Requirements: Python 3.12, Docker (for Postgres) and a GapGPT API key.

```
pip install -r requirements.txt
pip install -e .
```

Then copy `.env.example` to `.env` and fill in the values:

| Variable | Description |
|---|---|
| `GAPGPT_API_KEY`, `GAPGPT_BASE_URL`, `GAPGPT_MODEL` | Access to the LLM (OpenAI-compatible) |
| `PG_*` | Postgres connection settings |
| `SHOW_SOURCES` | If `true`, sources are also returned in the API response (default `false`) |
| `API_URL` | API address used by the UI (default `http://127.0.0.1:8000/chat`) |

The `.env` file is read only when the program starts, so restart the server after changing it.

## Usage

The contents of `data/processed/` and `chroma_db/` ship with the project. If you do not have `chroma_db`, build it once:

```
python scripts/ingest.py
```

The data-building and evaluation scripts need `data/raw/train.json` (the train split of PersianQuAD), which is not included in the repo; download it and put it in `data/raw/`.

**1. Postgres** (for query logging; replace the password with your own):

```
docker run -d --name dana-postgres -e POSTGRES_PASSWORD=<password> -e POSTGRES_DB=dana -p 5433:5432 -v dana_pgdata:/var/lib/postgresql/data postgres:17
```

Then create the table once (the container needs a few seconds to start):

```
docker exec -i dana-postgres psql -U postgres -d dana -c "CREATE TABLE IF NOT EXISTS queries (id SERIAL PRIMARY KEY, created_at TIMESTAMPTZ NOT NULL DEFAULT now(), question TEXT NOT NULL, answer TEXT, sources JSONB);"
```

Make sure `PG_PASSWORD` in `.env` matches the password you used above.

If Postgres is unavailable, an error is printed but the app keeps working, and queries are logged only to `logs/queries.jsonl`.

**2. API** (first terminal):

```
$env:HF_HUB_OFFLINE="1"
uvicorn dana.api:app
```

Interactive API docs open at `http://127.0.0.1:8000/docs`.

**3. Chat page** (second terminal):

```
python -m dana.ui
```

**Chat in the terminal** (without the API and UI):

```
python -m dana.agent
```

Type «خروج» (exit) to quit. On Windows, if you see a `charmap` error when running scripts, run `$env:PYTHONUTF8="1"` first.

## Evaluation

All retrieval numbers are measured on 1000 random questions from train with k=10. "Title only" means the correct article was retrieved; "title + answer" additionally requires the answer text to appear in the retrieved chunk.

### Retrieval

| Method | Hit@1 | MRR | Hit@1 (title + answer) | MRR (title + answer) |
|---|---|---|---|---|
| Semantic (e5-small) | 0.819 | 0.864 | 0.741 | 0.807 |
| Hybrid (e5 + BM25, RRF) | **0.878** | **0.919** | **0.811** | **0.874** |

Semantic: Hit@3 = 0.899, Hit@5 = 0.925, Hit@10 = 0.949.

### Chunk size (semantic search, 20% overlap)

| Chunk size (words) | Hit@1 | Hit@5 | MRR |
|---|---|---|---|
| 80 | 0.838 | 0.921 | 0.876 |
| 150 (chosen) | 0.820 | 0.926 | 0.865 |
| 300 | 0.765 | 0.898 | 0.822 |

At 150 words, Hit@5 is the best of the three and Hit@1 is close to the best, so this size was chosen.

### Answer quality (70 questions: 50 in the knowledge base, 20 outside)

| Metric | Result |
|---|---|
| Faithfulness of answers to sources (LLM-as-judge) | 49 of 50 |
| Judge sanity check (answers swapped between questions) | 10 of 10 flagged as unfaithful |
| Out-of-knowledge-base questions answered with "no answer found" | 18 of 20 |

### Final error rate on a train sample

On 683 random train questions, about **95.5%** of answers were correct (561 matched automatically and 91 judged manually), with a margin of error of about ±1.6%.

| Error type | Count |
|---|---|
| Wrong answer | 8 |
| "No answer found" | 18 |
| Ambiguous question | 5 |

The list of errors is in `evaluation/results/final_errors.csv`.

To rerun the train evaluation, run the scripts in this order:

```
python scripts/make_batches.py
python scripts/run_train_eval.py
python scripts/judge_train.py
python scripts/final_report.py
```

and for retrieval evaluation:

```
python evaluation/search_eval.py dana_wiki hybrid
```

## Technical notes

- Embedding model: `intfloat/multilingual-e5-small` (prefix `passage: ` for texts and `query: ` for questions); vectors are normalized and search uses cosine similarity.
- The knowledge base is about 5250 chunks of 150 words with a 30-word overlap, built from the train articles.
- `data/processed/` was built in a notebook in an early step and no script in the project rebuilds it, which is why it is kept in the repo.
- BM25 uses a simple regex tokenizer because hazm was far too slow on 5250 chunks.

## Limitations

- "Tell me more" returns almost the same answer as before, because the rewritten question retrieves the same chunks again.
- Semantic search is sensitive to a dropped word in the question, and some phrases (such as "استاندارد رمزنگاری پیشرفته", the Advanced Encryption Standard) are hard to find.
- The LLM is external (GapGPT), so an outage or an address change directly affects DANA.
- Occasionally the model answers from its own knowledge instead of saying "no answer found" (1 of 20 out-of-knowledge-base questions).
- No container image for DANA itself is provided (Docker is used only for Postgres).
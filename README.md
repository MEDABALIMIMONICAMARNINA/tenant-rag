# Permission-aware multi-tenant RAG

![tests](https://github.com/MEDABALIMIMONICAMARNINA/tenant-rag/actions/workflows/ci.yml/badge.svg)

Retrieval that respects who is asking. ACLs are enforced inside the vector
search (pre-filter), re-verified in application code, and every retrieval is
written to an audit log.
76 tests passing in CI, zero cross-tenant leaks, no measurable filtering overhead at 5,000 chunks.

## Architecture

```mermaid
flowchart LR
    C[Client] -->|Bearer JWT| A[FastAPI]
    A -->|verify token, derive tenant + roles| F[Build ACL filter]
    F -->|pre-filtered vector search| Q[(Qdrant)]
    Q --> R[ACL re-check in app code]
    R -->|only allowed chunks| L[LLM]
    R --> D[(Postgres audit log)]
    L --> A
    A --> C
    X[Ingestion] -->|chunk + tenant_id + ACL payload| Q
```

## Results

| Metric | Result |
|---|---|
| Tests | 76 passed (75 adversarial leakage queries + 1 revoke test) |
| Forbidden or cross-tenant chunks returned | 0 |
| Filter overhead, mean (5,012 chunks, 21 tenants) | -0.40 ms (6.54 to 6.14 ms) |
| Filter overhead, p95 | -0.39 ms (7.16 to 6.77 ms) |
| Permission revoke effective in | 82 ms |

## Quick start

```bash
docker compose up -d          # Qdrant (6333) + Postgres (5433)
pip install -r requirements.txt
python seed.py
uvicorn app.main:app
pytest tests -q
```

## Design decisions

- Identity comes only from the verified JWT, never the request body
- Pre-filtering, not post-filtering (post-filtering leaks through missing results)
- Second ACL check in code, so one filter bug is not a breach
- Append-only audit log with a per-document access endpoint
- Revoking a document's ACL updates all its chunks; the next query is blocked

## Limitations

- Dev-only /login endpoint and a default JWT secret
- LLM step uses a small local model; answer quality is not evaluated here
- Overhead measured on a small synthetic corpus
- Audit table is append-only by convention, not by database permissions
- No ACLs yet on chat history or summaries

import logging
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

from app.acl import acl_filter, allowed
from app.audit import accesses_for_doc, log_retrieval
from app.auth import current_user, make_token
from app.ingest import COLLECTION, client, embed
from app.llm import MODEL, generate
from seed import USERS

app = FastAPI()
log = logging.getLogger("acl")


class Ask(BaseModel):
    question: str


@app.post("/login/{name}")
def login(name: str):
    """Dev-only: issue a token for a seeded user."""
    u = USERS[name]
    return {"token": make_token(u["user_id"], u["tenant_id"], u["roles"])}


@app.post("/ask")
def ask(body: Ask, user: dict = Depends(current_user)):
    res = client.query_points(
        COLLECTION, query=embed(body.question),
        query_filter=acl_filter(user), limit=5,
    )
    safe = []
    for p in res.points:
        if allowed(p.payload, user):
            safe.append(p)
        else:
            log.error("ACL VIOLATION: %s for %s", p.payload["doc_id"], user["user_id"])

    chunks = [{"doc_id": p.payload["doc_id"], "text": p.payload["text"]} for p in safe]
    answer = generate(body.question, chunks)
    rid = log_retrieval(
        user, body.question,
        chunk_ids=[p.id for p in safe],
        doc_ids=[c["doc_id"] for c in chunks],
        model=MODEL,
    )
    return {"request_id": rid, "user": user["user_id"], "answer": answer, "sources": chunks}


@app.get("/admin/doc/{doc_id:path}/accesses")
def doc_accesses(doc_id: str, days: int = 30, user: dict = Depends(current_user)):
    if "admin" not in user["roles"] and "hr" not in user["roles"]:
        raise HTTPException(status_code=403, detail="Admins only")
    return accesses_for_doc(doc_id, user["tenant_id"], days)

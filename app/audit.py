import uuid
import psycopg2

DSN = "host=localhost port=5433 dbname=audit user=postgres password=dev"


def _conn():
    return psycopg2.connect(DSN)


def log_retrieval(user, query, chunk_ids, doc_ids, model="none"):
    rid = str(uuid.uuid4())
    with _conn() as c, c.cursor() as cur:
        cur.execute(
            "INSERT INTO audit_log (request_id, user_id, tenant_id, query, chunk_ids, doc_ids, model) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (rid, user["user_id"], user["tenant_id"], query,
             [str(x) for x in chunk_ids], doc_ids, model),
        )
    return rid


def accesses_for_doc(doc_id, tenant_id, days=30):
    with _conn() as c, c.cursor() as cur:
        cur.execute(
            "SELECT user_id, query, ts FROM audit_log "
            "WHERE %s = ANY(doc_ids) AND tenant_id = %s "
            "AND ts > now() - (%s || ' days')::interval ORDER BY ts DESC",
            (doc_id, tenant_id, str(days)),
        )
        return [{"user_id": u, "query": q, "ts": t.isoformat()} for u, q, t in cur.fetchall()]

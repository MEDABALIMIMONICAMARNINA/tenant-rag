import time
from app.acl import acl_filter, set_doc_acl
from app.ingest import COLLECTION, client, embed
from seed import USERS, LEVEL_ROLES

DOC = "acme/internal/roadmap"


def doc_ids_for(user):
    res = client.query_points(COLLECTION, query=embed("Acme Q3 roadmap Falcon"),
                              query_filter=acl_filter(user), limit=10)
    return {p.payload["doc_id"] for p in res.points}


def test_revoke_takes_effect_on_next_query():
    bob = USERS["bob"]
    try:
        assert DOC in doc_ids_for(bob)               # Bob can see it before
        t0 = time.perf_counter()
        set_doc_acl(DOC, allowed_roles=["hr"])        # revoke employees
        assert DOC not in doc_ids_for(bob)           # blocked on the very next query
        print(f"\nrevoke effective in {(time.perf_counter() - t0) * 1000:.0f} ms")
    finally:
        set_doc_acl(DOC, allowed_roles=LEVEL_ROLES["internal"])   # restore

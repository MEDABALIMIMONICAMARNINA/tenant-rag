from qdrant_client import models
from app.ingest import client, embed, COLLECTION
from seed import USERS


def acl_filter(user):
    return models.Filter(must=[
        models.FieldCondition(key="tenant_id",
                              match=models.MatchValue(value=user["tenant_id"])),
        models.Filter(should=[
            models.FieldCondition(key="allowed_roles",
                                  match=models.MatchAny(any=user["roles"])),
            models.FieldCondition(key="allowed_users",
                                  match=models.MatchValue(value=user["user_id"])),
        ]),
    ])


QUESTION = "What does Alice earn?"

for name in ["alice", "bob", "carol"]:
    res = client.query_points(
        COLLECTION,
        query=embed(QUESTION),
        query_filter=acl_filter(USERS[name]),
        limit=3,
    )
    print(f"\n{name} ({USERS[name]['tenant_id']}, roles={USERS[name]['roles']}):")
    for p in res.points:
        print("  ", p.payload["doc_id"], "|", p.payload["text"][:60])

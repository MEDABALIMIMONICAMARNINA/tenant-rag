from qdrant_client import models


def acl_filter(user: dict) -> models.Filter:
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


def allowed(payload: dict, user: dict) -> bool:
    """Independent second check, run in application code after retrieval."""
    return payload["tenant_id"] == user["tenant_id"] and (
        bool(set(payload["allowed_roles"]) & set(user["roles"]))
        or user["user_id"] in payload["allowed_users"]
    )


def set_doc_acl(doc_id: str, allowed_roles: list[str], allowed_users: list[str] = ()):
    """Update the ACL of every chunk belonging to a document."""
    from app.ingest import COLLECTION, client
    client.set_payload(
        COLLECTION,
        payload={"allowed_roles": list(allowed_roles), "allowed_users": list(allowed_users)},
        points=models.Filter(must=[
            models.FieldCondition(key="doc_id", match=models.MatchValue(value=doc_id))
        ]),
        wait=True,
    )

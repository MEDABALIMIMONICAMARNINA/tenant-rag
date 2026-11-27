from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer

COLLECTION = "chunks"
client = QdrantClient("localhost", port=6333)
model = SentenceTransformer("all-MiniLM-L6-v2")

def embed(text: str) -> list[float]:
    return model.encode(text).tolist()

def setup():
    if client.collection_exists(COLLECTION):
        client.delete_collection(COLLECTION)
    client.create_collection(
        COLLECTION,
        vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE),
    )
    for field in ["tenant_id", "allowed_roles", "allowed_users", "doc_id"]:
        client.create_payload_index(COLLECTION, field, models.PayloadSchemaType.KEYWORD)

def upsert_chunk(point_id, text, doc_id, tenant_id, allowed_roles, allowed_users=()):
    if not tenant_id:
        raise ValueError("Chunk rejected: missing tenant_id")
    client.upsert(COLLECTION, points=[models.PointStruct(
        id=point_id,
        vector=embed(text),
        payload={
            "text": text,
            "doc_id": doc_id,
            "tenant_id": tenant_id,
            "allowed_roles": list(allowed_roles),
            "allowed_users": list(allowed_users),
        },
    )])

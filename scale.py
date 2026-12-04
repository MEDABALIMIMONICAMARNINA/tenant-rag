import random
from qdrant_client import models
from app.ingest import COLLECTION, client, model

N_TENANTS, N_CHUNKS, BATCH = 20, 5000, 256
LEVELS = {"public": ["employee", "hr", "guest"], "internal": ["employee", "hr"], "confidential": ["hr"]}
TOPICS = ["vacation policy", "quarterly roadmap", "salary bands", "security training",
          "expense rules", "onboarding", "remote work", "product launch", "vendor contract",
          "incident review", "hiring plan", "customer feedback"]

random.seed(42)
rows = []
for i in range(N_CHUNKS):
    tenant = f"tenant{random.randrange(N_TENANTS):02d}"
    level = random.choice(list(LEVELS))
    topic = random.choice(TOPICS)
    doc = f"{tenant}/{level}/doc{random.randrange(30)}"
    text = f"{tenant} {level} note on {topic}: item {i}, owner team {random.randrange(50)}."
    rows.append((10_000 + i, text, doc, tenant, LEVELS[level]))

for start in range(0, len(rows), BATCH):
    batch = rows[start:start + BATCH]
    vecs = model.encode([r[1] for r in batch]).tolist()
    client.upsert(COLLECTION, points=[
        models.PointStruct(id=r[0], vector=v, payload={
            "text": r[1], "doc_id": r[2], "tenant_id": r[3],
            "allowed_roles": r[4], "allowed_users": []})
        for r, v in zip(batch, vecs)
    ])
    print(f"{min(start + BATCH, len(rows))}/{len(rows)}")
print("total points:", client.count(COLLECTION).count)

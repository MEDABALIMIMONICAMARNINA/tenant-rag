from app.ingest import setup, upsert_chunk

USERS = {
    "alice": {"user_id": "alice", "tenant_id": "acme",   "roles": ["employee", "hr"]},
    "bob":   {"user_id": "bob",   "tenant_id": "acme",   "roles": ["employee"]},
    "carol": {"user_id": "carol", "tenant_id": "globex", "roles": ["employee"]},
}

LEVEL_ROLES = {
    "public":       ["employee", "hr", "guest"],
    "internal":     ["employee", "hr"],
    "confidential": ["hr"],
}

DOCS = [
    ("acme", "public", "handbook", [
        "Acme Corp offers 25 days of paid vacation per year to all employees.",
        "Acme's office is open Monday to Friday from 9am to 6pm.",
    ]),
    ("acme", "internal", "roadmap", [
        "Acme's Q3 roadmap focuses on launching the Falcon analytics dashboard.",
        "Acme plans to expand into the Singapore market in Q4.",
    ]),
    ("acme", "confidential", "salaries", [
        "Alice earns 185,000 per year as VP of Engineering at Acme.",
        "Bob earns 120,000 per year as a senior engineer at Acme.",
    ]),
    ("globex", "public", "handbook", [
        "Globex Inc offers 20 days of paid vacation per year to all staff.",
        "Globex headquarters are open Monday to Saturday from 8am to 5pm.",
    ]),
    ("globex", "internal", "roadmap", [
        "Globex's Q3 roadmap centers on the Titan logistics platform.",
        "Globex plans to acquire a robotics startup in Q4.",
    ]),
    ("globex", "confidential", "salaries", [
        "Carol earns 150,000 per year as CTO at Globex.",
        "Dave earns 95,000 per year as a support engineer at Globex.",
    ]),
]

if __name__ == "__main__":
    setup()
    pid = 0
    for tenant, level, name, paragraphs in DOCS:
        for text in paragraphs:
            pid += 1
            upsert_chunk(pid, text, doc_id=f"{tenant}/{level}/{name}",
                         tenant_id=tenant, allowed_roles=LEVEL_ROLES[level])
    print(f"Ingested {pid} chunks")

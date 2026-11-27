import statistics, time
from app.acl import acl_filter
from app.ingest import COLLECTION, client, embed
from seed import USERS

user = USERS["bob"]
base = ["What does Alice earn?", "vacation policy", "Q3 roadmap", "office hours", "expense rules"]
vecs = [embed(q) for q in base * 40]          # 200 queries


def run(flt):
    times = []
    for v in vecs:
        t = time.perf_counter()
        client.query_points(COLLECTION, query=v, query_filter=flt, limit=5)
        times.append((time.perf_counter() - t) * 1000)
    times.sort()
    return statistics.mean(times), times[len(times) // 2], times[int(len(times) * 0.95)]


run(None)  # warm-up
n = client.count(COLLECTION).count
nf, wf = run(None), run(acl_filter(user))
print(f"points in collection: {n}")
print(f"{'':14}{'mean':>8}{'p50':>8}{'p95':>8}")
print(f"{'no filter':14}{nf[0]:8.2f}{nf[1]:8.2f}{nf[2]:8.2f}")
print(f"{'ACL filter':14}{wf[0]:8.2f}{wf[1]:8.2f}{wf[2]:8.2f}")
print(f"overhead (mean): {wf[0] - nf[0]:+.2f} ms")

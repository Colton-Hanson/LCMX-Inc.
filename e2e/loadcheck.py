"""Load check for NFR-PER-01 (TC-PER-01): N simultaneous signed-in users for a fixed time.

Run with the backend running on 127.0.0.1:8000 and the demo seed loaded
(python seed_monthly_report.py --refresh), using the backend virtual environment:

    python e2e/loadcheck.py 10 60

Target: p95 at most 1000 ms for reads and 2000 ms for writes, 0 errors.

Each virtual user loops over the core screens' API calls (groups, balances, group expenses,
activity, monthly analysis) and adds one small even-split expense per loop. Reports p50/p95 per
endpoint and the error count. Synthetic seed data only.
"""
import asyncio
import statistics
import sys
import time

import httpx

BASE = "http://127.0.0.1:8000"
USERS = ["alice", "bob", "carol", "dave", "john", "lisa", "emma"]  # seed_monthly_report.py accounts
VUSERS = int(sys.argv[1]) if len(sys.argv) > 1 else 10
SECONDS = int(sys.argv[2]) if len(sys.argv) > 2 else 60
timings = {}
errors = []


async def timed(client, name, method, url, **kw):
    start = time.perf_counter()
    r = await client.request(method, url, **kw)
    timings.setdefault(name, []).append((time.perf_counter() - start) * 1000)
    if r.status_code >= 400:
        errors.append((name, r.status_code))


async def vuser(i, deadline):
    name = USERS[i % len(USERS)]
    async with httpx.AsyncClient(base_url=BASE, timeout=30) as c:
        r = await c.post("/auth/login", json={"email": f"{name}@example.com",
                                               "password": f"{name.capitalize()}Password123!"})
        r.raise_for_status()
        uid = (await c.get("/auth/me")).json()["id"]
        gid = (await c.get("/groups")).json()[0]["id"]
        members = (await c.get(f"/groups/{gid}/members")).json()
        ids = [m.get("user_id", m.get("id")) for m in members
               if m.get("invite_status", "accepted") == "accepted"][:3]
        if uid not in ids:
            ids = [uid] + ids[:2]
        n = 0
        while time.perf_counter() < deadline:
            await timed(c, "GET /groups", "GET", "/groups")
            await timed(c, "GET /balances", "GET", "/balances")
            await timed(c, "GET /groups/{id}/expenses", "GET", f"/groups/{gid}/expenses")
            await timed(c, "GET /activity", "GET", "/activity")
            await timed(c, "GET /groups/{id}/analysis", "GET", f"/groups/{gid}/analysis",
                        params={"start_month": "2026-11", "end_month": "2026-12"})
            await timed(c, "POST /expenses", "POST", "/expenses", json={
                "group_id": gid, "description": f"Load check {i}-{n}", "amount": "12.34",
                "paid_by": uid, "participant_ids": ids, "split_method": "even"})
            n += 1


async def main():
    deadline = time.perf_counter() + SECONDS
    await asyncio.gather(*(vuser(i, deadline) for i in range(VUSERS)))
    total = sum(len(v) for v in timings.values())
    print(f"virtual users={VUSERS} duration={SECONDS}s requests={total} "
          f"throughput={total / SECONDS:.1f}/s errors={len(errors)}")
    print(f"{'endpoint':32} {'n':>6} {'p50 ms':>8} {'p95 ms':>8} {'max ms':>8}")
    allv = []
    for k, v in timings.items():
        v.sort(); allv += v
        p95 = v[int(0.95 * (len(v) - 1))]
        print(f"{k:32} {len(v):6d} {statistics.median(v):8.0f} {p95:8.0f} {v[-1]:8.0f}")
    allv.sort()
    print(f"{'ALL':32} {len(allv):6d} {statistics.median(allv):8.0f} "
          f"{allv[int(0.95 * (len(allv) - 1))]:8.0f} {allv[-1]:8.0f}")
    if errors:
        print("error sample:", errors[:5])


asyncio.run(main())

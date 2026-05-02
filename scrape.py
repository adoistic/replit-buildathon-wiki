#!/usr/bin/env python3
"""
Faster scrape: fan out multiple seeds in parallel, union by id.

Each seed sweep paginates with a 100-item window until 3 consecutive
empty pages, then we move on. We run several seeds concurrently with
a thread pool because each request is mostly waiting on the network.
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BASE = "https://buildathons.replit.app"
OUT = Path(__file__).parent / "scraped"
OUT.mkdir(parents=True, exist_ok=True)
SEEDS = [42, 1, 7, 99, 1234, 7777, 31415, 271828]

def get(url):
    req = urllib.request.Request(url, headers={
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def buildathons():
    return get(f"{BASE}/api/public/buildathons/visible")

def sweep(buildathon_id, seed, limit=100):
    """Return list of projects for one seeded sweep."""
    out = []
    seen = set()
    offset = 0
    zero_streak = 0
    while True:
        qs = urllib.parse.urlencode({
            "buildathonId": buildathon_id,
            "limit": limit,
            "offset": offset,
            "seed": seed,
        })
        d = get(f"{BASE}/api/public/projects?{qs}")
        batch = d.get("projects", [])
        for p in batch:
            if p["id"] not in seen:
                seen.add(p["id"])
                out.append(p)
        if not d.get("hasMore"):
            break
        if not batch:
            zero_streak += 1
            if zero_streak >= 3:
                break
        else:
            zero_streak = 0
        next_off = d.get("nextOffset")
        offset = next_off if next_off and next_off > offset else offset + (len(batch) or limit)
    return seed, out

def collect(buildathon_id, slug):
    by_id = {}
    print(f"=== {slug} ===", flush=True)
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(sweep, buildathon_id, s): s for s in SEEDS}
        for fut in as_completed(futs):
            s = futs[fut]
            try:
                seed, projects = fut.result()
            except Exception as e:
                print(f"  seed={s} FAILED: {e}", flush=True)
                continue
            before = len(by_id)
            for p in projects:
                by_id[p["id"]] = p
            print(f"  seed={seed:>8}  fetched={len(projects):<5}  +{len(by_id)-before:<4} new   total_unique={len(by_id)}", flush=True)
    return list(by_id.values())

def main():
    bs = buildathons()
    (OUT / "buildathons.json").write_text(json.dumps(bs, indent=2))
    print(f"buildathons: {len(bs)}\n", flush=True)

    combined = []
    for b in bs:
        slug = b["slug"]
        projects = collect(b["id"], slug)
        (OUT / f"projects_{slug}.json").write_text(json.dumps(projects, indent=2))
        print(f"  -> {slug}: {len(projects)} unique projects saved\n", flush=True)
        for p in projects:
            combined.append({"buildathonSlug": slug, **p})

    (OUT / "all_projects.json").write_text(json.dumps(combined, indent=2))
    print(f"all_projects.json: {len(combined)} rows", flush=True)

if __name__ == "__main__":
    t0 = time.time()
    main()
    print(f"Done in {time.time()-t0:.1f}s")

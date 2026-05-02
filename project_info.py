#!/usr/bin/env python3
"""
Print everything the public API knows about a single buildathon project.

Usage:
    python3 project_info.py <project-id>
    python3 project_info.py "RevCatcher"        # also accepts a name substring;
                                                # resolves it against all_projects.json
"""
import json
import sys
import urllib.request
from pathlib import Path

BASE = "https://buildathons.replit.app"
HERE = Path(__file__).parent / "scraped"

def fetch_detail(pid):
    req = urllib.request.Request(
        f"{BASE}/api/public/projects/{pid}",
        headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def resolve(needle):
    """Return a project id given an id or a name substring."""
    if "-" in needle and len(needle) >= 32:
        return needle  # already a uuid
    db = HERE / "all_projects.json"
    if not db.exists():
        sys.exit(f"all_projects.json not found — run scrape.py first or pass a UUID")
    needle_l = needle.lower()
    matches = [p for p in json.load(db.open()) if needle_l in p["name"].lower()]
    if not matches:
        sys.exit(f"no project found matching {needle!r}")
    if len(matches) > 1:
        print(f"Multiple matches for {needle!r}:", file=sys.stderr)
        for m in matches[:10]:
            print(f"  {m['id']}  {m['name']}  ({m['buildathonSlug']})", file=sys.stderr)
        sys.exit(1)
    return matches[0]["id"]

def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__.strip())
    pid = resolve(sys.argv[1])
    d = fetch_detail(pid)

    print(f"=== {d['name']} ===")
    print(f"id:          {d['id']}")
    print(f"buildathon:  {d['buildathon']['name']}")
    print(f"creator:     {d['user']['displayName']}  (id={d['user']['id']})")
    print(f"created:     {d['createdAt']}")
    print(f"updated:     {d['updatedAt']}")
    print()
    if d.get("teamName"):
        print(f"team:        {d['teamName']}")
    if d.get("teamMembers"):
        print(f"members:     {d['teamMembers']}")
    print(f"demo URL:    {d.get('demoUrl') or '-'}")
    print(f"replit URL:  {d.get('replitProjectUrl') or '-'}")
    print(f"video URL:   {d.get('videoUrl') or '-'}")
    print(f"website:     {d.get('websiteUrl') or '-'}")
    print(f"thumbnail:   {BASE}{d['thumbnailUrl']}" if d.get("thumbnailUrl") else "thumbnail:   -")
    print(f"tags:        {', '.join(t['name'] for t in d.get('tags', []))}")
    print()
    print("--- description ---")
    print(d.get("description") or "(no description)")
    print()

    subs = d.get("submissions") or []
    print(f"--- submissions ({len(subs)}) ---")
    for s in subs:
        print(f"  - title:        {s.get('title')}")
        print(f"    submittedAt:  {s.get('submittedAt')}")
        print(f"    isLate:       {s.get('isLate')}")
        if s.get("description"):
            preview = s["description"].replace("\n", " ")[:200]
            print(f"    description:  {preview}{'...' if len(s['description'])>200 else ''}")

    crit = d.get("criteria") or []
    print(f"\n--- judging criteria ({len(crit)}) ---")
    for c in crit:
        print(f"  - {c['name']}  (max={c.get('maxScore')}, weight={c.get('weight')})")
        if c.get("description"):
            print(f"      {c['description']}")

    awards = d.get("awards") or []
    print(f"\n--- awards ({len(awards)}) ---")
    for a in awards:
        print(f"  - {a}")
    print(f"\naverageScore: {d.get('averageScore')}")
    print(f"favoriteCount: {d.get('favoriteCount')}")
    print(f"peakFavorites: {d.get('peakFavorites')}")
    print(f"bucksTotal:    {d.get('bucksTotal')}")

if __name__ == "__main__":
    main()

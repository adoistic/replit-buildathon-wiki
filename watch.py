#!/usr/bin/env python3
"""
Continuous Replit Buildathon scraper.

Polls https://buildathons.replit.app/ public API on a fixed interval, diffs
each project against the last seen state, and emits an append-only event log
of every change observed: new submissions, description edits, link changes,
tag updates, favorite-count moves, score updates, awards, submission events.

Run:
    python3 watch.py                  # default 24h, every 5 min
    python3 watch.py --hours 6 --interval 60   # 6 hours, every 60 sec
    python3 watch.py --bootstrap-only          # populate details/ then exit
    python3 watch.py --once                    # one cycle, then exit

Outputs (under scraped/):
    all_projects.json           latest combined listing snapshot
    projects_<slug>.json        latest per-buildathon listing
    details/<id>.json           latest full per-project detail
    events.jsonl                append-only event log
    snapshots/<ts>/             full snapshot any time something changed
    watch.log                   human run log
    state.json                  watcher run state

The watcher rebuilds the wiki (build_wiki.py) on every cycle that has any
change.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BASE = "https://buildathons.replit.app"
ROOT = Path(__file__).resolve().parent
SCRAPED = ROOT / "scraped"
DETAILS = SCRAPED / "details"
SNAPSHOTS = SCRAPED / "snapshots"
EVENTS = SCRAPED / "events.jsonl"
STATE = SCRAPED / "state.json"
WATCH_LOG = SCRAPED / "watch.log"

SEEDS = [42, 1, 7, 99, 1234, 7777, 31415, 271828]
LIST_LIMIT = 100
LIST_WORKERS = 4
DETAIL_WORKERS = 6

# Fields on the listing object that we treat as "tracked": any change emits an
# event. Everything else (createdAt, communityTagSyncedAt) is informational.
TRACKED_LISTING_FIELDS = (
    "name", "description", "thumbnailUrl", "demoUrl", "replitProjectUrl",
    "videoUrl", "websiteUrl", "teamName", "teamMembers", "displayOrder",
    "favoriteCount", "peakFavorites", "submissionCount", "totalCheckpoints",
    "averageScore", "bucksTotal",
)
# Fields on the detail object — everything beyond what's in listing.
TRACKED_DETAIL_FIELDS = (
    "criteria", "submissions", "awards", "averageScore",
)


# ─── http ────────────────────────────────────────────────────────────────────

class HttpError(Exception):
    pass

def http_get(url: str, *, timeout: int = 30) -> Any:
    req = urllib.request.Request(url, headers={
        "Accept": "application/json",
        "User-Agent": "buildathon-watcher/1.0 (https://github.com/adoistic/replit-buildathon-wiki)",
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise HttpError(f"HTTP {e.code} on {url}") from e
    except urllib.error.URLError as e:
        raise HttpError(f"network error on {url}: {e.reason}") from e

def list_buildathons() -> list[dict]:
    return http_get(f"{BASE}/api/public/buildathons/visible")

def list_projects_seed(buildathon_id: str, seed: int, limit: int = LIST_LIMIT) -> list[dict]:
    """One seeded sweep — page until 3 empty pages in a row."""
    out, seen, offset, zero_streak = [], set(), 0, 0
    while True:
        qs = urllib.parse.urlencode({
            "buildathonId": buildathon_id, "limit": limit, "offset": offset, "seed": seed,
        })
        d = http_get(f"{BASE}/api/public/projects?{qs}")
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
    return out

def list_projects(buildathon_id: str) -> dict[str, dict]:
    by_id: dict[str, dict] = {}
    with ThreadPoolExecutor(max_workers=LIST_WORKERS) as ex:
        for fut in as_completed([ex.submit(list_projects_seed, buildathon_id, s) for s in SEEDS]):
            try:
                for p in fut.result():
                    by_id[p["id"]] = p
            except HttpError as e:
                log(f"  list seed sweep failed: {e}")
    return by_id

def fetch_detail(project_id: str) -> dict:
    return http_get(f"{BASE}/api/public/projects/{project_id}")


# ─── state / persistence ─────────────────────────────────────────────────────

def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def now_path_safe() -> str:
    # Filesystem-safe ISO: 2026-05-03T01-30-00Z
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")

def log(msg: str) -> None:
    line = f"[{now_iso()}] {msg}"
    print(line, flush=True)
    WATCH_LOG.parent.mkdir(parents=True, exist_ok=True)
    with WATCH_LOG.open("a") as f:
        f.write(line + "\n")

def load_state() -> dict:
    if STATE.exists():
        return json.loads(STATE.read_text())
    return {"started_at": None, "last_cycle_at": None, "cycles": 0,
            "events_written": 0, "ever_seen_ids": []}

def save_state(state: dict) -> None:
    STATE.write_text(json.dumps(state, indent=2))

def append_event(event: dict) -> None:
    EVENTS.parent.mkdir(parents=True, exist_ok=True)
    with EVENTS.open("a") as f:
        f.write(json.dumps(event, separators=(",", ":")) + "\n")

def load_detail(project_id: str) -> dict | None:
    f = DETAILS / f"{project_id}.json"
    if f.exists():
        try:
            return json.loads(f.read_text())
        except json.JSONDecodeError:
            return None
    return None

def save_detail(project_id: str, payload: dict) -> None:
    DETAILS.mkdir(parents=True, exist_ok=True)
    (DETAILS / f"{project_id}.json").write_text(json.dumps(payload, indent=2))


def merge_listing_into_detail(listing: dict, detail: dict) -> dict:
    """Build the canonical 'last seen' record for one project.

    The detail endpoint omits a few counters that only exist in the listing
    (favoriteCount, submissionCount, totalCheckpoints, bucksTotal). Without
    this merge, every cycle would emit spurious field-change events for
    those four fields on every project. We layer detail on top of listing so
    detail-side fields (criteria, submissions, awards, full user object) win
    while listing-only counters survive.
    """
    merged = dict(listing)
    merged.update(detail)
    return merged


# ─── diffing ─────────────────────────────────────────────────────────────────

def diff_fields(before: dict | None, after: dict, fields: tuple[str, ...]) -> dict:
    """Return {field: (old, new)} for tracked fields whose value changed."""
    if before is None:
        return {}
    changes = {}
    for f in fields:
        b, a = before.get(f), after.get(f)
        if b != a:
            changes[f] = (b, a)
    return changes

def diff_tags(before_tags, after_tags):
    """Return (added, removed) sets of tag names (lower-case)."""
    def normalize(ts):
        return {(t.get("name") or "").lower().strip() for t in (ts or [])}
    b = normalize(before_tags)
    a = normalize(after_tags)
    return sorted(a - b), sorted(b - a)

def diff_submissions(before_subs, after_subs):
    """Detect new / removed submissions by id."""
    def by_id(lst):
        return {s["id"]: s for s in (lst or []) if "id" in s}
    b = by_id(before_subs)
    a = by_id(after_subs)
    added = [a[k] for k in a.keys() - b.keys()]
    removed = [b[k] for k in b.keys() - a.keys()]
    return added, removed

def diff_awards(before_awards, after_awards):
    def normalize(awards):
        out = set()
        for x in awards or []:
            if isinstance(x, dict):
                out.add(x.get("id") or x.get("name") or json.dumps(x, sort_keys=True))
            else:
                out.add(str(x))
        return out
    b = normalize(before_awards)
    a = normalize(after_awards)
    return sorted(a - b), sorted(b - a)


# ─── snapshot / wiki rebuild ────────────────────────────────────────────────

def write_combined_snapshot(buildathons: list[dict], by_buildathon: dict[str, dict[str, dict]]) -> int:
    """Write all_projects.json and per-buildathon files. Returns total project count."""
    combined = []
    for b in buildathons:
        slug = b["slug"]
        plist = list(by_buildathon.get(slug, {}).values())
        (SCRAPED / f"projects_{slug}.json").write_text(json.dumps(plist, indent=2))
        for p in plist:
            combined.append({"buildathonSlug": slug, **p})
    (SCRAPED / "all_projects.json").write_text(json.dumps(combined, indent=2))
    (SCRAPED / "buildathons.json").write_text(json.dumps(buildathons, indent=2))
    return len(combined)

def archive_snapshot(buildathons: list[dict], by_buildathon: dict[str, dict[str, dict]]) -> Path:
    snap_dir = SNAPSHOTS / now_path_safe()
    snap_dir.mkdir(parents=True, exist_ok=True)
    combined = []
    for b in buildathons:
        slug = b["slug"]
        plist = list(by_buildathon.get(slug, {}).values())
        (snap_dir / f"projects_{slug}.json").write_text(json.dumps(plist, indent=2))
        for p in plist:
            combined.append({"buildathonSlug": slug, **p})
    (snap_dir / "all_projects.json").write_text(json.dumps(combined, indent=2))
    (snap_dir / "buildathons.json").write_text(json.dumps(buildathons, indent=2))
    return snap_dir

def rebuild_wiki() -> bool:
    builder = ROOT / "build_wiki.py"
    if not builder.exists():
        return False
    try:
        subprocess.run([sys.executable, str(builder)], check=True,
                       capture_output=True, timeout=180)
        return True
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
        log(f"  wiki rebuild failed: {e}")
        return False


# ─── core cycle ──────────────────────────────────────────────────────────────

def cycle(state: dict) -> dict:
    """One poll of the API. Returns counters for this cycle."""
    counters = {"new": 0, "list_changes": 0, "detail_changes": 0,
                "tag_changes": 0, "submission_changes": 0, "award_changes": 0,
                "details_fetched": 0, "errors": 0}

    # 1. List endpoint for both buildathons
    try:
        buildathons = list_buildathons()
    except HttpError as e:
        log(f"buildathons fetch failed: {e}")
        counters["errors"] += 1
        return counters

    by_buildathon: dict[str, dict[str, dict]] = {}
    for b in buildathons:
        slug = b["slug"]
        try:
            by_buildathon[slug] = list_projects(b["id"])
        except HttpError as e:
            log(f"  list({slug}) failed: {e}")
            by_buildathon[slug] = {}
            counters["errors"] += 1

    # 2. For each project, diff against previous detail snapshot
    ever_seen = set(state.get("ever_seen_ids", []))
    changed_ids: list[tuple[str, dict, dict]] = []  # (id, old_listing, new_listing)
    new_ids: list[str] = []

    # The "old listing" = whatever we have in details/<id>.json (we treat the
    # detail file as canonical state). On first run, everything is new.
    for slug, projects in by_buildathon.items():
        for pid, p in projects.items():
            old = load_detail(pid)  # None on first sight
            p_with_slug = {"buildathonSlug": slug, **p}

            if old is None:
                if pid in ever_seen:
                    # We knew about it but lost the detail file — re-fetch.
                    pass
                else:
                    new_ids.append(pid)
                changed_ids.append((pid, None, p_with_slug))
                continue

            # Compare tracked listing fields
            field_changes = diff_fields(old, p, TRACKED_LISTING_FIELDS)
            tag_added, tag_removed = diff_tags(old.get("tags"), p.get("tags"))

            if field_changes or tag_added or tag_removed:
                changed_ids.append((pid, old, p_with_slug))
                if field_changes:
                    counters["list_changes"] += 1
                if tag_added or tag_removed:
                    counters["tag_changes"] += 1

                for fname, (b, a) in field_changes.items():
                    append_event({
                        "ts": now_iso(), "type": "field_change",
                        "project_id": pid, "buildathon": slug,
                        "name": p.get("name"), "field": fname,
                        "before": b, "after": a,
                    })
                if tag_added or tag_removed:
                    append_event({
                        "ts": now_iso(), "type": "tag_change",
                        "project_id": pid, "buildathon": slug,
                        "name": p.get("name"),
                        "added": tag_added, "removed": tag_removed,
                    })

    # 3. Emit "new project" events
    for pid in new_ids:
        # find slug
        for slug, projs in by_buildathon.items():
            if pid in projs:
                append_event({
                    "ts": now_iso(), "type": "project_created",
                    "project_id": pid, "buildathon": slug,
                    "name": projs[pid].get("name"),
                    "creator": (projs[pid].get("user") or {}).get("displayName"),
                })
                break
        counters["new"] += 1
        ever_seen.add(pid)

    # 4. Detail re-fetch for every changed project
    if changed_ids:
        log(f"  fetching detail for {len(changed_ids)} project(s) (new: {counters['new']})")
        with ThreadPoolExecutor(max_workers=DETAIL_WORKERS) as ex:
            futs = {ex.submit(fetch_detail, pid): (pid, old, new)
                    for pid, old, new in changed_ids}
            for fut in as_completed(futs):
                pid, old_listing, new_listing = futs[fut]
                try:
                    detail = fut.result()
                except HttpError as e:
                    log(f"    detail({pid}) failed: {e}")
                    counters["errors"] += 1
                    continue
                counters["details_fetched"] += 1

                # Compare the detail-only fields against the previous detail.
                if old_listing is not None:
                    sub_added, sub_removed = diff_submissions(
                        old_listing.get("submissions"), detail.get("submissions"))
                    award_added, award_removed = diff_awards(
                        old_listing.get("awards"), detail.get("awards"))
                    detail_field_changes = diff_fields(
                        old_listing, detail, TRACKED_DETAIL_FIELDS)

                    if sub_added or sub_removed:
                        counters["submission_changes"] += 1
                        for s in sub_added:
                            append_event({
                                "ts": now_iso(), "type": "submission_added",
                                "project_id": pid,
                                "name": detail.get("name"),
                                "submission_id": s.get("id"),
                                "submission_title": s.get("title"),
                                "submitted_at": s.get("submittedAt"),
                                "is_late": s.get("isLate"),
                            })
                        for s in sub_removed:
                            append_event({
                                "ts": now_iso(), "type": "submission_removed",
                                "project_id": pid, "submission_id": s.get("id"),
                                "submission_title": s.get("title"),
                            })

                    if award_added or award_removed:
                        counters["award_changes"] += 1
                        for a in award_added:
                            append_event({"ts": now_iso(), "type": "award_added",
                                          "project_id": pid, "name": detail.get("name"),
                                          "award": a})
                        for a in award_removed:
                            append_event({"ts": now_iso(), "type": "award_removed",
                                          "project_id": pid, "award": a})

                    if detail_field_changes:
                        counters["detail_changes"] += 1
                        for fname, (b, a) in detail_field_changes.items():
                            # Suppress noise: submissions/awards/criteria are deep
                            # objects; structural diffs were already emitted above.
                            if fname in ("submissions", "awards"):
                                continue
                            append_event({
                                "ts": now_iso(), "type": "detail_field_change",
                                "project_id": pid, "name": detail.get("name"),
                                "field": fname, "before": b, "after": a,
                            })

                save_detail(pid, merge_listing_into_detail(new_listing, detail))

    # 5. Always rewrite the latest snapshots (cheap)
    total = write_combined_snapshot(buildathons, by_buildathon)

    # 6. If anything changed, archive a timestamped snapshot + rebuild wiki
    any_change = bool(changed_ids)
    if any_change:
        snap = archive_snapshot(buildathons, by_buildathon)
        log(f"  archived snapshot -> {snap.relative_to(ROOT)}")
        if rebuild_wiki():
            log(f"  wiki rebuilt")

    log(f"  cycle done · total={total} · {counters}")

    state["last_cycle_at"] = now_iso()
    state["cycles"] = state.get("cycles", 0) + 1
    state["events_written"] = sum(1 for _ in EVENTS.open()) if EVENTS.exists() else 0
    state["ever_seen_ids"] = sorted(ever_seen)
    return counters


# ─── bootstrap ───────────────────────────────────────────────────────────────

def bootstrap_details(force: bool = False) -> int:
    """Fetch detail for every currently-listed project. Idempotent: skips
    project ids that already have a details/<id>.json unless force=True.

    Saves a merged record (listing fields ∪ detail fields) so that follow-up
    cycle diffs compare like-with-like and don't fire spurious events for
    listing-only counters.
    """
    if not (SCRAPED / "all_projects.json").exists():
        log("no scraped/all_projects.json yet — running scrape.py")
        sub = ROOT / "scrape.py"
        if not sub.exists():
            log("scrape.py missing; aborting bootstrap")
            return 0
        subprocess.run([sys.executable, str(sub)], check=True)

    projects = json.loads((SCRAPED / "all_projects.json").read_text())
    listing_by_id = {p["id"]: p for p in projects}
    DETAILS.mkdir(parents=True, exist_ok=True)

    targets = [p["id"] for p in projects
               if force or not (DETAILS / f"{p['id']}.json").exists()]
    log(f"bootstrap: {len(targets)} project details to fetch (of {len(projects)} total)")

    fetched = errors = 0
    with ThreadPoolExecutor(max_workers=DETAIL_WORKERS) as ex:
        futs = {ex.submit(fetch_detail, pid): pid for pid in targets}
        for fut in as_completed(futs):
            pid = futs[fut]
            try:
                detail = fut.result()
                save_detail(pid, merge_listing_into_detail(listing_by_id[pid], detail))
                fetched += 1
                if fetched % 100 == 0:
                    log(f"  bootstrap progress: {fetched}/{len(targets)}")
            except HttpError as e:
                log(f"  bootstrap detail({pid}) failed: {e}")
                errors += 1

    log(f"bootstrap done: {fetched} fetched, {errors} errors")
    return fetched


# ─── main ────────────────────────────────────────────────────────────────────

def parse_args():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hours", type=float, default=24.0,
                    help="Stop after N hours (default 24).")
    ap.add_argument("--interval", type=int, default=300,
                    help="Seconds between polls (default 300 = 5 min).")
    ap.add_argument("--once", action="store_true",
                    help="Run a single cycle then exit.")
    ap.add_argument("--bootstrap-only", action="store_true",
                    help="Populate scraped/details/ then exit.")
    ap.add_argument("--force-bootstrap", action="store_true",
                    help="Re-fetch every detail file even if it already exists.")
    ap.add_argument("--no-bootstrap", action="store_true",
                    help="Skip the initial detail bootstrap.")
    return ap.parse_args()

_stop = False
def _on_signal(signum, _frame):
    global _stop
    log(f"received signal {signum} — stopping after current cycle")
    _stop = True

def main():
    args = parse_args()
    SCRAPED.mkdir(parents=True, exist_ok=True)

    log(f"watch.py starting · hours={args.hours} interval={args.interval}s")

    if args.bootstrap_only:
        bootstrap_details(force=args.force_bootstrap)
        return

    if not args.no_bootstrap:
        bootstrap_details(force=args.force_bootstrap)

    state = load_state()
    if state.get("started_at") is None:
        state["started_at"] = now_iso()
    save_state(state)

    signal.signal(signal.SIGINT, _on_signal)
    signal.signal(signal.SIGTERM, _on_signal)

    deadline = time.time() + args.hours * 3600
    while not _stop:
        log(f"cycle {state.get('cycles', 0) + 1}")
        try:
            cycle(state)
        except Exception as e:
            log(f"cycle failed: {e!r}")
            state.setdefault("cycle_errors", 0)
            state["cycle_errors"] += 1
        save_state(state)

        if args.once:
            break
        if time.time() >= deadline:
            log("hours budget exhausted — stopping")
            break
        # Sleep, but interrupt on signal
        sleep_remaining = args.interval
        while sleep_remaining > 0 and not _stop:
            chunk = min(sleep_remaining, 5)
            time.sleep(chunk)
            sleep_remaining -= chunk

    log(f"watch.py exiting · cycles={state.get('cycles')} events={state.get('events_written')}")
    save_state(state)

if __name__ == "__main__":
    main()

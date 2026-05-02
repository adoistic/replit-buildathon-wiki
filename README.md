# Replit Buildathon Wiki

A live, LLM-searchable knowledge base of every project submitted to the public
Replit buildathons at <https://buildathons.replit.app/gallery>.

- **2,217 projects** scraped at first snapshot (807 from the 10-Year, 1,410 from Agent 4)
- **22 themed clusters** + a "general" bucket, with full descriptions, demo links, tags, creators
- **Per-project detail** for every entry: submissions, judging criteria, awards, scores, favorite counts
- **Continuous watcher** that polls every 5 minutes for the next 24 hours and logs every change
- **Karpathy-style LLM Wiki** (raw/ + wiki/ + CLAUDE.md) so Claude or any code agent can answer
  questions about the corpus by greppable markdown rather than vector search

## Why this exists

The 10-Year Buildathon shipped 4,000+ projects in a 24-hour window. The official
gallery paginates with seeded random ordering and surfaces a few at a time —
which is fine for browsing, but useless if you want to:

- judge or shortlist (find every project in a theme)
- find your friend's submission without scrolling
- spot trends across the corpus
- ask an LLM "what did people build, and what's notable?"

This repo turns the public API into a flat, queryable artifact and keeps it
fresh while submissions are still landing.

## Quick start

```bash
git clone https://github.com/adoistic/replit-buildathon-wiki
cd replit-buildathon-wiki
ls wiki/          # browse the wiki
```

If you want to query with Claude Code:

```bash
cd wiki
claude
> what AI debugging tools were submitted to the 10-Year Buildathon?
> three healthtech projects aimed at deaf or hard-of-hearing users?
> any agentic projects using Stripe + Replit Agent?
```

`wiki/CLAUDE.md` tells Claude how the layout works and how to cite findings.

## Repo layout

```
.
├── README.md                       you are here
├── LICENSE                         MIT, plus a note on the underlying scraped data
├── TWEET.md                        suggested copy + tag slots if you share this
├── scrape.py                       one-shot parallel scraper (multi-seed union)
├── watch.py                        continuous 24-hour watcher with diff/event log
├── build_wiki.py                   compiles scraped/ into wiki/
├── project_info.py                 pretty-print one project (UUID or name match)
├── scraped/                        raw API snapshots — input to the wiki
│   ├── all_projects.json           combined latest snapshot (~4.6 MB)
│   ├── buildathons.json            buildathon metadata
│   ├── projects_<slug>.json        latest split by buildathon
│   ├── details/<id>.json           full per-project record (submissions,
│   │                               criteria, awards, scores) — one file each
│   ├── events.jsonl                append-only watcher event log
│   └── snapshots/<ts>/             timestamped full snapshots whenever
│                                   something changed (gitignored — local only)
└── wiki/                           the LLM-friendly knowledge base
    ├── CLAUDE.md                   schema + rules for any agent reading this
    ├── README.md                   wiki entry point
    ├── overview.md                 headline numbers, theme + tag tables
    ├── index.md                    catalog of every page
    ├── log.md                      append-only build history
    ├── buildathons/                per-buildathon overview pages
    ├── themes/                     22 themes + general — every project lives in
    │                               exactly one theme as a ### section anchored by
    │                               the first 8 chars of its UUID
    ├── synthesis/                  trends + notable picks (regenerated)
    └── raw/                        symlinks back into ../scraped/ (immutable)
```

## How the API works

The site is a React SPA backed by `/api/public/*` JSON endpoints. The two
useful ones are:

- `GET /api/public/buildathons/visible` — list of buildathons
- `GET /api/public/projects?buildathonId=…&seed=…&offset=…&limit=…` — paginated
  project listing with seeded random ordering. The API caps anonymous access
  to ~800–1,400 unique entries per buildathon — `total` reports the full
  underlying count (which includes drafts and hidden entries).
- `GET /api/public/projects/{id}` — full per-project payload: tags, submissions
  (with descriptions, timestamps, isLate flag), criteria with weights,
  averageScore, awards, favoriteCount, peakFavorites, bucksTotal, etc.

Multiple seeds + the seeded list endpoint, unioned by id, get the full
anonymous-visible set. `scrape.py` does that with 8 seeds in 4 threads in
under three minutes.

## The wiki (Karpathy LLM Wiki pattern)

Following [Andrej Karpathy's gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f),
the wiki has three layers:

1. **`raw/`** — immutable JSON sources (symlinked from `scraped/`). Never edited.
2. **`wiki/`** — LLM-curated markdown pages, organized by entity/theme, interlinked.
3. **`CLAUDE.md`** — the schema describing structure and conventions.

Plus the canonical `index.md` (catalog) and `log.md` (append-only build log).

Each project is a section in its primary theme page, anchored by the first 8
chars of its UUID:

```markdown
### RevCatcher <a id="13107521"></a>

- **id:** `13107521-18da-4843-8646-03a2f7e947c3`
- **by:** Dave Ferdinand
- **buildathon:** Replit 10 Year Buildathon
- **tags:** ai, b2b saas, automation, stripe, revenue
- **links:** [demo](https://revcatcher.com)

**About:**

> RevCatcher.com is a revenue leak intelligence platform for service businesses…

_Raw: `raw/projects/replit-10-year-buildathon.json` · id `13107521-…`_
```

Theme assignment is deterministic: tag match against an ordered taxonomy in
`build_wiki.py:THEMES`, falling back to a phrase-keyword scan over name +
description. Anything still unmatched lands in `themes/general.md`. Every
project's full description is in markdown so plain `grep` is a first-class
search tool.

## Search recipes

```bash
grep -ril "voice agent" wiki/themes/
grep -l  "stripe" wiki/themes/finance-and-fintech.md
grep -B1 -A3 "deaf" wiki/themes/accessibility-and-inclusion.md
grep -c  "claude\|anthropic" wiki/themes/*.md
```

Or query Claude directly with `wiki/` as cwd; CLAUDE.md prompts it to grep,
read, and cite with `themes/<slug>.md#<id8>` anchors.

## The continuous watcher

`watch.py` polls the public API on a fixed cadence and emits an append-only
**event log** of every change observed:

| Event type | Fired when |
|---|---|
| `project_created` | A new project id appears in either buildathon |
| `field_change` | A tracked listing field changed (name, description, demoUrl, replitProjectUrl, websiteUrl, videoUrl, thumbnailUrl, teamName, teamMembers, displayOrder, favoriteCount, peakFavorites, submissionCount, totalCheckpoints, averageScore, bucksTotal) |
| `tag_change` | Tags added or removed |
| `submission_added` / `submission_removed` | A submission was filed or withdrawn |
| `award_added` / `award_removed` | A judging award was assigned or revoked |
| `detail_field_change` | A detail-only field changed (criteria, averageScore) |

Each event is a JSON line in `scraped/events.jsonl`. Whenever any change is
observed in a cycle, the watcher also writes a full timestamped snapshot
under `scraped/snapshots/<ts>/` and rebuilds `wiki/` so the markdown stays
in sync.

### Run it

```bash
python3 watch.py                              # default: 24h, every 5 min
python3 watch.py --hours 6 --interval 60      # 6 hours, every minute
python3 watch.py --once                       # one cycle, then exit
python3 watch.py --bootstrap-only             # just populate scraped/details/
python3 watch.py --no-bootstrap               # skip the initial detail re-fetch
```

### What it tracks per cycle

For each cycle, the watcher:

1. Fetches both buildathons' project lists in parallel across 8 random seeds
2. Compares each project's listing fields against the last-known detail file
3. For any project that changed, refetches `/api/public/projects/{id}` to get
   the full record and diffs submissions, criteria, awards, scores
4. Appends one event per atomic change to `events.jsonl`
5. Writes `scraped/all_projects.json` (latest) and an archive snapshot if anything moved
6. Re-runs `build_wiki.py` if anything moved

It's idempotent: kill the process and restart, and it picks up from
`scraped/state.json` and the existing `details/`. Detail files act as the
canonical "last seen" state, so even after `git clone` on another machine the
watcher correctly diffs going forward.

## One-off helpers

```bash
python3 scrape.py                            # rebuild scraped/ from scratch
python3 build_wiki.py                        # rebuild wiki/ from scraped/
python3 project_info.py "BugBlind"           # print everything about one project
python3 project_info.py 13107521-18da-4843-8646-03a2f7e947c3
```

## Numbers (initial snapshot)

```
Total projects                     2,217
Replit 10 Year Buildathon            807
Agent 4 Buildathon                 1,410
With demo URL                      1,881
With Replit project URL            1,329
Avg description length             624 chars
Unique tags                        2,186
```

| Theme | Projects |
|---|--:|
| AI Agents & Agentic Systems | 280 |
| B2B SaaS & Business | 206 |
| Education & Learning | 198 |
| Health & Wellness | 185 |
| Finance & Fintech | 120 |
| Games & Entertainment | 112 |
| Creative & Design Tools | 88 |
| Productivity & Personal Tools | 77 |
| Developer Tools | 70 |
| Marketing & Content | 61 |
| Social & Community | 61 |
| (15 more themes) | … |
| General / Uncategorized | 482 |

## Use this in your own context

The data is yours under MIT — fork, scrape further buildathons, point Claude
at it, build a UI on top, train a small model on the descriptions, whatever.
The watcher works against any Replit buildathon id (just edit the `BUILDATHONS`
constant in `build_wiki.py` if you want different theme routing).

## License

[MIT](LICENSE). The code and the wiki structure are MIT-licensed. The
underlying project descriptions, screenshots, and submission data were
fetched from the public API and remain the property of their original
creators.

## Acknowledgments

- The Replit team for running the buildathons and exposing a clean public API
- Andrej Karpathy for the [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
  pattern this repo implements
- Every builder whose project is in here

If you tweet about this, see [TWEET.md](TWEET.md) for suggested copy and
who might be worth tagging.

# Buildathon Wiki — Schema

This is an LLM-searchable knowledge base for projects submitted to
Replit's public buildathons (https://buildathons.replit.app/gallery).
The pattern follows Andrej Karpathy's LLM Wiki gist (April 2026):
raw immutable sources, LLM-curated wiki pages, schema docs.

## Layout

```
wiki/
├── CLAUDE.md                    # this file — schema & rules
├── README.md                    # human-facing entry point
├── index.md                     # catalog of every page
├── log.md                       # append-only build log
├── overview.md                  # what this is, headline stats
├── buildathons/
│   ├── replit-10-year-buildathon.md
│   └── agent-4-buildathon.md
├── themes/                      # primary theme pages — every project lives in exactly one
│   ├── ai-agents-and-agentic-systems.md
│   ├── developer-tools.md
│   └── …                        # 22 themes + general
├── synthesis/
│   ├── trends.md                # patterns observed across the corpus
│   └── notable-builds.md        # hand-picked standouts by craft / ambition
└── raw/                         # IMMUTABLE — never edit
    ├── all_projects.json        # symlink → ../../scraped/all_projects.json
    ├── buildathons.json         # symlink → ../../scraped/buildathons.json
    └── projects/
        ├── replit-10-year-buildathon.json
        └── agent-4-buildathon.json
```

## Rules for Claude

1. **Never edit raw/.** Re-run `build_wiki.py` if you want to refresh.
2. **Each project lives in exactly one theme page.** The section anchor is the
   first 8 chars of its UUID (`### Name <a id="abcdef12"></a>`). Cross-link
   from synthesis pages with `themes/<slug>.md#<id8>`.
3. **Citations.** When answering, link the theme page + anchor and the raw
   JSON record. Example:
   > See [RevCatcher](themes/b2b-saas-and-business.md#13107521) — full record
   > in [`raw/projects/replit-10-year-buildathon.json`](raw/projects/replit-10-year-buildathon.json) (id `13107521-…`).
4. **Search strategy.** This corpus is well-suited to grep:
   ```bash
   grep -ril "voice agent" wiki/themes/
   grep -ril "stripe" wiki/themes/finance-and-fintech.md
   ```
   For broader queries scan `index.md` first to narrow files.
5. **Refreshing.** Re-running `build_wiki.py` overwrites everything except
   `log.md` (which it appends to) and any synthesis pages you've hand-edited
   marked with `<!-- handwritten -->` at the top.

## Theme assignment

The primary theme is chosen by tag match, in the order listed in
`build_wiki.py:THEMES`. A project that matches multiple themes gets the
earliest-listed one. Tagless projects fall through to keyword matching on
name + first 600 chars of description. Anything still unmatched lands in
`themes/general.md`.

## Field glossary

Every project section emits these fields when present:

- **id** — UUID (also the section anchor's first 8 chars)
- **by** — `displayName` of the submitter (or "FirstName LastName")
- **buildathon** — human name of the parent buildathon
- **tags** — comma-joined tag names (lower-case in raw data)
- **links** — demo / replit / video / site (any subset)
- **About** — full project description as a blockquote, line breaks preserved

## Generated

UTC: `2026-05-02T19:41:23+00:00`
Source: `scraped/all_projects.json` (2217 projects across 2 buildathons)

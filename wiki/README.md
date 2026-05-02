# Buildathon Wiki

LLM-searchable knowledge base for **2217** projects submitted to
the public Replit buildathons at https://buildathons.replit.app/gallery.

Built using Andrej Karpathy's LLM Wiki pattern: immutable raw JSON in
[`raw/`](raw/), grep-friendly markdown clusters in [`themes/`](themes/),
schema and rules in [`CLAUDE.md`](CLAUDE.md).

## Where to start

- **Headline numbers:** [`overview.md`](overview.md)
- **Browse by buildathon:** [`buildathons/`](buildathons/)
- **Browse by theme:** [`themes/`](themes/) — 22 themed clusters
- **Patterns across the corpus:** [`synthesis/trends.md`](synthesis/trends.md)
- **Standouts:** [`synthesis/notable-builds.md`](synthesis/notable-builds.md)
- **Full catalog:** [`index.md`](index.md)

## Querying with Claude

Point `claude` at this directory and ask. Examples:

> what AI debugging tools were built in the 10 Year buildathon?
> show me 3 healthtech projects aimed at the deaf or hard of hearing
> any projects using Stripe + agentic flows?

Claude will grep the theme files, cite specific project anchors, and follow
links into the raw JSON for full descriptions, demos, and metadata.

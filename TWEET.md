# Suggested copy for sharing

The 10-Year Buildathon shipped 4,000+ projects in 24 hours. Browsing them in
the official gallery is fine for one or two clicks, but unworkable for the
people actually trying to judge, shortlist, or just find their friend's
submission. This repo turns the public API into a flat, queryable artifact
plus a Karpathy-style LLM Wiki, and a watcher that keeps it fresh.

Below are several copy options. **Pick one.** All of them keep tag slots so
you can verify the @-handles before posting (Twitter rate-limits search, and
some folks change handles).

---

## Single tweet (under 280)

> Replit's 10-Year Buildathon shipped 2,200+ public projects in 24 hours.
>
> I scraped the gallery, built a Karpathy-style [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f),
> and put a 24h watcher on the API so the corpus stays live for judges & builders.
>
> Open source, MIT.
>
> 🔗 github.com/adoistic/replit-buildathon-wiki
>
> @Replit @amasad @mattppal

---

## Single tweet — community framing

> 2,217 projects went up at the Replit 10-Year Buildathon. Hard for judges to
> sift through, harder for builders to find each other.
>
> Built an open, LLM-searchable wiki of every submission, with a 24h live
> watcher tracking new entries, edits, scores, and awards.
>
> github.com/adoistic/replit-buildathon-wiki
>
> @Replit @amasad @mattppal @suraj_sharma14

---

## Thread (4 tweets)

**1/**
> The 10-Year Buildathon shipped 2,217 public projects in ~24 hours. Browsing
> the gallery one card at a time doesn't scale — for judges, for participants
> trying to find each other, or for anyone curious about what got built.
>
> So I open-sourced an LLM-searchable wiki of the entire corpus.

**2/**
> It's built on @karpathy's LLM Wiki pattern: raw JSON in `raw/`,
> grep-friendly markdown clusters in `themes/`, schema rules in `CLAUDE.md`.
>
> Every project lives in one of 22 themes — AI agents, education, healthtech,
> dev tools, finance, etc. Full descriptions inline.

**3/**
> Plus a continuous watcher that polls the public API every 5 minutes for the
> next 24 hours and emits an append-only event log of every change:
> new submissions, edits, score updates, awards as they land.
>
> Snapshots auto-archive whenever something moves.

**4/**
> Code & data: github.com/adoistic/replit-buildathon-wiki
>
> MIT license — fork it, point your favorite agent at `wiki/`, build a UI on
> top, train a small model, whatever helps.
>
> Tagging the folks running this: @Replit @amasad @mattppal @suraj_sharma14
>
> And @AnthropicAI / @googlecloud / @RevenueCat as buildathon partners.

---

## Quote-tweet (if you're QT-ing the buildathon announcement)

> Built this as a community thing for the Replit team and everyone else
> trying to keep up with 2,200+ submissions.
>
> An LLM-searchable wiki of every project + a 24h watcher tracking new entries
> as they land. Open source.
>
> github.com/adoistic/replit-buildathon-wiki

---

## Suggested tags — verify before posting

These are the people / accounts most likely worth tagging based on who's been
publicly running the buildathon and posting about it. Confirm each one's
current handle before you ship the tweet.

| Handle | Role / why tag |
|---|---|
| @Replit | Official Replit account |
| @amasad | Amjad Masad — Replit CEO, posts about Agent + the buildathon |
| @mattppal | Matt Palmer — Head of DevRel at Replit |
| @suraj_sharma14 | Suraj Sharma — DevRel; tweeted the original "Agent free for 24h" buildathon kickoff |
| @karpathy | Andrej Karpathy — coined the LLM Wiki pattern this repo implements |
| @AnthropicAI | Buildathon partner (Claude / Anthropic) |
| @googlecloud | Buildathon partner |
| @RevenueCat | Buildathon partner |
| @pirroh | Faris Masad — Replit co-founder (verify handle still active) |

If you want to add buildathon judges or specific submitters when their
project is highlighted, drop them under the relevant tweet so the mention
graph stays focused on the announcement, not the body.

---

## Hashtags (optional, low-priority)

`#Replit` `#Buildathon` `#10YearBuildathon` `#OpenSource` `#LLMWiki`

Twitter's hashtag reach has dropped a lot — most of the discoverability now
comes from quote-tweets and replies from the tagged accounts. Hashtags are
fine but not load-bearing.

---

## Image / media

If you want a one-glance image to attach:

- A screenshot of `wiki/overview.md` rendered (the theme distribution table
  reads well visually)
- A `tree wiki/` output cropped to a single screenful
- The first event from `events.jsonl` once the watcher catches a real change
  ("new project landed at 04:13 UTC")

The thread reads fine without media; add one only if you want the algorithm
boost.

# Suggested copy for sharing

The 10-Year Buildathon shipped 4,000+ projects in 24 hours. Browsing them in
the official gallery is fine for one or two clicks, but unworkable for the
people actually trying to judge, shortlist, or just find their friend's
submission. This repo turns the public API into a flat, queryable artifact
plus a Karpathy-style LLM Wiki, and a watcher that keeps it fresh.

Two surfaces below — **Twitter/X** (link in body) and **LinkedIn** (link in
the first comment, which is the LinkedIn convention because the algorithm
deboosts posts with outbound links in the body).

All copy options below keep verification slots — confirm each handle before
posting; both networks' search APIs are rate-limited and people occasionally
change handles.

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

---

# LinkedIn

LinkedIn deboosts posts with outbound links in the body, so the convention
is: **post body has the story, first comment carries the link.**

## Post body (no link — link goes in first comment)

> Replit's 10-Year Buildathon shipped 2,200+ public projects in a single
> 24-hour window. Hard for the team to judge, hard for builders to find each
> other, hard for anyone trying to learn from the corpus.
>
> So I open-sourced a community tool to help: an LLM-searchable wiki of every
> submission (built on Andrej Karpathy's LLM Wiki pattern — raw JSON,
> grep-friendly markdown clusters, schema docs), plus a continuous watcher
> that polls the public API every 5 minutes for the next 24 hours and logs
> every change — new projects, edits, score updates, awards as they land.
>
> 22 themes covering AI agents, healthtech, education, B2B SaaS, dev tools,
> finance, accessibility, and more. Each project lives in exactly one theme
> as a grep-friendly section with full description, demo URL, tags, and
> creator. Every project's full per-API record is in raw/ for anyone who
> wants to build on top of this — train a small model, build a UI, run
> sentiment, whatever.
>
> MIT-licensed. Fork it, point your favorite agent at the wiki/, build on top.
>
> Repo link in the comments 👇
>
> Hat tip to the @Replit team for running an open public API on the
> buildathon — made all of this possible without any scraping hacks.
>
> Tagging: @Amjad Masad @Matt Palmer @Suraj Sharma @Faris Masad
> @Andrej Karpathy @Jeremy Fritzhand @VentureStudio @Ahmedabad University
> @Anthropic @Google Cloud @RevenueCat
>
> #Replit #Buildathon #OpenSource #LLM #ClaudeCode #Karpathy

## First comment

> 🔗 https://github.com/adoistic/replit-buildathon-wiki
>
> Code, scrape, wiki, and the live event log — all there. Issues and PRs
> welcome. Built this as a community thing for everyone trying to make sense
> of 2,200+ buildathon submissions.

## Suggested LinkedIn handles — verify before posting

LinkedIn @-mentions resolve by typing the person's name and selecting from
the dropdown — there's no `@handle` shorthand like Twitter. The URLs below
are the canonical profile pages so you can confirm you're tagging the right
person before you select them in the LinkedIn composer.

### People

| Display name | LinkedIn URL | Why tag |
|---|---|---|
| Jeremy Fritzhand | <https://www.linkedin.com/in/fritzhand/> | CEO, VentureStudio @ Ahmedabad University |
| Amjad Masad | <https://www.linkedin.com/in/amjadmasad/> | Replit co-founder & CEO |
| Matt Palmer | <https://www.linkedin.com/in/matt-palmer/> | Head of DevRel at Replit |
| Suraj Sharma | <https://in.linkedin.com/in/surajsharma14> | DevRel; kicked off the public buildathon thread |
| Faris Masad | <https://www.linkedin.com/in/faris-masad-219b0515b/> | Replit co-founder |
| Andrej Karpathy | <https://www.linkedin.com/in/andrej-karpathy-9a650716/> | LLM Wiki pattern this implements |

### Organizations

| Page | LinkedIn URL |
|---|---|
| Replit | <https://www.linkedin.com/company/repl-it/> |
| VentureStudio | <https://in.linkedin.com/company/venturestudio1> |
| Ahmedabad University | <https://www.linkedin.com/school/ahmedabad-university/> |
| Anthropic | <https://www.linkedin.com/company/anthropicresearch/> |
| Google Cloud | <https://www.linkedin.com/showcase/google-cloud/> |
| RevenueCat | <https://www.linkedin.com/company/revenuecat/> |

### Tagging tips

- **Type "@" then the display name.** LinkedIn shows a dropdown — pick the
  person/page whose URL matches the table above.
- **Pages first, people second** in body copy reads cleaner; the algorithm
  weights mentions roughly equally.
- **Don't @-bomb.** 8–10 highly relevant tags > 20 marginal ones. If you have
  to choose, drop the partner orgs (Anthropic / Google Cloud / RevenueCat)
  before dropping the people who actually built or ran the buildathon.
- **First comment with the link** lets you also @-mention the same set so the
  notification graph doubles. Some posters duplicate the people tags in the
  comment to ensure they see it; that's a personal preference.

## Hashtags (LinkedIn)

LinkedIn hashtags do show up in feed surfaces, unlike Twitter's. Use 3–5:

`#Replit` `#Buildathon` `#OpenSource` `#LLM` `#ClaudeCode`

Optional supporting: `#AI` `#Hackathon` `#DeveloperCommunity` `#India`

---

## Universal copy notes

- The 10-Year Buildathon ends today, 2026-05-03 12:00 UTC. Posts about it
  are most useful before then; community judging extends past that.
- Numbers in the copy use the **initial-snapshot** count (2,217). The watcher
  is updating these live — by the time you post, the actual number will be
  higher. Pull a fresh count from `wiki/overview.md` if you want it accurate
  to the minute.
- If you want the post to be impressive without bragging, lead with the
  *problem* (4,000 submissions, no good way to navigate them), not with the
  *artifact*. Both networks reward problem-first framing in 2026.

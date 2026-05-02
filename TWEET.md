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

> Replit just turned 10. To celebrate, they made @Replit Agent free for 24
> hours and ran a buildathon with $100K+ in prizes. The result: 4,000+
> projects submitted in a single day.
>
> By the time you read this, the public gallery has well over 2,200 of those
> projects live. Each one is a screenshot, a tagline, and a demo link
> behind seeded random pagination. Beautiful for browsing one or two — but
> useless if you're a judge trying to shortlist, a builder looking for
> people working on similar problems, or anyone hoping to actually
> *understand* what shipped.
>
> So this weekend I open-sourced a small community tool to help everyone
> make sense of it.
>
> 𝗪𝗵𝗮𝘁 𝗶𝘁 𝗶𝘀
>
> A live, LLM-searchable wiki of every project submitted to the public Replit
> buildathons (Replit 10-Year + Agent 4 — 2,278 projects and counting at the
> time of writing). Built on Andrej Karpathy's "LLM Wiki" pattern: raw JSON
> in one place, grep-friendly markdown clustered into 22 themes, schema docs
> Claude can read, the whole thing point-an-agent-at-it queryable.
>
> Plus a continuous watcher that polls the public API every 5 minutes for
> the next 24 hours and writes an append-only event log of every change —
> new projects landing, descriptions edited, scores updating, awards being
> assigned. The wiki rebuilds automatically whenever something moves.
>
> 𝗪𝗵𝗼 𝗶𝘁'𝘀 𝗳𝗼𝗿
>
> • 𝗝𝘂𝗱𝗴𝗲𝘀 — every submission readable in one place by theme, creator, or tag
> • 𝗕𝘂𝗶𝗹𝗱𝗲𝗿𝘀 — find the other people working in your space; see what
>    "voice agent" or "Stripe-paywalled diagnostic" actually looks like
>    repeated 50 times across a corpus
> • 𝗥𝗲𝘀𝗲𝗮𝗿𝗰𝗵𝗲𝗿𝘀 𝗮𝗻𝗱 𝗲𝗱𝘂𝗰𝗮𝘁𝗼𝗿𝘀 — a snapshot of what 4,000 indie builders
>    decided was worth shipping the day Replit Agent went free
> • 𝗙𝘂𝘁𝘂𝗿𝗲 𝗯𝘂𝗶𝗹𝗱𝗮𝘁𝗵𝗼𝗻 𝗰𝗼𝗵𝗼𝗿𝘁𝘀 — concrete examples to learn from
>
> 𝗪𝗵𝗮𝘁'𝘀 𝗶𝗻 𝘁𝗵𝗲 𝗰𝗼𝗿𝗽𝘂𝘀
>
> Top clusters: AI agents (280), B2B SaaS (206), education (198), healthtech
> (185), finance (120), games (112), creative tools (88). The long tail is
> wild — a Socratic AI debugger that refuses to reveal the bug, a literacy
> app for deaf students with full ASL mode, a revenue-leak diagnostic that
> ships to a Stripe paywall on day one, a real-time collaborative
> brainstorming platform with structured methodologies (SCAMPER, SWOT,
> Brainwriting 6-3-5). Strong representation from India, MENA, and
> sub-Saharan Africa — many submissions are pointed at non-US markets.
>
> 𝗛𝗼𝘄 𝘁𝗼 𝘂𝘀𝗲 𝗶𝘁
>
> Clone the repo, open the wiki/ folder in Claude Code (or your favorite
> code agent), and ask. CLAUDE.md tells the agent how the layout works and
> how to cite findings. Sample queries: "what AI debugging tools were
> submitted to the 10-Year?", "three healthtech projects aimed at deaf or
> hard-of-hearing users?", "any agentic projects using Stripe + Replit
> Agent?". Plain grep works too — every project's full description is in
> markdown.
>
> 𝗪𝗵𝘆 𝗜 𝗯𝘂𝗶𝗹𝘁 𝘁𝗵𝗶𝘀
>
> A weekend project on the day Agent went free — both as a working example
> of what an AI agent and a few thousand lines of Python can produce, and
> because watching the buildathon gallery spin up was a reminder of how much
> creative energy gets lost in noise. The corpus deserved better navigation.
>
> Thanks to Jeremy Fritzhand and the team at VentureStudio @ Ahmedabad
> University for the ongoing nudge to ship in public. And huge thanks to
> the @Replit team for running an open public API — none of this would have
> been possible without it.
>
> 𝗥𝗲𝗽𝗼 𝗹𝗶𝗻𝗸 𝗶𝗻 𝘁𝗵𝗲 𝗰𝗼𝗺𝗺𝗲𝗻𝘁𝘀 👇 — MIT-licensed. Fork it, build on it,
> point your favorite agent at it. Issues and PRs welcome.
>
> Tagging: @Amjad Masad @Matt Palmer @Suraj Sharma @Faris Masad
> @Andrej Karpathy @Jeremy Fritzhand @VentureStudio @Ahmedabad University
> @Anthropic @Google Cloud @RevenueCat
>
> #Replit #Buildathon #OpenSource #LLM #ClaudeCode #Karpathy #VibeCoding

## First comment

> 🔗 https://github.com/adoistic/replit-buildathon-wiki
>
> Code, scrape, the LLM wiki, the live event log — all open and MIT-licensed.
> Issues and PRs welcome.
>
> If you're a 10-Year Buildathon submitter and your project's record looks
> off, the watcher is still running and will pick up your edits within
> 5 minutes. If you'd like to be highlighted in the synthesis/notable-builds
> page, drop me a line.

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

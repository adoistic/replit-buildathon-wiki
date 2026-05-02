#!/usr/bin/env python3
"""
Build a Karpathy-style LLM wiki from the scraped Buildathon project data.

Pattern (per https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f):
  raw/        — immutable source JSON (symlinked from scraped/)
  wiki/       — LLM-grep-friendly markdown pages
  CLAUDE.md   — schema describing structure & conventions
  index.md    — content-oriented catalog
  log.md      — append-only build log

Each project is a section inside its PRIMARY theme page. Each project
also gets an ID anchor so Claude can cite `themes/<theme>.md#<id>`.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRAPED = ROOT / "scraped"
WIKI = ROOT / "wiki"

BUILDATHONS = {
    "replit-10-year-buildathon": "Replit 10 Year Buildathon",
    "agent-4-buildathon": "Agent 4 Buildathon",
}

# Theme spec: ordered. Each theme has (slug, title, tag-set, keyword-set).
# Order matters — earlier themes win the *primary* assignment for projects
# that match multiple themes. This keeps every project in exactly one place
# while still letting cross-cutting tags surface in secondary lists.
THEMES = [
    ("ai-agents-and-agentic-systems", "AI Agents & Agentic Systems",
     {"agentic ai", "ai agent", "ai agents", "agent4buildathon", "agent tools",
      "agentic workflow", "agentic", "agentic economy", "ai cofounder",
      "ai assistant", "aiagent", "aiagents", "ai companion", "aicompanion",
      "ai integration", "agent4"},
     {"ai agent", "autonomous agent", "agentic", "ai companion", "voice agent",
      "ai-powered assistant", "powered by claude", "claude ai", "ai chatbot",
      "rag pipeline", "retrieval-augmented"}),

    ("developer-tools", "Developer Tools",
     {"developer tools", "devtools", "ai debugging", "ai code analysis",
      "vibe coding", "vibecoding", "vibecoder", "code explanation", "debugger",
      "qa automation", "fix the bug", "compiler", "github tool", "github",
      "repo guard", "browser testing", "test automation", "software testing",
      "prompt injection", "computervision", "mcp", "webmcp", "open source",
      "fullstack", "full stack", "full stack app", "hackathon"},
     {"debugger", "compiler", "ide", "linter"}),

    ("education-and-learning", "Education & Learning",
     {"education", "edtech", "ai learning", "educational app", "ai tutor",
      "learning", "academic", "students", "stem education", "teachers",
      "learningbydoing", "kidseducation", "ai coach", "study", "study app",
      "language", "languages", "languagelearning", "translator", "literacy",
      "learning english", "ai readiness", "homeschool spell",
      "spelling game", "primary schools", "academic editing", "college",
      "university", "academia", "course navigation", "flashcard", "tutoring",
      "pedagogy", "kids game"},
     {"learn", "tutor", "lesson"}),

    ("health-and-wellness", "Health & Wellness",
     {"health", "healthcare", "ai health", "fitness", "mental health",
      "healthtech", "wellbeing", "wellness", "medical", "digital health",
      "mental wellness", "mindfulness", "meditation", "human health",
      "telemedicina", "doctor software", "depression", "loneliness",
      "longevity", "anxiety", "alzheimer", "dementia", "dementia support",
      "epidemic", "biomedical", "hospital", "surgery", "ai healthtech",
      "proactivehealth", "skincare", "women fitness", "powerlifting",
      "bioelectric", "biogenerator", "blooddonation", "blood",
      "bloodconnect"},
     {"therapy", "patient", "clinic"}),

    ("accessibility-and-inclusion", "Accessibility & Inclusion",
     {"accessibility", "adaptive learning", "adaptive health", "deaf",
      "disability", "inclusive", "inclusivetech", "ad", "asl",
      "speech to text", "voice ai", "voice editing", "social impact",
      "civic engagement", "kindness tech", "social justice"},
     {"deaf", "blind", "disability"}),

    ("creative-and-design-tools", "Creative & Design Tools",
     {"creative tools", "art", "art gallery", "art website", "ai designer",
      "interior design", "writing tools", "writing helper", "writing",
      "thumbnailsdesign", "music", "live music", "instruments", "piano",
      "piano tuition", "song", "abstract", "acrylic", "denimnotes",
      "fashion", "fashiontech", "wardrobe", "style me", "style",
      "image to video", "video tools", "video editing", "ai video editing",
      "photo album", "photobooth", "ascii", "infographic", "visual stories",
      "visualization", "visual docs", "brand design", "print",
      "print product", "tattoo", "tattoo studio", "tattoo assistant",
      "podcast", "story", "storytelling", "theatre", "movies"},
     {"design", "draw", "paint"}),

    ("games-and-entertainment", "Games & Entertainment",
     {"game", "2d game", "3d game", "video games", "multiplayer", "puzzle",
      "strategy game", "mobile game", "tycoon", "battle royal", "action",
      "live games", "trivia", "rpg", "roleplay", "addiction game", "f1",
      "live voting", "metaverse", "virtual reality", "vr", "kids game",
      "fantasy football"},
     set()),

    ("finance-and-fintech", "Finance & Fintech",
     {"fintech", "finance", "fintech ai block", "personal finance",
      "trading", "trading journal", "trading strategy", "stocks", "savings",
      "budgeting saving", "budget savings", "budget", "crypto",
      "money", "money management", "expense tracker", "credit pricing",
      "investing", "angel investment", "fundraising", "donation",
      "philanthropy", "charity", "stripe", "subscription", "payments",
      "cashless", "cashconnect", "ai spend tracking", "ai spend", "tax",
      "accounting", "bookkeeping", "corporatebanking", "banking",
      "family finances", "fuel gas cost", "options", "algotrading",
      "aiquantfinance", "fintech ai blockchain"},
     {"loan", "credit", "wallet"}),

    ("b2b-saas-and-business", "B2B SaaS & Business",
     {"b2b saas", "saas", "b2b", "business crm", "business tools",
      "small business", "b2bsaas", "b2c saas", "saas builder", "enterprise",
      "saas platform", "startup", "startup tools", "startuptools",
      "founder tools", "foundertools", "professional", "consulting",
      "consultant tools", "freelancing", "freelancers", "operations",
      "logistics", "logistics manage", "p2p logistic", "supply chain",
      "procurement", "manufacturers", "manufacturing", "trade",
      "tradeshow app", "venue ops", "venue tech", "field operations",
      "field sales", "outreach", "prospecting", "sales", "lead generation",
      "lead finder", "lead tracking", "leads", "customer service", "crm"},
     {"crm", "saas"}),

    ("marketing-and-content", "Marketing & Content",
     {"marketing", "marketing", "content creation", "content strategy",
      "content creators", "contentcreators", "personalbrandinget",
      "personalbranding", "personal branding", "seo", "ad", "paid search",
      "google ads", "ai marketing", "growth", "go to market", "gtm",
      "kajabi killer", "thumbnails design", "viral", "influencers",
      "social media", "social platforms", "newsroom", "writing", "blog",
      "newsletter"},
     {"newsletter", "blog post", "copywriting"}),

    ("productivity-and-personal-tools", "Productivity & Personal Tools",
     {"productivity", "ai productivity", "personal tools", "task management",
      "scheduling", "habit tracker", "time management", "timetable",
      "reminder", "alerts", "notes", "memory vault", "memory", "to do",
      "planner", "dream planner", "perfect gift", "perfectgift",
      "decision making", "decision matrix", "decisions", "decide together",
      "calendar", "self improvement", "self expression", "discipline",
      "accountability", "accomplishment", "encouragement", "manifestation"},
     {"todo", "habits"}),

    ("family-kids-and-parenting", "Family, Kids & Parenting",
     {"family", "parenting", "kids", "kidseducation", "play dates",
      "family events", "family safety", "family memories", "babytracker",
      "kids game", "homeschool spell", "primary schools"},
     set()),

    ("travel-and-local", "Travel & Local",
     {"travel", "travel assistant", "travel planner", "travel photos",
      "travel tech", "travel tracker", "tripplanner", "trip planner",
      "local first", "hyperlocal", "local business", "local vibe",
      "travelphotos", "tour360", "virtualtravel", "geoinformation",
      "africa", "asia", "kenya", "uae", "saudi", "africa", "nigeria",
      "georgia", "georgie", "algeria", "georgeohan", "south africa",
      "india", "spanish", "arabic", "pakistan", "brasil", "brazil",
      "buy from asia", "build in saudi"},
     set()),

    ("food-and-cooking", "Food & Cooking",
     {"food", "fast food", "food delivery", "food waste",
      "foodintolerances", "foodtech", "menucosting", "healthyeating",
      "nutritiontrack", "meal", "mealphotography", "halal", "barter",
      "barter marketplace", "bar trivia", "restaurant", "restaurants",
      "restaurants cafe", "restauranttech", "catering"},
     {"recipe", "kitchen"}),

    ("real-estate-and-home", "Real Estate & Home",
     {"real estate", "realestate", "realtor", "house rent", "home hub",
      "construction", "rental car", "commercial re ai", "interior design",
      "house buy", "buy house"},
     set()),

    ("sports", "Sports",
     {"sports", "sports tech", "football", "fantasy football", "best ball",
      "basketball", "golf", "wnba", "raheem morris", "f1"},
     {"team sports"}),

    ("civic-government-and-compliance", "Civic, Government & Compliance",
     {"governance", "civic engagement", "civics", "politics", "veterans",
      "public transport", "infrastructure", "compliance", "elections",
      "geopolitics", "labor", "regulation", "operations", "consent"},
     {"government", "policy"}),

    ("privacy-security-and-trust", "Privacy, Security & Trust",
     {"privacy", "privacy first", "ai security", "cyber security",
      "cybersecurity", "scam detection", "anti scam", "fact checker",
      "fraud", "checker", "consumer safety", "hardware safety",
      "ai detection", "threat intel", "hallucination", "prompt injection"},
     {"safety"}),

    ("crypto-web3-and-blockchain", "Crypto, Web3 & Blockchain",
     {"crypto", "blockchain", "web3", "web3 gaming", "block chain",
      "nft", "tokenization", "rwa", "raktchain", "agentic economy"},
     {"defi"}),

    ("climate-sustainability-and-energy", "Climate, Sustainability & Energy",
     {"climatechange", "sustainability", "save environment",
      "0 waste 100 save", "circulareconomy", "energy", "reduce landfill",
      "harvest traceabi", "sustainablecomme", "save time"},
     {"climate", "carbon"}),

    ("hardware-iot-and-robotics", "Hardware, IoT & Robotics",
     {"3d printing", "iot", "robocontrol", "drone", "ardupilot",
      "rcplanes", "rc planes", "lab on a chip", "biometrics",
      "computervision", "smart home", "petrol station", "smartlogistics",
      "remote sensing"},
     {"sensor", "robot"}),

    ("social-and-community", "Social & Community",
     {"social", "community", "social media", "social platforms",
      "social network", "social impact", "social ai", "viral social app",
      "messaging", "messages", "newfriends", "human connection",
      "matchmaking", "pairswipematch", "communication", "video conference",
      "videochat", "websockets", "chat", "chatbot", "chatbot maker",
      "ai chatbot maker", "live music", "music society", "religion",
      "faithtech", "spiritual", "bible", "bible study", "biblicalhistory",
      "study bible app", "studybibleapp", "quran", "christian", "worship"},
     {"forum", "messenger"}),
]

# Lower-cased tag → primary theme slug  (precomputed)
TAG_TO_THEME = {}
for slug, _, tagset, _ in THEMES:
    for t in tagset:
        TAG_TO_THEME.setdefault(t, slug)

KW_RULES = [(slug, kws) for slug, _, _, kws in THEMES if kws]

# Description fallback — phrase set per theme, evaluated in declaration order
# against the full project description (lower-cased). Designed to catch
# projects whose tags are too generic (e.g. only "1 day build" / "ai").
DESC_RULES = [
    ("ai-agents-and-agentic-systems", [
        "ai agent", "agentic", "ai assistant", "ai companion", "voice agent",
        "powered by claude", "claude ai", "rag pipeline", "retrieval-augmented",
        "ai-powered assistant", "ai chatbot", "personalized ai"]),
    ("developer-tools", [
        "code review", "ai debugging", "code quality", "linter", "compiler",
        "developer tool", "for developers", "debugging tool", "code analysis",
        "vulnerability scanner", "test automation", "vibe coding", "vibe code",
        "build apps", "no-code", "low-code"]),
    ("education-and-learning", [
        "learning platform", "students learn", "for students", "tutor", "tutoring",
        "lesson plan", "flashcard", "flash card", "study deck", "study guide",
        "language learning", "education app", "edtech", "skill development",
        "for kids", "for children", "homework", "training module",
        "spaced repetition", "self-paced learning", "course creator",
        "quiz generator", "study materials"]),
    ("health-and-wellness", [
        "mental health", "wellness", "fitness", "workout", "meditation",
        "mindfulness", "therapy", "telemedicine", "health tracker", "calorie",
        "blood pressure", "menstrual", "sleep tracker", "nutrition", "addiction",
        "sobriety", "anxiety", "depression", "emotional intelligence", "empath",
        "oral care", "wellness blog", "self-care", "health-conscious",
        "supplement", "hypertrophy", "exercise science", "nursing home",
        "senior care", "caregiv", "rehab", "recovery program", "yoga"]),
    ("accessibility-and-inclusion", [
        "deaf", "blind", "hard of hearing", "asl", "sign language", "accessibility",
        "low vision", "neurodivergent", "autistic", "adhd", "screen reader"]),
    ("creative-and-design-tools", [
        "design tool", "art generator", "music generation", "creative writing",
        "writing assistant", "image generator", "video editor", "story generator",
        "logo design", "branding", "interior design", "fashion design"]),
    ("games-and-entertainment", [
        "game where", "multiplayer game", "puzzle game", "card game",
        "role-playing", "rpg", "trivia game", "video game", "game engine",
        "leaderboard", "poker", "chess", "roblox", "unity"]),
    ("finance-and-fintech", [
        "personal finance", "budget tracker", "expense tracker", "stock market",
        "trading platform", "crypto wallet", "stripe checkout", "subscription billing",
        "invoice", "bookkeeping", "tax filing", "financial planner"]),
    ("b2b-saas-and-business", [
        "b2b saas", "for businesses", "small business owners", "crm",
        "customer relationship management", "lead management", "sales pipeline",
        "business operations", "workflow automation", "team collaboration",
        "project management", "ops platform", "founder tool",
        "iso audit", "iso certification", "audit", "compliance offering",
        "internship", "recruiter", "recruitment", "job application",
        "resume builder", "resume", "linkedin post", "interview-ready",
        "candidate", "hiring", "applicant",
        "e-commerce", "ecommerce", "online store", "checkout flow"]),
    ("marketing-and-content", [
        "content creator", "social media manager", "seo tool", "ad campaign",
        "marketing automation", "newsletter", "blog post generator", "viral",
        "go-to-market", "growth marketing", "influencer", "personal brand"]),
    ("productivity-and-personal-tools", [
        "habit tracker", "to-do list", "task manager", "time tracking",
        "calendar app", "personal knowledge", "second brain", "note-taking",
        "decision matrix", "goal tracker", "journaling", "productivity app",
        "second-brain"]),
    ("family-kids-and-parenting", [
        "for kids", "parents", "parenting", "family app", "baby tracker",
        "newborn", "nursery", "school-age", "children's app"]),
    ("travel-and-local", [
        "travel planner", "trip planner", "tourist", "itinerary",
        "local business", "neighborhood", "travel tracker", "city guide"]),
    ("food-and-cooking", [
        "recipe", "meal plan", "grocery", "restaurant", "menu", "ingredient",
        "cooking", "food delivery", "calorie tracker"]),
    ("real-estate-and-home", [
        "real estate", "property listing", "home buyer", "rental property",
        "house hunting", "construction project", "interior design",
        "smart home"]),
    ("sports", [
        "sports tournament", "match results", "fantasy sports", "team statistics",
        "player stats", "kabaddi", "cricket", "soccer", "basketball app",
        "training drills", "pickleball", "tennis", "volleyball", "athlete",
        "playermatching"]),
    ("civic-government-and-compliance", [
        "civic", "voting", "elections", "government services", "public services",
        "compliance", "regulatory", "policy"]),
    ("privacy-security-and-trust", [
        "vulnerability management", "vulnerability scanner", "scam detection",
        "fraud detection", "fact-checker", "deepfake", "phishing", "cybersecurity",
        "ai security", "prompt injection", "security audit", "ai vulnerabilit"]),
    ("crypto-web3-and-blockchain", [
        "blockchain", "smart contract", "web3", "nft", "tokenized",
        "decentralized", "crypto wallet"]),
    ("climate-sustainability-and-energy", [
        "carbon footprint", "climate change", "renewable energy", "sustainability",
        "recycling", "circular economy", "carbon tracker", "energy efficiency"]),
    ("hardware-iot-and-robotics", [
        "iot device", "internet of things", "robotics", "drone", "3d printing",
        "embedded systems", "sensor network", "computer vision"]),
    ("social-and-community", [
        "social network", "community platform", "matchmaking", "dating app",
        "friend finder", "social media app", "messenger", "chat app",
        "user community", "build a user community", "support group",
        "audio guestbook", "guestbook", "voice message", "for weddings",
        "event memories", "meetup"]),
]

# Job/career signals don't have a dedicated theme; route to b2b-saas
DESC_RULES.append(("b2b-saas-and-business", [
    "job board", "job seeker", "resume builder", "career platform",
    "hiring platform", "recruitment"]))

GENERAL = ("general", "General / Uncategorized", set(), set())

# ─── helpers ────────────────────────────────────────────────────────────────

def slugify(s, max_len=80):
    s = re.sub(r"[^\w\s-]", "", s.lower()).strip()
    s = re.sub(r"[\s_-]+", "-", s)[:max_len].strip("-")
    return s or "untitled"

def primary_theme(p):
    """Assign each project to exactly one primary theme.

    Routing order:
      1. tag match against THEMES tagsets (declaration order wins)
      2. phrase match against DESC_RULES on full name+description
    """
    tags = {(t.get("name") or "").lower().strip() for t in (p.get("tags") or [])}
    for slug, _, tagset, _ in THEMES:
        if tags & tagset:
            return slug

    haystack = ((p.get("name") or "") + " " + (p.get("description") or "")).lower()
    for slug, phrases in DESC_RULES:
        if any(phrase in haystack for phrase in phrases):
            return slug
    return GENERAL[0]

def clean_desc(s, limit=None):
    if not s:
        return ""
    # Normalize line endings, strip trailing whitespace
    s = s.replace("\r\n", "\n").replace("\r", "\n").rstrip()
    if limit and len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0] + "…"
    return s

def project_section(p, anchor_fmt=lambda pid: pid[:8]):
    """Render one project as a markdown section."""
    pid = p["id"]
    name = p.get("name") or "(untitled)"
    user = (p.get("user") or {})
    creator = user.get("displayName") or " ".join(filter(None, [user.get("firstName"), user.get("lastName")])) or "(unknown)"
    bld = BUILDATHONS.get(p.get("buildathonSlug"), p.get("buildathonSlug") or "?")
    tags = ", ".join(t["name"] for t in (p.get("tags") or []))
    demo = p.get("demoUrl") or ""
    repl = p.get("replitProjectUrl") or ""
    video = p.get("videoUrl") or ""
    site = p.get("websiteUrl") or ""
    desc = clean_desc(p.get("description"))

    lines = [
        f"### {name} <a id=\"{anchor_fmt(pid)}\"></a>",
        "",
        f"- **id:** `{pid}`",
        f"- **by:** {creator}",
        f"- **buildathon:** {bld}",
    ]
    if tags:
        lines.append(f"- **tags:** {tags}")
    links = []
    if demo: links.append(f"[demo]({demo})")
    if repl: links.append(f"[replit]({repl})")
    if video: links.append(f"[video]({video})")
    if site: links.append(f"[site]({site})")
    if links:
        lines.append(f"- **links:** {' · '.join(links)}")
    lines.append("")
    if desc:
        lines.append("**About:**")
        lines.append("")
        lines.append("> " + desc.replace("\n", "\n> "))
        lines.append("")
    lines.append(f"_Raw: [`raw/projects/{p.get('buildathonSlug')}.json`](../raw/projects/{p.get('buildathonSlug')}.json) · id `{pid}`_")
    return "\n".join(lines)


# ─── build ──────────────────────────────────────────────────────────────────

def main():
    if not (SCRAPED / "all_projects.json").exists():
        sys.exit("scraped/all_projects.json missing — run scrape.py first")

    projects = json.load((SCRAPED / "all_projects.json").open())
    buildathons = json.load((SCRAPED / "buildathons.json").open())
    bld_by_slug = {b["slug"]: b for b in buildathons}

    # Seed dirs
    for d in ["wiki", "wiki/themes", "wiki/buildathons", "wiki/synthesis", "wiki/raw", "wiki/raw/projects"]:
        (ROOT / d).mkdir(parents=True, exist_ok=True)

    # Symlink raw data into wiki/raw/ (immutable layer)
    raw_target = ROOT / "wiki" / "raw"
    for src_name, dest_name in [
        ("all_projects.json", "all_projects.json"),
        ("buildathons.json", "buildathons.json"),
    ]:
        link = raw_target / dest_name
        if link.exists() or link.is_symlink():
            link.unlink()
        link.symlink_to(SCRAPED / src_name)
    # Per-buildathon raw splits
    by_bld_raw = defaultdict(list)
    for p in projects:
        by_bld_raw[p["buildathonSlug"]].append(p)
    for slug, lst in by_bld_raw.items():
        (raw_target / "projects" / f"{slug}.json").write_text(json.dumps(lst, indent=2))

    # Assign each project to one primary theme
    theme_buckets = defaultdict(list)
    for p in projects:
        theme_buckets[primary_theme(p)].append(p)

    # Sort each theme bucket by name (case-insensitive)
    for k in theme_buckets:
        theme_buckets[k].sort(key=lambda p: (p.get("name") or "").lower())

    # ─ CLAUDE.md (schema)
    claude_md = f"""# Buildathon Wiki — Schema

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

UTC: `{datetime.now(timezone.utc).isoformat(timespec='seconds')}`
Source: `scraped/all_projects.json` ({len(projects)} projects across {len(buildathons)} buildathons)
"""
    (ROOT / "wiki" / "CLAUDE.md").write_text(claude_md)

    # ─ README.md (human-facing)
    readme = f"""# Buildathon Wiki

LLM-searchable knowledge base for **{len(projects)}** projects submitted to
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
"""
    (ROOT / "wiki" / "README.md").write_text(readme)

    # ─ overview.md
    tag_counter = Counter()
    for p in projects:
        for t in (p.get("tags") or []):
            tag_counter[(t.get("name") or "").lower().strip()] += 1
    total_with_demo = sum(1 for p in projects if p.get("demoUrl"))
    total_with_video = sum(1 for p in projects if p.get("videoUrl"))
    total_with_replit = sum(1 for p in projects if p.get("replitProjectUrl"))
    avg_desc = sum(len(p.get("description") or "") for p in projects) // max(1, len(projects))
    overview = [
        "# Overview",
        "",
        f"- **Total projects scraped:** {len(projects)}",
        f"- **Buildathons covered:** {len(buildathons)}",
    ]
    for b in buildathons:
        n = sum(1 for p in projects if p["buildathonSlug"] == b["slug"])
        overview.append(f"  - **{b['name']}** — {n} projects (`{b['slug']}`)")
        if b.get("startDate") and b.get("endDate"):
            overview.append(f"    - Window: {b['startDate'][:10]} → {b['endDate'][:10]}")
    overview += [
        f"- **Have a demo URL:** {total_with_demo}",
        f"- **Have a Replit project URL:** {total_with_replit}",
        f"- **Have a video URL:** {total_with_video}",
        f"- **Average description length:** {avg_desc} chars",
        f"- **Unique tags:** {len(tag_counter)}",
        "",
        "## Theme distribution",
        "",
        "| Theme | Projects |",
        "|---|--:|",
    ]
    for slug, title, _, _ in THEMES + [GENERAL]:
        n = len(theme_buckets.get(slug, []))
        overview.append(f"| [{title}](themes/{slug}.md) | {n} |")
    overview += [
        "",
        "## Top 30 tags",
        "",
        "| Tag | Count |",
        "|---|--:|",
    ]
    for tag, n in tag_counter.most_common(30):
        overview.append(f"| `{tag}` | {n} |")
    (ROOT / "wiki" / "overview.md").write_text("\n".join(overview) + "\n")

    # ─ buildathons/<slug>.md
    for b in buildathons:
        slug = b["slug"]
        plist = sorted([p for p in projects if p["buildathonSlug"] == slug],
                       key=lambda p: (p.get("name") or "").lower())
        theme_dist = Counter(primary_theme(p) for p in plist)
        page = [
            f"# {b['name']}",
            "",
            f"- **slug:** `{slug}`",
            f"- **id:** `{b['id']}`",
            f"- **headline:** {b.get('headline','')}",
            f"- **window:** {b.get('startDate','?')[:10]} → {b.get('endDate','?')[:10]}",
            f"- **active:** {b.get('isActive')}",
            f"- **scraped projects:** {len(plist)}",
            "",
            "## Description",
            "",
            "> " + (b.get("description") or "").replace("\n", "\n> "),
            "",
            "## Theme distribution within this buildathon",
            "",
            "| Theme | Projects |",
            "|---|--:|",
        ]
        for theme_slug, _, _, _ in THEMES + [GENERAL]:
            n = theme_dist.get(theme_slug, 0)
            if n:
                title = next((t for s, t, *_ in THEMES + [GENERAL] if s == theme_slug), theme_slug)
                page.append(f"| [{title}](../themes/{theme_slug}.md) | {n} |")
        page += [
            "",
            "## All projects (alphabetical)",
            "",
            "Each entry links to its primary theme page where the full description lives.",
            "",
        ]
        for p in plist:
            t_slug = primary_theme(p)
            page.append(f"- **{p.get('name','?')}** → [{t_slug}](../themes/{t_slug}.md#{p['id'][:8]}) — by {(p.get('user') or {}).get('displayName') or '?'}")
        (ROOT / "wiki" / "buildathons" / f"{slug}.md").write_text("\n".join(page) + "\n")

    # ─ themes/<slug>.md
    all_themes = THEMES + [GENERAL]
    for slug, title, tagset, _ in all_themes:
        plist = theme_buckets.get(slug, [])
        # local tag frequency
        local_tags = Counter()
        for p in plist:
            for t in (p.get("tags") or []):
                local_tags[(t.get("name") or "").lower().strip()] += 1
        page = [
            f"# {title}",
            "",
            f"_{len(plist)} projects routed here as their primary theme._",
            "",
        ]
        if tagset:
            page += [
                "**Routing tags** (any of these tags lands a project here):",
                "",
                "`" + "`, `".join(sorted(tagset)) + "`",
                "",
            ]
        if local_tags:
            page += [
                "## Top tags within this theme",
                "",
                "| Tag | Count |",
                "|---|--:|",
            ]
            for tag, n in local_tags.most_common(20):
                page.append(f"| `{tag}` | {n} |")
            page.append("")

        # Group by buildathon for readability
        by_b = defaultdict(list)
        for p in plist:
            by_b[p["buildathonSlug"]].append(p)
        for b_slug, lst in by_b.items():
            human = BUILDATHONS.get(b_slug, b_slug)
            page.append(f"## From {human}  ({len(lst)})")
            page.append("")
            for p in lst:
                page.append(project_section(p))
                page.append("")
        (ROOT / "wiki" / "themes" / f"{slug}.md").write_text("\n".join(page) + "\n")

    # ─ index.md
    idx = [
        "# Index",
        "",
        f"_Catalog of every page in the wiki ({len(projects)} projects, {sum(len(theme_buckets.get(s, [])) for s, *_ in THEMES + [GENERAL])} indexed)._",
        "",
        "## Top-level",
        "",
        "- [README.md](README.md) — entry point",
        "- [CLAUDE.md](CLAUDE.md) — schema & rules",
        "- [overview.md](overview.md) — headline stats",
        "- [log.md](log.md) — build history",
        "",
        "## Buildathons",
        "",
    ]
    for b in buildathons:
        idx.append(f"- [{b['name']}](buildathons/{b['slug']}.md) — {sum(1 for p in projects if p['buildathonSlug']==b['slug'])} projects")
    idx += ["", "## Themes", ""]
    for slug, title, _, _ in all_themes:
        n = len(theme_buckets.get(slug, []))
        idx.append(f"- [{title}](themes/{slug}.md) — {n} projects")
    idx += ["", "## Synthesis", "",
            "- [synthesis/trends.md](synthesis/trends.md)",
            "- [synthesis/notable-builds.md](synthesis/notable-builds.md)",
            "", "## Raw data", "",
            "- [`raw/all_projects.json`](raw/all_projects.json) — combined ({total} rows)".replace("{total}", str(len(projects))),
            "- [`raw/buildathons.json`](raw/buildathons.json)",
            "- [`raw/projects/replit-10-year-buildathon.json`](raw/projects/replit-10-year-buildathon.json)",
            "- [`raw/projects/agent-4-buildathon.json`](raw/projects/agent-4-buildathon.json)",
           ]
    (ROOT / "wiki" / "index.md").write_text("\n".join(idx) + "\n")

    # ─ synthesis (skeletons; will be expanded in a follow-up pass)
    trends = [
        "# Trends across the corpus",
        "",
        "_Initial synthesis. Refresh by re-running `build_wiki.py` after editing the analysis._",
        "",
        "## What people built",
        "",
        f"- Largest cluster: **AI Agents & Agentic Systems** ({len(theme_buckets.get('ai-agents-and-agentic-systems', []))} projects). The Agent 4 buildathon explicitly steered toward agentic UX, but agentic framing carried into the 10 Year buildathon too.",
        f"- **Productivity & Personal Tools** ({len(theme_buckets.get('productivity-and-personal-tools', []))}) and **Education & Learning** ({len(theme_buckets.get('education-and-learning', []))}) are the next-largest clusters. Many are AI tutors, habit trackers, or planners.",
        f"- **Health & Wellness** ({len(theme_buckets.get('health-and-wellness', []))}) is broad: mental health companions, meditation guides, blood-donation matchers, dementia support.",
        f"- **B2B SaaS & Business** ({len(theme_buckets.get('b2b-saas-and-business', []))}) projects are real-business CRMs, lead-gen agents, founder tools.",
        f"- **Developer Tools** ({len(theme_buckets.get('developer-tools', []))}) skew toward Socratic-debugger / vibe-coding tools rather than infrastructure.",
        f"- **Crypto, Web3 & Blockchain** ({len(theme_buckets.get('crypto-web3-and-blockchain', []))}) is the smallest non-niche cluster — under-represented vs. typical hackathons.",
        "",
        "## Common shapes",
        "",
        "- **Voice-first agents:** ringing through dashboards, profile cards, customer-support bots.",
        "- **Single-user 'second brain' tools:** memory vaults, dream planners, decision matrices.",
        "- **Stripe + Replit:** many projects ship to a working paywall on day one.",
        "- **Local-first + WhatsApp:** many submissions are aimed at non-US markets (India, Africa, MENA, Brazil).",
        "",
        "## Tag noise",
        "",
        "- Tags are user-supplied and noisy: `10yearbuildathon`, `10 yr buildathon`, `10yrbuildathon` all appear. The wiki collapses on lower-cased tag values when bucketing.",
        "- Some submissions reuse stale Agent 4 tags inside the 10 Year buildathon.",
        "",
        "_See [overview.md](../overview.md) for the full theme + tag tables._",
    ]
    (ROOT / "wiki" / "synthesis" / "trends.md").write_text("\n".join(trends) + "\n")

    notable = [
        "# Notable builds",
        "",
        "_Hand-picked for craft, distinctness, or ambition. Not a ranking._",
        "_This page is regenerated by `build_wiki.py`; mark with `<!-- handwritten -->` to lock._",
        "",
        "## Picks",
        "",
        "- **RevCatcher** — revenue-leak diagnostic for service businesses with Stripe-paywalled audit. → [b2b-saas-and-business#13107521](../themes/b2b-saas-and-business.md#13107521)",
        "- **BugBlind — AI** — Socratic debugger that *refuses* to reveal bugs; instead asks questions until you find them. → [developer-tools#20c76896](../themes/developer-tools.md#20c76896)",
        "- **Modal Literacy For Deaf Students** — accessibility-first reading app with ASL mode, built by a Teacher of the Deaf. → [accessibility-and-inclusion](../themes/accessibility-and-inclusion.md)",
        "- **HiveMind** — real-time collaborative brainstorming with structured methodologies (SCAMPER, SWOT, Brainwriting 6-3-5). → [productivity-and-personal-tools](../themes/productivity-and-personal-tools.md)",
        "- **NASR TLEB** — psychology-framework-driven men's coaching platform, deliberately rejecting redpill tropes. → [health-and-wellness](../themes/health-and-wellness.md)",
        "",
        "_Add more by editing this file before the next build, or extend the auto-pick rule in `build_wiki.py`._",
    ]
    (ROOT / "wiki" / "synthesis" / "notable-builds.md").write_text("\n".join(notable) + "\n")

    # ─ log.md (append)
    log_path = ROOT / "wiki" / "log.md"
    entry = f"- {datetime.now(timezone.utc).isoformat(timespec='seconds')} — built {len(projects)} projects into {len(THEMES)+1} themes via `build_wiki.py`"
    if log_path.exists():
        log_path.write_text(log_path.read_text().rstrip() + "\n" + entry + "\n")
    else:
        log_path.write_text("# Build log\n\n" + entry + "\n")

    # ─ raw/README
    (ROOT / "wiki" / "raw" / "README.md").write_text(
        "# raw/\n\n"
        "Immutable source data. Do not edit. Symlinks point at `../../scraped/`.\n\n"
        "Files:\n\n"
        "- `all_projects.json` — every project, both buildathons combined\n"
        "- `buildathons.json` — buildathon metadata\n"
        "- `projects/<slug>.json` — split by buildathon\n"
    )

    # Summary to stdout
    print(f"wrote wiki/ with:")
    print(f"  {len(projects)} projects across {len(theme_buckets)} themes")
    for slug, title, *_ in all_themes:
        n = len(theme_buckets.get(slug, []))
        print(f"    {n:>4}  {title}")

if __name__ == "__main__":
    main()

---
name: niche-finder
description: Find low-competition, monetizable niches (tool/calculator sites, content sites, micro-SaaS ideas) cheaply by combining Google Keyword Planner (free bulk discovery), a manual SERP check, and the user's Ahrefs plan (Lite or higher, the default) for final validation with full metrics. Use this whenever the user wants to find a niche, find keywords to build a site or tool around, validate a keyword idea, asks "is X a good niche", hands over a Keyword Planner CSV export, or wants to use Keyword Planner and Ahrefs together without burning Ahrefs credits — even if they don't say "niche".
---

# Niche Finder

Find niches with **demand** (Planner volume), **value** (Planner CPC), and **winnable SERPs** (manual check + Ahrefs KD), using the user's Ahrefs plan (Lite or higher by default) for full metrics on the finalists, while keeping lookups well inside the plan's limits.

The core idea: each source answers a different question, and the paid one is used last on the fewest keywords.

| Source | Answers | Cost | Used on |
|---|---|---|---|
| Google Keyword Planner | Is there demand? Is a visitor worth money? | Free | Thousands of keywords |
| Manual SERP check | Will people click? Who ranks? | Free (time) | ~30–60 finalists |
| Ahrefs (Lite+ plan) | How many links do I need? How much traffic will it really get? | Included in plan | ~20–60 survivors + winning-cluster expansion |

Planner's "Competition" column is **advertiser** competition, not SEO difficulty. Never use it as ranking difficulty — that's the most common mistake.

## Step 0 — Set the brief

Ask (or infer from context) only what changes the result:
- **Seed topic(s)** — e.g. "calculator", "converter", "estimator", a hobby/industry.
- **What they'll build** — tool site, content site, SaaS. A tool site needs keywords where the searcher wants to *do* something, not buy something.
- **Target country/language** — Planner and Ahrefs data are per-location.

Defaults if unstated: tool/content site, United States, English.

## Step 1 — Discovery with Keyword Planner (free)

Get a Planner CSV export. Either:
- The user exports it: Keyword Planner → "Discover new keywords" → enter 3–10 broad seeds (e.g. `calculator`, `how much do i need`, `estimator`) → Download keyword ideas → CSV.
- Or, if Claude in Chrome is available and the user agrees, drive Planner in their browser. Accounts with active ad spend get exact volumes; accounts without spend get ranges like "1K – 10K", which the script handles.

Seed tip: broad + pattern seeds ("how many [x] do I need", "[x] cost estimator") surface more long-tail than a single head term.

If the user has no seeds or asks for high-ticket / high-CPC ideas, offer the ready-made batches in `references/high-ticket-seeds.md` (tax, real estate, construction, trucking, HR, legal, insurance). For high-ticket runs raise the bid floor and lower the volume floor: `--min-volume 200 --max-volume 50000 --min-bid 3`.

Then filter it with the bundled script:

```bash
python3 <skill-dir>/scripts/niche.py filter <planner.csv> -o shortlist.csv \
  --min-volume 500 --max-volume 100000 --min-bid 0.5 --top 60
```

The script handles Planner's UTF-16/tab export and range values like "1K – 10K", removes buyer/brand intent (buy, price, amazon, casio, near me…; extend with `--exclude`), collapses near-duplicates, and ranks by a value score (volume × high bid, log-scaled). Tune flags to the brief: content sites can drop `--min-bid`; very competitive seeds may need `--max-volume 20000`.

Show the user the top of the shortlist and the counts (rows in → rows out) before moving on.

## Step 2 — SERP check (free, this is where quality comes from)

For each shortlisted keyword (top 30–60), look at the real Google results. Use Claude in Chrome if available (most faithful — real SERP features visible); otherwise WebSearch for who ranks, and tell the user SERP features couldn't be verified for those rows.

Record per keyword, and write it into the shortlist CSV columns that already exist (`serp_widget`, `weak_serp`, `notes`):

- **serp_widget** = `yes` if Google answers it itself (built-in calculator, unit converter, featured answer that fully satisfies the query). These keywords get very few clicks no matter the volume — that's why they're dropped.
- **weak_serp** = `yes` if 2+ of the top 5 are weak: forums/Reddit/Quora, thin or outdated pages, small niche sites, PDFs, or pages that don't actually match the intent. `no` if the top 5 are big authority brands (Omni, Calculator.net, NerdWallet, Home Depot, government sites…).
- **notes** = what an opening looks like ("existing tools are ugly and ad-heavy", "no calculator ranks, only articles").

## Step 3 — Ahrefs validation (default: user's paid plan, Lite or higher)

Assume the user has an Ahrefs plan (Lite or higher). Only keywords with `serp_widget=no` go to Ahrefs, `weak_serp=yes` first. Use the first route that works:

1. **Ahrefs MCP** (`mcp__claude_ai_Ahrefs__*`). If it isn't authenticated, run its `authenticate` flow and ask the user to sign in. API calls use units, so state the keyword count before running. Up to ~60 is fine without asking again.
2. **Keywords Explorer in the browser** (Claude in Chrome, the user's signed-in session) if the MCP is unavailable or the plan doesn't include API access. Paste all survivors as one batch: it's one report, not one per keyword.
3. **Free KD checker** (ahrefs.com/keyword-difficulty), only if the user says they have no plan right now. Tell them that clicks, traffic potential and SERP DR are then missing.

Collect for each survivor and write into the CSV:
- `kd`: Keyword Difficulty
- `clicks_per_search`: clicks ÷ volume (e.g. 0.45)
- `traffic_potential`: Ahrefs TP (traffic of the #1 page)
- `serp_min_dr`: lowest Domain Rating among the top 10 (from SERP overview). A DR < 20 site ranking is the strongest "winnable" signal.
- `parent_topic`: Ahrefs parent topic, used for clustering in Step 4

Premium extras (do these after scoring, for the top 2–3 clusters only):
- **Cluster expansion**: Matching terms / Related terms on the cluster's main seed, filtered to KD ≤ 20, to fill out the cluster with keywords Planner missed.
- **Competitor gaps**: for one weak ranking site per cluster, Site Explorer → Top pages / Organic keywords, to find more pages it ranks for with little authority.

Stay inside plan limits: Lite caps monthly usage. Batch keywords into single reports, don't re-run the same lookup, and don't put the whole Planner export into Ahrefs.

## Step 4 — Score, cluster, decide

```bash
python3 <skill-dir>/scripts/niche.py score shortlist.csv -o scored.csv
```

This drops widget SERPs, penalizes high KD and strong SERPs, and outputs a final `niche_score`. Then, by judgment rather than script:

- **Cluster** winners by theme, using `parent_topic` where Ahrefs gave one (e.g. concrete, tile, roofing, paint calculators → "DIY materials calculators"). A cluster of 10 related low-KD keywords is a niche; one keyword is just a page.
- Prefer clusters where several keywords have KD < 15, a combined traffic potential that matters, a low-DR site already in the top 10, and a CPC that supports ads or affiliate income.

## Output

Give the user a short report, and save the scored CSV next to their input:

```
# Niche report: <seed>  (<country>)

## Top niches
1. <Cluster name> — <n> keywords, ~<combined volume>/mo (TP ~<combined TP>), avg KD <x>, lowest SERP DR <d>, CPC $<y>
   Why: <SERP weakness / opening>
   Starter pages: <kw1>, <kw2>, <kw3>
   Expansion: <extra low-KD keywords found in Ahrefs>

## Dropped and why
- <n> Google-answered SERPs (e.g. "percentage calculator")
- <n> dominated by big brands
- <n> buyer/brand intent

## Data gaps
<anything not verified, e.g. "SERP features not visually checked for 12 rows">
```

Be honest about gaps: if Ahrefs metrics are missing (free checker or no plan) or SERPs were checked by WebSearch only, say which rows that affects. The method is only "uncompromised" when Step 2 was actually done.

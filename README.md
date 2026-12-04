# Niche Finder: a Claude Code skill

Find **low-competition, monetizable niches** for calculator/tool sites, content sites and micro-SaaS. It combines free **Google Keyword Planner** data, a real **SERP check**, and your **Ahrefs** plan, and it uses Ahrefs last, on the fewest keywords, so you don't burn credits.

> Each source answers a different question. The paid one is used last.

| Source | Answers | Cost | Used on |
|---|---|---|---|
| Google Keyword Planner | Is there demand? Is a visitor worth money? | Free | Thousands of keywords |
| Manual SERP check | Will people click? Who ranks? | Free (time) | ~30–60 finalists |
| Ahrefs (Lite+) | How many links do I need? Real traffic? | Your plan | ~20–60 survivors |

It also avoids the most common mistake: Planner's **"Competition" column is advertiser competition, not SEO difficulty.**

---

## Install

### Option A: plugin (recommended)

Inside Claude Code:

```
/plugin marketplace add Mohammadalipanhwar11/niche-finder
/plugin install niche-finder@niche-finder
```

### Option B: copy the skill manually

```bash
git clone https://github.com/Mohammadalipanhwar11/niche-finder.git
mkdir -p ~/.claude/skills
cp -R niche-finder/skills/niche-finder ~/.claude/skills/
```

To install it for a single project only, copy it to `.claude/skills/` in that project instead.

**Requirements:** Python 3.8+ (standard library only, nothing to `pip install`). Optional: a Google Ads account for Keyword Planner, an Ahrefs plan (or the free KD checker), and Claude in Chrome for automated SERP checks.

---

## Usage

Just ask Claude in plain language. The skill triggers on its own:

- "Find me a niche for a calculator site"
- "Is *IFTA calculator* a good niche?"
- "Here's my Keyword Planner export, find the winners" (attach the CSV)
- "Give me high-ticket seed topics" (uses the built-in seed list)

Or call it directly: `/niche-finder trucking calculators, US`

### The workflow

1. **Brief:** seed topics, what you'll build (tool / content / SaaS), and country.
2. **Discovery:** export keyword ideas from Keyword Planner and filter them with the bundled script.
3. **SERP check:** mark Google-answered queries (widgets) and weak SERPs (forums, thin pages, small sites).
4. **Ahrefs:** KD, clicks per search, traffic potential, lowest DR in the top 10, parent topic. Survivors only.
5. **Score & cluster:** group the winners into niches and get a short report with starter pages.

### The script on its own

```bash
# Planner CSV (UTF-16/tab or CSV, range values like "1K – 10K" ok) -> ranked shortlist
python3 skills/niche-finder/scripts/niche.py filter planner.csv -o shortlist.csv \
  --min-volume 500 --max-volume 100000 --min-bid 0.5 --top 60

# After filling serp_widget / weak_serp / kd / ... columns -> final ranking
python3 skills/niche-finder/scripts/niche.py score shortlist.csv -o scored.csv
```

`filter` drops buyer/brand intent (`buy`, `price`, `amazon`, `near me`… extend with `--exclude`), collapses near-duplicates, and ranks by a value score (volume × high bid, log-scaled). `score` drops widget SERPs, penalizes high KD and strong SERPs, and flags rows that are still unverified.

---

## High-ticket seed topics

[`skills/niche-finder/references/high-ticket-seeds.md`](skills/niche-finder/references/high-ticket-seeds.md) has 8 ready-to-paste Keyword Planner batches with high CPCs and searchers who will pay:

| Batch | Examples |
|---|---|
| Contractor & construction | roofing estimate, HVAC load calculation, mechanic's lien deadline |
| Trucking & logistics | IFTA calculator, freight rate calculator, cost per mile trucking |
| Employer / HR compliance | overtime calculator by state, prevailing wage, FMLA eligibility |
| Tax & accounting | cost segregation calculator, 1031 exchange, R&D tax credit |
| Real estate investing | DSCR loan calculator, BRRRR calculator, property tax appeal |
| Insurance & benefits | ACA subsidy calculator, Medicare IRMAA, HSA calculator |
| Legal (hard SERPs) | personal injury settlement calculator, child support calculator |
| Pattern seeds | `[x] cost estimator`, `[x] by state`, `[x] eligibility` |

For these runs, use `--min-volume 200 --max-volume 50000 --min-bid 3`.

---

## Repo layout

```
.claude-plugin/
  plugin.json           # plugin manifest
  marketplace.json      # lets anyone /plugin marketplace add this repo
skills/niche-finder/
  SKILL.md              # the workflow Claude follows
  scripts/niche.py      # filter + score helper (stdlib only)
  references/high-ticket-seeds.md
```

## Contributing

Issues and PRs are welcome, especially:

- new seed batches for other industries or countries
- better buyer/brand exclusion terms
- scoring tweaks, backed by real niches you've validated

Please keep `niche.py` dependency-free.

## License

Proprietary. See [LICENSE](LICENSE). Personal use only; redistribution and resale are not permitted.

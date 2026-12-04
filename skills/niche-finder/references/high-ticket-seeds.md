# High-ticket seed topics

Ready-made seed batches for Google Keyword Planner's "Discover new keywords". Each batch is sized for one Planner run (paste the whole line). "High-ticket" means two things: high advertiser bids ($5–$50+ CPC) **and** a searcher, often a business or professional, who would pay for a tool, not only click an ad.

Recommended filter for these runs (high-CPC B2B keywords usually have lower volume):

```bash
python3 scripts/niche.py filter planner.csv -o shortlist.csv \
  --min-volume 200 --max-volume 50000 --min-bid 3 --top 60
```

| # | Batch | CPC | SERP difficulty | Data moat | Run order |
|---|---|---|---|---|---|
| 3 | Contractor & construction | High | Medium | Regional material/labor pricing, lien rules | 1st |
| 4 | Trucking & logistics | High | Low–medium | Diesel feeds, lane rates, IFTA tables | 1st |
| 5 | Employer / HR compliance | High | Medium | 50-state labor law & wage tables | 1st |
| 1 | Tax & accounting | Very high | Medium–high | Yearly, state-specific tax rules | 2nd |
| 2 | Real estate investing | High | Medium–high | Rent, comps, tax data by ZIP | 2nd |
| 7 | Insurance & benefits | Very high | High | Plan/subsidy tables | 3rd |
| 6 | Legal | Highest | Very high (YMYL) | State statutes | Last / optional |

---

## Batch 1: Tax & accounting

```
cost segregation calculator, 1031 exchange calculator, R&D tax credit calculator, sales tax nexus, payroll tax calculator, depreciation schedule, quarterly estimated tax, S corp salary calculator, ERC eligibility, business valuation calculator
```

Why: business owners and CPAs; rules change yearly and differ by state, so tools stay hard to copy.

## Batch 2: Real estate investing

```
rental property calculator, DSCR loan calculator, BRRRR calculator, cap rate calculator, property tax appeal, short term rental revenue estimator, fix and flip calculator, house hacking calculator, seller financing calculator
```

Why: investors pay for deal analysis; live rent/comp/tax data by ZIP is the moat.

## Batch 3: Contractor & construction estimating

```
roofing estimate, HVAC load calculation, solar panel estimator, electrical load calculator, construction bid estimator, concrete estimator, drywall estimate, change order, contractor markup calculator, mechanic's lien deadline
```

Why: contractors bid on jobs worth thousands; regional pricing and lien deadlines by state are real backend data.

## Batch 4: Trucking & logistics

```
freight rate calculator, IFTA calculator, cost per mile trucking, owner operator calculator, LTL freight class, detention time calculator, dispatch rate, fuel surcharge calculator
```

Why: owner-operators and small fleets run on thin margins and use tools daily; big finance brands don't dominate these SERPs.

## Batch 5: Employer, HR & compliance

```
employee cost calculator, overtime calculator by state, workers comp cost estimator, FMLA eligibility, prevailing wage, contractor vs employee test, PTO accrual calculator, final paycheck law by state
```

Why: small employers fear compliance mistakes; 50-state rules make good programmatic pages.

## Batch 6: Legal (highest CPC, hardest SERPs)

```
personal injury settlement calculator, child support calculator, alimony calculator, workers comp settlement calculator, statute of limitations by state, probate cost calculator, spousal support estimator
```

Warning: YMYL and law firms bid heavily on these. Worth a run because state-by-state tools often have weak SERPs, but expect strong competition.

## Batch 7: Insurance & benefits

```
life insurance needs calculator, ACA subsidy calculator, Medicare IRMAA, HSA calculator, business insurance cost estimator, umbrella insurance calculator, COBRA cost
```

## Batch 8: Pattern seeds (add to any batch)

Replace `[x]` with the batch's topic:

```
how much does [x] cost, [x] cost estimator, [x] by state, [x] eligibility, [x] calculator for contractors, [x] rate calculator
```

---

## Suggested order

1. **Batches 3, 4, 5 first.** They have high bids, buyers are businesses, the data moat is real, and NerdWallet/Omni-style brands don't own the SERPs.
2. **Batches 1, 2 next.** CPCs are higher, but SERPs are more crowded.
3. **Batch 6 last or skip.** Great CPC, brutal SERPs.

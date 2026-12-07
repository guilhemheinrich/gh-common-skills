---
category:
date:
budget:
picks:            # YAML sub-keys, exact models; shape:
                  #   best_value: <exact model>
                  #   best_if_budget_allows: <exact model>
prices:           # one YAML sub-key per pick, same names; shape:
                  #   best_value: {amount: , currency: , retailer: , date: }
status: open      # open | bought | abandoned
revisit_after:
---
<!-- Write the report in the user's language. Keep this structure and section order.
     Label statements as [fact], [inference] or [assumption]. Every cell and ladder step cites source ids (S1, S2...). -->

# <Title: the finding, e.g. "Model B is the best value; Model C's +120 EUR buys nothing you need">

Change of need or budget (if any; what changed, when, which steps were re-run):

## Need and assumptions
- Use case:
- Budget ceiling:
- Must-haves (gates):
- Nice-to-haves:
- Key criteria for D2 (max 4):
- What gains matter / willingness to pay:
- Country of purchase / horizon of use:
- Assumptions (not confirmed by the user):
- Category criteria used (sub-scores in D2-D8):

## Candidates (why included)
| Candidate (exact model) | Why in the set | Named by (source ids) |
|---|---|---|

Considered but excluded (reason):

| Brand or model | Reason (for example no verifiable offer, D1 FAIL, hard flag) | Source ids |
|---|---|---|

## Offers (candidate x seller)
Price = amount, currency, tax included or not, delivery, retailer, date, in stock.

| Candidate | Model match (exact / sibling) | Seller | Seller type (own / marketplace third party) | Price (amount, currency, tax, delivery) | Date | In stock | D5 | Eligible (reference offer?) |
|---|---|---|---|---|---|---|---|---|

Price spread across sellers for the same exact model (min / median / max):

Price history: NOT-CHECKED, or the source and what it shows:

Cheaper offers not recommended ("cheaper at seller X, not recommended because ..."):

## Price ladder
| Step | From -> To (reference offers) | Delta price | What the delta buys (evidence, source ids) | Matters for you? (essential / useful / irrelevant) | Verdict (justified / partly justified / not justified / not demonstrated) |
|---|---|---|---|---|---|

Same product, different price (rebadges, variants, list-price games; a spread above 1.5x is a soft flag):

Seller effect (D5 is excluded from dominance: which result would change with other sellers):

Sensitivity line (which result flips if one dimension is dropped):

## Scorecard
| Dimension | A | B | C |
|---|---|---|---|
| D1 Fit (PASS / FAIL / UNVERIFIED) | | | |
| D2 Measured performance | | | |
| D3 Durability and repairability | | | |
| D4 Brand trust | | | |
| D5 Seller trust (per offer) | | | |
| D6 Owner sentiment | | | |
| D7 Cost per year (score and cost in currency; partial: `U (partial: X EUR/yr purchase only)`) | | | |
| D8 Support and longevity | | | |

Format: `score (n=count: source ids)`, `U` for unknown. D2 is written with its
unrounded mean, for example `3 (mean 2.75; n=1: S1, sibling)`. Sub-scores of D2
and D3 (and of any category criterion) below the table. D7 example: `4 (62 EUR/yr, n=3: S11)`.

Evidence coverage: how many scores are `U`, and why (inaccessible versus not existing).

## Trust: brand
| | Brand A | Brand B | Brand C |
|---|---|---|---|
| Level (T0-T4; the level reflects entity verifiability, not industrial age) | | | |
| Founded or launched (entity, date, source): group, brand launch, EU selling entity. When sources disagree on a date, give both and name the source of each | | | |
| Trustpilot (rating, count, % 1-star, claimed, invited, date read) | | | |
| Recurring themes (after-sales / delivery / refund / product) | | | |
| Key evidence (source ids) | | | |

## Trust: seller (per offer)
| | Seller 1 | Seller 2 |
|---|---|---|
| Level (T0-T4) | | |
| Trustpilot (rating, count, % 1-star, claimed, invited, date read) | | |
| Recurring themes (after-sales / delivery / refund / product) | | |
| Legal notice / CGV read: yes / no | | |
| Price spread across sellers for the same model (min / median / max) | | |
| Key evidence (source ids) | | |

## Review integrity (per platform)
| Platform | Level (shop / product) | PASS / FAIL | Volume | Invited share | Notes |
|---|---|---|---|---|---|

## Red flags (per candidate, with check states)
| Candidate | Hard (veto) | Soft (warning) | Check states (VERIFIED-PRESENT / VERIFIED-ABSENT / NOT-CHECKED) |
|---|---|---|---|

"Red flags: none" only if every veto check is VERIFIED; otherwise "none found among checks done; not checked: ...".

## Verdict and confidence
- Best value:
- Best if budget allows:
- Conditional (UNVERIFIED, confirm before buying):
- Avoid:
- Overall confidence (high / medium / low) and why:

## What would change the verdict
-

## Pages to open (degraded mode)
Pages that could not be read, with what to read on each (one batched request):

-

## Sources
| Id | Title | URL | Model / revision tested | Published | Accessed | Tier (A / B / C) |
|---|---|---|---|---|---|---|

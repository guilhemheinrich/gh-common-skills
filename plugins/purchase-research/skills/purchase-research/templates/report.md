---
category:
date:
budget:
picks:            # YAML sub-keys, exact models; shape:
                  #   best_value: <exact model>
                  #   best_if_budget_allows: <exact model>
prices:           # one YAML sub-key per pick, same names; shape:
                  #   best_value: {amount: , currency: , retailer: , date: , url: }
status: open      # open | bought | abandoned
revisit_after:
---
<!-- Write the report in the user's language. Keep this structure and section order.
     Label statements as [fact], [inference] or [assumption]. Every cell and ladder step cites source ids (S1, S2...).
     Offer links: every model name in the title, the verdict, the candidates table, the ladder and the scorecard header is a
     Markdown link to that model's reference offer (its best price), written [Model](URL). The Offers section lists ALL offers.
     Link rules (page opened on the stated date, canonical product page, no tracking parameters, no URL = no link) are in
     references/scorecard.md, "Offers, ladder and verdict rules". An offer without URL is written without link, as "no link". -->

# <Title: the finding, e.g. "[Model B](URL) is the best value; [Model C](URL)'s +120 EUR buys nothing you need">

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
| Candidate (exact model, linked to its reference offer) | Why in the set | Named by (source ids) |
|---|---|---|

Considered but excluded (reason):

| Brand or model | Reason (for example no verifiable offer, D1 FAIL, hard flag) | Source ids |
|---|---|---|

## Offers (candidate x seller)
Price = amount, currency, tax included or not, delivery, retailer, date, in stock.
One block per candidate (exact model; model match: exact / sibling). List ALL offers found, the reference offer first
and marked, then the other eligible offers, then the ineligible ones with the reason. Line format:
`Seller (own / marketplace third party) - price (currency, tax, delivery) - date - in stock - D5 - [link](URL)`.
A third-party marketplace offer says so. No URL: write "no link" instead of the link.

### <Candidate A> (model match: exact / sibling)
- **Reference offer (best price)**: [Seller (own)](URL) - price - date - in stock - D5 - eligible
- [Seller 2 (marketplace third party)](URL) - price - date - in stock - D5 - eligible
- Seller 3 (marketplace third party) - price - date - no link - not eligible because ...

### <Candidate B> (model match: exact / sibling)
- **Reference offer (best price)**: [Seller (own)](URL) - price - date - in stock - D5 - eligible

Price spread across sellers for the same exact model (min / median / max):

Price history: NOT-CHECKED, or the source and what it shows:

## Price ladder
| Step | From -> To (reference offers; each model linked to its reference offer) | Delta price | What the delta buys (evidence, source ids) | Matters for you? (essential / useful / irrelevant) | Verdict (justified / partly justified / not justified / not demonstrated) |
|---|---|---|---|---|---|

Same product, different price (rebadges, variants, list-price games; a spread above 1.5x is a soft flag):

Seller effect (D5 is excluded from dominance: which result would change with other sellers):

Sensitivity line (which result flips if one dimension is dropped):

## Scorecard
### How to read the scores
- Scale 0-4: 0 poor (evidenced), 1 below average, 2 acceptable, 3 good, 4 top of the category reference (never relative to the other candidates; only D7 is).
- `U`: unknown, no usable evidence. Not 0, not 2.
- `n`: number of INDEPENDENT sources behind a score (not reviews or pages). n=1 low confidence, n=2 medium, n>=3 high. "provisional": a key check is missing.
- T0-T4 (D4 brand, D5 seller): the lower of the legal age level (under 2 years T1, 2-5 T2, 5-10 T3, over 10 T4) and a cap set by the worst negative signal (thin or mixed signals T2, weak after-sales T3, unidentifiable or liquidation T0). T4 also needs a clean record. Rules: `references/trust-assessment.md`.
- D1: PASS confirmed, FAIL eliminated, UNVERIFIED not confirmed (never counted as passed). Rules: `references/scorecard.md`.

| Dimension | [A](reference offer URL) | [B](reference offer URL) | [C](reference offer URL) |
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
Each model named below is a link to its reference offer. Under each recommended pick, add a "Where to buy" mini list:
the reference offer first, then the other eligible offers, each `[Seller (own / marketplace)](URL) - price - date`.

- Best value: [Model](URL)
  - Where to buy: [Seller (own)](URL) - price - date; [Seller 2](URL) - price - date
- Best if budget allows: [Model](URL)
  - Where to buy:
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

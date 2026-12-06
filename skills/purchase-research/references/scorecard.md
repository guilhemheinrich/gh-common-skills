# Scorecard

Fixed dimensions, identical for every research. Category profiles add criteria
as sub-scores inside these dimensions; they never remove a dimension and they
are not a separate row.

## Scale

Every dimension except D1 is scored 0-4, or `U` (unknown).

| Score | Meaning |
|---|---|
| 0 | Poor / clearly bad, evidenced |
| 1 | Below average |
| 2 | Acceptable / average for the category |
| 3 | Good |
| 4 | Excellent: top of the category reference (see D2), never relative to the other candidates |
| U | Unknown: no usable evidence. Never replace by 2, never by 0 |

Each score carries a confidence `n` and its source ids, written
`score (n=2: S1,S4)`. `n=1` is low confidence, `n=2` medium, `n>=3` high. A
score with `n=0` is `U`. Only D7 is set-relative; every other dimension is
anchored outside the set of candidates.

## Evidence floor (the single rule, referenced elsewhere)

- Brand claim or spec sheet only: score `U` for any quality dimension (D2, D3,
  D6, D8). Exception: D1 binary capabilities (size, port, compatibility).
- One independent source: a score is allowed, marked n=1 (low confidence).
  One source never makes a score high-confidence.
- D2 without a lab measurement: cap at 2, n=1 (editorial opinion).
- Counting n (independent sources only):
  - articles copying one lab test count once;
  - sources mirroring the same record count once (Pappers, Societe.com and
    Annuaire des entreprises mirror the RCS/INSEE record);
  - consumer organisations may republish joint international (ICRT) test
    campaigns: a shared test counts once;
  - a value declared by the manufacturer and republished by a registry or index
    site (EPREL, the French repairability index) is the manufacturer's claim,
    not an independent source.
- Funding: tier C sources never decide a score ALONE. `merchant_paid` sources
  are tier C. `affiliate_funded` labs (tier B) may carry a score, but D2 = 4
  requires at least one source with independence `independent`, or two
  affiliate-funded labs with different owners.
- Test freshness: record each test's PUBLICATION date and the exact model number
  or revision tested, for every source. Soft flag if a key score rests on tests
  older than 24 months, or if a silent revision under the same model number is
  reported.

## Sub-scores inside a dimension

Category criteria and the named inputs of D2/D3 are sub-scores. Dimension score
= rounded mean (half up) of its sub-scores, excluding `U` sub-scores (count and
show how many were excluded), capped at 1 if any sub-score is 0. If every
sub-score is `U`, the dimension is `U`. A criterion extends exactly ONE
dimension. Show the sub-scores next to the dimension score.

## D1 Fit to need (gate)

Measures: whether the product meets the must-haves from step 1. Three outcomes
per must-have:

- PASS: confirmed (spec sheet is enough for a binary capability; a
  performance-related claim needs an independent source).
- FAIL: confirmed not met. Eliminates the candidate. This is the D1 gate
  itself, not an extra red flag.
- UNVERIFIED: plausible but only brand-claimed or undocumented. The candidate
  cannot be "recommended"; it may appear as "conditional: confirm X before
  buying".

Nice-to-haves are listed but not scored here.

## D2 Measured performance

Measures: the criteria that matter for the stated use, from lab data. In step 1
declare the key criteria (maximum 4). Rate each key criterion on 0-4 against
the lab's own category reference (its median, its rating band or its category
ranking), never against the other candidates. D2 = rounded mean (half up) of
the key criteria, capped at 1 if any key criterion is 0. Show per-criterion
sub-scores.

| Score | Anchor (per criterion) |
|---|---|
| 0 | Fails, or clearly worse than the category entry level |
| 1 | Below the lab's category median, lower rating band |
| 2 | Around the median, middle band |
| 3 | Clearly above median, upper band |
| 4 | Top of the lab's own category ranking or top rating band, no weak spot |

Evidence: a lab measurement (ideally 2 labs for 3; 4 needs 2 or more labs that
agree plus the funding condition above). Without a lab measurement: cap at 2,
n=1 editorial.

## D3 Durability and repairability

Four sub-scores, aggregated with the sub-score rule:

| Sub-score | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Reliability (independent survey data only) | Clearly worst quartile | Below average | Average | Good | Clearly best |
| Spare parts duration, anchored to the LEGAL FLOOR of the category | Parts refused | Documented absence of a written commitment, or below the floor | At the legal minimum | Above the floor | Well above (about double or more) |
| Repairability (index or iFixit) | Index below 2 of 10 | 2 to under 4 | 4 to under 6 | 6 to under 8 | 8 or more |
| Commercial warranty beyond the legal guarantee | n/a | +0 years | +1 to 2 | +3 to 4 | +5 or more |

Notes: EU ecodesign rules already impose several years of spare parts for
several large appliances (verify per category on EUR-Lex), so a long number is
not automatically good: compare it to the legal floor. A French repairability
index is a manufacturer declaration (see the evidence floor). The commercial
warranty row starts at 1 (a legal-minimum warranty is not "poor", just
unremarkable); it has no 0 level.

## D4 Brand trust

Section A of `trust-assessment.md`, trust level T0-T4 as the 0-4 score. Applies
to the CANDIDATE (brand).

## D5 Seller trust

Section C of `trust-assessment.md`. Scored per OFFER (see below), so the same
candidate can have several D5 values.

## D6 Owner sentiment

Measures: what owners of THIS product report, built only from product-level
reviews on platforms that PASS the integrity test (section B of
`trust-assessment.md`). Shop-level platforms (Trustpilot, Avis Verifies) feed D4
and D5, never D6. Never the raw star average. n = number of PASS platforms; if
0, D6 is `U`. If every passing platform collects by merchant invitation, D6 is
capped at 3.

| Score | Anchor |
|---|---|
| 0 | Consistent serious complaints about the product itself |
| 1 | Mixed with recurring product issues |
| 2 | Mixed or neutral, no clear pattern |
| 3 | Mostly positive, minor recurring complaints |
| 4 | Consistently positive across several platforms, long-term owner reports, no integrity concerns |

## D7 Total cost of ownership

Measures: cost per year of use over the stated horizon.
Formula: (purchase price + consumables + energy + mandatory subscriptions +
expected repairs - expected resale value) / expected years of use.

- Show the inputs and the dated source for each, and ALWAYS show the cost per
  year in currency.
- Energy: convert the label unit (kWh/1000h, kWh/100 cycles, kWh/annum, depending
  on the product) to the user's usage before costing.
- Expected repairs and resale value are 0 unless sourced; when estimated, label
  as assumption and show it.
- Score = round(4 * (max - x) / (max - min)) over the candidates with a known
  cost per year (x is the candidate's cost). All equal, or (max - min) below 10%
  of min: every known candidate scores 2.
- `U` if a major input (for example consumables) is unknown.

## D8 Support and longevity

Measures: after-sales quality and how long the product stays supported. Inputs:
after-sales reachability and reported quality, warranty handling, service
network in the buyer's country, plus category items from the profile.

| Score | Anchor |
|---|---|
| 0 | No reachable support or documented refusals |
| 1 | Support only by form or chatbot, poor reports |
| 2 | Functional support, average reports |
| 3 | Good reports and a local service network |
| 4 | Strong independent reports, long written commitments, local repair network |

## Aggregation

No single weighted grand total by default: show the profile (all dimensions
side by side). If the user wants a total: compute it only over the dimensions
that are known (not `U`) for EVERY candidate being ranked (the common known
set), with the declared weights normalised over that set, and say which
dimensions were dropped. If fewer than half the dimensions are in the common
set, refuse to give a total. Never hide a low score or a `U` inside a total.

## Offers, ladder and verdict rules

- OFFER = (candidate, seller, dated price including tax and delivery, in stock).
  D5 is per offer. Hard flags on the product or brand veto the CANDIDATE; hard
  flags on the seller veto only that OFFER.
- Reference offer of a candidate = its cheapest eligible offer (no seller hard
  flag, D5 >= 2). The price ladder uses reference offers. Cheaper ineligible
  offers are noted separately ("cheaper at seller X, not recommended because ...").
- Ladder verdict per step up:
  - justified: the step buys a gain on an essential criterion, or a useful gain
    whose stated value (from step 1) is at least the price delta;
  - partly justified: mixed (some gain, some irrelevant cost);
  - not justified: gains only on irrelevant criteria, or no measurable gain
    where measurements exist;
  - not demonstrated: the gain is claimed but not measured (`U`).
- Verdict order: first eliminate (hard flags, D1 FAIL), then mark UNVERIFIED
  candidates as conditional.
- Dominance: a candidate that is >= another on every known common dimension and
  cheaper or equal dominates it; the other is dominated.
- Dominated candidates are removed from the ladder BEFORE it is built (listed
  separately, like ineligible offers), so no step compares against a product
  nobody should buy.
- Best value = greedy climb: start at the cheapest eligible, non-dominated rung;
  climb one step only while that step's verdict is "justified"; stop at the
  first step that is not. The rung where you stop is the best value.
- Best if budget allows = the highest eligible rung X within the budget ceiling
  for which the DIRECT step (best value -> X), judged as one step with its full
  price delta and full gain, is "justified". If there is none, it is the same
  as the best value: say so rather than naming a pricier product.
- Worked check: rungs A < B < C < D, verdicts A->B justified, B->C not
  justified, C->D justified. Best value = B (the climb stops at B->C). Best if
  budget allows = D only if B->D, judged as one step, is justified; otherwise B.
- Every step "not demonstrated" (common when labs are paywalled): best value is
  the cheapest eligible rung, and the report says the premium is unproven, not
  that it is worthless.
- Confidence of the recommendation: high = no hard-flag uncertainty (every veto
  check VERIFIED), at most 1 `U` on the recommended candidate, and at least 2/3
  of its scores with n>=2; low = more than 1/3 of its scores `U`, or a majority
  with n=1; otherwise medium. Each soft flag on the recommended candidate lowers
  one level.

## Red-flag rules

Hard flag = veto. Soft flag = warning: shown prominently and lowers the
confidence. Check states (VERIFIED-PRESENT, VERIFIED-ABSENT, NOT-CHECKED) are
defined in `SKILL.md`.

Hard, vetoing the CANDIDATE (product or brand):
- D1 gate fails (see D1; listed here only so the checklist is complete).
- Active safety recall, unresolved or with no remedy offered.
- Documented review fraud at scale (identical text, review farms, bought
  reviews established by a regulator or a credible investigation).
- Brand open insolvency when the product needs long-term support (liquidation is T0; safeguard or receivership caps trust at T1 and is a hard flag only when long-term support matters).
- Brand not identifiable as a legal entity, with VERIFIED-ABSENT registry entry.

Hard, vetoing the OFFER (seller):
- Seller not identifiable: no legal entity, no postal address, or VERIFIED-ABSENT registry entry.
- EXPRESS refusal of statutory rights, or clauses contrary to them (for example
  "no returns" on a distance sale in the EU). Silence on a page is only a soft flag.
- Seller in liquidation, or in safeguard or receivership when after-sales matters.

Soft (warning):
- Dropshipping pattern: ANY TWO of (disruptive price, company younger than 2
  years, thin or one-sided reviews).
- Seller or brand registered less than 12 months ago.
- Registered address is a domiciliation or virtual office with no evidence of staff.
- Review distribution J-shaped with a burst of recent 5-star reviews.
- Brand claims contradicted by an independent lab test.
- Marketplace seller with no history.
- Mandatory subscription or account for a core function.
- Single-source evidence behind more than half of the scores.
- List price inflated versus price history (fake discount).
- Spare parts or updates promised verbally but not in writing.
- Model sold under several model numbers with different components, or a silent revision under one model number.
- Statutory rights not stated (soft only; read the terms of sale first).
- A key score rests on tests older than 24 months.
- Seller based outside the buyer's jurisdiction with no EU or local representative.

Category profiles add their own flags.

Per-candidate checklist: list every veto check with its state. Write "Red
flags: none" only when every veto check is VERIFIED; otherwise "none found
among checks done; not checked: ...".

## Standard scorecard table

Candidates are columns. Fill each cell as `score (n=count: source ids)`; use
`U` for unknown. Show sub-scores of D2 and D3 below the table.

| Dimension | Candidate A | Candidate B | Candidate C |
|---|---|---|---|
| D1 Fit (gates) | PASS | PASS | UNVERIFIED: confirm X |
| D2 Measured performance | 2 (n=3: S1,S2,S5) | 3 (n=3: S1,S2,S5) | 4 (n=2: S1,S2) |
| D3 Durability and repairability | 2 (n=1: S4) | U | 3 (n=2: S4,S6) |
| D4 Brand trust | 3 (n=2: S7,S8) | 2 (n=2: S7,S8) | 1 (n=2: S7,S8) |
| D5 Seller trust (per offer) | 4 (shop 1) | 3 (shop 1) | 2 (shop 2) |
| D6 Owner sentiment | 3 (n=2: S9,S10) | 2 (n=1: S9) | U |
| D7 Cost per year | 4 (62 EUR/yr, n=3: S11) | 2 (80 EUR/yr, n=3: S11) | 0 (95 EUR/yr, n=3: S11) |
| D8 Support and longevity | 2 (n=1: S12) | 3 (n=2: S12,S13) | U |
| Red flags | none (all veto checks verified) | soft: ... | hard: ... |

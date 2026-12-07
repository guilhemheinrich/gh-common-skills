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
    not an independent source. It may fill its sub-score marked "declared"
    (cap rule in D3).
- Funding: tier C sources never decide a score ALONE. `merchant_paid` sources
  are tier C. `affiliate_funded` labs (tier B) may carry a score, but D2 = 4
  requires at least one source with independence `independent`, or two
  affiliate-funded labs with different owners.
- Model match (for every test or measurement used for a candidate), three states:
  - EXACT: same model number, or documented identical hardware;
  - SIBLING: same family, differences listed (suction, arm, station, bundle).
    A sibling test may feed D2 at most at n=1, flagged "sibling". It never raises
    confidence (when an EXACT source exists, a sibling adds nothing to n), and
    a D2 resting on a sibling test is NOT in the common known set for dominance
    (the candidate is "not comparable" on D2, see the dominance rules);
  - UNRELATED: unusable, ignored.
  Record the match state next to the model tested.
- Test freshness: record each test's PUBLICATION date and the exact model number
  or revision tested, for every source. Soft flag if a key score rests on tests
  older than 24 months, or if a silent revision under the same model number is
  reported.

## Sub-scores inside a dimension

Category criteria and the named inputs of D2/D3 are sub-scores. Dimension score
= rounded mean (half up) of its sub-scores, excluding `U` sub-scores (count and
show how many were excluded), capped at 1 if any sub-score is 0. If every
sub-score is `U`, the dimension is `U`. A criterion extends exactly ONE
dimension. Show the sub-scores next to the dimension score. Also show the
UNROUNDED mean next to the rounded score (for example `3 (mean 2.75)`).

A criterion that a profile builds from two sub-scores (for example pickup on
hard floor and on carpet) is first aggregated by their mean rounded half up;
that single value is the criterion's sub-score in the dimension mean. If one of
the two is `U`, the criterion takes the other one and the exclusion is shown.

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

A must-have may be quantitative (for example "autonomy of at least 7 days at N
uses per week"). Its default state is UNVERIFIED until a source supports the
figure. Contradictory data on a must-have is UNVERIFIED, never PASS. For a
technology must-have, the contradiction is between two different TECHNOLOGIES
(for example a rotating tower versus a solid-state time-of-flight sensor versus
a line laser); a different NAME for the same technology is not a contradiction.
The category profile gives the glossary of names.

Nice-to-haves are listed but not scored here.

## D2 Measured performance

Measures: the criteria that matter for the stated use, from lab data. In step 1
declare the key criteria (maximum 4). Rate each key criterion on 0-4 against
the lab's own category reference (its median, its rating band or its category
ranking), never against the other candidates. D2 = rounded mean (half up) of
the key criteria, capped at 1 if any key criterion is 0. Show per-criterion
sub-scores and the unrounded mean next to the rounded D2.

D2 difference rule (gain and dominance): a candidate is higher on D2 than
another only if the UNROUNDED means differ by at least 0.5, or at least two key
criteria differ in its favour. A smaller gap is a tie on D2, even when the
rounded scores differ.

| Score | Anchor (per criterion) |
|---|---|
| 0 | Fails, or clearly worse than the category entry level |
| 1 | Below the lab's category median, lower rating band |
| 2 | Around the median, middle band |
| 3 | Clearly above median, upper band |
| 4 | Top of the lab's own category ranking or top rating band, no weak spot |

Evidence: a lab measurement. D2 = 3 is allowed with one measuring lab, marked
n=1; D2 = 4 needs two agreeing labs plus the funding condition above. Without a
lab measurement: cap at 2, n=1 editorial.

Lab with raw measurements but no category reference (no median, band or
ranking): fix numeric thresholds BEFORE looking at the candidates (in step 1,
or the defaults of the category profile), state them in the report, and cap D2
at 3. Thresholds set after reading the results are post hoc and not allowed.

## D3 Durability and repairability

Four sub-scores, aggregated with the sub-score rule:

| Sub-score | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Reliability (independent survey data only) | Clearly worst quartile | Below average | Average | Good | Clearly best |
| Spare parts duration, anchored to the LEGAL FLOOR of the category | Parts refused | Documented absence of a written commitment, or below the floor | At the legal minimum | Above the floor | Well above (about double or more) |
| Repairability (index or iFixit) | Index below 2 of 10 | 2 to under 4 | 4 to under 6 | 6 to under 8 | 8 or more |
| Commercial warranty beyond the legal guarantee | n/a | +0 years | +1 to 2 | +3 to 4 | +5 or more |

Declared values: a manufacturer-declared index may fill its sub-score, marked
"declared", but D3 then cannot exceed 2. D3 is `U` if every non-`U` sub-score
is declared or is the legal-minimum default (the warranty row at +0 years, or
spare parts at the legal minimum with no other source). A sub-score that is
only the legal-minimum default does not count as evidence.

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
- `U` if a major input (for example consumables) is unknown. An indicative
  partial cost may be shown next to it, written `U (partial: X EUR/yr purchase
  only)`; it is never scored.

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

- OFFER = (candidate, seller, dated price including tax and delivery, in stock,
  URL of the product page). D5 is per offer. Hard flags on the product or brand
  veto the CANDIDATE; hard flags on the seller veto only that OFFER.
- Offer URL (the one place this rule lives): the exact product page where the
  price was read.
  - The page was actually opened on the stated date. Otherwise the offer is
    NOT-CHECKED and is shown without a link, as "price not re-read".
  - Canonical product page only: never a search-result or listing URL; strip
    tracking and affiliate parameters (utm_*, gclid, fbclid, ref and similar).
  - One link per (candidate, seller). A marketplace third-party offer is labelled
    as such, never as the marketplace operator's own.
  - No URL known: the offer is shown without a link and flagged "no link". Never
    invent or reconstruct a URL.
- Reference offer of a candidate = its cheapest eligible offer (no seller hard
  flag, D5 >= 2). It is the "best price" link: every place that names the
  candidate links to it. The price ladder uses reference offers.
- List every other offer of the candidate too, each with its link, price, date,
  seller type and, when ineligible, the reason: cheaper ineligible offers
  ("cheaper at seller X, not recommended because ...") and dearer eligible ones.
- Ladder verdict per step up:
  - justified: the step buys a gain on an essential criterion, or a useful gain
    whose value stated by the user (step 1) is at least the price delta;
  - partly justified: mixed (some gain, some irrelevant cost);
  - not justified: gains only on irrelevant criteria, or no measurable gain
    where measurements exist;
  - not demonstrated: the gain is claimed but not measured (`U`).
- Value of useful gains: when the user states no value, only essential gains
  can make a step "justified"; useful gains give "partly justified" at most.
- Verdict order: first eliminate (hard flags, D1 FAIL), then mark UNVERIFIED
  candidates as conditional.
- Dominance: a candidate that is >= another on every known common PRODUCT and
  BRAND dimension (D2, D3, D4, D6, D7, D8) and cheaper or equal dominates it; the
  other is dominated. It needs at least one STRICT advantage (a lower reference
  price, or a higher dimension; D2 counts as higher only under the D2 difference
  rule). Conditions:
  - Tie: if two candidates tie on price and on every known dimension (a D2 gap
    below the D2 difference rule is a tie), neither dominates: keep both on ONE
    rung and explain the trade-off with sub-scores.
  - D2 must be in the common known set to declare dominance. Otherwise the
    candidate is "not comparable" (conditional), not "dominated".
  - If the deciding dimension has n=1, write "dominated (low confidence)" and
    keep the candidate visible below the ladder.
  - D5 is a property of the OFFER: it decides offer eligibility and is excluded
    from dominance. The report states the seller effect separately (which
    candidate would change rank if the offers came from other sellers).
  - D1: a candidate with D1 UNVERIFIED never dominates a D1 PASS candidate. A
    D1 PASS candidate may dominate an UNVERIFIED one; that one stays listed.
  - Sensitivity line (required in the report): which result (a dominance, the
    best value) flips if one dimension is dropped from the comparison.
- Dominated candidates are removed from the ladder BEFORE it is built (listed
  separately, like ineligible offers), so no step compares against a product
  nobody should buy.
- Best value = greedy climb: start at the cheapest eligible, non-dominated rung
  AMONG THE CANDIDATES WHOSE D1 IS PASS; climb one step only while that step's
  verdict is "justified"; stop at the first step that is not. The rung where you
  stop is the best value. Conditional (D1 UNVERIFIED) candidates are listed
  beside the ladder, each with "if confirmed, would sit here" (its price
  position); they never start the climb. When a conditional candidate is
  compared with the PASS rung just above it, the D1 confirmation that rung
  already carries counts as an essential gain in that comparison.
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
- Spread above 1.5x (maximum over minimum) between the sellers found for the
  same EXACT model: "list-price game suspected" (default threshold, tunable).
- Spare parts or updates promised verbally but not in writing.
- Model sold under several model numbers with different components, or a silent revision under one model number.
- Statutory rights not stated (soft only; read the terms of sale first).
- A key score rests on tests older than 24 months.
- Candidate set skewed by source reach (one retailer or one brand group; see
  `candidate-selection.md`).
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

---
name: purchase-research
description: Strict, repeatable method for researching a purchase on the web. Compares products with the same fixed scorecard every time, explains what justifies each price increase (price ladder), and assesses brand and seller trust with review-integrity checks. Never trusts marketing claims or a single source. Use when the user asks "which X should I buy", "compare products", "is it worth the price", "best X under N", "quel X acheter", "comparatif", "ça vaut le coup", "pourquoi c'est plus cher", "est-ce fiable ce site / cette marque", "recherche avant achat", or wants a buying decision backed by evidence.
---

# Purchase research

Goal: help the user understand, between products, what justifies each price
increase, using the SAME metrics every time. Trust (company, seller, reviews) is
a first-class axis, not an afterthought.

Language: run the research in whatever language is useful, but write the final
report in the user's language.

Details are loaded on demand from `references/`. Do not skip steps and do not
reorder them.

## Rules of evidence (apply to every step)

- Every factual claim carries a source URL and an access date. No source, no claim.
- Every source gets an id (S1, S2...) in the report, with the exact model number
  or revision tested and its publication date. Every scorecard cell and ladder
  step cites the ids.
- Evidence hierarchy, strongest first:
  1. independent lab measurement
  2. aggregated verified-owner reviews across several platforms
  3. expert editorial opinion
  4. brand claims and spec sheets
  Brand claims never raise a score on their own. The single evidence floor and
  the rules for counting independent sources are in `references/scorecard.md`.
- One source never makes a score high-confidence, and a single-source score is
  marked n=1.
- Unknown is scored `U`, never as average and never as zero.
- Three check states, used for every verification (registry entry, recall,
  legal notice, ...): VERIFIED-PRESENT, VERIFIED-ABSENT, NOT-CHECKED
  (inaccessible or out of tool reach). Only VERIFIED-ABSENT can trigger a
  "not found" veto. NOT-CHECKED is `U` and lowers confidence.
- Flag affiliate, sponsored and merchant-paid content. Look for who profits from a recommendation.
- Prices are dated and per retailer, with currency, tax status and delivery.
- Label each statement as fact, inference or assumption.
- Fetch sources from `references/sources.yaml`. Honour each entry's `status`.
  Never fabricate a page you could not open.

## Degraded mode

- `degraded` source: use a browser tool when available; otherwise send ONE
  batched request to the user listing the pages to open and what to read, and
  continue with what is available. When the user cannot be asked, put that
  batched "pages to open" list in the report instead.
- Ratings and offers can be extracted cheaply from pages that allow it (JSON-LD): see
  `scripts/jsonld_probe/README.md`.
- `paywalled` lab: use the free summary or verdict visible without login, record
  it as such, never infer hidden scores. If the profile says the user subscribes,
  the signed-in route in `references/personal-layer.md` ("Access") applies first.
- Review integrity: do at least the minimum checks doable by plain fetch
  (`references/trust-assessment.md`, section B). If even those cannot be done,
  D6 is `U`.
- Estimates (expected repairs, resale value) are 0 unless sourced; label any
  estimate as an assumption and show it.
- Close the report with an evidence-coverage line: how many scores are `U` and
  why (inaccessible versus not existing).

## Pipeline

Order: personal layer, frame, profiles, candidates, scorecard, trust assessment,
red flags, price ladder, verdict, output.

A change of need or budget in the middle of a run: re-run steps 3, 7 and 8, keep
the evidence already gathered, and state the change at the top of the report.

### 0. Load personal layer (optional)
If a persistence store is reachable, read the user's profile, category sources
and earlier research notes, and reuse what is still fresh. Rules, hierarchy and
precedence in `references/personal-layer.md`. If no store is reachable, go on
without one, reusing an earlier report if the user or the session provides one.

### 1. Frame the need
Establish: use case, budget ceiling, must-haves (pass/fail gates), nice-to-haves,
country of purchase (drives which sources and consumer law apply), horizon of
use. Must-haves may be quantitative (rules in `references/scorecard.md`, D1).
Declare the key criteria for D2 (maximum 4), with their numeric thresholds when
the category profile provides defaults. Ask what gains matter and roughly what
the user would pay for them; assume useful gains are worth 0 unless the user
states a value, and state it. Ask at
most a few questions, and only for critical missing information. Otherwise
state your assumptions explicitly at the top of the report.

### 2. Load category profile(s)
Read the matching file(s) in `references/categories/`. A product can match several
(a connected washing machine matches both existing profiles). If none matches,
read `references/categories/_template.md`, derive category-specific criteria from
it, and state them to the user before scoring.

### 3. Build the candidate set
Follow `references/candidate-selection.md`: at least two independent source
types, price bands, the top lab-rated model of each band (fallback and off-list
sources are covered there), 3 to 6 candidates.
Record why each candidate is in the set and which sources named it.

### 4. Fill the scorecard
For every candidate, fill the fixed scorecard in `references/scorecard.md` for
D1-D3 and D6-D8 (the quality dimensions): same dimensions, same 0-4 scale, `U`
where evidence is missing, a confidence and source ids per score. Category
criteria are sub-scores inside the dimension they extend. D4, D5 and offers
come in the next step.

### 5. Trust assessment
Follow `references/trust-assessment.md`. Assess the brand (D4, per candidate)
and the seller (D5, per offer) SEPARATELY: a marketplace third-party seller is
not the brand. An offer is (candidate, seller, dated price including tax and
delivery, in stock, product-page URL; link rules in `references/scorecard.md`). Run the review-integrity checks before using any review
number, and use them to finish D6.

### 6. Apply red-flag rules
Apply the hard (veto) and soft (warning) rules in `references/scorecard.md` and
`references/trust-assessment.md`. A product or brand hard flag eliminates the
candidate; a seller hard flag eliminates only that offer. Fill the per-candidate
checklist with check states. List every flag raised, with the evidence.

### 7. Build the price ladder (the spine of the output)
Remove dominated candidates first (list them separately; rule in
`references/scorecard.md`). Use each remaining candidate's reference offer (its
cheapest eligible offer) and sort by price. The climb starts among D1-PASS
candidates; conditional ones sit beside the ladder (same file). For each step up, state:
- the price delta;
- what that delta measurably buys, from evidence and not from spec-sheet adjectives;
- whether it matters for THIS use: essential, useful or irrelevant;
- a verdict: justified, partly justified, not justified or not demonstrated
  (rules in `references/scorecard.md`).

Note cheaper ineligible offers separately. Also call out "same product,
different price" cases: rebadges, retailer-exclusive variants, model-number
games, list-price inflation (check price history).

### 8. Verdict
Eliminate first (hard flags, D1 FAIL), then mark UNVERIFIED candidates as
conditional ("confirm X before buying"): they are never "recommended". Give a
recommended pick per profile: best value, best if budget allows, and avoid
(with the reason), using the dominance and ladder rules in
`references/scorecard.md`. State the confidence (high, medium or low) from the
mapping in that file. State what would change the recommendation (a price
drop, a missing data point, a changed need).

### 9. Output
Write the chat summary using `templates/report.md`. If a store is reachable,
save the report as a research note, propose (never silently write) profile
updates, and update the watch list on request
(`references/personal-layer.md`). Other formats: see "Representations" below.

## Representations

The chat summary (`templates/report.md` structure) is always produced. The
research can also be written in other formats, each optional, each a pair of one
method file and one template:
1. Markdown note, for a note store such as Joplin or a folder:
   `references/representation-markdown.md` + `templates/report.md`.
2. Claude artifact (Claude only): `references/representation-claude-artifact.md`
   + `templates/report-artifact.html`.

A further format gets the same pair (`references/representation-<name>.md` and a
template). Every format carries the same content, the same offer links (each
model one click from its offers) and the same `U` for unknowns; a format never
fills a gap. Every format also carries a reading guide for the notation (scale,
`U`, `n`, trust levels). Sharing rules (private by default; personal-layer content is not
shared without asking) live in the reference files.

## Anti-patterns

| Anti-pattern | What to do instead |
|---|---|
| Quoting the first page of search results | Build candidates from independent tests (step 3) |
| Repeating spec-sheet claims as findings | Score only measured or independently reported facts |
| Using a 4.7-star average as evidence | Run integrity checks, then score D6 from the cleaned data |
| Treating one review site or one article as truth | Require independent corroboration, show source count |
| Filling gaps with "probably average" | Score `U` and lower the confidence |
| Comparing prices from different dates or retailers | Date every price and name the retailer |
| Treating a marketplace seller as the brand | Assess brand and seller separately (step 5) |
| Calling a pricier product "better" | Tie each price step to a measured gain that matters for this use |
| Burying red flags below the ranking | Veto and warn before recommending |
| Advice on a category without its profile | Load or derive category criteria first (step 2) |
| Inventing prices, ratings or dates | Show `U` and say what could not be verified |
| Reading "not checked" as "clean" | Report NOT-CHECKED and lower the confidence |

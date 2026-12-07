# Candidate selection (step 3)

Goal: a shortlist that is not an echo of affiliate roundups.

## Sources of candidates

- Draw candidates from at least two independent source TYPES (for example a lab
  test and a consumer-organisation survey).
- When the category is tested, include at least one tier-A `lab_test` source
  (see `sources.yaml`).
- Affiliate roundups may add candidates but never alone justify inclusion.
- Never source candidates from ads, sponsored results or the first search page alone.
- Paywalled index pages still list model names and "from" prices: use them to
  seed candidates, and never infer the hidden scores. When the profile lists the
  source under `subscriptions`, read it signed in as described in
  `references/personal-layer.md` ("Access").
- Off-list sources are allowed. Classify each one in the report with the same
  schema as `sources.yaml` (kind, independence, tier) and, at the end, propose
  adding it to `sources.yaml` (after verifying it).

## Fallback when tier A is unreadable

If every tier-A rating is unreadable (paywalled or blocked), use tier-B
MEASURED tests. The band pick then becomes "best measured among readable
tests". Say so in the report.

When only ONE measured lab is readable, say so in this step and label the pick
"best of what one lab tested" (the set follows the lab's catalogue, not the
market). The final pick then needs a second measured source; without one, state
up front that the confidence is capped at low.

## Tested model versus offered model

Match each test to the offered model with the three states of `scorecard.md`
(EXACT, SIBLING, UNRELATED). A candidate whose only test is a sibling stays
eligible, flagged "sibling". Before writing "no test exists", search the lab's
own sitemap or index for the model family (for example the sitemap noted in the
`lavelab` entry of `sources.yaml`): a differently named page or an earlier
revision may exist.

## Price bands

1. Collect the models found in tier-A and tier-B sources whose price is within
   the budget ceiling (+10%).
2. Split that price range into thirds: entry, mid, premium.
3. In each band take the highest lab-rated eligible model first, even if no
   roundup mentions it (or the best measured one, see the fallback). Tie-break:
   more independent sources, then lower price.
4. Total 3 to 6 candidates. If a band is empty or weak, it may be filled with
   the best measured model that has a verified offer, and the report flags "no
   strong candidate in this band". Otherwise say the band is empty.

Record why each candidate is in the set and which sources (ids) named it.

## Reach bias

The tools and readable retailers decide which models can be priced, which can
skew the set. Soft flag "candidate set skewed by source reach" (one retailer or
one brand group; see `scorecard.md`). When possible, keep at least two brand
groups among the eligible candidates. List the reference brands that were
considered but excluded, with the reason (for example no verifiable offer), in
the "Considered but excluded" table of the report.

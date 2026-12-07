# Trust assessment

Three separate assessments: A (company or brand), B (review integrity), C
(seller). Never merge them: a trustworthy brand can be sold by a doubtful
marketplace seller, and a great shop can sell a poor brand. A and the brand
hard flags apply to the CANDIDATE; C and the seller hard flags apply to the
OFFER (definitions in `scorecard.md`).

Each check ends in one of three states (defined in `SKILL.md`): VERIFIED-PRESENT,
VERIFIED-ABSENT, NOT-CHECKED. NOT-CHECKED is `U` and lowers confidence; do not
infer good faith from silence. Only VERIFIED-ABSENT triggers a "no registry
entry" veto. Record each item with a source id, a URL and an access date.

## Trust level scale (D4 and D5; score = level)

Level = min(age level, cap from the worst negative signal).

Age level, from the legal creation date: under 2 years = T1 (young); 2 to 5
years = T2 (some history); 5 to 10 years = T3 (several years); over 10 years =
T4 (long track record).

Which age counts: use the age of a group only if the group's ownership of the
selling entity is verified; otherwise use the selling entity's own age. ALWAYS
report separately the BRAND LAUNCH date (for a sub-brand) and the registration
date of the EU selling entity, each with entity, date and source.

The age level applies only with a LEGAL CREATION date from a primary registry.
A date that only shows when a foreign entity's French record was opened (for
example an INSEE or SIRENE opening date) is NOT a creation date: the entity age
is NOT-CHECKED and gives no age level. Ways to verify ownership: the legal
notice of the brand's shop naming the entity and its parent, an annual report,
a stock exchange filing. Fallback for D4 only: when the selling entity is
recent or its age is NOT-CHECKED, but the BRAND has a verifiable launch date and
a product history, use the brand launch date as the age, and cap D4 at T2 (no
T3 or T4) unless ownership is verified. With no age level and no fallback, D4
is `U`. When sources disagree on a date, give both and name the source of each.

| Cap | Negative signal |
|---|---|
| T0 | Cannot be identified; liquidation; documented fraud |
| T1 | Safeguard or receivership; unresolved legal or consumer problems; opaque ownership; a publicly documented vulnerability the vendor refused to fix |
| T2 | Negative equity, unexplained revenue decline, late or absent filings; mixed or thin signals; unpatched publicly documented vulnerabilities; the Trustpilot cap (see "Trustpilot reading checklist") |
| T3 | Past recalls handled slowly or partially; weak or absent after-sales evidence; the Trustpilot cap for 30 to 99 reviews |

T4 additionally requires healthy accounts, a clean recall history, strong
independent reports and a local presence; otherwise cap at T3.

## A. Company / brand

| Check | How | What to look for |
|---|---|---|
| Legal existence and age | Registry. France: Annuaire des entreprises (official), Pappers, Societe.com (these mirror one record: count once). UK: Companies House. Elsewhere: OpenCorporates, North Data, the national registry, or the EU business registers search on e-Justice | Legal entity matching the name on the site, creation date, legal form, status active. Small French businesses under VAT franchise have no intra-EU VAT number: a missing VAT number alone is not a flag |
| VAT number check | VIES (EU) | Number valid and registered. Registration only, not quality |
| Financial signals | Filed accounts (revenue trend, equity, losses), size of the workforce | Shrinking revenue, negative equity, late or absent filings. Small is not bad; unexplained decline is |
| Legal events | France: BODACC (insolvency proceedings, safeguard, liquidation). Elsewhere: official insolvency notices | Any proceeding, recent change of owner or of name |
| Recall history | RappelConso, EU Safety Gate, US CPSC | Past recalls: how fast and how fully the remedy was delivered |
| Domain age | RDAP (ICANN lookup), Wayback Machine first capture | A domain much younger than the claimed company age, or claims that changed overnight |
| Physical address | Legal notices, registry, map check | A real, consistent address; a domiciliation or virtual office with no evidence of staff is a soft flag |
| After-sales reachability | Contact page, phone, local service network, independent reports | Several channels and a presence in the buyer's country. "Answers within days" needs independent reports: a published number only proves a channel exists |

Disruptive price (far below the market for the same measured performance)
combined with a young company and thin reviews: the dropshipping soft flag
triggers on ANY TWO of the three (see `scorecard.md`); require lab evidence.

## B. Review integrity checks

Applies to shop-level platforms (Trustpilot, Avis Verifies, Google) and to
product-level reviews (retailer product pages, marketplace, forums). Shop-level
platforms feed D4 and D5 only; only product-level reviews feed D6. Run these
checks before using any review number.

Platform PASS test (per platform, for D6): at least 30 product-level reviews
for the exact model in the last 24 months; no burst (no 7-day window holding
more than 30% of the reviews) unless explained by a launch; invited share below
70% where the platform shows it; no documented fraud. Otherwise FAIL for that
platform. INCONCLUSIVE (volume known, but histogram or dates unknown) counts
as FAIL for D6. Platforms fed by the same merchant invitations (for example a retailer
product page and the review-collection service it uses) count as one platform.

1. Volume. Small numbers do not support a rating; say so. Compare volume with the age of the company and its likely sales.
2. Distribution shape. A natural distribution is J-shaped with a visible tail of 1-3 star reviews. Suspicious: nearly all 5-star with almost nothing in between, or a bimodal 5/1 shape.
3. Time pattern. Bursts of reviews in a few days, long silence, then another burst; a recent wave of 5-star after a wave of negatives; many reviews on the day of a campaign.
4. Invited versus organic. Trustpilot labels reviews collected by invitation; a profile with mostly invited reviews has been filtered by the company's choice of whom to invite. Avis Verifies is commissioned and configured by the merchant: it proves a purchase happened, not independence.
5. Claimed profile and platform warnings. Is the profile claimed and paying for tools? Does the platform display warnings or removed-review notices?
6. Company replies. Reply rate, speed and tone. Copy-pasted replies, accusations towards customers, or replies only to 5-star reviews are signals.
7. Text repetitiveness. Same phrases, same structure, generic praise with no usage detail, reviewers with one review only, reviewers who review many unrelated companies in a day.
8. Consistency of negative themes. Repeated delivery and refund complaints concern the seller; repeated defects concern the product. A repeated, specific complaint is more credible than a single angry one.
9. Cross-platform consistency. Compare at least two independent platforms. Large disagreement between them is itself a finding.
10. Product reviews versus shop reviews. Do not use one for the other.
11. Merged variants. Marketplaces often merge reviews across variants or different products under one listing. Check that reviews mention the model you are considering and that dates match the current version.

Minimum viable checks doable with a plain fetch (when the full set is out of
reach): volume, the histogram shown on the page, dates on the most recent page,
and invited labels. Retailer product pages commonly show a count and an average
without a histogram: that case is INCONCLUSIVE, hence FAIL for D6 (see the
PASS test). If even the minimum checks cannot be done, D6 is `U`.

Turning this into D6 (owner sentiment):
1. Keep only product-level reviews (checks 10, 11), from platforms that PASS.
2. Extract the recurring themes, split into praised and criticised, with their frequency.
3. Check cross-platform agreement (check 9) and look for long-term owner reports (after 6-12 months of use).
4. Score with the D6 anchors in `scorecard.md`; n = number of PASS platforms; 0 PASS = `U`; if every passing platform collects by merchant invitation, cap at 3.

The raw star average is never used directly. Report the cleaned themes and the
distribution instead.

### Trustpilot reading checklist (shop-level: D4 and D5 only, never D6)

Record, for each brand or seller page (read by one of the access routes below,
see the `trustpilot` entry in `sources.yaml`): rating; review count; share of 1-star
and of 5-star reviews; claimed or unclaimed profile; invited or not; reviews in
the last 12 months; recurring themes split into product, after-sales, delivery
and refund; whether the company replies.

Also record: the ALL-TIME histogram and the 12-month histogram when they
differ (say which one the page shows). If the histogram contradicts the
headline rating (for example a majority of 1-star reviews with a 3.5 rating),
flag it and say so. If brand and seller share a domain, fill both report rows
from the same page and say so.

Quick route for rating and count: run `scripts/jsonld_probe/probe.py --html` on a page the user saved from their own browser (see `scripts/jsonld_probe/README.md`); the histogram, claimed status and invitation data still have to be read from the page.

Trustpilot access routes, in order of preference:
1. Official public API, when the user has a key (the NAME of its environment
   variable is in the profile, see `references/personal-layer.md`, "Access";
   never write the value anywhere). Facts read on developers.trustpilot.com on
   2026-12-07; the calls themselves are not tested (no key in this session).
   - Base `https://api.trustpilot.com/v1`; the key goes in the header
     `apikey: <key>` (the documentation advises against passing it as a query
     parameter).
   - `GET /v1/business-units/find?name=<domain>` (the domain as Trustpilot lists
     it) returns the business unit: `id`, `displayName`, `country`, `status`,
     `numberOfReviews` {`total`, `usedForTrustScoreCalculation`, `oneStar` to
     `fiveStars`} and `score` {`trustScore`, `stars`}.
     `GET /v1/business-units/{id}` returns the same by id.
   - The star counts give the all-time histogram the checklist needs (share of
     1-star and 5-star reviews).
   - All-reviews endpoints and the Data Solutions API
     (`datasolutions.trustpilot.com/v1`; latest reviews limited to 5, full set
     with a `startDate`) exist, but their terms and availability depend on the
     account: not verified here, not tested.
2. Browser pane reading of `https://fr.trustpilot.com/review/{domain}` (see the
   `trustpilot` entry in `sources.yaml`).
3. Third-party paid APIs or MCP servers (for example the scrapereviews MCP
   server, `https://github.com/scrapereviews/mcp-server`, which needs its own
   API key and credits; Apify actors; DataForSEO Trustpilot data). Not tested.
   These are third-party scrapers and may conflict with Trustpilot's terms. Use
   one only if the user chose to enable it; label its data "via third-party
   API (vendor name)" in the report.

Data from the API: say so in the source cell ("Trustpilot API (official)", with
the date) and keep the same fields. The documented response has no claimed,
invited or last-12-months field and no 12-month histogram: those fields are `U`
via the API (fill them from the page when it was also read, otherwise leave
`U`), and the histogram is the all-time one.

Cap rule (DEFAULT thresholds; the user can tune them, say so in the report),
for a rating below 2.5 and a recurring specific after-sales or refund theme:
- 100 reviews or more: cap that brand (D4) or seller (D5) at T2;
- 30 to 99 reviews: cap at T3, plus the mandatory soft flag "thin shop-level
  evidence";
- under 30 reviews: no cap, same soft flag.

A single detailed claim is a signal to look for corroboration, never a fact:
label it [claim by one reviewer].

Compare with category peers: a whole category can score low (for example robot
vacuums). Report the peer scores Trustpilot lists, and treat a score as
discriminating only relative to its peers.

Review-related soft flags: "thin shop-level evidence" (under 100 reviews with a
rating below 2.5); J-shaped distribution with a recent burst of 5-star
reviews; heavy invitation bias; replies only to positive reviews; large
cross-platform disagreement. Hard flag: documented review fraud.

## C. Seller (versus brand)

Identify which kind of seller is offering the price. For a marketplace
third-party seller, the route to the legal entity is the marketplace's own
seller page: Boulanger seller page, Amazon "Seller details", Cdiscount seller
legal notice. If it is not reachable: D5 = `U`, the offer is not eligible, and
do NOT search the registry by the seller's handle (handles are ambiguous).

| Seller type | Notes |
|---|---|
| Official brand store | Brand is the seller; best for warranty and returns |
| Authorised reseller | Check the brand's list of authorised resellers; warranty is normally honoured |
| Marketplace operator selling directly | Good returns; check it is the operator and not a third party |
| Marketplace third-party seller | Different company: assess it on its own (legal entity, history, ratings count, shipping origin) |
| Parallel import / grey market | The commercial warranty may be void, wrong plug or firmware region; the statutory guarantee against the seller still applies in the EU |

Checks:
- Legal notices (mentions legales in France): company name, legal form, registration number, address, VAT number (see the franchise note in A), publication director, host. Hard flag only when nothing identifies the seller (VERIFIED-ABSENT).
- Terms of sale (CGV): read them before raising any flag. Withdrawal and guarantee rights often sit in the CGV rather than on product pages.
- Return policy: duration, who pays, restocking fees, conditions.
- Statutory rights, context only (verify the current law on Legifrance or EUR-Lex for the buyer's country): in the EU, a 14-day right of withdrawal for most distance purchases (with exemptions: custom-made goods, unsealed hygiene goods, opened sealed software, among others) and a legal guarantee of conformity of at least 2 years for goods, owed by the SELLER. Hard flag only on EXPRESS refusal or clauses contrary to these rights (for example "no returns" on a distance sale in the EU). Silence on a page is a soft flag, "statutory rights not stated".
- Legal guarantee versus commercial warranty: the statutory guarantee is owed by the seller and cannot be waived; the commercial warranty (brand or seller) is optional and has its own conditions. Never present a commercial warranty as the legal one.
- Payment protection: card payment with chargeback, platform buyer protection. Avoid bank transfer to an unknown seller.
- Mediation: French law requires businesses selling to consumers to offer access to a consumer mediator (verify on Legifrance or economie.gouv.fr). For cross-border EU issues, the European Consumer Centre.
- Seller history: age of the shop (domain, registry), number and dates of seller ratings on the marketplace, complaints in public reports. A seller registered less than 12 months ago is a soft flag.
- Price versus history: check price trackers; a permanent "discount" from an inflated list price is not a bargain.

D5 is never scored from the registry alone: the registry gives existence and
age, shop-level reviews (Trustpilot checklist in B) give after-sales and
delivery behaviour. A large, well-established retailer can still have a poor
after-sales record: apply the Trustpilot cap.

Offer links: each offer carries the URL of the product page where its price
was read (rules in `scorecard.md`, "Offers, ladder and verdict rules"). Here, the
seller type decides the label: a marketplace third-party offer is shown as such,
with the seller's own page as the route to its legal entity. An offer whose page
was not opened is NOT-CHECKED ("price not re-read"), has no link, and cannot be the
reference offer until it is re-read.

Score D5 per OFFER with the T0-T4 scale. The same candidate can be T4 at the
brand store and T1 at an unknown third-party seller: report both.

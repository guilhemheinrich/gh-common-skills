# Category profile: appliances and durables

## Scope
Washing machines, dryers, fridges, dishwashers, ovens, vacuum cleaners, power
tools, small appliances, furniture, mattresses. Products expected to last years
and to be repaired rather than replaced. Combine with `software-backed-devices.md`
for connected models. Robot vacuums have their own profile,
`robot-vacuums.md`, to combine with this one.

## Extra criteria
These are sub-scores inside D2, D3, D7 and D8 (see the sub-score rule in
`../scorecard.md`). Each criterion extends exactly ONE dimension.

| Criterion | Extends | How to score | Required evidence |
|---|---|---|---|
| Reliability and failure rate | D3 | Share of units failing within N years, by brand and by type, from large surveys. 0 = clearly worst quartile, 4 = clearly best | Que Choisir reliability surveys, Which? and Consumer Reports surveys, the Fnac Darty after-sales barometer as a tier C signal only (one retailer group); at least 2 independent surveys for a score above 2 |
| Spare parts availability duration | D3 | Years parts stay available after the last unit is sold, anchored to the legal floor of the category (see D3 in `../scorecard.md`). In France the manufacturer must tell the seller how long parts will be available (verify current rules on Legifrance). "No written commitment found after checking" = 1; not checked = `U` | Product sheet, vendor statement, French index data |
| Repairability or durability index | D3 | France: 0-10 repairability index, replaced by a durability index for TVs and washing machines in 2025; verify the current list of categories on Legifrance or the ministry page. Display at the point of sale is mandatory in France: read the score on the product sheet or retailer page and record it as DECLARED by the manufacturer. A per-model listing exists on indicereparabilite.fr (search behaviour not verified) | fr-indice-reparabilite; the score counts as the manufacturer's declaration, not as an independent source |
| Warranty beyond legal | D3 | Years of commercial warranty beyond the legal guarantee, per the D3 table in `../scorecard.md` | Vendor warranty terms with URL |
| Energy and water label | D7 | Annual consumption from the EU label, converted to the user's usage (kWh per 100 cycles, per annum, ... depending on the product) and to cost per year with local price | EPREL by model identifier (manufacturer-declared); compare to lab measurements when available |
| Consumables and running costs | D7 | Filters, bags, detergent dosing, descaling, replacement parts price | Vendor store, independent cost comparisons |
| Service network | D8 | Service points in the buyer's country, waiting time reports, who pays transport | Vendor site, independent reports, repair directories |
| Noise, ergonomics, cleaning or washing performance | D2 | Lab measurement on the criteria that matter for the use (these are the key criteria declared in step 1) | Consumer-organisation tests |

## Required evidence
Reliability: brand claims alone give `U` (evidence floor in `../scorecard.md`).
Parts duration: needs a written statement, not a sales-staff promise. Energy:
take the figure from EPREL for the exact model, convert it to the user's usage,
and flag when lab results differ from the label by a large margin. Check
current legal obligations (ecodesign parts duration, information duties) on
EUR-Lex and Legifrance rather than from memory.

## Category red flags
Hard (veto):
- Active safety recall without a remedy.
- No spare parts offered at all for a product that is expected to be repaired (for example sealed unit with no stated parts availability and no service network).

Soft (warning):
- Brand with significantly worse failure rates than competitors in independent surveys.
- Repairability or durability score missing for a category where it is mandatory.
- Warranty only at the legal minimum for a premium-priced product.
- Spare parts priced very high relative to the product (check the price of the most failure-prone part, for example a main board or motor).
- Model sold under different model numbers by different retailers with different components.
- Consumables locked to the brand with no third-party option.
- Very long delivery or repair times in owner reports.

## Category-specific sources
quechoisir, 60millions, which, stiftungwarentest, testachats, consumerreports,
rtings, lesnumeriques, fr-indice-reparabilite, eprel, ifixit, rappelconso,
safetygate, longuevieauxobjets, fnacdarty-barometer, legifrance, eurlex, dgccrf,
reddit (r/BuyItForLife, failure themes only), keepa, idealo, ledenicheur, geizhals.

## Useful questions for step 1
- How many people, how heavy is the use (loads per week, rooms, size of household)?
- How long do you intend to keep it?
- Would you pay for repair, or would you replace it?
- Space, noise and installation constraints (built-in, door swing, floor)?
- Energy and water price in your area?

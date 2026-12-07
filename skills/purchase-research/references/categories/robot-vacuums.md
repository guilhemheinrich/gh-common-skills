# Category profile: robot vacuums

## Scope
Robot vacuums, with or without mopping, with or without a self-emptying or
self-cleaning dock. Combine with `appliances-and-durables.md` (parts, repair,
energy) and `software-backed-devices.md` (app, cloud, updates, vulnerabilities).
Extra category sources can come from the user's personal layer
(`achat/sources/robot-vacuums`, see `../personal-layer.md`).

## Extra criteria
Each criterion extends exactly ONE dimension (sub-score rule in `../scorecard.md`).

DEFAULT numeric thresholds, declared up front so they are never set after
looking at the candidates. They are defaults the user can tune (a personal
override in the profile is allowed); state the thresholds in use in the report.
A 4 needs two agreeing labs. Without a lab measurement D2 is capped at 2.

D2 has exactly FOUR key criteria here: navigation, pickup, mopping and noise.
Pickup is one criterion built from two sub-scores (hard floor and carpet),
aggregated by their mean rounded half up (rule in `../scorecard.md`, sub-score
section). The lab's test material and protocol must match the declared one
(default: beads on hard floor, salt on carpet, as in the lavelab tests): when a
lab used another protocol (for example coffee and rice), that sub-score is `U`
for that lab, never converted.

| Criterion | Extends | How to score | Required evidence |
|---|---|---|---|
| Navigation and obstacle avoidance | D2 | Obstacles = the ones the lab used (cable, sock or plush, shoe, pet waste, straps). A failure = the robot touched, dragged or ran over an obstacle. 3 = at most 1 failure and no stuck event; 2 = 2 or 3 failures, or one stuck event; 1 = 4 or more failures. A lab that gives no per-obstacle result, or a protocol that differs from the declared one: `U` | Lab protocol results (lavelab, rtings, consumer organisations) |
| Pickup (one criterion, two sub-scores: hard floor, carpet) | D2 | Hard floor, mean pickup percent: 95 or more = 3; 85 to under 95 = 2; under 85 = 1. Carpet, pickup percent: 65 or more = 3; 50 to under 65 = 2; under 50 = 1. Criterion = mean of the two, rounded half up | Lab measurement with the protocol named (must match, see above) |
| Mopping on dried stains | D2 | Mean lab mopping score out of 5: 4 or more = 3; 3 to under 4 = 2; under 3 = 1 | Lab measurement, never the spec of hot-water washing |
| Noise at 1 m, standard mode | D2 | 54 dB or less = 3; 55 to 58 = 2; 59 or more = 1 | Measured dB at 1 m in the lab (state the mode) |
| Dock autonomy in days | D8 | Days between manual interventions = clean tank capacity divided by water per run, from the user's mopping frequency. Water per run is `U` unless the lab states litres per run; then "weekly maintenance" is reported NOT VERIFIED for every candidate. Always show the tank volumes (clean, dirty, dust bag) so the reader can do the arithmetic. A scenario with an assumed water use is allowed only labelled as an assumption | Lab-stated litres per run; vendor tank volumes as claims |
| Consumables cadence | D7 | Bags, pads, filters, brushes, cleaning solution: replacement interval and price, third-party availability | Vendor store with date, independent cost notes |
| App and cloud dependency | D8 | Works without account, offline and on the local network, or cloud only | Vendor docs, independent teardown, owner reports |
| Update commitment | D8 | Written years of security and app updates (see `software-backed-devices.md`) | Vendor page with URL and date |
| Consumables, electricity and water-connection kit (cost) | D7 | Per-year costs of bags, pads, filters, brushes and solution, plus electricity and the cost of a water-connection kit if wanted | Dated prices per retailer |

## Required evidence
Quality dimensions follow `../scorecard.md`. Measured criteria need a lab
measurement with its protocol (and the model tested). Thresholds above are
fixed before reading results; with a lab that publishes raw numbers and no
category reference they are mandatory. Trustpilot scores of the whole category
tend to be low: use them only relative to the peers listed on the page
(`../trust-assessment.md`, Trustpilot checklist). Statutory rights and the
mediation duty (verify on Legifrance) matter more than the brand's shop rating:
buy from a seller established in the buyer's country when possible.

Must-have patterns (each is a D1 gate, UNVERIFIED until supported):
- auto-empty dust bin or bag;
- clean-water plus dirty-water station;
- LiDAR: confirm the sensor TECHNOLOGY on the vendor spec AND in an independent test. Two different technologies make it UNVERIFIED; a different name for the same technology does not (rule in `../scorecard.md`, D1). Glossary: tower = LDS = LiDAR = "radar" (rotating sensor on top); "Mini-ToF" or "dToF" in the chassis = solid-state, NOT a tower; line laser = a third technology. Ask the user in step 1 whether a solid-state sensor satisfies "LiDAR at minimum"; until answered, it is UNVERIFIED;
- sold in France (a verifiable offer from a seller established there).

## Category red flags
Hard (veto):
- A cloud-only device from a vendor in insolvency proceedings or whose servers are announced for shutdown (as in `software-backed-devices.md`).
- Active safety recall without a remedy.

Soft (warning):
- Cloud-only device from a very young vendor.
- Security vulnerabilities publicly reported and not patched (also caps trust, see `../trust-assessment.md`).
- Consumables locked to the brand with no third-party option.
- Mopping claims resting only on specs (hot-water wash, rotation speed).

## Category-specific sources
rtings, lavelab, labomaison, notebookcheck, quechoisir, testachats, taenk,
electrodepot, boulanger, ecovacs-fr-shop, roborock-fr-shop, trustpilot, wikipedia (founding dates and ownership only),
eprel, fr-indice-reparabilite, rappelconso, safetygate, cisa-kev, nvd,
cnil-sanctions, annuaire-entreprises.

## Useful questions for step 1
- How often do you mop (per week)? It decides the real dock autonomy.
- Rugs and carpet (type, pile height)? Pets?
- Budget ceiling?
- Does a solid-state ToF sensor (not a rotating tower) satisfy "LiDAR at minimum"?
- Tolerance for noise (dB at 1 m)?
- Do you want a water-connection kit, or manual tank refills?

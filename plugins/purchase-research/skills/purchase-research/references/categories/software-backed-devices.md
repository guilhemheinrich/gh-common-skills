# Category profile: software-backed devices

## Scope
Phones, tablets, laptops, routers, smart-home devices, wearables, connected
appliances, TVs with smart platforms, infotainment systems. A device whose value
and safety depend on software the vendor must keep maintaining. Combine with
`appliances-and-durables.md` for connected appliances (robot vacuums:
`robot-vacuums.md`).

## Extra criteria
These are sub-scores inside D3, D7 and D8 (see the sub-score rule in
`../scorecard.md`). Each criterion extends exactly ONE dimension.

| Criterion | Extends | How to score | Required evidence |
|---|---|---|---|
| Update policy length | D8 | Guaranteed years of security updates counted from the date of purchase availability, not from launch. 1-2 years = 1, 3-4 = 2, 5-6 = 3, 7+ = 4. "No written commitment found after checking vendor pages" = 1 (documented absence); "not checked / inaccessible" = `U` | Written commitment (vendor page or box) with URL and date; verbal promises count as unstated |
| Observed update cadence | D8 | Release history of the last 12-24 months: regular, irregular, abandoned | Firmware or OS release notes, vendor update pages, third-party trackers |
| End-of-life date | D8 | Remaining supported years at purchase date | endoflife.date, vendor lifecycle page |
| Vulnerability history and patch latency | D8 | Number of CVEs, severity, days between public disclosure and patch; "actively exploited" is checked against the CISA Known Exploited Vulnerabilities catalog | NVD, CVE records, CISA KEV, vendor advisories |
| Open versus closed firmware | D8 | Community firmware or bootloader unlock possible after support ends | Vendor and community documentation |
| Cloud dependency | D8 | Does it work offline and on the local network? What happens if the vendor stops its servers? | Vendor docs, independent teardown, owner reports |
| Mandatory account or subscription | D7 | Include subscription in cost per year; flag if needed for core function | Vendor pricing page, review notes |
| Data collection and privacy | D8 | Data collected, location of processing, opt-outs, track record (regulator sanctions, for example CNIL) | Privacy policy, privacy reviews, regulator actions |
| Commitment on spare parts and battery | D3 | Replaceable battery, parts years offered, anchored to the legal floor (see D3 in `../scorecard.md`) | Vendor statement; for smartphones and tablets, the repairability class on the EU energy label in EPREL (from 2025, verify the current status) |

## Required evidence
Do not score update policy above 2 without a written vendor commitment.
Do not score vulnerability handling without at least one record of past
vulnerabilities and fixes (absence of CVEs on an obscure product is NOT
evidence of security: it can mean nobody looked). Cloud dependency is `U`
until tested or documented.

## EU context (state cautiously, verify current status before relying on it)
- The EU ecodesign rules for smartphones and tablets (applying from mid-2025, per the regulation published in 2023) require energy label data, a minimum number of years of spare parts and software updates after the product leaves the market, and repairability and durability information. Check EPREL for the model, and check the exact current obligations on an official source.
- The EU Cyber Resilience Act sets cybersecurity obligations for products with digital elements, with obligations phased in over several years (reporting duties first, main obligations later). Verify the current application dates before telling the user a given product is covered.
- Sellers of goods with digital elements owe security and conformity updates for the period the consumer can reasonably expect (Directive (EU) 2019/771, transposed in the French consumer code). Verify on Legifrance and EUR-Lex.
- These rules apply to products placed on the EU market and do not guarantee a vendor's behaviour; vendors' own written commitments still matter.

## Category red flags
Hard (veto):
- A cloud-only device from a vendor in insolvency proceedings or whose servers have been announced for shutdown.
- Known actively exploited vulnerability (listed in the CISA KEV catalog) with no patch and no vendor response.

Soft (warning):
- No stated update period.
- Last firmware or OS release more than 12-18 months old for a product still on sale.
- Brand younger than a few years selling a cloud-only device.
- Mandatory account or subscription for a core function.
- Update period counted from launch of the model, leaving little time from the purchase date.
- Support promise limited to "security updates" with no feature updates when the product's value depends on features.
- Vendor with a history of disabling features after sale.
- Data sharing with third parties that cannot be disabled.

## Category-specific sources
endoflife, nvd, cve, cisa-kev, cnil-sanctions, mozilla-pni (archived), eprel, ifixit,
notebookcheck, dxomark, rtings, legifrance, eurlex, reddit (to find failure themes only).

## Useful questions for step 1
- How many years do you want to keep it?
- Does it need to work without internet?
- Do you accept a subscription or an account?
- Which ecosystem do you already use (compatibility, standard such as Matter)?
- How sensitive is the data it will see (camera, microphone, location)?

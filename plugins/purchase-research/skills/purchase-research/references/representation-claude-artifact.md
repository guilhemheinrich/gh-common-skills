# For Claude only. Not part of the method.

How to turn the finished research into a Claude Artifact: one HTML page hosted
at a claude.ai link, private to the owner until they choose to share it.

## When to use

Optional representation listed under "Representations" in `SKILL.md` (step 9).
It carries the same content as `templates/report.md`, the same offer links and
the same `U` for unknowns. The chat summary stays the primary output: never
replace it with the page, and never delay it for the page. Build the page only
after the research and the verdict are final, from the finished report, and only
when the artifacts tools are available in the session.

## First: read the hosting guide

Before writing the page, call the claude-artifacts `guide` tool with intent
"other", then with topics "pages" and "design". The hosting rules change over
time: **what the guide returns wins over this file.**

The account may also offer a Data artifact type for dashboards (see `list_types`
and `describe_type`). The plain-page template below is the portable default: use
it unless the guide or the user points to the Data type.

## Build a report page

1. Copy `templates/report-artifact.html` to the session scratchpad (never edit
   the template in the repository, never write the page into a repository).
2. Replace the whole `REPORT` object (it carries an "EXAMPLE DATA" comment) with
   the finished report. Every field maps to a section of `templates/report.md`
   (table below). Data text stays in the user's language.
3. Translate the `LABELS` object to the user's language. The template ships with
   French labels; the code, the comments and the schema stay in English.
4. Drop a section only when the report itself has no data for it (an empty or
   missing field makes the page skip that section). **Never fill a gap**: an
   unknown is `"U"` or `null`, never `0`, never an estimate, never a copied
   value from another candidate.
5. Check source ids: every id cited anywhere (`sources[]` arrays or inside free
   text, such as `S12`) must exist in `sources[]`. An unknown id is drawn in red
   and logged to the console.
6. Run the one check below, then publish.

Free-text fields may cite source ids in the text; the page turns them into links
to the Sources table. Quote marks inside data strings: use the typographic form
of the user's language, or escape them.

## REPORT schema

| Field | Content |
|---|---|
| `meta` | `title` (the finding), `date`, `language`, `category`, `country`, `horizon`, `budget {min, max, ceiling, tolerance, currency}`, `change_notice` (string or null), `gates[]` (D1 must-haves), `assumptions[]`, `confidence {level: high\|medium\|low, reasons[], coverage_line}` |
| `verdicts` | `best_value` and `best_if_budget_allows`: `{candidate, reason, same_as_best_value?}`; `avoid[]`: `{candidate or label + offer, reason}`; `conditional[]`: `{candidate, reason, confirm}`; `what_would_change[]`: strings |
| `candidates[]` | `id`, `name`, `short?`, `brand`, `model_match` (`exact\|sibling`), `status` (`ranked\|dominated\|conditional\|excluded\|ineligible`), `d1 {state: PASS\|FAIL\|UNVERIFIED, note, sources[]}`, `scores {D2..D8}`, `offers[]`, `brand_trust`, `seller_trust`, `note` |
| `scores.Dn` | `score` (0-4 or `"U"`), `unrounded?`, `n?`, `confidence?`, `sources[]`, `note?`, `partial?` (for example `"67,8 EUR/yr, purchase only"` while the score stays `U`), `subscores?[{label, text, score?, sources[]}]` |
| `offers[]` (all offers of a candidate) | `seller`, `seller_type` (`brand_store\|retailer\|marketplace`), `price`, `currency`, `tax_delivery`, `date`, `in_stock`, `url` (product page where the price was read; `null` shows "no link"; rules in `scorecard.md`, never invented), `eligible` (`true\|false\|null`), `ineligible_reason`, `is_reference` (the cheapest eligible offer, the "best price"), `note?`, `sources?[]`. The page derives the reference offer from `is_reference`, then the first eligible offer, then the first offer. `verdicts.avoid[].offer` may carry its own `url` |
| `ladder` | `steps[{from, to, delta, buys[{kind: gain\|loss\|claimed, text, sources[]}], matters: essential\|useful\|irrelevant, verdict: justified\|partly\|not_justified\|not_demonstrated, note}]`, `dominated[{candidate, by, reason, low_confidence}]`, `conditional_note`, `sensitivity_line`, `notes[]`, `unmeasured[{name, price, claim, sources[]}]` |
| `offers_spread` | `scope`, `min`, `median` (null shows `U`), `max`, `currency`, `history_check` |
| `excluded[]` | `{name, reason, sources[]}`: considered but excluded |
| `trust` | `brands[]` and `sellers[]`: `{name, level T0-T4, provisional?, candidates[ids], launch {text, sources[]}, platforms[{platform, rating, count, one_star_pct, five_star_pct, claimed, invited, twelve_month_count, read_date, note, sources[]}], themes[], note, sources[]}`; `review_integrity[{platform, level, result: PASS\|FAIL\|INCONCLUSIVE\|NOT-CHECKED\|null, volume, invited_share, notes, sources[]}]` |
| `flags` | `hard[]` and `soft[]`: `{candidate, text, sources[], check_state: VERIFIED-PRESENT\|VERIFIED-ABSENT\|NOT-CHECKED}`; `hard_note` (what "no hard flag" covers and what was not checked); `checks[{name, states {candidateId: state}, sources[]}]` |
| `sources[]` | `id` (`S1`, `S19b`), `title`, `url` (http or https, else shown as text), `extra_urls?[]`, `kind`, `tier` (`A\|B\|C\|null`), `published`, `accessed`, `model_tested`, `note?` |
| `pages_to_open[]` | `{text, url?}` |

Ladder node order is by price and derived from `steps` (every candidate that
appears as `from` or `to`). A candidate with `status: "conditional"` is drawn
dashed with "if confirmed, would sit here"; `dominated` entries are drawn under
the rail, faded, with the dominator named, and are not rungs.

## Section to field mapping (templates/report.md)

| Page section | report.md section | REPORT field |
|---|---|---|
| Header, notice, need and assumptions | title, change notice, Need and assumptions | `meta` |
| Verdict strip | Verdict and confidence | `verdicts`, `meta.confidence` |
| Price ladder, step cards | Price ladder | `ladder`, `candidates[].offers` |
| Scorecard heat grid, cell detail | Scorecard (and D2/D3 sub-scores) | `candidates[].d1`, `candidates[].scores` |
| Offers table, spread line, excluded list | Offers, Candidates (excluded) | `candidates[].offers`, `offers_spread`, `excluded` |
| Trust, review integrity | Trust: brand, Trust: seller, Review integrity | `trust` |
| Red flags | Red flags (with check states) | `flags` |
| Candidate cards | Candidates | `candidates[]` |
| What would change | What would change the verdict | `verdicts.what_would_change` |
| Pages to open | Pages to open (degraded mode) | `pages_to_open` |
| Sources | Sources | `sources` |
| Footer | date of the research | `meta.date` |

## Constraints known as of 2026-12 (verify against the guide)

- One complete HTML document starting with `<!DOCTYPE html>`; all CSS, JS and data inline.
- Only cdnjs, jsdelivr, unpkg libraries and Google Fonts load from outside. The template uses no library and Google Fonts only; it falls back to system fonts if they do not load.
- Remote images do not load: inline SVG only. Never hotlink product photos.
- `fetch` to other hosts is blocked.
- No `alert`, no print, no download.
- Links are plain `<a href>` and open outside the page. Only http and https URLs are linked.
- `localStorage` only for a remembered filter, always inside try/catch (the template remembers the "show dominated columns" toggle).
- In `location.hash` only a plain `#name` (ASCII letters, digits, hyphens). Never `settings`, `sidebar`, `customize`, `upgrade`, `downloads` or `comment-*`. Source rows use `#S12`; sections use `#sec-ladder` and similar.
- Light and dark themes: full light palette in the bare `:root` block, redefined under `@media (prefers-color-scheme: dark)` guarded by `:root:not([data-theme="light"])`, and again under `:root[data-theme="dark"]`; `color-scheme` set; explicit body background from a token.
- Minimum 16 px gutter; wide tables scroll inside their own `overflow-x:auto` container, never the body; readable at 360-400 px.
- Everything meant to be read is visible at rest after load (no `opacity:0` waiting for a scroll).
- Never write a dollar sign directly before a digit anywhere in the page (write "EUR 299" or "299 EUR").

## Design rules the template follows (keep them when editing)

- Summary before detail: verdict strip on the first screen, then the ladder, then the evidence.
- The price ladder is the main graphic and is drawn proportionally to price on a labelled scale, with the budget ceiling as a vertical line and the tolerance zone hatched. Connectors are coloured by step verdict AND differ in stroke style (solid, dashed, dotted), and the verdict is always written as text too.
- The Notation section keeps its collapsed reading guide ("Comment lire les notes"), generic data in `LABELS.guide`; translate it with the other labels, never drop it.
- Colour is never the only carrier of meaning: scores print their number, `U` is hatched and dashed and prints "U", check states print their name.
- Semantic colours (good, warn, crit, unknown) are separate from the accent (petrol) and only ever mean a verdict or a state.
- Three visually distinct kinds in step cards: measured gains (solid, "+"), measured losses (solid, "minus"), claimed-not-measured (dashed, hatched, "?").
- Under 860 px the rail becomes a vertical timeline with a proportional position bar per node.
- All text from `REPORT` goes through DOM text nodes (`el()` helper, never `innerHTML`); URLs pass `safeUrl()` (http/https only).
- Headings in order (one h1, h2 per section, h3 inside), semantic tables with `scope`, visible focus states, `text-wrap: balance` on headings, tabular numerals, `prefers-reduced-motion` respected.
- Avoid the generic looks: no cream and serif and terracotta, no near-black and acid green, no purple-blue gradient hero, no emoji as markers, not everything centred, not the same rounded card everywhere.
- Wherever a model is named (verdict card, ladder node, scorecard column, step card, candidate card) the page shows a "Best price" link to the reference offer and an "Offers" disclosure that lists ALL offers in place (reference first and highlighted, ineligible ones faded with their reason). It is a plain `details` element: keyboard operable, closed by a second click or Escape, and the Offers table section still lists every offer, so the disclosure is never the only way to see them.
- Tokens (named colours, fonts, one-line layout comment) stay at the top of `<style>`.

## One check before publishing

Open the file once and look at it at desktop width and at about 390 px if a
browser is available (the built-in browser: open the file, `resize_window` to
390x844, then reset with preset "desktop"). Look for: a section missing, text
clipped at the right edge of the rail, horizontal scroll of the page body, red
(unknown) source ids. If no browser is available, extract the script and run
`node --check` on it.

## Publishing

1. Write the HTML file in the session scratchpad, not in a repository.
2. Publish with `publish_files` (`as: "index.html"`, title, icon "cart"), or `publish_version` with the whole HTML if `publish_files` is not available. The title is the finding or a short form of it.
3. Give the user the URL and say the page is private to them until THEY share it: this server cannot change sharing.
4. Privacy: a report that contains personal data from the personal layer (profile, address, budget history, household details) must not be shared without asking the user first. Keep such data out of the page unless the user wants it there.

### Updating a published report

Read the live state with `get_artifact` (version id, read mode). For a small
change (a price, a verdict, a label) use `edit_version` with exact `old_text`
that occurs once, and `base_version` set to the live version. For a rebuilt
report use `publish_version` or `publish_files` with the same slug and
`base_version`. If the call is rejected as a conflict, read again and retry from
the live version. When the artifact is shared (`read` is users, org or public),
pass `shared_live` with that value; never republish a shared page with changes
the user did not ask for. After an update that changes prices or the verdict,
change `meta.date` and say so in the chat.

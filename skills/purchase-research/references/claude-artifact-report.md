# For Claude only. Not part of the method.

How to turn the finished research into a Claude Artifact: one HTML page hosted
at a claude.ai link, private to the owner until they choose to share it.

## First: read the hosting rules

Before writing the page, call the claude-artifacts `guide` tool with intent
"other", then with topics "pages" and "design". The hosting rules change over
time: what the guide returns wins over this file.

## Constraints known as of 2026-12 (verify against the guide)

- One complete HTML document starting with `<!DOCTYPE html>`.
- All CSS, JS and data inline.
- Remote images do not load: use inline SVG. Never hotlink product photos.
- External fetch is blocked.
- Links to sources are plain `<a href>` (they open outside the page).
- No downloads, no alert, no print.
- Light and dark themes through `data-theme` on the root element.
- Tables must stay readable at 360 px width (horizontal scroll container or stacked cells).

## Page structure

1. Title = the finding, for example "Model B is the best value; Model C's +120 EUR buys nothing you need".
2. First screen: verdict, overall confidence, and the price ladder as the main graphic: horizontal steps, each step labelled with the price delta and coloured by verdict (justified, partly justified, not justified, not demonstrated).
3. Scorecard table: `U` visible, confidence (n) and source ids shown in each cell; offers table (candidate x seller) next to it.
4. Trust section: brand and seller side by side.
5. Red flags: hard (veto) and soft (warning), with evidence.
6. One card per candidate. Sources are cited per finding (source ids), not per candidate.
7. Assumptions and what would change the verdict.
8. Full source list with access dates and tiers.
9. Date of the research.

## Implementation

- Keep the data in a JS array (candidates, ladder steps, scores, sources) and render the sections with `map()`.
- All source text goes in through `textContent`, or escape & < > " ' before joining strings into HTML (data rendered with `map().join('')`): titles, quotes and reviews come from the web.
- Do not invent prices, ratings or reviews to fill gaps: show `U`.
- Write the page in the user's language.

## Publishing

1. Write the HTML file in the session scratchpad, not in a repository.
2. Publish with `publish_files` (or `publish_version` if it is not available) with a title and the icon "cart".
3. The artifact is private by default: give the user the URL and say it is private. Sharing is the user's decision; this server cannot change it.

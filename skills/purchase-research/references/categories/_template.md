# Category profile template

A category profile adds sub-scores to the fixed scorecard (`../scorecard.md`) for
one family of products. Each criterion extends exactly ONE dimension (D2 to
D8); the dimension score is the rounded mean of its sub-scores (see the
sub-score rule in `../scorecard.md`). Copy this file to `<category-name>.md` and fill every
section. Keep it factual and tool-oriented: what to measure, where, and what
counts as a red flag. Do not put prices or product recommendations here.

If a category does not have a profile, derive these sections on the fly and state them
to the user before scoring.

## Scope
Which products this profile covers, and which other profiles it commonly combines with.

## Extra criteria
For each criterion: name, what it measures, the ONE scorecard dimension it extends
(D2 to D8), how to score it (0-4 anchors or a measured value), and what evidence is acceptable.

| Criterion | Extends | How to score | Required evidence |
|---|---|---|---|
| ... | D3 | ... | ... |

## Required evidence
The minimum evidence needed before the category scores may be anything but `U`
(for example: at least one independent lab test, plus a written vendor commitment).

## Category red flags
Hard (veto) and soft (warning) rules specific to this category, in the same form
as in `../scorecard.md`.

## Category-specific sources
List source ids from `../sources.yaml`. Extra category sources can also come
from the user's personal layer (`achat/sources/<category>`, see
`../personal-layer.md`). If a needed source is missing, use it with a full URL in the
report, and propose adding it to `sources.yaml` (with verification) at the end of the research.

## Useful questions for step 1
Questions that matter for this category and that the user may not think of
(for example: how long do you plan to keep it, how important is repair).

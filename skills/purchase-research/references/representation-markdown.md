# Representation: Markdown note

Optional representation listed under "Representations" in `SKILL.md` (step 9).
The template is `templates/report.md`.

## Purpose

Keep the finished research as a durable, searchable Markdown note, so that a
later research can start from it (`references/personal-layer.md`, step 0). It
carries the same content as the chat summary and the other representations: the
same sections, the same offer links, the same `U` for unknowns. Never fill a gap
to make the note look complete.

## Two targets

| Target | Front matter | Where it goes |
|---|---|---|
| Joplin note | A fenced code block at the top of the note body | The research notebook of the personal layer |
| Plain `.md` file | Real YAML front matter (`---` block) | The research folder of the store, or any folder the user names |

Folder names, the title convention and the hierarchy are defined once in
`references/personal-layer.md`; do not restate them here. The note title is
`<YYYY-MM-DD> <category> - <short title>`.

## Joplin

- Joplin does not interpret YAML front matter. Put the front-matter block as a
  fenced code block (three backticks, language `yaml`) at the very top of the
  note, so it stays readable and the same text can be moved to a file unchanged.
- No HTML. Tables, headings and Markdown links are fine.
- Saving, when the Joplin MCP tools are available:
  1. `list_notebooks` to find the id of the research notebook (hierarchy in
     `references/personal-layer.md`). If a level of the hierarchy is missing,
     create it with `create_notebook` first.
  2. `create_note` with that notebook id, the title above and the report as the
     body. One note per research.
  3. Never delete a note and never overwrite an existing one without asking the
     user. To refresh an earlier research, ask, then either update it on
     request or create a new dated note.
  4. Report back the note title and its notebook.
- If the Joplin tools are not available, fall back to the plain-file target.

## Plain file

- Real YAML front matter: the `---` block at the top of `templates/report.md`,
  as is.
- File name: the note title, made filesystem safe.
- Write it in the store folder when `PURCHASE_STORE` is set; otherwise write it
  where the user can import it and say where.

## Offer links

- Every model name in the title, the verdict, the candidates table, the ladder
  and the scorecard header is a Markdown link to its reference offer (best
  price): `[Model](URL)`.
- The Offers section lists ALL offers per candidate as
  `Seller (own / marketplace) - price - date - link`, the reference offer first
  and marked, ineligible offers last with the reason. An offer without a URL is
  written without link, as "no link". Link rules (page opened on the stated
  date, canonical product page, no tracking parameters, never invented) are in
  `references/scorecard.md`, "Offers, ladder and verdict rules".
- Under each recommended pick in the verdict, add the "Where to buy" mini list
  of `templates/report.md`.

## Long reports

Keep the section order of `templates/report.md`. The Sources table stays at the
end, whatever the length, so that every source id (S1, S2...) resolves in one
place.

## Sharing

A note is private to its store. A report that used the personal layer (profile,
budget habits, owned products) is not copied to a shared notebook, a shared
folder or a public page without asking the user.

## Checklist: what must be in the note

- [ ] Front matter (category, date, budget, picks, prices with dates and URL,
      status, revisit_after)
- [ ] Title (the finding) and the change of need or budget, if any
- [ ] Need and assumptions
- [ ] Candidates (why included) and Considered but excluded
- [ ] Offers: all offers per candidate, reference first, with links or "no link"
- [ ] Price ladder, with the "same product, different price", seller effect and
      sensitivity lines
- [ ] Scorecard (D1-D8, `U` where unknown) with the "How to read the scores" block of `templates/report.md` kept, and the evidence-coverage line
- [ ] Trust: brand, Trust: seller, Review integrity
- [ ] Red flags with check states
- [ ] Verdict and confidence, with "Where to buy" under each recommended pick
- [ ] What would change the verdict
- [ ] Pages to open (degraded mode), when any page could not be read
- [ ] Sources table (id, title, URL, model tested, published, accessed, tier)

# Personal layer (optional persistence)

Loaded on demand from step 0 and step 9 of `SKILL.md`.

## Purpose

A persistence layer made of Markdown notes that describe the user's persona and
history, so that a research starts from what is already known and leaves
something reusable. It is kept OUTSIDE the shared repository (private data).
The spec is backend agnostic: a Joplin notebook of Markdown notes, or a plain
folder of `.md` files with the same hierarchy (a notebook = a folder, a note =
a file). Never hardcode a path or a token.

## Finding the store

1. The environment variable `PURCHASE_STORE`, pointing to a folder.
2. Otherwise, when the Joplin MCP tools are available in the session, the
   notebook named `achat`.
3. If neither is reachable: run without persistence, write the final report as
   a local Markdown file the user can import (front matter included), and say so.

## Hierarchy (names are fixed so notes are findable)

```
achat/
  profil                  persona: country, language, budget habits, preferred and
                          avoided brands, tolerance for noise / risk / maintenance,
                          products already owned, per-category threshold overrides,
                          standing must-haves. Free Markdown, short fixed header.
  sources/<category>      extra or preferred sources for a category (for example
                          robot-vacuums): a table with the fields of sources.yaml
                          (id, name, url, kind, independence, tier, caveats, status,
                          last_checked). May also DISABLE or re-tier a shared source,
                          with a reason.
  recherches/<YYYY-MM-DD> <category> - <short title>
                          one note per research: the report, with a front-matter block
                          (category, date, budget, picks, prices with dates,
                          status: open | bought | abandoned, revisit_after).
  suivi                   watch list: products to re-check, target price, last price
                          seen with its date.
```

Blank templates are in `templates/personal/`; `templates/report.md` starts with
the front-matter block, so a saved report is a valid `recherches/` note.

## Rules

- Step 0 (before step 1): if a store is reachable, read `profil`,
  `sources/<category>` and any earlier `recherches/` note for the same
  category. Reuse evidence that is still fresh: prices older than 30 days are
  stale and must be re-read; tests and registry data may be reused with their
  original dates. Say what was reused.
  No store, but an earlier report is provided by the user or already exists in
  the session: treat it like an earlier `recherches/` note, with the same
  freshness rules (prices older than 30 days are re-read; tests and registry
  data are reused with their original dates) and say what was reused.
- Precedence: the user's words in this conversation > `profil` > skill
  defaults. A profile NEVER lowers the evidence floor, never removes a hard red
  flag and never turns `U` into a score. Personal sources use the same schema
  and tier rules; a user-chosen tier cannot exceed what the independence field
  allows (see `sources.yaml` and `scorecard.md`).
- Step 9 (output): save the report as a note in `recherches/` with the front
  matter; update `suivi` if the user wants to follow a product; PROPOSE profile
  updates (new preferences learned, sources that worked or failed). Never write
  `profil` silently: show the proposed diff and ask.
- Privacy: nothing from the personal layer is committed to the shared
  repository; the repository ships templates only.
- Note format and saving through the Joplin tools or a plain file:
  `references/representation-markdown.md`.

## Access (paywalled sources and API keys)

The `profil` carries an "access" block (template in `templates/personal/profil.md`):
- `subscriptions`: the ids (from `sources.yaml`) of paywalled sources the user
  subscribes to, for example `quechoisir`, `testachats`, `rtings`.
- `api_key_vars`: the NAMES of environment variables that hold API keys, for
  example `TRUSTPILOT_API_KEY`. NAMES only, NEVER values. Keys live in an
  unversioned file or in the OS environment: never in the repository, never in
  a note, never pasted into chat. A key variable that is not set means the
  source is simply unavailable (degraded mode).

Rule for a source whose `status` is `paywalled` when the profile lists it under
`subscriptions`: use the browser pane in which the user is already signed in.
- The user signs in themselves. The agent never types, stores or asks for
  credentials, and never bypasses a login, a paywall or a bot check.
- Read only what the signed-in page shows; record the source as read through
  the user's subscription, with the date.
- No signed-in session (or no browser pane): degraded mode (`SKILL.md`): ask the
  user to open the pages, or to paste the text.
- A source not listed under `subscriptions` stays on the free summary only.

Whether a given source can actually be read this way (layout, anti-bot) is
not tested: record what happened, never infer hidden scores.

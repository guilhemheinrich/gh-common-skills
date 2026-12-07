# gh-common-skills

Shared, general-purpose skills for Claude Code. Each skill is a self-contained
directory that can be copied or linked into any user's skills folder. Skills here
are not tied to one project or company.

## Layout

```
skills/<name>/
  SKILL.md          method only, short; frontmatter name + description
  references/       details loaded on demand (profiles, data, guides)
  templates/        output skeletons (templates/personal/ for private-layer notes)
  scripts/          optional helper tools (purchase-research: scripts/jsonld_probe/, a polite JSON-LD extractor for ratings and offers)
```

A skill may ship `references/personal-layer.md` plus `templates/personal/`
(purchase-research does): an optional persistence layer of Markdown notes about
the user (persona, preferred sources, past research, watch list), kept outside
this repository (a Joplin notebook or a plain folder pointed to by an
environment variable). The repository ships blank templates only.

Current skills:

| Skill | Purpose |
|---|---|
| `purchase-research` | Strict, repeatable web research before a purchase: fixed scorecard, price ladder, brand and seller trust, review-integrity checks |

## Install

Copy or symlink a skill directory into your Claude Code skills folder.

```bash
# copy
cp -r skills/purchase-research ~/.claude/skills/

# or symlink (updates follow the repo)
ln -s "$(pwd)/skills/purchase-research" ~/.claude/skills/purchase-research
```

On Windows use a junction instead of a symlink, for example from PowerShell:
`New-Item -ItemType Junction -Path "$HOME\.claude\skills\purchase-research" -Target "D:\path\to\skills\purchase-research"`.

Restart or reload Claude Code so the skill is listed.

## Add a source (purchase-research)

Edit `skills/purchase-research/references/sources.yaml`. Copy an entry, fill every
field (the schema is documented at the top of the file), and only add the site
after fetching it and confirming it resolves and does what `measures` claims. Set
`last_checked` to the date of the check, and `status` to `paywalled` or `degraded`
when automated reading is limited. Add a `search_url` only if the pattern was
verified.

## Add a category (purchase-research)

Copy `skills/purchase-research/references/categories/_template.md` to a new file
named after the category, fill each section, and reference source ids from
`sources.yaml`. The method itself (`SKILL.md`) stays category-agnostic: category
criteria belong only in profiles.

## Conventions

- All files are written in English; skills tell Claude to answer in the user's language.
- Never write a dollar sign directly before a digit in a skill file: slash-command argument substitution would consume it. Write "EUR 299", "299 EUR" or "USD 49".

---
name: pdbg-game-rules
description: Document or maintain PDBG game rules, card mechanics, zones, WCS metadata, or expansion gimmicks without inventing unsupported behavior.
---

# PDBG Game Rules

Use this skill when documenting or interpreting game rules, card classes, zones, XP, drafting, expansion gimmicks, or bots.

## Source Priority

1. Specific game setup or expansion rules
2. Bundled Comprehensive Rules
3. Bundled Tournament Rules
4. Historical rulebook and authoritative Git/card history
5. Card text itself

Do not use card-browser assumptions as rules evidence.

## Required Boundaries

- XP: fixed, negative, and variable values are different.
- Specific setup rules override general setup rules.
- A card under Trainer is public and owned, but is not controlled as a normal play-zone card.
- Ongoing and in-front-of-Trainer cards remain in play during end cleanup.
- WCS tier is currently database metadata, not a repository-implemented draft engine.
- No repository implementation of bots or a local play engine exists.
- Do not infer draft pack sizes, draft direction, bot decisions, or generation gimmick state without source text.

## Update Workflow

1. Read `docs/GAME_RULES.md`.
2. Check bundled PDFs and relevant card text.
3. Cite the authoritative source in the documentation.
4. Mark uncertain or expansion-specific behavior explicitly.
5. Keep implementation status separate from rules text.

Right:

```markdown
The repository does not implement WCS drafting; `wcs_tier` is filterable metadata only.
```

Wrong:

```markdown
WCS uses four eight-card packs and round-by-round snake drafting.
```

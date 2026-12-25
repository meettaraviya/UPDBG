---
name: pdbg-card-data
description: Import and modify PDBG card records, filters, lookup joins, API caching, or card assets safely.
---

# PDBG Card Data

Use this skill for card CSV imports, `cards`/`cards_flat` queries, card lookup APIs, card filters, or related-card behavior.

## Workflow

1. Confirm whether the change affects `cards`, `cards_flat`, lookup tables, join tables, or only UI presentation.
2. Preserve the public `card_id` format and normalize Unicode dashes to `-`.
3. Update `src/lib/cardQueries.js` and `/api/cards` together if filter semantics change.
4. Update card image handling through `src/lib/cardAssets.js`.
5. Preserve exact XP semantics: fixed integers, negative values, and `*` variable XP.
6. Run `npm run check:env` before a Supabase-backed import or query.
7. Run `npm run lint`.

## Import

```bash
npm run check:env
npm run db:import-cards -- path/to/cards.csv
```

The import script upserts `cards`, lookup tables, and join rows. It must fail loudly on invalid XP or unresolved lookup names.

## Export

```bash
npm run db:export-cards
```

This reads `cards_flat` in ordered pages of 1,000 rows and writes JSON and CSV under `data/exports/`. It preserves image paths as references and does not download artwork.
Use the anon key where RLS permits the read; keep any service-role key server-side.

## Caching

- Browser card filtering should continue to hit `/api/cards`.
- Next.js unstable-cache and CDN cache semantics are separate.
- Bump cache namespaces when query semantics, normalized parameters, or result shape change.
- Do not cache unbounded or unvalidated query inputs.

## Example

Right:

```text
card_id=PDB-001, xp=*, primary_types=Pokemon
```

Wrong:

```text
Convert every non-numeric XP value to 0 silently.
```

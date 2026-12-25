---
description: Card database queries, CSV imports, and card asset conventions
applyTo: 'scripts/**/*.{js,mjs},src/lib/card*.{js,ts},src/app/api/cards/**/*.{js,jsx}'
---

# Card Data Conventions

- Card IDs are stable public identifiers such as `PDB-001`; UUID primary keys are internal where applicable.
- Preserve order and de-duplicate related card IDs.
- Normalize Unicode dashes to ASCII `-` in card-ID comparisons.
- For array filters, distinguish AND/OR include modes from exclude modes and handle `__none__` explicitly.
- Keep `/api/cards` filter normalization aligned with `src/lib/cardQueries.js`.
- Keep public card API cache headers and Next.js unstable-cache namespaces intentional and documented.
- The card import script must fail on invalid XP values or unresolved lookup names rather than silently coercing data.
- Resolve stored `image_path` values through `NEXT_PUBLIC_CARD_ASSETS_HOST`; do not assume every card has a public legacy `image_url`.
- Preserve `wcs_tier` as numeric competitive metadata unless a separate WCS rule source documents drafting behavior.

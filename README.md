
# PDBG Site

A Next.js application for the fan-made Pokémon Deckbuilding Game. It provides a searchable card database, published articles and author profiles, downloadable rules/resources, and a Supabase-backed article administration experience.

## Features

- Card browser with URL-backed filters, sorting, multiple view modes, and incremental loading
- Card detail pages with images, effects, rules clarifications, WCS tier, and related cards
- Article listing and filtering by group, tag, author, and text
- MDX article rendering with card references, images, inline rows, and GFM
- Magic-link authentication for authors and editors
- Role-based article editing and publishing
- Admin tools for article groups, tags, and editor allow-list entries
- Local resource directory discovery for PDFs and documents

## Technology

- Next.js 16 App Router and React 19
- Supabase for authentication, database queries, and storage URLs
- MDX and `react-markdown`-based content rendering
- Tailwind CSS 3/PostCSS
- Vercel Analytics

## Requirements

- Node.js 20 or newer
- npm
- A configured Supabase project
- Access to card and article asset storage or a compatible public asset host

## Local Setup

1. Install dependencies:

   ```bash
   npm install
   ```

2. Create `.env.local` in the repository root.

   ```dotenv
   NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
   NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
   NEXT_PUBLIC_CARD_ASSETS_HOST=https://your-card-assets-host.example

   # Required only by the card import script or server actions using the admin client
   SUPABASE_URL=https://your-project.supabase.co
   SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
   ```

   `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY` are required for normal application operation. `NEXT_PUBLIC_CARD_ASSETS_HOST` is used to turn stored card image paths into public URLs. The service-role key is server-only and must never be exposed to browser code.

3. Start the development server:

   ```bash
   npm run dev
   ```

4. Open `http://localhost:3000`.

## Commands

```bash
npm run dev       # Start Next.js in development mode
npm run build     # Create a production build
npm run start     # Run the production build
npm run lint      # Run ESLint
```

## Card Import

The CSV import utility upserts normalized card data and lookup/join tables:

```bash
node scripts/importCards.mjs data/cards_import.csv
```

The script expects `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY` and writes to the `cards`, lookup, and join tables described in [the architecture guide](docs/ARCHITECTURE.md).

To export the current card catalog from the `cards_flat` view into structured JSON and CSV:

```bash
npm run db:export-cards
```

The export is written to `data/exports/cards.json` and `data/exports/cards.csv` by default. Pass an output directory after `--` to change it:

```bash
npm run db:export-cards -- path/to/output
```

The exporter reads up to 1,000 cards per Supabase query and retains image paths/URLs as data references; it does not download card artwork. It prefers the public anon key and respects Supabase RLS, falling back to the server-only service-role key if configured.

## Repository Customization

Project-local Copilot guidance is stored in:

- `.github/copilot-instructions.md` for global repository conventions
- `.github/instructions/*.instructions.md` for file-pattern-specific Next.js, card, and article rules
- `.github/skills/pdbg-card-data/SKILL.md` for card imports and queries
- `.github/skills/pdbg-articles/SKILL.md` for article and MDX workflows
- `.github/skills/pdbg-game-rules/SKILL.md` for rules-source and implementation-boundary checks

Before environment-dependent work, run:

```bash
npm run check:env
```

## Repository Guide

- [Architecture and code guide](docs/ARCHITECTURE.md)
- [Game rules and mechanics guide](docs/GAME_RULES.md)
- [Card layout schema](docs/CARD_LAYOUT_SCHEMA.md)
- [Public and admin route map](docs/ARCHITECTURE.md#route-map)
- [Supabase and asset integrations](docs/ARCHITECTURE.md#data-and-integrations)
- [Contributing to cards or articles](docs/ARCHITECTURE.md#common-development-workflows)

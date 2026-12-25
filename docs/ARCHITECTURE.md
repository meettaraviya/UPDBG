# Architecture and Code Guide

## Overview

PDBG Site is a Next.js App Router application with three main areas:

1. **Card database** - browse and filter cards, open detail pages, and navigate related cards.
2. **Articles** - publish MDX content, group and tag articles, and link articles to card records.
3. **Administration** - authenticate allow-listed users and manage drafts, published articles, metadata, and editor roles.

For game-system terminology and gameplay mechanics, see [Game Rules and Mechanics](GAME_RULES.md).

Public pages can render server-side and use Supabase with the anon key. Administrative actions are server-side and rely on Supabase auth sessions plus an application-level `article_editors` role table. Supabase Row Level Security should remain the final authorization boundary.

## Route Map

### Public pages

| Route | Purpose | Main implementation |
|---|---|---|
| `/` | Site landing page and featured articles | `src/app/page.js` |
| `/cards` | Filterable, incremental card browser | `src/app/cards/page.js`, `src/app/cards/CardsClientPage.js` |
| `/cards/[cardId]` | Card detail and related-card view | `src/app/cards/[cardId]/page.js` |
| `/articles` | Published article list and filters | `src/app/articles/page.js` |
| `/articles/[slug]` | Published article body and metadata | `src/app/articles/[slug]/page.js` |
| `/authors/[slug]` | Author profile, bio, and published articles | `src/app/authors/[slug]/page.js` |
| `/resources` | Downloads and embedded tutorial videos | `src/app/resources/page.js` |
| `/contact` | Project contact/support information | `src/app/contact/page.js` |
| `/login` | Passwordless author/editor login | `src/app/login/page.js` |

The shared banner and navigation are implemented in `src/components/SiteBanner.js`.

### Authenticated article routes

| Route | Purpose |
|---|---|
| `/auth/callback` | Exchanges a Supabase email-link code and creates the session cookie |
| `/articles/preview/[id]` | Renders a draft or published article for allow-listed users |
| `/admin/articles` | Lists editable articles for the current role |
| `/admin/articles/new` | Creates a new draft and opens it in the editor |
| `/admin/articles/[id]` | Edits article metadata and MDX body |
| `/admin/meta` | Manages article groups and tags |
| `/admin/editors` | Admin-only editor allow-list management |

The nested admin layouts enforce authentication and role access. `/admin/layout.js` allows any existing editor role; `/admin/editors/layout.js` restricts access to `admin`.

## Card System

### Data query layer

`src/lib/cardQueries.js` is the primary card query module. It:

- Applies set, type, cost, XP, tier, attack-count, keyword, subtype, symbol, name, and effect filters
- Supports include/exclude and "None" sentinels for array fields
- Builds Supabase/Postgres filters for array columns
- Supports sorting and offset/limit pagination
- Returns both `data` and exact `count`
- Uses `/api/cards` in browser code and direct Supabase queries on the server

The application primarily reads the `cards_flat` Supabase view. Card detail and hover data also read from `cards` or `cards_flat`.

### Browser flow

`CardsClientPage.js` keeps filtering and pagination state in the URL. It:

- Uses `useSearchParams` for shareable filter state
- Reads/restores view and panel preferences from `localStorage`
- Fetches incremental batches when an IntersectionObserver sentinel becomes visible
- Merges results by card ID
- Supports full card, thumbnail, and text views
- Restores the card list position after returning from detail/article navigation

Card filter controls live in `src/components/CardFilters.js`.

### API routes

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/cards` | GET | Filtered, paginated card search with CDN and Next Data Cache |
| `/api/cards/[cardId]` | GET | Small card lookup for hover previews |
| `/api/cards/batch` | POST | Resolve up to 100 card IDs for article prefetch |
| `/api/cards/lookup` | GET | Flat card lookup by `card_id` |
| `/api/card-preview` | GET | Legacy preview lookup over `cards_flat` |

The `/api/cards` route normalizes filter/query parameters and caches results in Next.js Data Cache for one year. It also emits public CDN cache headers with stale-while-revalidate behavior. Cache namespaces should be bumped if the query shape or implementation changes.

### Card detail flow

`src/app/cards/[cardId]/page.js` fetches one row by `card_id`, not the UUID primary key. It reconstructs return links from the `from` search parameter, renders image variants, effects, rules, WCS tier, and a list of related card IDs.

`src/lib/cardAssets.js` converts `image_path` values into public asset URLs using `NEXT_PUBLIC_CARD_ASSETS_HOST`.

## Article System

### Article listing

`src/app/articles/page.js` fetches published articles and joins:

- `article_groups`
- `article_tags` -> `tags`
- `article_authors` -> `profiles`

Filtering is performed with Supabase query filters and joined IDs for tags and authors. Date sorting is completed in JavaScript after loading.

The article list preserves the current query string in a `from` parameter so a card detail page or article can return to the original list.

### Article detail and rendering

`src/app/articles/[slug]/page.js` renders only `status = 'published'`. `src/app/articles/[slug]/ArticleBody.js` preprocesses the stored `body_mdx` and serializes it with GFM support.

Article MDX supports:

- Standard Markdown
- `CardRef` or `[[CARD-ID]]` card references
- `<CardImage>` / `<Card>` card images
- `<CardInline>` or `<CardInlineRow>` / `<CardRow>` inline card layouts
- `<SupabaseImage>` / `<Img>` Supabase storage images

`[[CARD-ID]]` references are converted outside fenced code blocks. Valid references use a pattern such as `PDB-001`; card IDs are normalized by replacing Unicode dash characters with ASCII `-`.

The client prefetches referenced cards through `/api/cards/batch`, while `CardRef` uses a shared in-memory cache and lazy fetch fallback. This keeps article hover previews fast and avoids repeated card lookups.

### Author profiles

`src/app/authors/[slug]/page.js` accepts a profile vanity slug or UUID. It renders profile metadata and joins through `article_authors` to list published articles.

Avatar URLs come from `avatar_path`:

- HTTP(S) paths are used directly
- Relative paths are resolved under the Supabase `avatars` public storage bucket

## Authentication and Authorization

Supabase SSR helpers live in `src/lib/supabase/server.js` and `src/lib/supabase/browser.js`.

The login flow is:

1. `/login` requests a Supabase OTP magic link with `shouldCreateUser: false`.
2. Supabase redirects to `/auth/callback?next=/admin/articles`.
3. The callback exchanges the authorization code, writes auth cookies, loads the user, and requires a matching `article_editors` row.
4. The callback signs unauthorized users out.

Roles are:

- `author`: may edit articles in which they are an author
- `editor`: may edit article content and manage tags/groups in implemented actions
- `admin`: may publish/unpublish, manage metadata, and manage editor allow-list entries

The role hierarchy is enforced in server actions and layouts in addition to UI visibility. Current author restrictions include:

- Cannot change article group or tags
- Cannot add, remove, or reorder authors
- May update title, slug, excerpt, and MDX body

Publishing and unpublishing require at least `editor`. Article metadata actions also revalidate public and admin routes.

## Data and Integrations

### Supabase

The application uses both the anon and service-role keys:

- Browser and server components use `NEXT_PUBLIC_SUPABASE_ANON_KEY`
- `/auth/callback` and server layouts use auth cookies with the anon key
- `scripts/importCards.mjs` and `src/lib/supabase/admin.js` use `SUPABASE_SERVICE_ROLE_KEY`

The service-role key must only exist in server-side environments.

Application-confirmed tables and views include:

| Name | Usage |
|---|---|
| `cards` | Card base records and import target |
| `cards_flat` | Denormalized card query/view, including filter/sort helper columns |
| `primary_types`, `keywords`, `subtypes`, `symbols` | Card lookup values |
| `card_primary_types`, `card_keywords`, `card_subtypes`, `card_symbols` | Card-to-lookups join tables |
| `profiles` | Author identity, display name, slug, avatar, and bio |
| `article_editors` | Auth-user allow list and role |
| `articles` | Article metadata and MDX body |
| `article_groups` | Article section/group metadata |
| `tags` | Article tags |
| `article_tags` | Article-to-tag join table |
| `article_authors` | Article-to-profile join table with author position/role |

No SQL migrations or Supabase schema dump are stored in this repository. Database table setup and RLS policies must be managed in the Supabase project.

### Assets

Card image paths are resolved through `NEXT_PUBLIC_CARD_ASSETS_HOST`. Supabase storage is used for avatars and article images:

- Avatars: public `avatars` bucket
- Article `<SupabaseImage>` values: public bucket selected in component props

Static public assets include logos and downloadable files under `public/downloads`.

## Shared Components

| Component | Responsibility |
|---|---|
| `SiteBanner` | Shared logo and navigation |
| `CardFilters` | URL-backed card filter controls |
| `CardRef` | Card hover preview and card detail link |
| `CardImage` / `CardImageGallery` | Card image rendering and variants |
| `CardInlineRow` | Inline article card layouts |
| `SupabaseImage` | Public Supabase storage image rendering |
| `ArticleBody` | MDX compilation and article component mapping |
| `BackToResultsButton` | Restores card browser or article navigation state |
| `ConfirmForm` | Confirmation-required admin mutations |
| `ViewportScrollbar` | Card-browser viewport scrollbar behavior |
| `FadeIn` | Page transition animation wrapper |
| `DebugViewport` | Development-only viewport diagnostics |

Some of the component directory contains alternate or legacy implementations, including `src/components/articles/CardRef.js` and `src/components/articles/ArticleEditorClient.jsx`. The active article detail route imports `src/components/CardRef.js` through `src/app/articles/[slug]/ArticleBody.js`; verify imports before refactoring or replacing legacy variants.

## Card Import Workflow

`scripts/importCards.mjs` reads a CSV file (default: `data/cards_import.csv`) and:

1. Parses card IDs, XP values, costs, text, arrays, related IDs, and rules
2. Calculates `attack_count` from exact `Attack:` markers
3. Upserts rows into `cards`
4. Upserts lookup values for primary types, keywords, subtypes, and symbols
5. Resolves lookup IDs
6. Replaces each card's join-table rows

List fields use `|` separators and accept `__none__` for an empty list. Related cards accept Postgres array literals, pipe-delimited values, or comma-delimited values.

Run it with:

```bash
node scripts/importCards.mjs path/to/cards.csv
```

The script fails loudly on invalid XP values or unresolved lookup names. It requires both Supabase URL and service-role credentials.

To export the current `cards_flat` view for analysis, run `npm run db:export-cards`. It writes `cards.json` and `cards.csv` under `data/exports/` by default and reads at most 1,000 rows per Supabase query. It uses the anon key when available, respecting RLS, and otherwise may use the server-only service-role key. Image paths/URLs are exported as references; artwork is not downloaded.

## Common Development Workflows

### Add or change a public route

- Add a `page.js` under `src/app`
- Reuse `SiteBanner` for consistent navigation
- Use `createClient` from `src/lib/supabase/server.js` for server-side Supabase access
- Preserve `from`/back-navigation parameters when linking into card detail pages

### Change card filters

- Update the controls and URL parameters in `src/components/CardFilters.js`
- Update filter handling in `src/lib/cardQueries.js`
- Update API parameter normalization in `src/app/api/cards/route.js`
- Bump the `/api/cards` cache namespace when the normalized query shape or semantics change

### Add or edit article content

- Create/edit through `/admin/articles/[id]`
- Use `[[CARD-ID]]` for a prefetchable card reference
- Use existing MDX components or add a mapped component to `ArticleBody`
- Revalidate public routes after publish/unpublish or metadata changes

### Change roles or metadata

- Update server actions together with UI/layout restrictions
- Keep application checks in server code
- Rely on Supabase RLS for database enforcement
- Revalidate affected admin and public paths

## Configuration

Key configuration files:

- `next.config.mjs`: React Compiler enabled
- `jsconfig.json`: `@/*` alias maps to `src/*`
- `tailwind.config.js`: Tailwind configuration
- `postcss.config.js`: PostCSS pipeline
- `eslint.config.mjs`: ESLint configuration

## Validation

Run:

```bash
npm run lint
npm run build
```

The build requires valid public Supabase environment variables and network access to resources used during build-time server rendering. There is no test suite or database migration directory in the current repository snapshot.

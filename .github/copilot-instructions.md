# PDBG Site Repository Instructions

- This is a Next.js 16 App Router, React 19, Supabase, and Tailwind repository.
- Use the `@/*` alias for imports from `src/*`.
- Preserve public/admin route boundaries: public pages should not require auth; admin pages and mutations must verify the Supabase session and `article_editors.role`.
- Reuse `src/lib/supabase/server.js` for Server Components and `src/lib/supabase/browser.js` for Client Components.
- Never expose `SUPABASE_SERVICE_ROLE_KEY` to browser code.
- Keep `cards_flat` and card APIs in mind when changing card filters or sorting.
- Preserve `from` navigation parameters when linking from articles or cards.
- Treat `docs/GAME_RULES.md` and the bundled rule PDFs as authoritative game documentation.
- Do not invent WCS drafting rules or bot behavior; mark repository gaps explicitly.
- Use ASCII by default in source comments unless a file already uses Unicode for user-facing content.
- Run `npm run check:env` before environment-dependent work and `npm run lint` after code changes.

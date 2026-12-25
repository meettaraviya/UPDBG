---
description: Next.js App Router and Supabase implementation conventions
applyTo: 'src/**/*.{js,jsx,ts,tsx}'
---

# Next.js and Supabase Conventions

- Prefer Server Components for Supabase reads and static/public rendering.
- Put client-only state and browser interactions in files marked `"use client"`.
- Use `createClient` from `src/lib/supabase/server.js` in server code.
- Use `createClient` from `src/lib/supabase/browser.js` for browser auth and client interactions.
- Do not create `supabase-js` clients with the service-role key in a Client Component.
- When using dynamic route params or search params in Next.js 16, accept and await Promise-like values before destructuring.
- Revalidate public article and card paths after server mutations where cached or prerendered data may change.
- Bump unstable-cache namespaces if cached card query semantics or normalized query shape change.
- Preserve role checks in server actions and layouts, not only in UI visibility.

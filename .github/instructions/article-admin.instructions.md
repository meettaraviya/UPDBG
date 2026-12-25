---
description: Article MDX, author profiles, and role-based administration
applyTo: 'src/app/admin/**/*.{js,jsx,ts,tsx},src/app/articles/**/*.{js,jsx,ts,tsx},src/app/authors/**/*.{js,jsx,ts,tsx},src/lib/articles/**/*.{js,ts}'
---

# Article Administration Conventions

- Published article routes must require `status = 'published'`; preview routes may load any status but must require authentication and editor allow-list membership.
- Roles are `author < editor < admin`. Authors can edit only articles in `article_authors`, and cannot change group, tags, or author membership.
- Only editor/admin roles may publish or unpublish articles.
- Use Supabase auth and `article_editors` checks in server code. UI hiding is not authorization.
- Preserve ordered article authors by the `position` column.
- Preserve the `from` article query string when linking an article to card details.
- Card references in MDX use `[[CARD-ID]]` outside fenced code blocks. Preserve normalization and batch-prefetch behavior.
- Revalidate `/articles`, article detail paths, `/admin/articles`, and the edited article after mutations.

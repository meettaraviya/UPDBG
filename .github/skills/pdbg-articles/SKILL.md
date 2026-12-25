---
name: pdbg-articles
description: Implement or debug PDBG article publishing, MDX rendering, author profiles, or role-based administration.
---

# PDBG Articles

Use this skill for `/articles`, `/authors`, `/admin/articles`, article previews, MDX, tags/groups, or Supabase article mutations.

## Workflow

1. Identify whether the route is public, preview-only, or role-protected.
2. Read articles only as published where public detail/list behavior requires it.
3. Verify `article_editors.role` and article authorship in Server Components or server actions.
4. Preserve ordered authors by `position` and ordered groups/tags.
5. Preserve the `from` query string for card back-navigation.
6. Revalidate public and admin routes after mutations.

## Role Rules

- `author`: edit authored articles only; do not change group, tags, or author list
- `editor`: edit and manage article metadata
- `admin`: publish, unpublish, manage metadata, and manage editor allow-list entries

Application role checks are not substitutes for Supabase RLS.

## MDX

Supported article components include `CardRef`, `CardImage`, `CardInlineRow`, and `SupabaseImage`. Card references should use `[[CARD-ID]]` outside fenced code fences.

Example:

```mdx
<CardRow card="PDB-001" />
The reference [[PDB-001]] opens a hover preview.
```

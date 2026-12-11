# Tote Tracker — Supabase edition

This branch (`claude/tote-supabase`) runs Tote Tracker the same way as the chores
app: a static React front end on GitHub + a **Supabase** back end (no server to run).

## Supabase project
- Project: **tote-tracker** (ref `lqjgvpnkzhsrpusqnwkc`)
- Postgres tables: `profiles`, `totes`, `items`, `photos`, `settings` (all with Row-Level Security)
- Auth: Supabase Auth (email + password); roles `admin` / `editor` / `viewer` in `profiles`
- Storage: private bucket `tote-photos` for scan images
- Edge Functions: `register`, `analyze`, `admin-create-user`, `admin-manage-user`
- Public read of a shared tote via the `get_shared_tote(token)` RPC

The public Supabase URL and anon key are baked into `frontend/src/lib/supabase.js`
(safe to ship — all access is guarded by RLS).

## One-time setup steps (in the Supabase dashboard)
1. **Authentication → Sign In / Providers → Email:** turn **OFF** "Allow new users to
   sign up". All account creation goes through the app's Edge Functions, so this keeps
   signups invite-only. (The in-app "Open Registration" toggle still works.)
2. **Edge Functions → Secrets:** add `ANTHROPIC_API_KEY` (a valid key) so AI photo
   scanning works. Optional: `ANTHROPIC_MODEL` (defaults to `claude-sonnet-5`).

## Deploy the front end (GitHub Pages, like the chores app)
A GitHub Actions workflow (`.github/workflows/deploy-tote-tracker.yml`) builds
`tote-tracker/frontend` and publishes it to a **`gh-pages`** branch on every push to
`claude/tote-supabase`. (It deploys straight from this branch — no merge to `main`.)

One-time setup:
1. The workflow runs automatically on push and creates the `gh-pages` branch.
2. In the repo on GitHub: **Settings → Pages → Build and deployment → Source:
   "Deploy from a branch" → Branch: `gh-pages` / `(root)` → Save**.
3. The site publishes at **https://jcchavez650.github.io/JC-Home/**

The app uses hash-based routes and a `/JC-Home/` base path so it works correctly
under that URL (refreshes and QR share links included). No environment variables needed.

## First run
The **first person to sign up becomes the admin**. After that, registration is
invite-only — the admin adds users from the **Users** page.

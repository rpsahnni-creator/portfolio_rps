# Deploying to Vercel

One Vercel project serves the whole site from this repo:

- **Frontend** — the React app in `frontend/` is built (`yarn build`) and served as static files.
- **Backend** — `api/index.py` runs the FastAPI app from `backend/server.py` as a Python
  function. `vercel.json` sends every `/api/*` request to it, so the frontend calls `/api/...`
  on the same domain (no CORS setup needed, and the admin login cookie just works).
- **Database** — Vercel doesn't run PostgreSQL itself, so use a hosted one. **Neon** (free tier,
  one click from Vercel's Marketplace) is the easiest. Uploaded images and the resume PDF are
  stored in the database, so nothing is lost between deploys.

All config is already in the repo: `vercel.json`, `api/index.py`, `requirements.txt`,
`.vercelignore`.

## 1. Import the project

1. Push this repo to GitHub.
2. [vercel.com/new](https://vercel.com/new) → import the repo.
3. Leave **Root Directory** as the repo root (`./`) and **Framework Preset** as "Other" —
   `vercel.json` already sets the install/build commands and output folder.
4. Don't deploy yet if it asks — add the database and environment variables first (step 2–3).
   (If it deploys anyway, it will just fail until they exist; redeploy after step 3.)

## 2. Add a database (Neon)

1. Vercel project → **Storage** → **Create Database** → **Neon** (Postgres).
2. Pick the region **Singapore (ap-southeast-1)** — the API function runs in Vercel's Singapore
   region (`sin1` in `vercel.json`), and the two should be close together. If you choose another
   region, change `regions` in `vercel.json` to the nearest Vercel region.
3. Connect it to the project for all environments. This adds `DATABASE_URL` (and a few other
   `POSTGRES_*`/`PG*` variables) automatically.

Tables and seed content are created automatically on the first API request.

> Using another provider (Supabase, Railway, your own server)? Just set `DATABASE_URL` to its
> connection string (`postgresql://user:pass@host:5432/db?sslmode=require`). Use the provider's
> **pooled** connection string if it has one.

## 3. Environment variables

Vercel project → **Settings → Environment Variables** (Production + Preview):

| Variable | Value |
|---|---|
| `DATABASE_URL` | added by the Neon integration (step 2) |
| `JWT_SECRET` | a long random string — e.g. `python -c "import secrets; print(secrets.token_urlsafe(48))"` |
| `ADMIN_EMAIL` | admin panel login email |
| `ADMIN_PASSWORD` | admin panel password (only used the first time, to create the admin) |
| `OWNER_EMAIL` | where new contact-form enquiries are sent |
| `CORS_ORIGINS` | your site URL, e.g. `https://your-domain.com` (comma-separate several) |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM_EMAIL`, `SMTP_USE_TLS` | same as `backend/.env.example` |
| `EMAIL_FROM_NAME`, `EMAIL_REPLY_TO` | optional |
| `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` / `GEMINI_API_KEY`, `CHAT_PROVIDER` | for the AI chatbot (at least one key) |

Leave `REACT_APP_BACKEND_URL` **unset** — the frontend then calls `/api` on its own domain.

Then **Deployments → Redeploy**.

## 4. Custom domain

Project → **Settings → Domains** → add your domain and follow the DNS instructions. HTTPS is
automatic. Update `CORS_ORIGINS` to the new domain and redeploy.

If the domain currently points at the AWS EC2 server, changing its DNS records to Vercel moves
traffic over. If the old server's database has content you want to keep (enquiries, analytics,
admin edits, uploads), copy it into Neon **before the first API request** creates fresh tables:

```bash
# on the EC2 server
docker compose exec db pg_dump -U postgres --no-owner rps_portfolio > rps_portfolio.sql
# then, from your machine, load it into Neon (use the *unpooled* connection string)
psql "<DATABASE_URL_UNPOOLED>" -f rps_portfolio.sql
```

## Limits to know

- **Uploads**: Vercel rejects request bodies over 4.5 MB, so on Vercel the admin upload limit is
  4 MB (images are re-encoded to WebP anyway).
- **Cold starts**: the first API request after a quiet period takes a second or two longer while
  the function starts and connects to the database.
- **Function timeout**: 60 s (`maxDuration` in `vercel.json`), enough for chatbot replies.

## Local development is unchanged

`uvicorn`, `yarn start` and `docker compose up` work exactly as before (see the main README).
The Vercel-specific behaviour (lazy startup, small DB pool, 4 MB upload cap) only switches on
when the `VERCEL` environment variable is present, which Vercel sets automatically.

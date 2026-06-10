# Habit Tracker

Personal habit tracker that syncs with Google Calendar (via n8n) and supports manual
logging. Single-user, Google OAuth, dark mode only, installable as a PWA.

- **Backend:** Django 5 + Django REST Framework (session auth)
- **Frontend:** React 18 + TypeScript + Tailwind CSS, built with Vite
- **Database:** PostgreSQL 16 (SQLite fallback for local dev)
- **Deployment:** Docker Compose — `web` (Django/Gunicorn), `db` (Postgres), `caddy`
  (static frontend + reverse proxy with automatic HTTPS)

The full specification lives in [CLAUDE.md](CLAUDE.md).

## Quick start (Docker)

```bash
cp .env.example .env   # fill in real values (see below)
docker compose up -d --build
```

Caddy serves the app on your `DOMAIN` (automatic HTTPS) and proxies `/api/`,
`/accounts/` and `/django-admin/` to Django.

### Environment variables (`.env`)

| Variable | Purpose |
|----------|---------|
| `SECRET_KEY` | Django secret key |
| `DEBUG` | `False` in production |
| `DATABASE_URL` | e.g. `postgres://habits:habits@db:5432/habits` |
| `POSTGRES_PASSWORD` | password for the `db` service |
| `ALLOWED_HOSTS` | comma-separated hostnames |
| `CSRF_TRUSTED_ORIGINS` | e.g. `https://habits.example.com` |
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | OAuth credentials |
| `ALLOWED_EMAIL` | the only Google account allowed to sign in |
| `SYNC_API_KEY` | shared secret for n8n sync calls |
| `DOMAIN` | hostname Caddy serves |

### Google OAuth setup

1. In Google Cloud Console create an **OAuth client ID** (web application).
2. Authorized redirect URI: `https://<DOMAIN>/accounts/google/login/callback/`.
3. Put the client ID/secret into `.env`. Any Google account other than
   `ALLOWED_EMAIL` is redirected to an "Access denied" page.

## n8n integration

Both endpoints require the header `X-Sync-Token: <SYNC_API_KEY>`. Events are matched
to habits via the habit's **Google Calendar ID** field, and deduplicated by
`google_event_id` (`update_or_create`), so repeated syncs are idempotent.

**Initial / bulk sync** — `POST /api/sync/bulk/`

```json
[
  { "id": "evt123", "summary": "Morning run", "start": "2026-06-09", "calendar_id": "abc@group.calendar.google.com" }
]
```

`start` may be `YYYY-MM-DD`, an ISO datetime, or a Google-style
`{"date": ...}` / `{"dateTime": ...}` object. Response: `{"created": n, "updated": m, "skipped": k}`.

**Single event trigger** — `POST /api/sync/event/`

```json
{ "id": "evt123", "summary": "Morning run", "start": "2026-06-09", "calendar_id": "abc@...", "status": "confirmed" }
```

`status: "cancelled"` deletes the corresponding log; anything else upserts.

## Local development

Backend (SQLite by default — no env needed):

```bash
python3 -m venv .venv && .venv/bin/pip install -r backend/requirements.txt
cd backend
../.venv/bin/python manage.py migrate
../.venv/bin/python manage.py runserver   # http://localhost:8000
```

Frontend (dev server proxies `/api` and `/accounts` to `:8000`):

```bash
cd frontend
npm install
npm run dev   # http://localhost:5173
```

> Note: Google sign-in needs OAuth credentials even locally
> (`GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `ALLOWED_EMAIL` env vars, redirect URI
> `http://localhost:5173/accounts/google/login/callback/`).

### Tests

```bash
cd backend && ../.venv/bin/python manage.py test   # 47 tests
cd frontend && npx vitest run                      # date-helper unit tests
```

## API overview

| Endpoint | Description |
|----------|-------------|
| `GET /api/auth/user/` · `POST /api/auth/logout/` | session info / logout |
| `GET·POST /api/habits/` · `PATCH·DELETE /api/habits/:id/` | habit CRUD (delete = soft) |
| `GET /api/logs/?habit=:id&month=YYYY-MM` · `POST /api/logs/` · `DELETE /api/logs/:id/` | logs; only `manual` logs deletable |
| `GET /api/stats/summary/` | per-habit streaks and counts |
| `POST /api/sync/bulk/` · `POST /api/sync/event/` | n8n sync (X-Sync-Token) |

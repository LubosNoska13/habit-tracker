# Habit Tracker Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the full-stack Habit Tracker specified in `CLAUDE.md` — Django 5 + DRF API with Google Calendar sync endpoints, React 18 + TS + Tailwind dark-mode frontend, packaged with Docker Compose (web, db, caddy).

**Architecture:** Django serves a session-authenticated JSON API under `/api/` (plus allauth OAuth under `/accounts/`); React is a static SPA built by Vite and served by Caddy, which reverse-proxies `/api/` and `/accounts/` to Django. n8n pushes Google Calendar events into `/api/sync/*` authenticated by an `X-Sync-Token` header. PostgreSQL in production; SQLite fallback for local dev/tests (no Postgres-specific features used).

**Tech Stack:** Django 5, DRF, django-allauth (Google), dj-database-url, gunicorn, whitenoise · React 18, TypeScript, Vite 5, Tailwind CSS 3 (Node 18 on dev machine — hence Vite 5/Tailwind 3), react-router-dom, axios · PostgreSQL 16, Caddy 2.

**Environment notes (dev machine):** Python 3.12, Node 18.19, Docker 29 available but **no compose plugin** — compose stack cannot be run locally; verify via backend test suite (SQLite), `npm run build`, and `docker build` of each image.

**Spec interpretation decisions (locked in):**
- `current_streak`: counts back from today; if today is not yet logged, a streak ending yesterday still counts (streak isn't broken until the day ends). `today_done` reports today separately.
- Sync event `start` may be a plain `"YYYY-MM-DD"` string, an ISO datetime string, or a Google-style object `{"date": ...}` / `{"dateTime": ...}` — accept all, store the date part.
- GCal event `summary` is stored as the log's `note`.
- Unknown `calendar_id` in sync payloads: skip that event (bulk) / return 404-ish ignore (single) rather than erroring the whole batch; response reports counts.
- `SyncState` model is created per spec but token bookkeeping is driven by n8n; the API only updates `last_sync` on successful sync calls.
- Frontend serving: the `caddy` compose service builds from `frontend/Dockerfile` (multi-stage: node build → caddy image with `dist/` at `/srv`), mounting the root `Caddyfile`.

---

## File Structure

```
habit-tracker/
├── docker-compose.yml          # web, db, caddy
├── Caddyfile                   # static SPA + /api,/accounts proxy
├── .env.example
├── .gitignore
├── backend/
│   ├── Dockerfile              # python:3.12-slim + gunicorn
│   ├── requirements.txt
│   ├── manage.py
│   └── app/
│       ├── __init__.py
│       ├── settings.py         # env-driven, allauth, DRF defaults
│       ├── urls.py
│       ├── wsgi.py
│       ├── habits/
│       │   ├── __init__.py, apps.py, admin.py
│       │   ├── models.py       # HabitType, HabitLog, SyncState
│       │   ├── serializers.py
│       │   ├── views.py        # viewsets + stats
│       │   ├── stats.py        # pure streak functions
│       │   ├── urls.py
│       │   ├── adapters.py     # allauth ALLOWED_EMAIL gate
│       │   ├── auth_views.py   # /api/auth/user/, /api/auth/logout/
│       │   ├── migrations/
│       │   └── tests/          # test_models, test_api, test_stats, test_auth
│       └── sync/
│           ├── __init__.py, apps.py
│           ├── views.py        # bulk + event
│           ├── utils.py        # parse_event_date, token check
│           ├── urls.py
│           └── tests.py
└── frontend/
    ├── Dockerfile              # node build → caddy serve
    ├── package.json, vite.config.ts, tsconfig*.json
    ├── tailwind.config.js      # darkMode 'class', token palette
    ├── index.html              # <html class="dark">, Inter font
    ├── public/manifest.json, public/sw.js, public/icons/
    └── src/
        ├── main.tsx, App.tsx, index.css
        ├── types/index.ts      # HabitType, HabitLog, HabitStats, User
        ├── api/client.ts       # axios instance (CSRF, credentials)
        ├── api/habits.ts, api/logs.ts, api/stats.ts, api/auth.ts
        ├── hooks/useAuth.tsx   # auth context/provider
        ├── lib/dates.ts        # month grid helpers (tested w/ vitest)
        ├── components/Layout.tsx        # sidebar / bottom tabs
        ├── components/HabitCard.tsx
        ├── components/HeatmapCalendar.tsx
        ├── components/LogEntry.tsx
        ├── components/HabitFormModal.tsx
        └── pages/Dashboard.tsx, Habits.tsx, Logs.tsx, Login.tsx, AccessDenied.tsx
```

---

### Task 1: Repo + backend scaffold

**Files:** Create `.gitignore`, `backend/requirements.txt`, `backend/manage.py`, `backend/app/{__init__,settings,urls,wsgi}.py`, `backend/app/habits/` and `backend/app/sync/` app skeletons.

- [ ] `.gitignore`: `__pycache__/`, `*.pyc`, `.env`, `db.sqlite3`, `node_modules/`, `dist/`, `.venv/`, `staticfiles/`
- [ ] `requirements.txt`:
  ```
  Django>=5.0,<6.0
  djangorestframework>=3.15
  django-allauth[socialaccount]>=65.0
  dj-database-url>=2.0
  psycopg[binary]>=3.1
  gunicorn>=22.0
  whitenoise>=6.6
  ```
- [ ] Create venv `.venv`, install requirements.
- [ ] `settings.py` essentials: env-driven `SECRET_KEY`/`DEBUG`/`DATABASE_URL` (sqlite fallback `backend/db.sqlite3`); `ALLOWED_EMAIL`, `SYNC_API_KEY` read from env; apps: django defaults + `django.contrib.sites`, `allauth`, `allauth.account`, `allauth.socialaccount`, `allauth.socialaccount.providers.google`, `rest_framework`, `app.habits`, `app.sync`; `SITE_ID=1`; allauth: email-only Google login, `SOCIALACCOUNT_ADAPTER='app.habits.adapters.RestrictedSocialAdapter'`, `LOGIN_REDIRECT_URL='/'`; DRF defaults: `SessionAuthentication`, `IsAuthenticated`; whitenoise middleware + `allauth.account.middleware.AccountMiddleware`; `USE_TZ=True`; `CSRF_TRUSTED_ORIGINS` from env.
- [ ] `urls.py`: `/django-admin/`, `/accounts/` (allauth), `/api/` → habits urls, `/api/sync/` → sync urls.
- [ ] Verify: `python manage.py check` → "System check identified no issues".
- [ ] Commit: `feat: scaffold Django backend with settings and app skeletons`

### Task 2: Models

**Files:** `backend/app/habits/models.py`, `admin.py`, migration, `tests/test_models.py`.

- [ ] Write failing tests: HabitType str/defaults; HabitLog unique `google_event_id` (two logs with same id → IntegrityError) and `unique_together`-free manual logs; SyncState OneToOne.
- [ ] Models per CLAUDE.md:
  ```python
  class HabitType(models.Model):
      name = models.CharField(max_length=100)
      color = models.CharField(max_length=7)          # "#RRGGBB"
      icon = models.CharField(max_length=10)          # emoji
      google_calendar_id = models.CharField(max_length=255, null=True, blank=True)
      created_at = models.DateTimeField(auto_now_add=True)
      is_active = models.BooleanField(default=True)

  class HabitLog(models.Model):
      SOURCE_CHOICES = [("manual", "Manual"), ("google_calendar", "Google Calendar")]
      habit_type = models.ForeignKey(HabitType, on_delete=models.CASCADE, related_name="logs")
      date = models.DateField()
      note = models.CharField(max_length=500, blank=True, default="")
      source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="manual")
      google_event_id = models.CharField(max_length=255, null=True, blank=True, unique=True)
      created_at = models.DateTimeField(auto_now_add=True)

  class SyncState(models.Model):
      habit_type = models.OneToOneField(HabitType, on_delete=models.CASCADE, related_name="sync_state")
      sync_token = models.CharField(max_length=512, null=True, blank=True)
      last_sync = models.DateTimeField(auto_now=True)
  ```
- [ ] `makemigrations habits`, run tests → pass. Register models in admin.
- [ ] Commit: `feat: add HabitType, HabitLog and SyncState models`

### Task 3: Habits & Logs API

**Files:** `serializers.py`, `views.py`, `urls.py`, `tests/test_api.py`.

- [ ] Failing tests (force_authenticate w/ a user): list returns only `is_active` habits by default; POST creates; PATCH updates; DELETE sets `is_active=False` (200/204, row still exists). Logs: GET filtered by `?habit=&month=YYYY-MM`; POST creates manual log; DELETE manual → 204; DELETE google_calendar log → 403. Unauthenticated → 403.
- [ ] `HabitTypeViewSet` (queryset `filter(is_active=True)`, `perform_destroy` soft delete), `HabitLogViewSet` (`get_queryset` parses `habit` + `month` params; `destroy` returns 403 unless `source == "manual"`). Router: `habits`, `logs`.
- [ ] Run `manage.py test app.habits` → pass. Commit: `feat: add habits and logs REST endpoints`

### Task 4: Stats summary

**Files:** `stats.py`, `views.py` (add `stats_summary` view), `urls.py`, `tests/test_stats.py`.

- [ ] Failing tests for pure functions and endpoint:
  - dates {today, today-1, today-2} → current 3, longest 3, today_done True
  - dates {today-1, today-2} → current 2 (grace day), today_done False
  - dates {today-2} → current 0
  - gap pattern → longest computed across gaps; empty → 0/0
- [ ] Implementation:
  ```python
  def current_streak(dates: set[date], today: date) -> int:
      start = today if today in dates else today - timedelta(days=1)
      if start not in dates:
          return 0
      n, d = 0, start
      while d in dates:
          n += 1
          d -= timedelta(days=1)
      return n

  def longest_streak(dates: set[date]) -> int:
      best = run = 0
      prev = None
      for d in sorted(dates):
          run = run + 1 if prev == d - timedelta(days=1) else 1
          best = max(best, run)
          prev = d
      return best
  ```
- [ ] `GET /api/stats/summary/`: for each active habit build the spec dict (`habit_id, habit_name, color, current_streak, longest_streak, month_count, total_count, today_done`); one query for all logs (`values_list("habit_type_id", "date")`), group in Python. "Today" = `timezone.localdate()`.
- [ ] Tests pass. Commit: `feat: add stats summary endpoint with streak calculation`

### Task 5: Sync endpoints

**Files:** `sync/views.py`, `sync/utils.py`, `sync/urls.py`, `sync/tests.py`.

- [ ] Failing tests: missing/wrong `X-Sync-Token` → 401; bulk creates logs idempotently (same payload twice → same row count); event upsert; event `status=="cancelled"` deletes log; unknown calendar_id skipped; `start` accepted as `"2026-06-09"`, ISO datetime, `{"date": ...}`, `{"dateTime": ...}`; `last_sync` updated on SyncState (created if missing).
- [ ] `utils.parse_event_date(start)` → `date`; `SyncTokenPermission` comparing header to `settings.SYNC_API_KEY` with `constant_time_compare` (401 when unset).
- [ ] `POST /api/sync/bulk/` (list payload) and `POST /api/sync/event/`: map `calendar_id → HabitType(google_calendar_id=...)`; `HabitLog.objects.update_or_create(google_event_id=ev["id"], defaults={habit_type, date, note=summary, source="google_calendar"})`; cancelled → `filter(google_event_id=...).delete()`. Both `@authentication_classes([])` + sync permission (CSRF-exempt, no session). Response `{"created": n, "updated": m, "skipped": k}` / `{"status": ...}`.
- [ ] Tests pass. Commit: `feat: add n8n sync endpoints with X-Sync-Token auth`

### Task 6: Auth

**Files:** `habits/adapters.py`, `habits/auth_views.py`, `habits/urls.py`, `tests/test_auth.py`.

- [ ] Failing tests: adapter raises `ImmediateHttpResponse` redirect to `/access-denied` for non-matching email, passes for `ALLOWED_EMAIL` (case-insensitive); `/api/auth/user/` 403 anon / user JSON when logged in; `POST /api/auth/logout/` logs out.
- [ ] `RestrictedSocialAdapter(DefaultSocialAccountAdapter).pre_social_login`: extract email from sociallogin; if `!= settings.ALLOWED_EMAIL` → `raise ImmediateHttpResponse(HttpResponseRedirect("/access-denied"))`. Also `is_open_for_signup` → True only for matching email.
- [ ] `auth_views.current_user` returns `{"email", "name"}`; `logout_view` (POST) calls `django.contrib.auth.logout`, returns 204. Wire into `habits/urls.py` as `auth/user/`, `auth/logout/`.
- [ ] Settings: `SOCIALACCOUNT_PROVIDERS["google"]["APP"]` from `GOOGLE_CLIENT_ID/SECRET` env; `SOCIALACCOUNT_LOGIN_ON_GET = True`.
- [ ] Tests pass; full suite green. Commit: `feat: add Google OAuth gate and auth endpoints`

### Task 7: Frontend scaffold

**Files:** `frontend/` via `npm create vite@5 ... --template react-ts`; add `tailwindcss@3 postcss autoprefixer`, `react-router-dom`, `axios`; `vitest` dev-dep.

- [ ] `tailwind.config.js`: `darkMode: 'class'`; `theme.extend.colors`: `background:#0f0f0f, surface:#1a1a1a, surfaceHover:#222222, border:#2a2a2a, primary:#f0f0f0, muted:#666666`; `fontFamily.sans: ['Inter', ...]`.
- [ ] `index.html`: `<html lang="en" class="dark">`, Inter via Google Fonts, `<meta name="theme-color" content="#0f0f0f">`, manifest link, title "Habit Tracker".
- [ ] `index.css`: tailwind directives + `body { @apply bg-background text-primary font-sans; }`.
- [ ] `vite.config.ts`: dev proxy `/api` + `/accounts` → `http://localhost:8000`.
- [ ] Verify `npm run build` succeeds. Commit: `feat: scaffold Vite React TS frontend with dark Tailwind theme`

### Task 8: Types, API layer, auth context, routing, layout

**Files:** `src/types/index.ts`, `src/api/*.ts`, `src/hooks/useAuth.tsx`, `src/lib/dates.ts` (+ vitest test), `src/components/Layout.tsx`, `src/pages/{Login,AccessDenied}.tsx`, `src/App.tsx`.

- [ ] Types mirror API: `HabitType {id,name,color,icon,google_calendar_id,created_at,is_active}`, `HabitLog {id,habit_type,date,note,source,google_event_id,created_at}`, `HabitStats` per summary shape, `User {email,name}`.
- [ ] `api/client.ts`: axios with `withCredentials`, `xsrfCookieName: 'csrftoken'`, `xsrfHeaderName: 'X-CSRFToken'`, baseURL `/api`. Typed wrappers in `api/habits.ts`, `logs.ts`, `stats.ts`, `auth.ts`.
- [ ] `lib/dates.ts`: `monthGrid(year, month)` → array of cells (date|null padding, Monday-first), `toISODate(d)`, `monthLabel`. Vitest tests: June 2026 grid length/padding, ISO formatting.
- [ ] `useAuth`: context fetching `/api/auth/user/` on mount → `{user, loading, logout}`; 401/403 → user null.
- [ ] `App.tsx`: BrowserRouter; unauthenticated → `/login`; routes `/`, `/habits`, `/logs`, `/login`, `/access-denied` inside `Layout`.
- [ ] `Layout`: desktop fixed sidebar (Dashboard/Habits/Logs, icons + labels, active = habit-colored left border/lighter surface), mobile bottom tab bar (`min-h-[44px]` targets), per design tokens. `Login`: centered card + "Sign in with Google" → `window.location.href = '/accounts/google/login/'`. `AccessDenied`: message page.
- [ ] `npm run build` + `npx vitest run` pass. Commit: `feat: add app shell, routing, auth context and API layer`

### Task 9: Dashboard

**Files:** `src/components/{HabitCard,HeatmapCalendar}.tsx`, `src/pages/Dashboard.tsx`.

- [ ] `HeatmapCalendar({year, month, loggedDates, color})`: `grid grid-cols-7 gap-1`, weekday header row, one rounded cell/day — logged: `style={{backgroundColor: color}}`; not: `bg-[#2a2a2a]`; today ring.
- [ ] `HabitCard({stats, loggedDates, onLogToday})`: icon + name with color accent bar, today status, "Log today" button (disabled/checked when `today_done`), `🔥 {current_streak}`, month count, heatmap. `rounded-xl border border-border bg-surface`.
- [ ] `Dashboard`: fetch stats summary + current-month logs per habit (parallel); 1-col mobile / `md:grid-cols-2`; "Log today" → `POST /api/logs/ {habit_type, date: todayISO}` then refetch.
- [ ] Build passes. Commit: `feat: add dashboard with habit cards and monthly heatmap`

### Task 10: Habits page

**Files:** `src/components/HabitFormModal.tsx`, `src/pages/Habits.tsx`.

- [ ] Modal (create/edit): name input; 8-color preset palette (`#ef4444 #f97316 #eab308 #22c55e #06b6d4 #3b82f6 #8b5cf6 #ec4899`) as selectable swatches; emoji picker (`💪 🏃 📖 🧘 💧 🛌 🥗 ✍️ 🎯 🎸 🧹 💊`); optional Google Calendar ID input. Drawer-from-bottom on mobile, centered modal on desktop.
- [ ] `Habits`: list rows (icon, name, color dot, GCal badge if linked) with Edit + Delete (confirm → DELETE soft); "Add Habit" button.
- [ ] Build passes. Commit: `feat: add habits management page with add/edit modal`

### Task 11: Logs page

**Files:** `src/components/LogEntry.tsx`, `src/pages/Logs.tsx`.

- [ ] `Logs`: habit dropdown (defaults to first); prev/next month nav with label; calendar grid (reuse `monthGrid`): logged days colored, click empty past/today cell → create manual log, click logged cell → if manual: confirm + delete; if google_calendar: read-only 📅 marker; future cells disabled.
- [ ] `LogEntry` list below: date, note, source badge (`manual` neutral / `google_calendar` colored, 📅).
- [ ] Build passes. Commit: `feat: add logs page with calendar editing and log list`

### Task 12: PWA

**Files:** `public/manifest.json`, `public/sw.js`, `public/icons/icon-192.png`, `icon-512.png`, register in `main.tsx`.

- [ ] Manifest: name/short_name "Habit Tracker", `display: standalone`, `background_color`/`theme_color: #0f0f0f`, icons.
- [ ] `sw.js`: install → precache `/`, `/index.html`; fetch → `/api/` GET: network-first, cache fallback (read-only offline); others: cache-first then network+cache. Skip non-GET.
- [ ] Generate simple solid-color PNG icons (Python/Pillow or base64). Register SW on load in `main.tsx` (prod only).
- [ ] Build passes. Commit: `feat: add PWA manifest and offline service worker`

### Task 13: Docker + Caddy + env

**Files:** `backend/Dockerfile`, `frontend/Dockerfile`, `docker-compose.yml`, `Caddyfile`, `.env.example`.

- [ ] `backend/Dockerfile`: `python:3.12-slim`, install reqs, copy, `collectstatic`, CMD migrate + `gunicorn app.wsgi:application -b 0.0.0.0:8000`.
- [ ] `frontend/Dockerfile`: stage 1 `node:18-alpine` build; stage 2 `caddy:2-alpine` with `COPY --from=build /app/dist /srv`.
- [ ] `docker-compose.yml`: `db` (postgres:16, volume, healthcheck), `web` (build backend, env_file .env, depends_on db healthy), `caddy` (build frontend, ports 80/443, mounts `./Caddyfile`, caddy_data volume).
- [ ] `Caddyfile`: site `{$DOMAIN:localhost}`; `handle /api/*` + `handle /accounts/*` + `handle /django-admin/*` → `reverse_proxy web:8000`; fallback `root * /srv`, `try_files {path} /index.html`, `file_server`.
- [ ] `.env.example`: `SECRET_KEY, DEBUG, DATABASE_URL, GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, ALLOWED_EMAIL, SYNC_API_KEY, DOMAIN, CSRF_TRUSTED_ORIGINS`.
- [ ] Verify: `docker build backend/` and `docker build frontend/` succeed (compose plugin unavailable locally — note in README).
- [ ] Commit: `feat: add Docker Compose deployment with Caddy reverse proxy`

### Task 14: Final verification + README

- [ ] Run full backend suite (`manage.py test`), `npx vitest run`, `npm run build`, `manage.py check --deploy` (warnings OK in dev).
- [ ] Smoke test: run dev server with sqlite, create habit + log via API (curl with session or DRF test), hit stats.
- [ ] `README.md`: setup (env vars, Google OAuth app config, compose up), n8n integration notes (bulk + event payloads, header), local dev instructions.
- [ ] Commit: `docs: add README with setup and n8n integration guide`

## Verification (end-to-end)

1. `cd backend && ../.venv/bin/python manage.py test` → all green.
2. `cd frontend && npm run build && npx vitest run` → build + tests green.
3. `docker build backend/`, `docker build frontend/` → images build.
4. Manual: dev servers up, login-gated routes redirect, sync endpoint accepts token-authenticated POSTs.

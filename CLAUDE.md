# Habit Tracker

Personal habit tracker web application. Syncs with Google Calendar as a data source, but
also supports manual habit management. **Single-user** app with Google OAuth authentication.
**Dark mode only**, responsive for desktop and mobile.

This file is the canonical specification for the project. No code exists yet — implement
against the contract below. Preserve all concrete values (hex colors, env var names,
endpoint paths, model field names, choices) exactly as written.

---

## Tech Stack

- **Backend:** Django 5 + Django REST Framework
- **Frontend:** React 18 + TypeScript + Tailwind CSS (dark mode only)
- **Database:** PostgreSQL
- **Auth:** Google OAuth via `django-allauth` — restrict to a single email via the
  `ALLOWED_EMAIL` env variable
- **Deployment:** Docker Compose (services: `web`, `db`, `caddy`)

---

## Data Models

### HabitType
- `id`
- `name` (string)
- `color` (hex string, for UI)
- `icon` (emoji string)
- `google_calendar_id` (nullable string — links to a Google Calendar)
- `created_at`
- `is_active` (boolean, soft delete)

### HabitLog
- `id`
- `habit_type` (FK → `HabitType`)
- `date` (DateField)
- `note` (optional string)
- `source` (choices: `'manual'`, `'google_calendar'`; default: `'manual'`)
- `google_event_id` (nullable, **unique** — for deduplication during sync)
- `created_at`

### SyncState
One row per `HabitType` linked to a Google Calendar.
- `habit_type` (OneToOne FK)
- `sync_token` (nullable string — Google Calendar incremental sync token)
- `last_sync` (DateTimeField)

---

## Backend API Endpoints

### Auth
- `GET /api/auth/user/` — returns current user info
- `POST /api/auth/logout/`

### Habits
- `GET /api/habits/` — list all HabitTypes
- `POST /api/habits/` — create new HabitType
- `PATCH /api/habits/:id/` — update HabitType
- `DELETE /api/habits/:id/` — soft delete (set `is_active=False`)

### Logs
- `GET /api/logs/?habit=:id&month=YYYY-MM` — filter logs by habit and month
- `POST /api/logs/` — manually create a log entry
- `DELETE /api/logs/:id/` — delete a log. **Only `source='manual'` logs may be deleted;
  Google Calendar logs cannot be deleted manually.**

### Stats
- `GET /api/stats/summary/` — returns, for each habit:
  ```json
  {
    "habit_id": 1,
    "habit_name": "Run",
    "color": "#10b981",
    "current_streak": 5,
    "longest_streak": 12,
    "month_count": 9,
    "total_count": 140,
    "today_done": true
  }
  ```
  - `current_streak`: consecutive days up to today
  - `longest_streak`: longest run of consecutive days ever
  - `month_count`: logs in the current calendar month
  - `total_count`: all logs
  - `today_done`: whether a log exists for today

### Sync
Called by n8n. Secured by an API key in the `X-Sync-Token` header, validated against the
`SYNC_API_KEY` env var.

- `POST /api/sync/bulk/` — initial sync. Accepts an array of Google Calendar events:
  ```json
  [{ "id": "...", "summary": "...", "start": "...", "calendar_id": "..." }]
  ```
  Maps `calendar_id` → `HabitType` via the `google_calendar_id` field. Uses
  `update_or_create` keyed on `google_event_id` for idempotency.

- `POST /api/sync/event/` — single event from an n8n trigger:
  ```json
  { "id": "...", "summary": "...", "start": "...", "calendar_id": "...", "status": "..." }
  ```
  - If `status == "cancelled"`, delete the corresponding log.
  - Otherwise `update_or_create` (keyed on `google_event_id`).

---

## Frontend Pages & Components

### Layout
- Sidebar navigation on desktop; bottom tab bar on mobile.
- Always dark background (`#0f0f0f` or similar near-black).
- Navigation items: **Dashboard**, **Habits**, **Logs**.

### Dashboard Page (`/`)
For each active `HabitType`, show a card with:
- Habit name + icon + color accent
- Today's status (done / not done) with a quick **"Log today"** button
- Current streak with fire emoji (🔥)
- This month's count
- Monthly heatmap calendar (current month; each day colored if logged, grey if not)

### Habits Page (`/habits`)
- List of all habits with edit/delete actions.
- **"Add Habit"** button opens a modal/drawer with:
  - Name input
  - Color picker (preset palette of 8 colors)
  - Icon picker (small set of emojis)
  - Optional: Google Calendar ID field

### Logs Page (`/logs`)
- Select habit from a dropdown.
- Month/year navigation (prev/next).
- Calendar grid view of the selected month:
  - Click a past/today date to add a manual log.
  - Click an existing log to delete it — **only if `source='manual'`**. GCal logs show a
    calendar icon and are read-only.
- List view below the calendar showing logs with date, note, and source badge.

### Stats
Shown on Dashboard cards — no separate page needed.
- **Streak calculation:** count consecutive days going backwards from today.
- **Month count:** logs in the current calendar month.
- Streak logic is a **pure backend calculation in Python**, returned via
  `/api/stats/summary/`.

### Key Components
- `HabitCard` — dashboard card described above.
- `HeatmapCalendar` — 7-column CSS grid, one cell per day, colored if logged that day.
- `LogEntry` — a row in the Logs list view.

---

## Design System (Dark Mode Only)

### Colors
| Token | Value |
|-------|-------|
| Background | `#0f0f0f` |
| Surface (cards) | `#1a1a1a` |
| Border | `#2a2a2a` |
| Text primary | `#f0f0f0` |
| Text muted | `#666666` |
| Accent | the habit's own `color` for highlights |

### Typography
- Font: **Inter** (Google Fonts)
- Sizes follow Tailwind defaults.

### Tailwind config
- `darkMode: 'class'`; add the `dark` class to `<html>` permanently.
- Extend `colors` with the palette above as named tokens.

### Component style notes
- Rounded corners: `rounded-xl` for cards, `rounded-lg` for buttons.
- **No box shadows** — use a border instead.
- Hover states: slightly lighter surface.
- Mobile: full-width cards stacked, large tap targets (min 44px).
- Desktop: 2-column grid for habit cards on the dashboard.

---

## Auth Flow
1. User visits any page → redirect to `/login` if not authenticated.
2. `/login` page shows a **"Sign in with Google"** button.
3. After OAuth, check whether the email matches the `ALLOWED_EMAIL` env var.
4. If not matched → return **403** and show an **"Access denied"** page.
5. If matched → redirect to the dashboard.

---

## Docker Compose Setup

Services:
- **web** — Django + Gunicorn on port `8000`
- **db** — PostgreSQL 16
- **caddy** — reverse proxy with automatic HTTPS. Proxies `/` to the React build and
  `/api/` to Django.

Environment variables (via `.env` file):
- `SECRET_KEY`, `DEBUG`, `DATABASE_URL`
- `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`
- `ALLOWED_EMAIL`
- `SYNC_API_KEY` (for n8n authentication)

---

## Project Structure

```
habit-tracker/
├── docker-compose.yml
├── Caddyfile
├── .env.example
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── manage.py
│   └── app/
│       ├── settings.py
│       ├── urls.py
│       ├── habits/         # models, views, serializers, urls
│       └── sync/           # sync views + utils
└── frontend/
    ├── Dockerfile
    ├── package.json
    └── src/
        ├── App.tsx
        ├── pages/          # Dashboard, Habits, Logs
        ├── components/     # HabitCard, HeatmapCalendar, LogEntry...
        ├── api/            # axios instance + API calls
        └── types/          # TypeScript interfaces
```

---

## Additional Notes
- All dates stored in **UTC**, displayed in the user's local timezone.
- `HeatmapCalendar`: 7-column CSS grid, one cell per day, colored if logged that day.
- Streak logic: pure backend calculation in Python, returned via `/api/stats/summary/`.
- **PWA:** add `manifest.json` and a basic service worker that caches the app shell and
  the last API responses for offline viewing (read-only).
- n8n connects to `/api/sync/` endpoints using the `X-Sync-Token` header; the token is
  stored in the `SYNC_API_KEY` env var.

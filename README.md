# NOVENTIQ Technologies — website, dashboards and client app

Django + Tailwind business site built from the NOVENTIQ Technologies flyer, with
role-based dashboards (owner / agent / client) and a Flutter client/agent app.

All public content — services, contacts, locations, brand colours — is editable
in Django admin. Bookings, working schedules and staff notes are managed from
the web dashboards or the API.

## Stack

| Layer | Choice |
|---|---|
| Backend | Django 6.1 |
| API | Django REST Framework + SimpleJWT |
| Styling | Tailwind CSS v4 (CLI build, no JS framework) |
| Interactivity | ~90 lines of vanilla JS |
| Database | SQLite in development; Postgres via env vars |
| Images | Pillow |
| Mobile / web app | Flutter 3.50 (client + agent) |

## Quick start

```powershell
# 1. Dependencies (venv already exists in this checkout)
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Environment (copy the example, then edit)
Copy-Item .env.example .env

# 3. Database
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_content   # flyer content + brand colours

# 4. Admin account (or reuse the local one below)
.\.venv\Scripts\python.exe manage.py createsuperuser

# Optional: demo agent/client pair with one live booking
.\.venv\Scripts\python.exe scripts\seed_test_users.py

# 5. CSS (only after template changes)
npm install
npm run css:build

# 6. Run
.\.venv\Scripts\python.exe manage.py runserver
```

Open <http://127.0.0.1:8000> and the admin at <http://127.0.0.1:8000/admin/>.
API documentation is at <http://127.0.0.1:8000/api/docs/>.

> `python` is not on PATH in this environment; use `py` or the venv interpreter
> shown above.

### Local superuser (development only)

The local database includes a seeded superuser named **`admin`**. Set a private
development password before using or sharing the local database:

```powershell
.\.venv\Scripts\python.exe manage.py changepassword admin
```

Never commit a real `.env` or reuse a development password in production.

### Demo accounts (development only)

`scripts/seed_test_users.py` creates a ready-to-use agent/client pair and books
Claire with Jason for the next available service slot. It is idempotent, so it
is safe to run again after resetting the database.

| Role | Username |
|---|---|
| Agent | `Jason` |
| Client | `Claire` |

```powershell
.\.venv\Scripts\python.exe scripts\seed_test_users.py
.\.venv\Scripts\python.exe manage.py changepassword Jason
.\.venv\Scripts\python.exe manage.py changepassword Claire
```

Both accounts can sign in on the website or the Flutter app. Change or remove
them before sharing a public deployment.

## Roles and dashboards

| Capability | Owner | Agent | Client |
|---|:---:|:---:|:---:|
| Public website | ✓ | ✓ | ✓ |
| Self-register | — | — | ✓ |
| Book a service | — | — | ✓ |
| See bookings | ✓ (all) | ✓ (assigned) | ✓ (own) |
| Confirm / complete / cancel bookings | ✓ | ✓ | cancel own |
| Manage own weekly hours and time off | ✓ | ✓ | — |
| See own activity log / add notes | ✓ | ✓ | — |
| Create and deactivate agents | ✓ | — | — |
| See every agent's bookings and report | ✓ | — | — |
| Use the Flutter app | agent view | ✓ | ✓ |

The owner may also take agent work; an agent can never act as an owner. Clients
are always created with the `client` role and only see their own bookings.in

All roles sign in through the same website login at `/accounts/login/`; owners
can also use Django admin at `/admin/`. Each browser profile has its own
session, so users on different devices or separate Chrome profiles can stay
signed in at the same time. Separate windows and tabs in one Chrome profile
share the same login; signing in as another person there replaces the active
account for that profile.

To share one computer, create a Chrome profile for each user: select the
profile icon in Chrome, choose **Add Chrome profile**, then open the website
from that profile's window. Do not use separate windows or Incognito windows
as separate accounts; they share their profile's session.

Web entry points:

| Page | URL |
|---|---|
| Client dashboard | `/accounts/dashboard/client/` |
| Agent dashboard | `/accounts/dashboard/agent/` |
| Agent schedule | `/accounts/dashboard/agent/schedule/` |
| Owner overview | `/accounts/dashboard/owner/` |
| Owner agents | `/accounts/dashboard/owner/agents/` |
| Owner reports + CSV | `/accounts/dashboard/owner/reports/` |

Owners create agents from **Dashboard → Agents → New agent**. Agents sign in
with the username/password set there; they cannot promote themselves.

## API overview

The authenticated Flutter app uses the same Django accounts and database.
Public endpoints provide site settings, services, agents and availability;
clients can register, book and submit contact enquiries; staff can manage
bookings and schedules; owners can manage agents and view reports.

- Authentication: `/api/auth/register/`, `/api/auth/token/`,
  `/api/auth/token/refresh/`
- Public content and enquiries: `/api/site/`, `/api/services/`,
  `/api/agents/`, `/api/enquiries/`
- Account and booking: `/api/me/`, `/api/bookings/`
- Staff and owner: `/api/agent/schedule/`, `/api/agent/time-off/`,
  `/api/agent/activities/`, `/api/owner/agents/`, `/api/owner/reports/`

See `/api/docs/` for the complete request and response schemas.

## Editing content

| To change… | Go to admin → |
|---|---|
| Business name, tagline, motto, colours, currency, socials | **Site settings** |
| Phone / WhatsApp / email entries (add, edit, delete) | **Contacts** |
| Offices / service areas (add, edit, delete) | **Locations** |
| Services (add, edit, delete, feature on home, duration, price) | **Services** |
| Trust badges on home/about | **Highlights** |
| Contact-form submissions | **Enquiries** |
| Client, agent and owner accounts | **Users** |
| Bookings and booking statuses | **Bookings** |
| Weekly availability and time off | **Availability windows** / **Time off** |
| Staff activity trail | **Activities** |

Brand colours are applied through CSS custom properties injected in
`templates/base.html`, so changing them in admin re-themes the whole site
immediately — no rebuild. Tailwind utilities for those colours are defined in
`assets/css/input.css`.

The booking flow uses each service's `duration_minutes` and the agent's active
weekly `Availability`, minus existing bookings and `TimeOff`. Slots are generated
in 30-minute steps (60-minute service = 5 slots in a 09:00–12:00 window).

## Flutter app

The app lives in `mobile/`. Guests can browse the live website content, services
and contact options before signing in. It uses the same API users, supports
client self-registration, service/agent browsing, live slot selection, booking,
cancellation, agent bookings, schedule/time-off and an activity log. Owners can
use it in agent mode; owner reports live in the web dashboard.

```powershell
cd mobile
flutter pub get

# Flutter web
flutter run -d chrome --web-port 3000 `
  --dart-define=API_BASE=http://127.0.0.1:8000/api

# Android emulator instead of a browser
flutter run --dart-define=API_BASE=http://10.0.2.2:8000/api
```

For a release APK, use the deployed Django API's HTTPS URL:

```powershell
flutter build apk --release `
  --dart-define=API_BASE=https://api.example.com/api
```

Replace `https://api.example.com/api` with the actual deployment URL before
building; the example is not a configured production endpoint.

Build checks:

```powershell
cd mobile
flutter analyze
flutter test
flutter build web --dart-define=API_BASE=http://127.0.0.1:8000/api
```

`API_BASE` defaults to `http://127.0.0.1:8000/api`. For a physical phone, use the
computer's LAN address (for example `http://192.168.1.20:8000/api`) and add that
host to `DJANGO_ALLOWED_HOSTS`.

Development allows every CORS origin because Flutter web picks a local port. In
production list the app origin explicitly:

```env
CORS_ALLOWED_ORIGINS=https://app.example.com
```

## API overview

Base URL: `/api/`. Public endpoints are open; the rest need a bearer token.

| Method | Path | Purpose |
|---|---|---|
| POST | `/auth/register/` | Create a client account |
| POST | `/auth/token/` | Obtain access + refresh JWT |
| POST | `/auth/token/refresh/` | Rotate the access token |
| GET | `/me/` | Current user profile and role |
| GET | `/services/` | Active services |
| GET | `/agents/?service=<id-or-slug>` | Agents who offer a service |
| GET | `/agents/<id>/slots/?service=<id>&date=YYYY-MM-DD` | Open slots |
| GET/POST | `/bookings/` | List own/assigned bookings; create as client |
| POST | `/bookings/<reference>/cancel/` | Cancel a booking |
| POST | `/bookings/<reference>/status/` | Staff status change |
| GET/POST/PATCH/DELETE | `/agent/schedule/` | Own weekly hours (`?agent=` for owners) |
| GET/POST/DELETE | `/agent/time-off/` | Own time off |
| GET/POST | `/agent/activities/` | Own activity log; `message` adds a note |
| GET | `/owner/agents/` | Owner agent workload summary |
| GET | `/owner/reports/?from=&to=&agent=` | Owner report data |

Access tokens last 60 minutes; refresh tokens 14 days (rotated on refresh).
Browsable docs and the OpenAPI schema are at `/api/docs/` and `/api/schema/`.

## Layout of the code

```
config/settings/   base.py (shared) · dev.py · prod.py
apps/accounts/     User roles, availability, time off, activity, dashboards
apps/bookings/     Booking model, slot generation, client/staff booking views
apps/api/          REST API serializers, views, permissions, JWT endpoints
apps/core/         home, about, robots.txt, sitemaps, icons, seed command
apps/services/     Service model, list + detail pages
apps/enquiries/    contact form, Enquiry model, email notification
apps/siteconfig/   SiteSettings, Contact, Location, context processor
templates/         base shell, partials, public pages, role dashboards
assets/css/        Tailwind source (input.css) — outside static/ on purpose
static/css/        built stylesheet (committed so runserver works out of the box)
static/js/         mobile nav, scroll reveal, footer year, booking slot picker
mobile/            Flutter client/agent app
docs/              flyer-inventory.md (source-of-truth transcription)
scripts/           make_assets.py, smoke_test.py, check_site.py, seed_test_users.py
```

## Windows production deployment

Waitress is a production WSGI server that runs on Windows. The commands below
assume PowerShell from the project root and an HTTPS-terminating reverse proxy
such as IIS with Application Request Routing (ARR).

1. Create the production environment and install Windows-compatible dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements-windows-prod.txt
Copy-Item .env.windows-prod.example .env
```

2. Edit `.env` with a unique `DJANGO_SECRET_KEY`, the real
   `DJANGO_ALLOWED_HOSTS`, `SITE_URL` and `DJANGO_CSRF_TRUSTED_ORIGINS`, and
   production email/database values. Keep `DJANGO_DEBUG=False` and
   `DJANGO_SECURE_SSL_REDIRECT=True`. Generate a secret with:

```powershell
.\.venv\Scripts\python.exe -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```
3. Configure IIS with an HTTPS binding and ARR reverse proxy to
   `http://127.0.0.1:8000`. Forward the original `Host`, set
   `X-Forwarded-Proto: https`, and redirect all public HTTP traffic to HTTPS.
   Restrict access to Waitress so clients can only reach the site through IIS.
4. Apply migrations, load initial content if needed, collect static files, and
   check the production settings:

```powershell
.\.venv\Scripts\python.exe manage.py check --deploy --settings=config.settings.prod
.\.venv\Scripts\python.exe manage.py migrate --settings=config.settings.prod
.\.venv\Scripts\python.exe manage.py seed_content --settings=config.settings.prod
.\.venv\Scripts\python.exe manage.py collectstatic --noinput --settings=config.settings.prod
```

5. Start Waitress on the loopback interface:

```powershell
.\.venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8000 --url-scheme=https --threads=8 config.wsgi:application
```

For automatic startup and recovery, create a Windows service or Task Scheduler
task that runs this executable with the same arguments, using the project root
as its working directory. Configure it to start at boot and restart on failure.
Use a dedicated non-administrator account with access to the project, database,
and media directories. Keep `.env` private and back up the database and uploaded
media. SQLite is intended only for small, single-server deployments; configure
PostgreSQL for a larger or concurrent production workload.

## Linux production deployment

1. Install `requirements-prod.txt` on the Linux server.
2. Set env vars: `DJANGO_SECRET_KEY` (at least 32 random bytes),
   `DJANGO_ALLOWED_HOSTS`, `SITE_URL`, `CONTACT_NOTIFICATION_EMAIL`, plus
   `EMAIL_HOST*` for SMTP. Add `CORS_ALLOWED_ORIGINS` for the Flutter web app.
3. For Postgres, set `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`,
   `POSTGRES_HOST`, `POSTGRES_PORT` — SQLite is used when `POSTGRES_DB` is empty.
4. Run:

```bash
python manage.py migrate --settings=config.settings.prod
python manage.py seed_content --settings=config.settings.prod
python manage.py collectstatic --noinput --settings=config.settings.prod
gunicorn config.wsgi:application
```

`config/wsgi.py` defaults to `config.settings.prod`, which enables HSTS, secure
cookies, SSL redirect and compressed manifest static storage.

## Checks

```powershell
# Django
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
.\.venv\Scripts\python.exe scripts\smoke_test.py
.\.venv\Scripts\python.exe scripts\check_site.py

# Flutter
cd mobile
flutter analyze
flutter test
```

`smoke_test.py` renders every public page, submits the contact form, signs in as
client/agent/owner, creates and confirms a booking, checks the CSV report and
exercises JWT. It prints status codes and exits non-zero on failure.

`check_site.py` is the website-wiring audit: it renders every public page and
each role dashboard, verifies every `{% static %}` reference resolves, confirms
`base.html` links the built `css/site.css` (and that the stylesheet was rebuilt),
follows every internal link to catch 404s, checks role separation, and renders
the custom 404 page with `DEBUG` off. Run `npm run css:build` first so the
stylesheet reflects the current templates.

## Notes

- `my flyer.jpeg` is the untouched source artwork; the site uses the optimised
  copy at `static/img/flyer.jpeg`.
- The contact form stores the enquiry **before** attempting email, so a mail
  failure never loses a lead.
- `CONTACT_NOTIFICATION_EMAIL` empty = no notification email sent (form still
  saves).
- `SiteSettings` is exposed to templates as `company` (not `site`, which Django's
  login view already uses).
- A logo image is not included yet; the site and app use a text wordmark and a
  monogram tile. Upload the real logo in admin when available.
- The API uses a development-length `DJANGO_SECRET_KEY` locally, which makes
  PyJWT print `InsecureKeyLengthWarning` during tests. Set a 32+ byte key in
  production.

"""Crawl the whole site and verify its connections.

Checks:
  * every public page and role dashboard renders (HTTP 200);
  * every ``{% static %}`` reference in ``templates/`` resolves to a real file;
  * the stylesheet linked from ``base.html`` exists and contains the brand utilities;
  * internal ``href``/``src`` links on rendered pages resolve (no 404s);
  * role separation still hides owner pages from clients and agents;
  * the 404 handler renders the custom page.

Temporary agent/client accounts are created and removed again, so it is safe to
run against the development database.

Run:  .\\.venv\\Scripts\\python.exe scripts\\check_site.py
"""

import os
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

import django  # noqa: E402

django.setup()

import logging  # noqa: E402

# drf-spectacular logs schema warnings; the schema endpoint is still exercised below.
logging.getLogger("drf_spectacular").setLevel(logging.ERROR)

from django.contrib.staticfiles import finders  # noqa: E402
from django.test import Client  # noqa: E402
from django.test.utils import override_settings  # noqa: E402
from django.urls import reverse  # noqa: E402

from apps.accounts.models import User  # noqa: E402
from apps.services.models import Service  # noqa: E402

TEMP_USERS = [
    ("check-agent", User.Role.AGENT, "check-agent@example.com"),
    ("check-client", User.Role.CLIENT, "check-client@example.com"),
]

failures: list[str] = []
checked_links: dict[tuple[str, str], int] = {}

STATIC_REF = re.compile(r"""\{%\s*static\s+['"]([^'"]+)['"]\s*%\}""")
CSS_LINK = re.compile(r"""<link[^>]+rel=["']stylesheet["'][^>]*href=["']([^"']+)["']""", re.I)


class LinkCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls: list[str] = []

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        for attr in ("href", "src"):
            value = data.get(attr)
            if value:
                self.urls.append(value)


def fail(message: str) -> None:
    failures.append(message)
    print(f"FAIL  {message}")


def ok(message: str) -> None:
    print(f"OK    {message}")


def check_static_references() -> None:
    print("\n-- Static references --")
    templates = ROOT / "templates"
    seen: set[str] = set()
    for path in templates.rglob("*.html"):
        for match in STATIC_REF.finditer(path.read_text(encoding="utf-8")):
            seen.add(match.group(1))

    for reference in sorted(seen):
        if finders.find(reference):
            ok(f"static/{reference}")
        else:
            fail(f"missing static file: static/{reference}")

    css = ROOT / "static" / "css" / "site.css"
    if not css.exists() or css.stat().st_size < 1000:
        fail("static/css/site.css is missing or empty (run: npm run css:build)")
        return
    contents = css.read_text(encoding="utf-8", errors="ignore")
    for needle in (".bg-brand", ".text-ink", "password"):
        if needle in contents:
            ok(f"site.css contains {needle}")
        else:
            fail(f"site.css is missing {needle} — rebuild it with npm run css:build")

    base = (ROOT / "templates" / "base.html").read_text(encoding="utf-8")
    if "css/site.css" in base:
        ok("base.html links the built stylesheet")
    else:
        fail("base.html does not link css/site.css")
    if "css/company.css" in base:
        fail("base.html still links the old css/company.css")


def service_routes() -> list[tuple[str, str]]:
    routes = []
    for service in Service.objects.filter(is_active=True):
        routes.append((f"service: {service.slug}", service.get_absolute_url()))
    return routes


def page_routes(owner, agent, client_user) -> list[tuple[str, str, object]]:
    """(label, url, acting user or None)."""
    public = [
        ("home", reverse("core:home")),
        ("about", reverse("core:about")),
        ("services", reverse("services:list")),
        ("contact", reverse("enquiries:contact")),
        ("login", reverse("accounts:login")),
        ("signup", reverse("accounts:signup")),
        ("robots.txt", reverse("core:robots")),
        ("sitemap.xml", reverse("django.contrib.sitemaps.views.sitemap")),
        ("admin login", "/admin/login/"),
        ("api schema", "/api/schema/"),
        ("api docs", "/api/docs/"),
    ]
    routes = [(label, url, None) for label, url in public]
    routes += [(label, url, None) for label, url in service_routes()]

    if owner:
        routes += [
            ("owner: dashboard redirect", reverse("accounts:dashboard"), owner),
            ("owner: overview", reverse("accounts:owner_dashboard"), owner),
            ("owner: agents", reverse("accounts:owner_agents"), owner),
            ("owner: add agent", reverse("accounts:owner_agent_create"), owner),
            ("owner: edit self", reverse("accounts:owner_agent_edit", args=[owner.pk]), owner),
            ("owner: schedule", reverse("accounts:schedule"), owner),
            ("owner: agent schedule", reverse("accounts:owner_agent_schedule", args=[owner.pk]), owner),
            ("owner: reports", reverse("accounts:owner_reports"), owner),
            ("owner: report filters", reverse("accounts:owner_reports") + "?agent=abc&status=bogus&from=not-a-date", owner),
            ("owner: report csv", reverse("accounts:owner_reports") + "?export=csv", owner),
            ("owner: activity", reverse("accounts:activities"), owner),
            ("owner: bookings", reverse("bookings:agent_list"), owner),
        ]

    if agent:
        routes += [
            ("agent: overview", reverse("accounts:agent_dashboard"), agent),
            ("agent: bookings", reverse("bookings:agent_list"), agent),
            ("agent: schedule", reverse("accounts:schedule"), agent),
            ("agent: activity", reverse("accounts:activities"), agent),
        ]

    if client_user:
        routes += [
            ("client: overview", reverse("accounts:client_dashboard"), client_user),
            ("client: book", reverse("bookings:new"), client_user),
            ("client: bookings", reverse("bookings:mine"), client_user),
        ]

    return routes


def check_pages(routes) -> list[tuple[str, object, str]]:
    print("\n-- Pages --")
    rendered = []
    for label, url, user in routes:
        client = Client(raise_request_exception=False)
        if user:
            client.force_login(user)
        response = client.get(url)

        expected = 302 if label == "owner: dashboard redirect" else 200
        if response.status_code != expected:
            fail(f"{label} ({url}) returned {response.status_code}, expected {expected}")
            continue
        ok(f"{label} -> {response.status_code}")

        content_type = response.get("Content-Type", "")
        if "text/html" in content_type:
            html = response.content.decode("utf-8", errors="ignore")
            if label == "home":
                match = CSS_LINK.search(html)
                if match and "css/site.css" in match.group(1):
                    ok("home page stylesheet link -> css/site.css")
                else:
                    fail("home page does not load css/site.css")
            rendered.append((label, user, html))
    return rendered


def check_roles(owner, agent, client_user) -> None:
    print("\n-- Role separation --")
    checks = []
    if client_user:
        checks.append(("client cannot open owner area", client_user, reverse("accounts:owner_dashboard"), 403))
    if agent:
        checks.append(("agent cannot open owner area", agent, reverse("accounts:owner_dashboard"), 403))
        checks.append(("agent cannot open add-agent", agent, reverse("accounts:owner_agent_create"), 403))
    for label, user, url, expected in checks:
        client = Client()
        client.force_login(user)
        response = client.get(url)
        if response.status_code == expected:
            ok(f"{label} -> {response.status_code}")
        else:
            fail(f"{label} returned {response.status_code}, expected {expected}")


def check_404() -> None:
    print("\n-- 404 handler --")
    # With DEBUG on, Django renders its technical 404 instead of 404.html, so
    # exercise the production handler explicitly.
    with override_settings(DEBUG=False):
        response = Client().get("/definitely-not-a-real-page/")
    if response.status_code == 404 and b"find that page" in response.content:
        ok("custom 404 page renders")
    else:
        fail(f"404 handler returned {response.status_code} or wrong content")


def should_check_link(value: str) -> bool:
    if not value or value.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
        return False
    parsed = urlparse(value)
    if parsed.scheme and parsed.scheme not in ("http", "https"):
        return False
    if parsed.netloc and parsed.netloc not in ("testserver", "127.0.0.1", "localhost"):
        return False
    return True


def check_links(rendered) -> None:
    print("\n-- Internal links --")
    for label, user, html in rendered:
        client = Client(raise_request_exception=False)
        if user:
            client.force_login(user)
        collector = LinkCollector()
        collector.feed(html)

        for raw in collector.urls:
            if not should_check_link(raw):
                continue
            parsed = urlparse(raw)
            path = parsed.path or "/"
            # Admin chrome links are Django's business; the login page itself is checked above.
            if path.startswith("/admin/"):
                continue

            key = (getattr(user, "username", "anonymous"), path)
            if key in checked_links:
                continue

            response = client.get(path)
            checked_links[key] = response.status_code
            if response.status_code >= 400:
                fail(f"broken link on {label}: {path} -> {response.status_code}")

    ok(f"checked {len(checked_links)} unique internal link(s)")


def main() -> int:
    owner = User.objects.filter(role=User.Role.OWNER, is_active=True).first()
    if not owner:
        fail("no active owner account found (run: manage.py createsuperuser)")

    created = []
    users = {}
    try:
        for username, role, email in TEMP_USERS:
            user, was_created = User.objects.get_or_create(
                username=username, defaults={"role": role, "email": email}
            )
            if was_created:
                user.set_unusable_password()
                user.save(update_fields=["password"])
                created.append(user)
            users[role] = user

        check_static_references()
        rendered = check_pages(page_routes(owner, users[User.Role.AGENT], users[User.Role.CLIENT]))
        check_roles(owner, users[User.Role.AGENT], users[User.Role.CLIENT])
        check_404()
        check_links(rendered)
    finally:
        User.objects.filter(pk__in=[user.pk for user in created]).delete()

    print(f"\n{'FAILURES: ' + str(len(failures)) if failures else 'ALL CHECKS PASSED'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

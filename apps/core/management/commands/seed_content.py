"""Seed the database with the content from the NOVENTIQ Technologies flyer.

Idempotent: safe to run more than once. Existing rows are updated, not duplicated.
Run with:  python manage.py seed_content
"""

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from apps.core.models import Highlight
from apps.services.models import Service
from apps.siteconfig.models import Contact, Location, SiteSettings

SITE = {
    "business_name": "NOVENTIQ Technologies",
    "tagline": "Innovation. Precision. Excellence.",
    "short_description": (
        "NOVENTIQ Technologies is your trusted partner for innovative, reliable "
        "and customized technology solutions. Let's work together to achieve more!"
    ),
    "motto": "Your vision, our expertise.",
    "pillars": "Innovate, Excel, Succeed",
    "primary_color": "#0A1F44",
    "accent_color": "#C8963E",
    "surface_color": "#F7F4EE",
    "text_color": "#0F1420",
    "currency": "FCFA",
    "opening_hours": "Monday – Friday: 8:00 – 18:00\nSaturday: 9:00 – 13:00",
}

CONTACTS = [
    {"kind": Contact.Kind.PHONE, "label": "Call us", "value": "+237 670 20 78 73", "order": 1},
    {"kind": Contact.Kind.WHATSAPP, "label": "Chat on WhatsApp", "value": "+237 670 20 78 73", "order": 2},
    {"kind": Contact.Kind.EMAIL, "label": "Email us", "value": "tientcheujunior83@gmail.com", "order": 3},
]

LOCATIONS = [
    {
        "label": "Head office",
        "address": "Yaoundé",
        "city": "",
        "country": "Cameroon",
        "order": 1,
    },
]

SERVICES = [
    ("Logo Creation", "pen", "Distinctive logos that make your business instantly recognisable.", True),
    ("Visual Materials", "image", "Posters, flyers, social graphics and print assets that stay on brand.", True),
    ("Brand Identity", "palette", "A complete visual system — colours, type and usage rules.", True),
    ("Web & Mobile Apps", "code-app", "Fast, responsive websites and apps built around your workflow.", True),
    ("Tailor-made Solutions", "wrench", "Custom software shaped to how your business actually operates.", False),
    ("Digitalization of Activities", "gear", "Move manual processes into reliable digital systems.", False),
    ("Technical Support", "headset", "Responsive help when something needs fixing or explaining.", False),
    ("Preventive Maintenance", "wrench", "Scheduled checks that stop small issues becoming outages.", False),
]

HIGHLIGHTS = [
    ("Advice & Support", "users", "Straight answers and guidance before, during and after delivery."),
    ("Quality Guaranteed", "shield", "Work we stand behind, checked against the brief."),
    ("Professional Service", "star", "Clear communication and deadlines that are respected."),
    ("Innovative Solutions", "sparkles", "Practical ideas that move you ahead, not just for show."),
    ("Responsive Support", "bolt", "Quick replies when you need us most."),
]


class Command(BaseCommand):
    help = "Seed site content from the NOVENTIQ flyer (idempotent)."

    def handle(self, *args, **options):
        self._site()
        self._contacts()
        self._locations()
        self._services()
        self._highlights()
        self.stdout.write(self.style.SUCCESS("Content seeded."))

        if not SiteSettings.load().logo:
            self.stdout.write(
                self.style.WARNING(
                    "No logo uploaded yet — the site uses a text wordmark. "
                    "Add one under Admin > Site settings."
                )
            )

    def _site(self):
        settings = SiteSettings.load()
        for field, value in SITE.items():
            setattr(settings, field, value)
        settings.save()
        self.stdout.write(f"  site: {settings.business_name}")

    def _contacts(self):
        for data in CONTACTS:
            Contact.objects.update_or_create(
                kind=data["kind"],
                value=data["value"],
                defaults={
                    "label": data["label"],
                    "order": data["order"],
                    "is_active": True,
                },
            )
        self.stdout.write(f"  contacts: {Contact.objects.count()}")

    def _locations(self):
        for data in LOCATIONS:
            Location.objects.update_or_create(
                address=data["address"],
                city=data["city"],
                defaults={
                    "label": data["label"],
                    "country": data["country"],
                    "order": data["order"],
                    "is_active": True,
                },
            )
        self.stdout.write(f"  locations: {Location.objects.count()}")

    def _services(self):
        for order, (title, icon, summary, featured) in enumerate(SERVICES, start=1):
            Service.objects.update_or_create(
                slug=slugify(title),
                defaults={
                    "title": title,
                    "icon": icon,
                    "summary": summary,
                    "description": summary,
                    "is_featured": featured,
                    "is_active": True,
                    "order": order,
                },
            )
        self.stdout.write(f"  services: {Service.objects.count()}")

    def _highlights(self):
        for order, (title, icon, description) in enumerate(HIGHLIGHTS, start=1):
            Highlight.objects.update_or_create(
                title=title,
                defaults={
                    "icon": icon,
                    "description": description,
                    "order": order,
                    "is_active": True,
                },
            )
        self.stdout.write(f"  highlights: {Highlight.objects.count()}")

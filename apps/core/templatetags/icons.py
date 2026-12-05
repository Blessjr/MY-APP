"""Inline SVG icons, so no icon font or JS is needed.

Usage: {% load icons %} {% icon 'shield' size=20 class='text-accent' %}
"""

from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe

register = template.Library()

# Each value is the inner markup of a 24x24 stroke icon.
ICONS = {
    "phone": '<path d="M6.6 3.5h2.3l1.4 3.4-1.8 1.3a12 12 0 0 0 5.3 5.3l1.3-1.8 3.4 1.4v2.3a2 2 0 0 1-2.2 2A16.5 16.5 0 0 1 4.6 5.7a2 2 0 0 1 2-2.2Z"/>',
    "whatsapp": '<path d="M12 3a9 9 0 0 0-7.7 13.6L3 21l4.5-1.2A9 9 0 1 0 12 3Z"/><path d="M8.8 8.4c.2-.5.5-.5.8-.5h.4c.2 0 .4 0 .6.4l.8 1.7c.1.3 0 .5-.1.7l-.4.5c-.2.2-.1.4 0 .6a6 6 0 0 0 2.4 2.1c.3.1.5.1.6-.1l.5-.6c.2-.2.4-.2.6-.1l1.7.8c.3.1.4.3.4.5a2 2 0 0 1-1.4 1.6c-.6.2-1.4.2-2.9-.5a9 9 0 0 1-3.9-3.5c-.6-1-.7-1.8-.6-2.4a2.2 2.2 0 0 1 .5-1.1Z"/>',
    "email": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 7 8.5 6 8.5-6"/>',
    "pin": '<path d="M12 21s7-5.6 7-11a7 7 0 1 0-14 0c0 5.4 7 11 7 11Z"/><circle cx="12" cy="10" r="2.5"/>',
    "check": '<path d="m4.5 12.5 5 5 10-11"/>',
    "shield": '<path d="M12 3 5 6v5.5c0 4.4 3 8 7 9.5 4-1.5 7-5.1 7-9.5V6l-7-3Z"/><path d="m9 12 2 2 4-4"/>',
    "bolt": '<path d="M13 3 5 14h5l-1 7 8-11h-5l1-7Z"/>',
    "sparkles": '<path d="M12 3.5 13.6 8 18 9.5 13.6 11 12 15.5 10.4 11 6 9.5 10.4 8 12 3.5Z"/><path d="M18.5 15.5 19.3 17.7 21.5 18.5 19.3 19.3 18.5 21.5 17.7 19.3 15.5 18.5 17.7 17.7 18.5 15.5Z"/>',
    "headset": '<path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="3" y="14" width="4" height="6" rx="2"/><rect x="17" y="14" width="4" height="6" rx="2"/><path d="M20 20a3 3 0 0 1-3 3h-3"/>',
    "code": '<path d="m8 6-5 6 5 6M16 6l5 6-5 6M13.5 4l-3 16"/>',
    "palette": '<path d="M12 3a9 9 0 0 0 0 18c1.4 0 2-.9 2-1.8 0-1.3-1.2-1.6-1.2-2.7 0-.8.7-1.5 1.7-1.5H16a5 5 0 0 0 5-5c0-4-4-7-9-7Z"/><circle cx="7.5" cy="10.5" r="1"/><circle cx="11" cy="7.5" r="1"/><circle cx="15.5" cy="8.5" r="1"/><circle cx="17" cy="12.5" r="1"/>',
    "pen": '<path d="m15 4 5 5-11 11H4v-5L15 4Z"/><path d="m12 7 5 5"/>',
    "image": '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="m4 18 5-5 4 4 3-3 4 4"/>',
    "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 3v2.5M12 18.5V21M4.2 7.5l2.2 1.3M17.6 15.2l2.2 1.3M4.2 16.5l2.2-1.3M17.6 8.8l2.2-1.3"/>',
    "wrench": '<path d="M15.5 4a5 5 0 0 0-6 6L4 15.5 8.5 20l5.5-5.5a5 5 0 0 0 6-6l-3 3-3-1-1-3 3-3Z"/>',
    "app": '<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M10.5 5.5h3"/>',
    "code-app": '<rect x="3" y="4" width="18" height="14" rx="2"/><path d="M3 8h18M8 22h8"/><path d="m9.5 12.5 2 2-2 2M14.5 16.5h2"/>',
    "arrow-right": '<path d="M4 12h15M13 6l6 6-6 6"/>',
    "arrow-left": '<path d="M20 12H5M11 6l-6 6 6 6"/>',
    "star": '<path d="m12 3 2.9 5.9 6.5.9-4.7 4.6 1.1 6.5-5.8-3-5.8 3 1.1-6.5L2.6 9.8l6.5-.9L12 3Z"/>',
    "users": '<circle cx="9" cy="8" r="3.2"/><path d="M3.5 20a5.5 5.5 0 0 1 11 0"/><path d="M16 5.5a3 3 0 0 1 0 5.8M17.5 20a5.5 5.5 0 0 0-2-4.3"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18 14 14 0 0 1 0-18Z"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
    "calendar": '<rect x="3" y="4.5" width="18" height="16" rx="2"/><path d="M8 2.5v4M16 2.5v4M3 9h18"/>',
    "eye": '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12Z"/><circle cx="12" cy="12" r="3"/>',
    "eye-off": '<path d="m3 3 18 18"/><path d="M10.6 6.1A9.7 9.7 0 0 1 12 6c6 0 9.5 6 9.5 6a17 17 0 0 1-3.1 3.9M6.2 6.7A16.7 16.7 0 0 0 2.5 12S6 18 12 18a9.8 9.8 0 0 0 4.2-.9"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "wallet": '<path d="M4 6.5A2.5 2.5 0 0 1 6.5 4H19a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H6.5A2.5 2.5 0 0 1 4 17.5v-11Z"/><path d="M4 8h17"/><circle cx="16.5" cy="14" r="1"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4.5 21a7.5 7.5 0 0 1 15 0"/>',
    "logout": '<path d="M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3"/><path d="M10 17l5-5-5-5M15 12H3"/>',
    "message": '<path d="M21 12a8 8 0 0 1-8 8H7l-4 3v-5.5A8 8 0 0 1 5 5.5 8 8 0 0 1 12 4h1a8 8 0 0 1 8 8Z"/>',
    "briefcase": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8.5 7V5.5A1.5 1.5 0 0 1 10 4h4a1.5 1.5 0 0 1 1.5 1.5V7M3 12h18"/>',
    "grid": '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "close": '<path d="M6 18 18 6M6 6l12 12"/>',
}

# Friendly aliases so content editors can type natural words.
ALIASES = {
    "logo": "pen",
    "design": "palette",
    "brand": "palette",
    "visual": "image",
    "web": "code",
    "mobile": "app",
    "tailor": "wrench",
    "custom": "wrench",
    "support": "headset",
    "maintenance": "wrench",
    "quality": "shield",
    "innovative": "sparkles",
    "innovation": "sparkles",
    "professional": "star",
    "responsive": "bolt",
    "advice": "users",
    "location": "pin",
    "map-pin": "pin",
    "mail": "email",
    "call": "phone",
    "settings": "gear",
    "dashboard": "grid",
    "other": "globe",
    "website": "globe",
}


@register.simple_tag
def icon(name: str, size: int = 20, **attrs):
    key = (name or "").strip().lower()
    key = ALIASES.get(key, key)
    inner = ICONS.get(key, ICONS["check"])

    extra = " ".join(
        f'{attr.replace("_", "-")}="{value}"' for attr, value in attrs.items()
    )
    return format_html(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="{}" height="{}" '
        'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true" {}>{}</svg>',
        size,
        size,
        mark_safe(extra),
        mark_safe(inner),
    )

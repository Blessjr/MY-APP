"""Static-asset helpers.

``{% asset 'css/site.css' %}`` behaves like ``{% static %}`` but, while
``DEBUG`` is on, appends the file's modification time as a cache-busting
query string. That means the browser always picks up a rebuilt Tailwind
stylesheet without a hard refresh. In production WhiteNoise's manifest
storage already fingerprints file names, so the plain URL is returned.
"""

import os

from django import template
from django.conf import settings
from django.contrib.staticfiles import finders
from django.templatetags.static import static

register = template.Library()


@register.simple_tag
def asset(path: str) -> str:
    url = static(path)
    if not settings.DEBUG:
        return url

    found = finders.find(path)
    if not found:
        return url

    try:
        version = int(os.path.getmtime(found))
    except OSError:
        return url
    return f"{url}?v={version}"

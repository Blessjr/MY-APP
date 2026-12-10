"""Small helpers that turn querysets into chart-ready series.

Everything here returns plain lists/dicts so templates can render dependency-free
CSS/SVG charts without a JavaScript framework.
"""

from datetime import timedelta

from django.db.models import Count, Sum
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone

STATUS_STYLES = {
    "pending": {"label": "Pending", "color": "#b45309"},
    "confirmed": {"label": "Confirmed", "color": "#0369a1"},
    "completed": {"label": "Completed", "color": "#047857"},
    "cancelled": {"label": "Cancelled", "color": "#b91c1c"},
}


def _pct(value, maximum):
    if not maximum:
        return 0
    return round((value / maximum) * 100)


def _day_counts(queryset, date_field, start, end):
    rows = (
        queryset.filter(
            **{
                f"{date_field}__date__gte": start,
                f"{date_field}__date__lte": end,
            }
        )
        .annotate(bucket=TruncDate(date_field))
        .values("bucket")
        .annotate(total=Count("id"))
        .order_by("bucket")
    )
    return {row["bucket"]: row["total"] for row in rows if row["bucket"]}


def _month_counts(queryset, date_field, start, end):
    rows = (
        queryset.filter(
            **{
                f"{date_field}__date__gte": start,
                f"{date_field}__date__lte": end,
            }
        )
        .annotate(bucket=TruncMonth(date_field))
        .values("bucket")
        .annotate(total=Count("id"))
        .order_by("bucket")
    )
    return {row["bucket"].strftime("%Y-%m"): row["total"] for row in rows if row["bucket"]}


def daily_series(queryset, days=14, date_field="scheduled_for"):
    """One bar per day for the last ``days`` days, including empty days."""
    end = timezone.localdate()
    start = end - timedelta(days=days - 1)
    counts = _day_counts(queryset, date_field, start, end)
    maximum = max(counts.values(), default=0)

    bars = []
    for offset in range(days):
        day = start + timedelta(days=offset)
        value = counts.get(day, 0)
        bars.append(
            {
                "label": day.strftime("%a"),
                "sublabel": day.strftime("%d %b"),
                "value": value,
                "pct": _pct(value, maximum),
            }
        )
    return bars


def monthly_series(queryset, months=6, date_field="scheduled_for"):
    """One bar per calendar month for the last ``months`` months."""
    today = timezone.localdate()
    first_this_month = today.replace(day=1)
    start = first_this_month
    for _ in range(months - 1):
        start = (start - timedelta(days=1)).replace(day=1)
    counts = _month_counts(queryset, date_field, start, today)
    maximum = max(counts.values(), default=0)

    bars = []
    cursor = start
    for _ in range(months):
        value = counts.get(cursor.strftime("%Y-%m"), 0)
        bars.append(
            {
                "label": cursor.strftime("%b"),
                "sublabel": cursor.strftime("%Y"),
                "value": value,
                "pct": _pct(value, maximum),
            }
        )
        cursor = (cursor + timedelta(days=32)).replace(day=1)
    return bars


def status_breakdown(queryset, center_label="Bookings"):
    """Donut segments plus a ready-to-use ``conic-gradient`` string."""
    counts = {
        row["status"]: row["total"]
        for row in queryset.values("status").annotate(total=Count("id"))
    }
    total = sum(counts.values())
    segments = []
    stops = []
    cursor = 0.0

    for key, style in STATUS_STYLES.items():
        count = counts.get(key, 0)
        if not count:
            continue
        share = (count / total) * 100 if total else 0
        segments.append(
            {
                "key": key,
                "label": style["label"],
                "color": style["color"],
                "count": count,
                "pct": round(share),
            }
        )
        stops.append(f"{style['color']} {cursor:.2f}% {cursor + share:.2f}%")
        cursor += share

    return {
        "segments": segments,
        "total": total,
        "center_label": center_label,
        "conic": "conic-gradient(" + ", ".join(stops) + ")" if stops else "",
    }


def rank_rows(queryset, value_field="service_name", limit=5):
    """Rank a queryset by booking count, with bar widths relative to the top."""
    rows = (
        queryset.values(value_field)
        .annotate(total=Count("id"), value=Sum("price"))
        .order_by("-total", value_field)[:limit]
    )
    maximum = max((row["total"] for row in rows), default=0)
    return [
        {
            "label": row[value_field] or "Unassigned",
            "value": row["total"],
            "amount": row["value"] or 0,
            "pct": _pct(row["total"], maximum),
        }
        for row in rows
    ]


def agent_rank(queryset, limit=6):
    """Rank agents by assigned bookings for the owner report."""
    rows = (
        queryset.filter(agent__isnull=False)
        .values(
            "agent__id",
            "agent__first_name",
            "agent__last_name",
            "agent__username",
        )
        .annotate(total=Count("id"), value=Sum("price"))
        .order_by("-total")[:limit]
    )
    maximum = max((row["total"] for row in rows), default=0)
    ranked = []
    for row in rows:
        name = (
            f"{row['agent__first_name']} {row['agent__last_name']}".strip()
            or row["agent__username"]
        )
        ranked.append(
            {
                "label": name,
                "value": row["total"],
                "amount": row["value"] or 0,
                "pct": _pct(row["total"], maximum),
            }
        )
    return ranked


def booking_value(queryset, status=None):
    qs = queryset if status is None else queryset.filter(status=status)
    return qs.aggregate(total=Sum("price"))["total"] or 0


def completed_rate(queryset):
    total = queryset.count()
    if not total:
        return 0
    completed = queryset.filter(status="completed").count()
    return round((completed / total) * 100)

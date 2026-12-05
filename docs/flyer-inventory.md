# Flyer inventory — NOVENTIQ Technologies

Transcription of the source artwork `my flyer.jpeg` and where each element lives in
the site. This is the reference document: if the flyer changes, update this file and
the corresponding admin entry together.

**Source asset:** `my flyer.jpeg` — 853 × 1280 px, 96 DPI (screen resolution).
**Web copy:** `static/img/flyer.jpeg` (re-encoded, progressive).

## Text content

| Flyer element | Exact text | Lives in |
|---|---|---|
| Brand name | NOVENTIQ Technologies | `SiteSettings.business_name` |
| Tagline | Innovation. Precision. Excellence. | `SiteSettings.tagline` |
| Body copy | NOVENTIQ Technologies is your trusted partner for innovative, reliable and customized technology solutions. Let's work together to achieve more! | `SiteSettings.short_description` |
| Closing line | Your vision, our expertise. | `SiteSettings.motto` |
| Three words | Innovate · Excel · Succeed | `SiteSettings.pillars` |
| Phone / WhatsApp | +237 670 20 78 73 | `Contact` rows (Phone + WhatsApp) |
| Email | tientcheujunior83@gmail.com | `Contact` row (Email) |
| Location | Yaoundé – Cameroon | `Location` row |

## Services listed on the flyer

Each is one `Service` row, editable/deleteable in admin.

1. Logo Creation
2. Visual Materials
3. Brand Identity
4. Web & Mobile Apps
5. Tailor-made Solutions
6. Digitalization of Activities
7. Technical Support
8. Preventive Maintenance

## Trust points / values listed on the flyer

Each is one `Highlight` row.

1. Advice & Support
2. Quality Guaranteed
3. Professional Service
4. Innovative Solutions
5. Responsive Support

## Layout of the original

Portrait poster, read top to bottom:

1. Brand mark / wordmark — "NOVENTIQ Technologies"
2. Tagline — "Innovation. Precision. Excellence."
3. Introductory paragraph
4. Service list (the eight items above)
5. Trust points (the five items above)
6. Contact block — phone/WhatsApp, email, location
7. Closing three words — Innovate / Excel / Succeed
8. Sign-off — "Your vision, our expertise."

## Colour and type

The palette below was chosen for the site and is **not** sampled from the flyer
(the artwork was not machine-readable at build time). Confirm against the original
and adjust under **Admin → Site settings → Brand colours** if they differ.

| Token | Value | Used for |
|---|---|---|
| Primary (navy) | `#0A1F44` | Header bar, footer, primary buttons |
| Accent (gold) | `#C8963E` | Eyebrows, icons, links, highlights |
| Accent strong | `#8A6420` | Small gold text where contrast matters |
| Surface | `#F7F4EE` | Alternating section backgrounds |
| Text | `#0F1420` | Body copy |

Typography: system UI stack (Segoe UI on Windows, SF on Apple, Roboto on Android).
No web-font download, so nothing blocks first paint.

## Still missing from source

- Vector logo (SVG/AI/EPS) — currently a text wordmark with a monogram tile
- Print-resolution artwork (300 DPI) if printed collateral is ever needed

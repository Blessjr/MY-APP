from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "static" / "img"
IMG.mkdir(parents=True, exist_ok=True)

PRIMARY = (11, 31, 59)
ACCENT = (29, 107, 255)
WHITE = (255, 255, 255)
MUTED = (148, 163, 184)

# --- Open Graph card 1200x630 ---------------------------------------------
og = Image.new("RGB", (1200, 630), PRIMARY)
draw = ImageDraw.Draw(og)

# Soft accent glow, drawn as concentric circles with low alpha on an overlay.
glow = Image.new("RGBA", og.size, (0, 0, 0, 0))
gdraw = ImageDraw.Draw(glow)
for radius, alpha in ((520, 18), (380, 18), (250, 22)):
    gdraw.ellipse(
        (950 - radius, 120 - radius, 950 + radius, 120 + radius),
        fill=(*ACCENT, alpha),
    )
og = Image.alpha_composite(og.convert("RGBA"), glow).convert("RGB")
draw = ImageDraw.Draw(og)


def load_font(size: int, bold: bool = False):
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


draw.rectangle((80, 88, 92, 148), fill=ACCENT)
draw.text((120, 88), "NOVENTIQ", font=load_font(76, True), fill=WHITE)
draw.text((124, 172), "TECHNOLOGIES", font=load_font(28, True), fill=ACCENT)
draw.text(
    (84, 300),
    "Innovation. Precision. Excellence.",
    font=load_font(46, True),
    fill=WHITE,
)
draw.text(
    (84, 372),
    "Your vision, our expertise.",
    font=load_font(30),
    fill=MUTED,
)
draw.text(
    (84, 500),
    "+237 670 20 78 73   ·   tientcheujunior83@gmail.com",
    font=load_font(26),
    fill=MUTED,
)
draw.text((84, 540), "Yaoundé — Cameroon", font=load_font(26), fill=MUTED)

og.save(IMG / "og-image.jpg", quality=88, optimize=True)
print("wrote", IMG / "og-image.jpg")

# --- Web-optimised copy of the flyer --------------------------------------
flyer_src = ROOT / "my flyer.jpeg"
if flyer_src.exists():
    with Image.open(flyer_src) as im:
        im = im.convert("RGB")
        im.save(IMG / "flyer.jpeg", quality=86, optimize=True, progressive=True)
    print("wrote", IMG / "flyer.jpeg")

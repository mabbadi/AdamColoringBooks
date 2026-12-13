"""Compose the print-ready front cover: cover art (no text, from generate_page.py --mode cover)
cropped to the KDP front-cover shape + title and subtitle typeset with a real font.

Output size = trim + bleed (default 8.5 x 11 in + 0.125 in bleed top/bottom/outer edge) at 300 DPI.
Writes <out>.png (also the preview) and <out>_print.pdf.
"""
import argparse
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "Fredoka.ttf")  # SIL Open Font License (commercial use allowed), see fonts/OFL.txt
FALLBACK = "C:/Windows/Fonts/comicbd.ttf"
TITLE_COLORS = ["#E53935", "#FB8C00", "#FDD835", "#43A047", "#1E88E5", "#8E24AA"]  # rainbow, cycled per letter
DPI = 300


def font(size, weight="Bold"):
    try:
        f = ImageFont.truetype(FONT, size)
        f.set_variation_by_name(weight)
        return f
    except Exception:
        return ImageFont.truetype(FALLBACK, size)


def spaced_width(draw, text, f, spacing):
    return sum(draw.textlength(ch, font=f) for ch in text) + spacing * (len(text) - 1)


def fit_size(draw, text, max_w, start, spacing_ratio, weight):
    size = start
    while size > 20:
        f = font(size, weight)
        if spaced_width(draw, text, f, size * spacing_ratio) <= max_w:
            return f, size
        size -= 4
    return font(size, weight), size


def draw_spaced(img, text, f, y, spacing, fills, outline, stroke, shadow=True):
    """Draw text letter by letter, centered, with letter spacing, a white outline and a soft shadow."""
    draw = ImageDraw.Draw(img)
    x = (img.width - spaced_width(draw, text, f, spacing)) / 2
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sx = x
        for ch in text:
            sd.text((sx + stroke * 0.6, y + stroke * 0.8), ch, font=f, fill=(0, 0, 0, 90),
                    stroke_width=stroke, stroke_fill=(0, 0, 0, 90))
            sx += draw.textlength(ch, font=f) + spacing
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(stroke * 0.8)))
        draw = ImageDraw.Draw(img)
    i = 0
    for ch in text:
        if ch.strip():
            fill = fills[i % len(fills)] if isinstance(fills, list) else fills
            draw.text((x, y), ch, font=f, fill=fill, stroke_width=stroke, stroke_fill=outline)
            i += 1
        x += draw.textlength(ch, font=f) + spacing


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--art", required=True, help="Cover art PNG without text (2:3 portrait)")
    p.add_argument("--title", default="Adam’s Colorful Life")
    p.add_argument("--subtitle", default="")
    p.add_argument("--output", required=True, help="Output PNG, e.g. <book>/print_pages/cover_front.png")
    p.add_argument("--trim", default="8.5x11", help="Trim size in inches, WxH")
    p.add_argument("--top_crop", type=float, default=0.8,
                   help="Share of the art's surplus height removed from the top (rest from the bottom)")
    p.add_argument("--text_scale", type=float, default=0.88, help="Scale of title/subtitle size (1 = full width)")
    a = p.parse_args()

    tw, th = (float(v) for v in a.trim.split("x"))
    W, H = round((tw + 0.125) * DPI), round((th + 0.25) * DPI)   # front cover + bleed
    safe = round(0.3 * DPI)                                      # bleed 0.125 + 0.175 in inside trim (KDP minimum 0.125)

    art = Image.open(a.art).convert("RGB")
    # crop art to the target aspect (it is taller than the book), then scale to print size
    crop_h = round(art.width * H / W)
    if crop_h < art.height:
        top = round((art.height - crop_h) * a.top_crop)
        art = art.crop((0, top, art.width, top + crop_h))
    else:  # art wider than needed: crop the sides
        crop_w = round(art.height * W / H)
        left = (art.width - crop_w) // 2
        art = art.crop((left, 0, left + crop_w, art.height))
    img = art.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
    img = img.convert("RGBA")

    draw = ImageDraw.Draw(img)
    max_w = (W - 2 * safe) * a.text_scale
    tf, ts = fit_size(draw, a.title, max_w, 330, 0.06, "Bold")
    y = safe
    draw_spaced(img, a.title, tf, y, ts * 0.06, TITLE_COLORS, "white", max(6, ts // 14))
    y += round(ts * 1.08)
    if a.subtitle:
        sf, ss = fit_size(draw, a.subtitle, max_w, 150, 0.02, "SemiBold")
        draw_spaced(img, a.subtitle, sf, y, ss * 0.02, "#0D3B8C", "white", max(4, ss // 10))

    out = img.convert("RGB")
    out.save(a.output, dpi=(DPI, DPI))
    pdf = os.path.splitext(a.output)[0] + "_print.pdf"
    out.save(pdf, resolution=DPI)
    print(f"Saved front cover {W}x{H}px ({tw + 0.125}x{th + 0.25} in @ {DPI} DPI): {a.output} and {pdf}")


if __name__ == "__main__":
    main()

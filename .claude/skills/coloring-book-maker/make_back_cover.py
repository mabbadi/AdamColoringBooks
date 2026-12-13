"""Compose the back cover and the KDP full-wrap paperback cover (back + spine + front).

Back panel: back art (from generate_page.py --mode cover, one character on the left, open space on the right)
cropped to the cover shape, a text panel with the blurb, tilted previews of interior pages, and a clear
barcode area (bottom right) that KDP fills in.
Full wrap: width = bleed + trim + spine + trim + bleed, height = trim + 2 x bleed, at 300 DPI.
Spine width for white paper = page count x 0.002252 in (KDP); no spine text below 79 pages.
"""
import argparse
import os

from PIL import Image, ImageDraw, ImageFilter

from make_cover import DPI, font, TITLE_COLORS

BLEED = 0.125


def crop_to(img, W, H, top_share):
    crop_h = round(img.width * H / W)
    if crop_h < img.height:
        top = round((img.height - crop_h) * top_share)
        img = img.crop((0, top, img.width, top + crop_h))
    return img.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))


def wrap(draw, text, f, max_w):
    lines, line = [], ""
    for word in text.split():
        test = f"{line} {word}".strip()
        if draw.textlength(test, font=f) <= max_w:
            line = test
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def thumbnail(page_path, size, angle):
    pg = Image.open(page_path).convert("RGB")
    art = pg.crop((0, 0, pg.width, pg.width))          # square artwork, without the caption footer
    art = art.resize((size, size), Image.LANCZOS)
    border = max(10, size // 28)
    card = Image.new("RGBA", (size + 2 * border, size + 2 * border), "white")
    card.paste(art, (border, border))
    shadow = Image.new("RGBA", (card.width + 60, card.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle((30, 40, 30 + card.width, 40 + card.height), fill=(0, 0, 0, 90))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    shadow.alpha_composite(card, (30, 30))
    return shadow.rotate(angle, resample=Image.BICUBIC, expand=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--back_art", required=True)
    p.add_argument("--front", required=True, help="Front cover PNG from make_cover.py (trim + bleed size)")
    p.add_argument("--pages", nargs="+", required=True, help="2-3 interior page PNGs to preview")
    p.add_argument("--page_count", type=int, required=True, help="Interior PDF page count (odd counts are rounded up)")
    p.add_argument("--heading", default="Join Adam on his colorful adventures!")
    p.add_argument("--blurb", required=True)
    p.add_argument("--bullets", nargs="*", default=[])
    p.add_argument("--output_dir", required=True)
    p.add_argument("--trim", default="8.5x11")
    a = p.parse_args()

    tw, th = (float(v) for v in a.trim.split("x"))
    W, H = round((tw + BLEED) * DPI), round((th + 2 * BLEED) * DPI)
    b = round(BLEED * DPI)
    margin = b + round(0.3 * DPI)

    back = crop_to(Image.open(a.back_art).convert("RGB"), W, H, 0.8).convert("RGBA")
    draw = ImageDraw.Draw(back)

    # text panel (upper area), soft white rounded box
    px0, px1 = margin, W - margin
    hf, bf = font(118, "Bold"), font(76, "Medium")
    inner = px1 - px0 - 140
    head_lines = wrap(draw, a.heading, hf, inner)
    body_lines = wrap(draw, a.blurb, bf, inner)
    bullet_lines = [ln for t in a.bullets for ln in wrap(draw, "•  " + t, bf, inner)]
    lh_h, lh_b = 140, 100
    panel_h = 90 + len(head_lines) * lh_h + 30 + len(body_lines) * lh_b + (30 + len(bullet_lines) * lh_b if bullet_lines else 0) + 70
    py0 = b + round(0.45 * DPI)
    panel = Image.new("RGBA", back.size, (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle((px0, py0, px1, py0 + panel_h), radius=60, fill=(255, 255, 255, 215))
    back.alpha_composite(panel)
    draw = ImageDraw.Draw(back)
    y = py0 + 80
    ci = 0
    for ln in head_lines:  # heading in rainbow words
        x = (W - draw.textlength(ln, font=hf)) / 2
        for word in ln.split(" "):
            draw.text((x, y), word, font=hf, fill=TITLE_COLORS[ci % len(TITLE_COLORS)])
            x += draw.textlength(word + " ", font=hf)
            ci += 1
        y += lh_h
    y += 30
    for ln in body_lines:
        draw.text(((W - draw.textlength(ln, font=bf)) / 2, y), ln, font=bf, fill="#0D3B8C")
        y += lh_b
    if bullet_lines:
        y += 30
        bw = max(draw.textlength(ln, font=bf) for ln in bullet_lines)
        for ln in bullet_lines:
            draw.text(((W - bw) / 2, y), ln, font=bf, fill="#0D3B8C")
            y += lh_b
    panel_bottom = py0 + panel_h

    # page previews on the right half, above the barcode area
    barcode_top = H - b - round(0.25 * DPI) - round(1.2 * DPI)
    region_x0, region_x1 = round(W * 0.47), W - margin
    region_y0, region_y1 = panel_bottom + 60, barcode_top - 140
    n = len(a.pages)
    size = min(round((region_x1 - region_x0) / 2.15), round((region_y1 - region_y0) / 2.15))
    spots = [(region_x0, region_y0), (region_x1 - size, region_y0 + size // 5), ((region_x0 + region_x1 - size) // 2, region_y1 - size)]
    angles = [-6, 5, -3]
    for i, page in enumerate(a.pages[:3]):
        t = thumbnail(page, size, angles[i])
        x, y0 = spots[i]
        back.alpha_composite(t, (max(0, x - 30), max(0, y0 - 30)))

    back = back.convert("RGB")
    os.makedirs(a.output_dir, exist_ok=True)
    back.save(os.path.join(a.output_dir, "cover_back.png"), dpi=(DPI, DPI))

    # full wrap: back | spine | front
    pages = a.page_count + (a.page_count % 2)
    spine_w = round(pages * 0.002252 * DPI)
    front = Image.open(a.front).convert("RGB").resize((W, H), Image.LANCZOS)
    wrap_img = Image.new("RGB", (2 * W + spine_w, H), "white")
    wrap_img.paste(back, (0, 0))
    spine = front.crop((0, 0, 1, H)).resize((spine_w, H))  # continue the front's left-edge colors
    wrap_img.paste(spine, (W, 0))
    wrap_img.paste(front, (W + spine_w, 0))
    out_png = os.path.join(a.output_dir, "cover_full_wrap.png")
    out_pdf = os.path.join(a.output_dir, "cover_full_wrap.pdf")
    wrap_img.save(out_png, dpi=(DPI, DPI))
    wrap_img.save(out_pdf, resolution=DPI)
    print(f"Back: {W}x{H}px. Full wrap: {wrap_img.width}x{H}px = {wrap_img.width / DPI:.3f} x {H / DPI:.3f} in "
          f"(spine {spine_w}px = {spine_w / DPI:.4f} in for {pages} pages). Saved {out_png} and {out_pdf}")


if __name__ == "__main__":
    main()

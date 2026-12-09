import argparse
import glob
import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

def get_font(size, italic=False):
    if italic:
        candidates = [
            "C:\\Windows\\Fonts\\georgiai.ttf",
            "C:\\Windows\\Fonts\\timesi.ttf",
            "/System/Library/Fonts/Supplemental/Georgia Italic.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
        ]
    else:
        candidates = [
            "C:\\Windows\\Fonts\\georgia.ttf",
            "C:\\Windows\\Fonts\\comic.ttf",
            "C:\\Windows\\Fonts\\arial.ttf",
            "/System/Library/Fonts/Supplemental/Georgia.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def fit_proportional(img, max_w, max_h):
    """Scales an image UP or DOWN proportionally so it fills the page cleanly."""
    ratio = min(max_w / img.width, max_h / img.height)
    new_w = int(img.width * ratio)
    new_h = int(img.height * ratio)
    return img.resize((new_w, new_h), Image.Resampling.LANCZOS)

def create_dedication_page(width, height):
    page = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(page)

    outer = 220
    inner = 240
    draw.rectangle([outer, outer, width - outer, height - outer], outline=(40, 40, 40), width=4)
    draw.rectangle([inner, inner, width - inner, height - inner], outline=(120, 120, 120), width=2)

    title_font = get_font(82, italic=False)
    body_font = get_font(56, italic=True)
    sign_font = get_font(64, italic=False)

    title = "For Adam"
    dedication_body = (
        "This project was created to bring images and words to the wonderful world "
        "of my son, Adam - a living testimony to his incredible adventures, "
        "and a memory to treasure when he is grown."
    )
    sign_off_1 = "With immense love,"
    sign_off_2 = "Dad"

    wrapped_body = textwrap.wrap(dedication_body, width=42)
    line_height = 85
    total_block_h = 140 + (len(wrapped_body) * line_height) + 180
    y = (height - total_block_h) // 2

    bbox = draw.textbbox((0, 0), title, font=title_font)
    draw.text(((width - (bbox[2] - bbox[0])) // 2, y), title, fill=(0, 0, 0), font=title_font)
    y += 140

    for line in wrapped_body:
        bbox = draw.textbbox((0, 0), line, font=body_font)
        draw.text(((width - (bbox[2] - bbox[0])) // 2, y), line, fill=(25, 25, 25), font=body_font)
        y += line_height

    y += 70
    bbox1 = draw.textbbox((0, 0), sign_off_1, font=body_font)
    draw.text(((width - (bbox1[2] - bbox1[0])) // 2, y), sign_off_1, fill=(25, 25, 25), font=body_font)
    y += 80

    bbox2 = draw.textbbox((0, 0), sign_off_2, font=sign_font)
    draw.text(((width - (bbox2[2] - bbox2[0])) // 2, y), sign_off_2, fill=(0, 0, 0), font=sign_font)

    return page

def build_pdfs(pages_dir, kdp_pdf_path, share_pdf_path):
    # Amazon KDP 8.5" x 11" at 300 DPI = 2550 x 3300 pixels
    kdp_w, kdp_h = 2550, 3300
    page_files = sorted(glob.glob(os.path.join(pages_dir, "page_*.png")))
    cover_path = os.path.join(pages_dir, "cover_front.png")

    if not page_files:
        raise FileNotFoundError(f"No page_*.png files found in {pages_dir}")

    kdp_pages = []
    share_pages = []

    # Full-size cover on Page 1 of Share Edition
    if os.path.exists(cover_path):
        cover_img = Image.open(cover_path).convert("RGB")
        cover_sheet = Image.new("RGB", (kdp_w, kdp_h), (255, 255, 255))
        cover_fitted = fit_proportional(cover_img, kdp_w - 120, kdp_h - 120)
        cx = (kdp_w - cover_fitted.width) // 2
        cy = (kdp_h - cover_fitted.height) // 2
        cover_sheet.paste(cover_fitted, (cx, cy))
        share_pages.append(cover_sheet)

    # Interior pages: large readable artwork + footer, leaving space for page number at bottom
    max_w = kdp_w - 260   # 2290 px wide (fills ~90% of page width)
    max_h = kdp_h - 360   # 2940 px tall
    page_num_font = get_font(44)

    for idx, path in enumerate(page_files, start=1):
        art = Image.open(path).convert("RGB")
        art_fitted = fit_proportional(art, max_w, max_h)

        sheet = Image.new("RGB", (kdp_w, kdp_h), (255, 255, 255))
        x = (kdp_w - art_fitted.width) // 2
        y = 130
        sheet.paste(art_fitted, (x, y))

        # Clean centered page number near bottom
        draw = ImageDraw.Draw(sheet)
        num_label = f"- {idx} -"
        bbox = draw.textbbox((0, 0), num_label, font=page_num_font)
        nx = (kdp_w - (bbox[2] - bbox[0])) // 2
        draw.text((nx, kdp_h - 140), num_label, fill=(60, 60, 60), font=page_num_font)

        kdp_pages.append(sheet)
        share_pages.append(sheet)

        # Blank back page for KDP print edition (prevents marker/paint bleed-through)
        kdp_pages.append(Image.new("RGB", (kdp_w, kdp_h), (255, 255, 255)))

    # Append permanent Dedication Page at the end
    dedication = create_dedication_page(kdp_w, kdp_h)
    kdp_pages.append(dedication)
    share_pages.append(dedication)

    os.makedirs(os.path.dirname(os.path.abspath(kdp_pdf_path)), exist_ok=True)
    kdp_pages[0].save(kdp_pdf_path, "PDF", resolution=300.0, save_all=True, append_images=kdp_pages[1:])
    share_pages[0].save(share_pdf_path, "PDF", resolution=300.0, save_all=True, append_images=share_pages[1:])

    print(f"Built KDP Print PDF ({len(kdp_pages)} pages): {kdp_pdf_path}")
    print(f"Built Share PDF ({len(share_pages)} pages): {share_pdf_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compile KDP Print PDF and Shareable PDF with page numbers & dedication.")
    parser.add_argument("--pages_dir", required=True, help="Folder containing cover_front.png and page_01.png...")
    parser.add_argument("--kdp_pdf", required=True, help="Output Amazon KDP Interior PDF path")
    parser.add_argument("--share_pdf", required=True, help="Output Shareable Friends & Family PDF path")
    args = parser.parse_args()
    build_pdfs(args.pages_dir, args.kdp_pdf, args.share_pdf)

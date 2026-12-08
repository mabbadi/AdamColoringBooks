import argparse
import glob
import os
from PIL import Image

def build_kdp_pdf(pages_dir, output_pdf):
    # Amazon KDP 8.5" x 11" at 300 DPI = 2550 x 3300 pixels
    kdp_width, kdp_height = 2550, 3300
    page_files = sorted(glob.glob(os.path.join(pages_dir, "page_*.png")))

    if not page_files:
        raise FileNotFoundError(f"No page_*.png files found in {pages_dir}")

    pdf_pages = []
    # 0.5-inch safe print margin (150 px at 300 DPI)
    margin = 150
    max_w = kdp_width - (margin * 2)
    max_h = kdp_height - (margin * 2)

    for idx, path in enumerate(page_files):
        art = Image.open(path).convert("RGB")
        art.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)

        # Create crisp white 8.5x11 KDP page and center the illustration + story footer
        sheet = Image.new("RGB", (kdp_width, kdp_height), (255, 255, 255))
        x = (kdp_width - art.width) // 2
        y = (kdp_height - art.height) // 2
        sheet.paste(art, (x, y))
        pdf_pages.append(sheet)

        # Insert a blank back page after every coloring page (prevents marker/paint bleed-through)
        if idx < len(page_files) - 1:
            blank_back = Image.new("RGB", (kdp_width, kdp_height), (255, 255, 255))
            pdf_pages.append(blank_back)

    os.makedirs(os.path.dirname(os.path.abspath(output_pdf)), exist_ok=True)
    pdf_pages[0].save(
        output_pdf,
        "PDF",
        resolution=300.0,
        save_all=True,
        append_images=pdf_pages[1:]
    )
    print(f"Successfully built KDP Interior PDF ({len(pdf_pages)} total pages): {output_pdf}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compile coloring pages into an 8.5x11 300 DPI Amazon KDP PDF.")
    parser.add_argument("--pages_dir", required=True, help="Folder containing page_01.png, page_02.png, etc.")
    parser.add_argument("--output_pdf", required=True, help="Output PDF file path")
    args = parser.parse_args()
    build_kdp_pdf(args.pages_dir, args.output_pdf)

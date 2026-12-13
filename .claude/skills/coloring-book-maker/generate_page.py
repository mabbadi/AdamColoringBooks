import argparse
import base64
import io
import os
import textwrap
from openai import OpenAI
from PIL import Image, ImageDraw, ImageFont

def load_env_file():
    # Loads KEY=value lines from the repo-root .env; real environment variables win.
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".env")
    if not os.path.exists(env_path):
        return
    with open(env_path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            value = value.strip().strip('"').strip("'")
            if value and not os.environ.get(key.strip()):
                os.environ[key.strip()] = value

REF_MAX_SIDE = 768        # reference pictures are shrunk to this before upload (fewer input tokens)
PAGE_UPSCALE = 2          # interior art is enlarged locally (1024 -> 2048 px) for sharper print
BW_THRESHOLD = 170        # pixels darker than this become black, the rest pure white

def load_ref(path):
    """Shrink a reference picture in memory so the API receives fewer pixels."""
    img = Image.open(path)
    img = img.convert("RGBA" if img.mode in ("RGBA", "LA", "P") else "RGB")
    img.thumbnail((REF_MAX_SIDE, REF_MAX_SIDE), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    name = os.path.splitext(os.path.basename(path))[0] + ".png"
    return (name, buf.getvalue(), "image/png")

def clean_line_art(img):
    """Enlarge interior art and force pure black & white: no gray shading, crisp print lines."""
    gray = img.convert("L")
    gray = gray.resize((gray.width * PAGE_UPSCALE, gray.height * PAGE_UPSCALE), Image.Resampling.LANCZOS)
    bw = gray.point(lambda v: 0 if v < BW_THRESHOLD else 255)
    return bw.convert("RGB")

def get_storybook_font(size):
    # Tries common clean rounded/storybook fonts on Mac & Windows, falls back to default
    font_candidates = [
        "/System/Library/Fonts/Supplemental/Comic Sans MS.ttf",
        "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf",
        "/Library/Fonts/Arial.ttf",
        "C:\\Windows\\Fonts\\comic.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in font_candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def add_story_footer(img, caption_text):
    width, height = img.size
    font_size = max(24, int(width * 0.032))
    font = get_storybook_font(font_size)

    # Wrap story text neatly to fit page margins
    wrapped_lines = textwrap.wrap(caption_text.strip(), width=48)
    line_spacing = int(font_size * 1.35)
    total_text_height = len(wrapped_lines) * line_spacing

    # Reserve at least 16% of the page, but grow so long captions never get clipped
    bottom_padding = int(font_size * 1.2)
    footer_height = max(int(height * 0.18), 30 + total_text_height + bottom_padding)
    canvas = Image.new("RGB", (width, height + footer_height), (255, 255, 255))
    canvas.paste(img, (0, 0))

    draw = ImageDraw.Draw(canvas)

    # Draw a subtle thin black divider line between the coloring art and story text
    line_margin = int(width * 0.08)
    draw.line(
        [(line_margin, height + 24), (width - line_margin, height + 24)],  # 24px gap below art
        fill=(0, 0, 0),
        width=3
    )

    y_text = height + 20 + max(10, (footer_height - 20 - bottom_padding - total_text_height) // 2)

    for line in wrapped_lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        text_width = bbox[2] - bbox[0]
        x_text = (width - text_width) // 2
        draw.text((x_text, y_text), line, fill=(0, 0, 0), font=font)
        y_text += line_spacing

    return canvas

def main():
    parser = argparse.ArgumentParser(description="Generate KDP coloring book pages and cover from kid sketches.")
    parser.add_argument("--prompt", required=True, help="Scene, characters, and cover title/subtitle description")
    parser.add_argument("--output", required=True, help="Output PNG path")
    parser.add_argument("--mode", default="page", choices=["page", "cover"], help="Interior coloring page or full-color cover")
    parser.add_argument("--caption", default="", help="Story text from story.txt to print at the bottom of interior pages")
    parser.add_argument("--model", default="gpt-image-2", help="OpenAI image model (e.g., gpt-image-2, gpt-image-2.5-flare, gpt-image-2.6-flare)")
    parser.add_argument("--quality", default="low", choices=["low", "medium", "high"], help="Image quality tier (low=~$0.006, medium=~$0.053, high=~$0.211)")
    parser.add_argument("--refs", nargs="*", default=[], help="Reference image paths from characters/ and kid_drawings/")
    parser.add_argument("--size", default=None, choices=["1024x1024", "1024x1536", "1536x1024"], help="Image dimensions (default: 1024x1024 for pages, 1024x1536 for the cover)")
    parser.add_argument("--skip-existing", action="store_true", help="Do nothing (no API call) if --output already exists")

    args = parser.parse_args()
    if args.size is None:
        # Square art + caption footer fits an 8.5x11 page well and costs less than portrait
        args.size = "1024x1536" if args.mode == "cover" else "1024x1024"

    if args.skip_existing and os.path.exists(args.output):
        print(f"Skipped (already exists): {args.output}")
        return

    load_env_file()
    if not os.environ.get("OPENAI_API_KEY"):
        raise SystemExit("OPENAI_API_KEY is not set: add it to the .env file at the repo root.")
    client = OpenAI()  # Reads OPENAI_API_KEY from the environment / .env

    if args.mode == "cover":
        full_prompt = (
            f"{args.prompt}. "
            "Style requirements: Vibrant, cheerful, professional children's coloring book front cover illustration, "
            "rich bright colors, warm storybook lighting, charming characters adapted faithfully from the reference drawings. "
            "ABSOLUTELY NO TEXT, letters, title, words or numbers anywhere in the image: the title is added later by a separate tool. "
            "Soft, even daylight: no glows, light rays, sparkles, lens flares, halos or glowing outlines on characters or objects. "
            "Correct anatomy: every person has exactly two arms, hands and legs; every teddy or animal has exactly two ears and two eyes; "
            "no duplicated body parts or objects. Generic clothing and shoes with no brand logos or brand stripes. "
            "Layout for print: the background artwork extends fully to all four edges. The top 30% of the image is calm, open "
            "background (plain sky or a softly painted wall) with no characters, faces or important objects, reserved for the title. "
            "All characters and key objects fit between 30% and 93% of the image height and stay at least 3% from the left and "
            "right edges, because the image is cropped at top and bottom to the book's shape."
        )
    else:
        full_prompt = (
            f"{args.prompt}. "
            "Style requirements: Professional children's coloring book interior page, clean bold black ink outlines only, "
            "pure solid white background, no gray shading, no shadows, no gradients, no color fill, no embedded text, "
            "simple large open areas suitable for children to paint or color, centered composition with generous white border. "
            "Made for young children (3-7 years): few, big, simple shapes with thick even outlines; low detail. "
            "NO solid black or filled areas anywhere: hair, eyebrows, pupils aside from a tiny dot, clothes, shoes, screens and "
            "objects are all drawn as outlines only, left white inside to be colored (hair = outline plus a few simple strand lines, never filled). "
            "Keep backgrounds and textures minimal: rugs, carpets, wallpaper, fabrics and furniture are plain or have at most a simple "
            "border or a few large shapes, never dense intricate patterns, no hatching, no tiny repeated ornaments."
        )

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)

    if args.refs:
        result = client.images.edit(
            model=args.model,
            image=[load_ref(path) for path in args.refs],
            prompt=full_prompt,
            size=args.size,
            quality=args.quality
        )
    else:
        result = client.images.generate(
            model=args.model,
            prompt=full_prompt,
            size=args.size,
            quality=args.quality
        )

    image_bytes = base64.b64decode(result.data[0].b64_json)
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    if args.mode == "page":
        img = clean_line_art(img)

    # Add crisp parent-readable story caption at the bottom of interior pages
    if args.mode == "page" and args.caption.strip():
        img = add_story_footer(img, args.caption)

    # Save at 300 DPI for Amazon KDP print readiness
    img.save(args.output, format="PNG", dpi=(300, 300))
    print(f"Saved {args.mode} (300 DPI) to: {args.output}")

if __name__ == "__main__":
    main()

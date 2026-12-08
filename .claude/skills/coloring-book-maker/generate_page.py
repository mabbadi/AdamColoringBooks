import argparse
import base64
import os
from openai import OpenAI

def main():
    parser = argparse.ArgumentParser(description="Generate KDP coloring book pages and cover from kid sketches.")
    parser.add_argument("--prompt", required=True, help="Scene, characters, and cover title/subtitle description")
    parser.add_argument("--output", required=True, help="Output PNG path")
    parser.add_argument("--mode", default="page", choices=["page", "cover"], help="Interior coloring page or full-color cover")
    parser.add_argument("--refs", nargs="*", default=[], help="Reference image paths from kid_drawings/")
    parser.add_argument("--model", default="gpt-image-2", help="OpenAI image model (gpt-image-1 is retired)")
    parser.add_argument("--size", default="1024x1536", choices=["1024x1024", "1024x1536", "1536x1024"], help="Image dimensions")
    args = parser.parse_args()

    client = OpenAI()  # Reads OPENAI_API_KEY from your environment

    if args.mode == "cover":
        full_prompt = (
            f"{args.prompt}. "
            "Style requirements: Vibrant, cheerful, professional children's coloring book front cover illustration, "
            "rich bright colors, warm storybook lighting, charming characters adapted faithfully from the reference drawings, "
            "bold clean readable children's book title lettering at the top with generous safe margins for print trim."
        )
    else:
        full_prompt = (
            f"{args.prompt}. "
            "Style requirements: Professional children's coloring book interior page, clean bold black ink outlines only, "
            "pure solid white background, no gray shading, no shadows, no gradients, no color fill, "
            "simple large open areas suitable for children to paint or color, centered composition with generous white border."
        )

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)

    if args.refs:
        image_files = [open(path, "rb") for path in args.refs]
        try:
            result = client.images.edit(
                model=args.model,
                image=image_files,
                prompt=full_prompt,
                size=args.size,
                quality="high"
            )
        finally:
            for f in image_files:
                f.close()
    else:
        result = client.images.generate(
            model=args.model,
            prompt=full_prompt,
            size=args.size,
            quality="high"
        )

    image_bytes = base64.b64decode(result.data[0].b64_json)
    with open(args.output, "wb") as out_file:
        out_file.write(image_bytes)

    print(f"Saved {args.mode} to: {args.output}")

if __name__ == "__main__":
    main()

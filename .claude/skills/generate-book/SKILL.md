---
name: generate-book
description: Generates the whole coloring book for the latest approved book (book_<N>, N = Latest_Book_Version in root version.info), with the full-color cover, one black-and-white page per story page whatever their number, and the KDP + share PDFs, using the coloring-book-maker skill. Use when the user asks to generate, make or build the (latest) book. Accepts an optional book number (e.g. "book 3") and quality (low/medium/high).
---

# Generate the Latest Book

1. **Pick the book folder**
   - If the user named a book (e.g. "book 3"), use `book_3`.
   - Otherwise run `python .claude/skills/create-template/book_version.py latest`, which prints `book_<N>` for the root `Latest_Book_Version`. Call this folder `<book>`.
   - Stop and tell the user if `<book>/story.txt` is missing or empty (suggest draft-story → approve-story), or if no OpenAI key is available: `OPENAI_API_KEY` must be filled in the repo-root `.env` file (or set in the environment). Check only whether the `.env` line has a value; never print or repeat the key.

2. **Read the inputs:** `<book>/story.txt`, `characters/character_bible.md`, and every image in `<book>/kid_drawings/` (it may be empty: then pages are drawn from the story and character references only).

3. **Count the pages:** the number of `Page <n>:` blocks in `story.txt` is the page count P. Any number is fine. If the story has no `Page` markers, split it into scenes of 2–3 sentences as coloring-book-maker describes, and tell the user how many pages that gave.

4. **Before generating, show the user the plan:** the folder, P, the quality, the subtitle, the drawing → page map (coloring-book-maker step 2), and where each kid's artwork (files named with `drawing` etc.) will be placed inside the pictures, e.g. "Fares's world-peace drawing → framed on the wall, page 8", and where each of Adam's toys (files named with `toy` etc.) will appear, in the action or in the background, e.g. "helicopter toy → flying over the toy-car race, page 7". If `<book>/print_pages/` already has images, say they will be **kept** (reused at no cost via `--skip-existing`) and only missing pages generated, unless the user asks to redo all or specific pages.

5. **Generate with the coloring-book-maker skill**, following all its rules (character refs, anti-twin details, drawing file-name matching, `--quality low` unless the user asked for medium/high, cost savings from its step 6, simple line art and scene-appropriate clothing from its step 4):
   - Pass `--skip-existing` for every image except the ones the user asked to redo, so reruns only pay for what is missing or redone.
   - Cover: art without text in `<book>/print_pages/cover_art.png`, then `make_cover.py` adds the title `Adam’s Colorful Life` and the subtitle from the `Subtitle:` line of `story.txt` and writes the print-size `<book>/print_pages/cover_front.png` (coloring-book-maker step 7).
   - Pages: `<book>/print_pages/page_01.png` … `page_<PP>.png` (two-digit, one per story page, 1 to P), each with `--caption` set to that page's exact text from `story.txt`.
   - The pages are independent: if one fails, retry it once, then carry on and report it at the end.

6. **Quality check** (coloring-book-maker step 9): look at every generated image. Regenerate (without `--skip-existing`) only a page that clearly fails: wrong title spelling, characters that look like twins, missing story elements, broken lines, cropped caption, dense textures or black-filled hair/areas a child cannot color, clothes that do not fit the scene (shirts in the pool, day clothes in bed). At most one retry per page, then report it instead of spending more. Gray shading is not a failure: the script removes it.

7. **Build the PDFs:**
   ```
   python .claude/skills/coloring-book-maker/build_kdp_pdf.py --pages_dir <book>/print_pages --kdp_pdf <book>/Adams_Colorful_Life_KDP_Interior.pdf --share_pdf <book>/Adams_Colorful_Life_Share_Edition.pdf
   ```
   Before running, remove any stale `page_XX.png` in `print_pages/` numbered above P (left over from an earlier run with more pages), so they don't end up in the PDF; tell the user which ones you removed.

8. **Report:** the paths of the cover, the P pages and both PDFs, any page that failed or was regenerated, and the quality used.

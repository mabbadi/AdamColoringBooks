---
name: coloring-book-maker
description: Converts family stories, character reference sheets, and children's drawings into print-ready black-and-white coloring book pages (with parent-readable story captions at the bottom) plus a full-color monthly cover for Amazon KDP.
---

# Coloring Book & Cover Illustrator Workflow

When the user asks to illustrate a story or generate a monthly coloring book:

1. **Load the Family Character Bible:** Always read `characters/character_bible.md` first so you know every family member's exact **Reference Image** path, relative height, hairstyle, facial features, and signature outfit.
2. **Read the Story & Kid Drawings:** Read `story.txt` inside the active monthly book folder and inspect all drawings inside `kid_drawings/`.
3. **Select Matching Character References:** For each scene (and the cover), identify which family members appear, look up their exact **Reference Image** path in `characters/character_bible.md` (e.g., `characters/adam.png`, `characters/cousin_fares.png`), and pass those paths into `--refs` alongside the relevant drawing(s) from `kid_drawings/`. Only include character images for people actually present in that scene.
4. **Enforce Anti-Twin Visual Distinction:** Whenever two or more children appear in the same scene, explicitly describe each child's distinct height difference, hairstyle, facial traits (such as glasses or freckles), and unique signature outfit from `characters/character_bible.md` in `--prompt` so they never look like twins.
5. **Cost & Quality Default:** Always pass `--quality low` by default when running `generate_page.py` to keep API costs minimal (~$0.006/image) unless the user explicitly asks for `--quality medium` or `--quality high` for a final print run.
6. **Generate the Monthly Full-Color Cover (`print_pages/cover_front.png`):**
   - Create a joyful, vibrant **full-color** children's coloring book front cover featuring the main characters and highlights from that month's story and the kids' drawings.
   - Include clean, playful, bold children's book typography at the top:
     - **Main Title:** `Adam’s Colorful Life`
     - **Subtitle:** A short, catchy subtitle based on that month's story content (or use the exact subtitle provided by the user).
   - Run `python .claude/skills/coloring-book-maker/generate_page.py` with `--mode cover`, `--quality low` (unless overridden by user), `--size 1024x1536` (or `1024x1024` if square), and all relevant character + kid drawing paths in `--refs`.
7. **Generate Black-and-White Interior Coloring Pages (`print_pages/page_01.png`, `page_02.png`, etc.):**
   - Break `story.txt` into individual page scenes if not already numbered. Keep each page's story text to 2–3 short, parent-readable sentences.
   - Match each scene to the corresponding child's drawing in `kid_drawings/`, preserving their exact character shapes, silly proportions, and creative details.
   - Run `python .claude/skills/coloring-book-maker/generate_page.py` with:
     - `--mode page`
     - `--quality low` (unless overridden by user)
     - `--caption "<exact story sentences for that page from story.txt>"` so the script prints clean, readable text at the bottom of the page for a parent to read aloud.
8. **Quality Check:** Verify that the cover title spelling (**Adam’s Colorful Life**) and subtitle are crisp and accurate, confirm that Adam and his cousins look clearly distinct from one another, verify that the story footer text at the bottom of every page is legible and uncropped, and ensure interior illustrations contain zero gray shading.
9. **Compile Amazon KDP & Shareable PDFs:** After all interior pages pass the quality check, run `python .claude/skills/coloring-book-maker/build_kdp_pdf.py --pages_dir <active_folder>/print_pages --kdp_pdf <active_folder>/Adams_Colorful_Life_KDP_Interior.pdf --share_pdf <active_folder>/Adams_Colorful_Life_Share_Edition.pdf` to create both final PDFs.

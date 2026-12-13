---
name: coloring-book-maker
description: Converts family stories, character reference sheets, and children's drawings into print-ready black-and-white coloring book pages (with parent-readable story captions at the bottom) plus a full-color monthly cover for Amazon KDP.
---

# Coloring Book & Cover Illustrator Workflow

When the user asks to illustrate a story or generate a monthly coloring book:

1. **Load the Family Character Bible:** Always read `characters/character_bible.md` first so you know every family member's exact **Reference Image** path, relative height, hairstyle, facial features, and signature outfit.
2. **Read the Story & Kid Drawings:** Read `story.txt` inside the active monthly book folder and inspect all drawings inside `kid_drawings/`.
   - **Use the file names as hints.** Every drawing's file name (minus the extension) describes its content and tells you where it belongs, e.g. `adam pokemon gift.jpg`, `adam helicopter.jpg`, `adam toy friend.jpg`. Before generating anything, build a short **drawing → page map**:
     1. Split each file name into keywords (people such as `adam`, `fares`, `omar`, `grandpa`, `dad`; objects, places, activities or events such as `pokemon`, `gift`, `helicopter`, `pool`, `tennis`, `ice cream`).
     2. Compare those keywords with each page's story text, matching synonyms and related ideas too (`gift` ↔ present / surprise / received; `pool` ↔ swimming / splashing; `toy friend` ↔ favorite toys / plays with toys).
     3. Assign the drawing to the page whose story best matches (most and most specific keywords; the object/event outweighs a character name, since most drawings include `adam`). A drawing may serve more than one page if it fits several, and a page may use several drawings.
     4. Confirm the match by looking at the image itself; if the picture clearly contradicts its name, trust the picture.
   - **Generic names** (e.g. `drawing adam 1.jpg`, `IMG_1234.jpg`) carry no scene hint: place them by what they visually show, or use them as general style/character inspiration (and on the cover) when no page fits.
   - **Unmatched story pages** (no drawing fits) are illustrated from the story text and character references alone; never force an unrelated drawing onto a page.
   - Show the drawing → page map to the user (one line per page) before generating, so they can spot a wrong pairing.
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
   - Use the drawing → page map from step 2: pass each page's matched drawing(s) from `kid_drawings/` in `--refs`, and in `--prompt` name the drawing and say how to use it as composition inspiration — the arrangement of figures, the key object the file name points to (e.g. the Pokémon gift Adam is receiving), poses, and setting — while preserving the child's character shapes, silly proportions, and creative details. Example: `--prompt "Adam receiving a Pokemon toy as a gift... Use the child's drawing 'adam pokemon gift' as the composition guide: keep the gift box and the Pokemon where the child placed them..."`.
   - Run `python .claude/skills/coloring-book-maker/generate_page.py` with:
     - `--mode page`
     - `--quality low` (unless overridden by user)
     - `--caption "<exact story sentences for that page from story.txt>"` so the script prints clean, readable text at the bottom of the page for a parent to read aloud.
8. **Quality Check:** Verify that the cover title spelling (**Adam’s Colorful Life**) and subtitle are crisp and accurate, confirm that Adam and his cousins look clearly distinct from one another, verify that the story footer text at the bottom of every page is legible and uncropped, and ensure interior illustrations contain zero gray shading.
9. **Compile Amazon KDP & Shareable PDFs:** After all interior pages pass the quality check, run `python .claude/skills/coloring-book-maker/build_kdp_pdf.py --pages_dir <active_folder>/print_pages --kdp_pdf <active_folder>/Adams_Colorful_Life_KDP_Interior.pdf --share_pdf <active_folder>/Adams_Colorful_Life_Share_Edition.pdf` to create both final PDFs.

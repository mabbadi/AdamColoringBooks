# Adam's Colorful Life — Coloring Books

Turns Adam's real weeks (family notes + his own drawings) into printable coloring books: black-and-white story pages with a read-aloud caption at the bottom, a full-color cover, and PDFs for Amazon KDP and sharing.

## Folder layout

```
characters/             Reference pictures + character_bible.md (names, looks, outfits)
story_notes/            Inbox: write rough notes about Adam's week here
version.info            Latest_Book_Version = N  (newest book with an approved story)
book_<N>/               One folder per book; N is its version (book_1, book_2…)
  story.txt             The approved story (Book Title, Subtitle, Page 1…)
  story_notes/          Archived notes this story came from
  kid_drawings/         Adam's drawings, named by what they show (e.g. "adam pokemon gift.jpg")
  print_pages/          Generated cover_front.png, page_01.png…
  *.pdf                 KDP interior + share edition
```

## What are skills?

Skills are reusable instructions for Claude Code, stored in `.claude/skills/<name>/SKILL.md` (plus any helper scripts). Start `claude` in this folder and either type `/<skill-name>` or just ask in plain words (e.g. "draft the story from my notes") and Claude picks the matching skill.

| Skill | What it does |
|---|---|
| `/create-template` | Creates the empty folder `book_<latest+1>` for the next book. Optional: approve-story does it too. |
| `/draft-story` | Reads `story_notes/` and writes `story_notes/draft_story.txt` for you to review. |
| `/approve-story` | Moves the draft into the next book folder as `story.txt`, archives the notes, and raises `Latest_Book_Version`. |
| `/coloring-book-maker` | Generates the cover and pages from `story.txt` + `kid_drawings/` + characters, then builds the PDFs. |

## Making a new book

1. Write notes about Adam's week in `story_notes/` (any `.txt`, bullet points are fine).
2. `/draft-story` → review and edit `story_notes/draft_story.txt` (or ask Claude for changes).
3. `/approve-story` → the story lands in e.g. `book_2/story.txt`.
4. Drop Adam's drawings into that book's `kid_drawings/`. Name them by what they show so they get matched to the right page.
5. `/coloring-book-maker` on that folder. Image generation needs an OpenAI key first:
   ```powershell
   $env:OPENAI_API_KEY="sk-..."
   claude
   ```
   Pages use `--quality low` (cheap drafts) unless you ask for medium/high for the final print.

## Requirements

Python 3 with `openai` and `Pillow` (`pip install openai pillow`), and Claude Code.

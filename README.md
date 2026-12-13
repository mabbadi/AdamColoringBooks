# Adam's Colorful Life — Coloring Books

Turns Adam's real weeks (family notes + his own drawings) into printable coloring books: black-and-white story pages with a read-aloud caption at the bottom, a full-color cover, and PDFs for Amazon KDP and sharing.

## Folder layout

```
characters/             Reference pictures + character_bible.md (names, looks, outfits)
story_notes/notes.txt   Inbox: write rough notes about Adam's week here (free format; file made by /create-template)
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
| `/create-template` | Creates the empty folder `book_<latest+1>` for the next book and an empty notes file, `story_notes/notes.txt`. Optional: approve-story does it too. |
| `/draft-story` | Reads `story_notes/` and writes a 10+ page draft, `story_notes/draft_story.txt`, for you to review. |
| `/approve-story` | Moves the draft into the next book folder as `story.txt`, archives the notes, and raises `Latest_Book_Version`. |
| `/generate-book` | Builds the latest approved book (`book_<Latest_Book_Version>`): cover, one page per story page (any number), and both PDFs. Add e.g. "book 3" or "high quality" to override. |
| `/coloring-book-maker` | The illustration rules and scripts `/generate-book` uses; you rarely call it directly. |

## Making a new book

1. `/create-template` (optional) → makes the next `book_<N>` and `story_notes/notes.txt`. Write your notes there in any format.
2. `/draft-story` → review and edit `story_notes/draft_story.txt` (or ask Claude for changes).
3. `/approve-story` → the story lands in e.g. `book_2/story.txt`.
4. Drop Adam's drawings into that book's `kid_drawings/`. Name them by what they show so they get matched to the right page.
5. `/generate-book` → cover, pages and PDFs in that book folder. Image generation needs your OpenAI key in `.env` at the repo root (`OPENAI_API_KEY=sk-...`; copy `.env.example` if `.env` is missing). `.env` is git-ignored, so the key is never committed.
   Images use low quality (cheapest) unless you ask for medium/high. Pages are square, cleaned to pure black & white and enlarged locally for crisp print, and rerunning `/generate-book` only generates missing pages (ask to "redo page 7" to replace one).

## Requirements

Python 3 with `openai` and `Pillow` (`pip install openai pillow`), and Claude Code.

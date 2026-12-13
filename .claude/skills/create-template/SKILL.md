---
name: create-template
description: Creates the empty project folder for the next Adam's Colorful Life book, book_<N> where N = Latest_Book_Version in version.info + 1, with kid_drawings/, print_pages/, story_notes/ and an empty story.txt. Use when the user wants to start a new week/month book or set up a new story folder.
---

# Create Next Book Template

Book versions:
- Root `version.info` holds `Latest_Book_Version = N`: the newest book whose story has been approved.
- Each book lives in a folder named `book_<N>` at the repo root (e.g. `book_1`, `book_2`). The folder name is the version.

Steps:

1. Run `python .claude/skills/create-template/book_version.py ensure-next` from the repo root.
   - `EXISTS book_<N>`: the folder for the next version is already there. Change nothing and tell the user its path.
   - `CREATED book_<N>`: a new folder was made, containing:
     ```
     kid_drawings/    (empty; .gitkeep only)
     print_pages/     (empty; .gitkeep only)
     story.txt        (empty; filled by the approve-story skill)
     ```
   - It then prints `NOTES TEMPLATE story_notes/notes.txt` when it placed a notes file (just a few `#` instruction lines; the notes themselves are free-form) in the root `story_notes/` inbox, or `NOTES already present` when that inbox already holds notes, which it leaves untouched.
2. Do **not** change the root `version.info`; only approve-story raises it.
3. Tell the user the folder path and remind them of the flow:
   - Drop the kid's drawings into `<folder>/kid_drawings/`, named by what they show (e.g. `adam pokemon gift.jpg`), so coloring-book-maker can match them to pages.
   - Write notes about Adam's week in `story_notes/notes.txt` (the root inbox, not inside the book folder), then run the draft-story skill.

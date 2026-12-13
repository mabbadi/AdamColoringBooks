---
name: draft-story
description: Turns the user's rough notes about Adam's week or month (text files in story_notes/) into a draft story, story_notes/draft_story.txt, in the exact story.txt format used by coloring-book-maker, for the user to review. Use when the user asks to draft, write or prepare the story from their notes.
---

# Draft Story From Notes

1. **Read the inputs**
   - Every text file in `story_notes/` at the repo root **except** `draft_story.txt`. These are the parent's rough notes: bullet points, half sentences, any language or order. If there are none, stop and tell the user to add notes there first.
   - `characters/character_bible.md`, for the correct names and relationships (Cousin Fares, Cousin Omar, Grandpa Salem, Dad…). Use those names consistently.
   - The previous book's `story.txt` (`book_<N>` where N = root `Latest_Book_Version`), to match its tone and length and to avoid repeating its title.
   - If the next book's folder already exists (run `python .claude/skills/create-template/book_version.py status`), list its `kid_drawings/` file names. Where a drawing's name matches an event in the notes (e.g. `adam pokemon gift.jpg` ↔ "got a Pokémon from grandpa"), give that event its own page so the drawing has a home.

2. **Write the draft** to `story_notes/draft_story.txt` (overwrite any older draft), in exactly this format:
   ```
   Book Title: Adam’s Colorful Life
   Subtitle: <short, catchy summary of the highlights, e.g. Tennis, Cousins, Ice Cream & Splashy Fun!>

   Page 1:
   <2–3 short sentences>

   Page 2:
   ...
   ```
   Rules:
   - One page per distinct event or moment; usually 4–8 pages. Keep events in the notes' chronological order.
   - 2–3 short, warm, parent-readable sentences per page, past tense, third person ("Adam…"). Simple words a 5-year-old enjoys hearing.
   - Every page must describe one clear, **drawable** scene: who is there, where, and what they are doing with which objects. Avoid abstract feelings with nothing to draw.
   - Use only facts from the notes. Do not invent people, places or events; small cheerful flourishes ("laughed together") are fine.
   - Leave out anything private or unsuitable for a printed book (addresses, school names, full names of non-family, medical details) and mention what you left out.

3. **Report for review:** show the user the draft text, list which drawings you paired with which pages (if any), and point out any notes you could not place or details you were unsure of. Tell them to edit `story_notes/draft_story.txt` directly or ask for changes, then run the approve-story skill.

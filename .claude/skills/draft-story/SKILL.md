---
name: draft-story
description: Turns the user's rough notes about Adam's week or month (text files in story_notes/) into a draft story, story_notes/draft_story.txt, in the exact story.txt format used by coloring-book-maker, for the user to review. Use when the user asks to draft, write or prepare the story from their notes.
---

# Draft Story From Notes

1. **Read the inputs**
   - Every text file in `story_notes/` at the repo root **except** `draft_story.txt` (normally `story_notes/notes.txt`, created by create-template). These are the parent's rough notes: bullet points, half sentences, any language or order. If there are none, stop and tell the user to add notes there first.
   - `characters/character_bible.md`, for the correct names and relationships (Cousin Fares, Cousin Omar, Grandpa Salem, Dad…). Use those names consistently.
   - If the notes hold nothing but `#` instruction lines, stop and tell the user to fill in `story_notes/notes.txt`.
   - The previous book's `story.txt` (`book_<N>` where N = root `Latest_Book_Version`), to match its tone and length and to avoid repeating its title.
   - If the next book's folder already exists (run `python .claude/skills/create-template/book_version.py status`), list its `kid_drawings/` file names. Where a drawing's name matches an event in the notes (e.g. `adam pokemon gift.jpg` ↔ "got a Pokémon from grandpa"), give that event its own page so the drawing has a home. Files named with `drawing`, `painting`, `artwork` etc. are the kids' own artworks: they don't need their own page (generate-book places them inside the pictures), but you may mention them in a scene where it fits naturally (e.g. "Fares showed everyone his drawing of the whole world"). The same goes for files of Adam's toys (`toy`, `teddy`, `plush`…): generate-book draws them into the pictures, in the action or the background. Not every drawing has to be mentioned in the story, and never report such files as "unplaced".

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
   - **At least 10 pages** (10–12 is ideal). Focus on the newest period in the notes; if it has too few events, expand its big moments into several scenes (e.g. a gift: the arrival, the unwrapping, playing with it) and weave in events from earlier weeks in the notes that no previous book used.
   - Tell it as one flowing story with a beginning and a cozy ending (bedtime works well), not a list of facts.
   - 2–3 short, warm, parent-readable sentences per page, past tense, third person ("Adam…"). Simple words a 5-year-old enjoys hearing.
   - Every page must describe one clear, **drawable** scene: who is there, where, and what they are doing with which objects. Avoid abstract feelings with nothing to draw.
   - **Be creative but stay close to the notes:** every page must grow from something in the notes. Add playful details, pretend play, sounds, small dialogue and imagination (e.g. the teddies "joining" the dance) to make scenes lively. Do not invent new people, trips, places or major events.
   - The notes are free-form: no fixed structure is expected. Ignore lines starting with `#` (instructions from the notes file).
   - **No trademarks in the text:** never name brands or licensed characters (Pokémon, Pikachu, Paw Patrol, Disney, Lego, TV-show or film titles…), since the book is sold on KDP. Describe them generically by look instead (e.g. "two amazing big teddies: a round, fluffy yellow friend and a cute puppy in a blue cap", "a brave cartoon puppy"), keeping enough of the shape and colors that Adam recognizes them. List what you replaced in the report.
   - Leave out anything private or unsuitable for a printed book (addresses, school names, full names of non-family, medical details) and mention what you left out.

3. **Report for review:** show the user the draft text, list which drawings you paired with which pages (if any), and point out any notes you could not place or details you were unsure of. Tell them to edit `story_notes/draft_story.txt` directly or ask for changes, then run the approve-story skill.

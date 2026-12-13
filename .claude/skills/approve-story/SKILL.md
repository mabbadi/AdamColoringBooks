---
name: approve-story
description: Approves the reviewed draft (story_notes/draft_story.txt) by moving it into the next book folder as story.txt (creating that folder via create-template if missing), archiving the notes with it, and raising Latest_Book_Version in version.info. Use when the user approves the draft story or says it's ready.
---

# Approve Draft Story

1. **Check the draft:** `story_notes/draft_story.txt` must exist and follow the story format (`Book Title:`, `Subtitle:`, `Page 1:`…). If it is missing, stop and suggest running draft-story. If the format is broken, show the problem and stop.

2. **Find or create the target folder:** run `python .claude/skills/create-template/book_version.py ensure-next`. It finds `book_<N>` where N = root `Latest_Book_Version` + 1, or creates it (the same thing the create-template skill does), and prints `EXISTS book_<N>` or `CREATED book_<N>`. That folder is `<folder>` below.

3. **Move the story in:**
   - If `<folder>/story.txt` is empty or missing, move `story_notes/draft_story.txt` to `<folder>/story.txt`.
   - If it already has content, show the user both versions and ask before overwriting.

4. **Archive the notes:** create `<folder>/story_notes/` and move the remaining files from `story_notes/` into it, so the source notes stay with their book and `story_notes/` is empty for the next one. Keep the `story_notes/` folder itself (with its `.gitkeep`).

5. **Raise the version:** run `python .claude/skills/create-template/book_version.py bump`, which sets the root `version.info` to `Latest_Book_Version = <next>`.

6. **Report:** the folder path, the new version number, and the next step: add drawings to `<folder>/kid_drawings/` (named by what they show) if not done yet, then run the generate-book skill (it builds the latest approved book, which is now `<folder>`).

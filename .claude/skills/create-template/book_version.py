"""Book version helper shared by the create-template, draft-story and approve-story skills.

Root `version.info` holds `Latest_Book_Version = N`: the newest book whose story is approved.
Each book lives in a folder named `book_<N>` at the repo root.

Commands (run from anywhere; paths are resolved from the repo root):
  python book_version.py status        Show the latest version and the folder for the next one.
  python book_version.py latest        Print book_<latest> (the newest approved book), or fail if missing.
  python book_version.py ensure-next  Find book_<latest+1>, creating it if missing; print its path.
  python book_version.py bump          Set Latest_Book_Version to latest+1 (book_<latest+1> must exist).
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ROOT_VERSION = ROOT / "version.info"
SUBFOLDERS = ["kid_drawings", "print_pages"]
NOTES_DIR = ROOT / "story_notes"
NOTES_TEMPLATE = """\
# WRITE YOUR NOTES FOR book_{version} IN THIS FILE.
# Any format, any language: free text, bullet points, half sentences.
# Write what Adam did, who he was with, new words, new favorites... anything worth a page.
# Lines starting with # are ignored. When done, run /draft-story in Claude Code.

"""


def latest_version():
    text = ROOT_VERSION.read_text(encoding="utf-8-sig") if ROOT_VERSION.exists() else ""
    m = re.search(r"^\s*Latest_Book_Version\s*=\s*(\d+)\s*$", text, re.M | re.I)
    if not m:
        sys.exit(f"ERROR: could not read Latest_Book_Version from {ROOT_VERSION}")
    return int(m.group(1))


def book_folder(version):
    return ROOT / f"book_{version}"


def create_folder(folder):
    folder.mkdir()
    for sub in SUBFOLDERS:
        (folder / sub).mkdir()
        (folder / sub / ".gitkeep").touch()
    (folder / "story.txt").touch()


def ensure_notes_template(version):
    """Put a notes template in the root story_notes/ inbox unless notes are already there."""
    NOTES_DIR.mkdir(exist_ok=True)
    existing = [p for p in NOTES_DIR.iterdir()
                if p.is_file() and p.name not in (".gitkeep", "draft_story.txt") and p.stat().st_size > 0]
    if existing:
        return None
    path = NOTES_DIR / "notes.txt"
    path.write_text(NOTES_TEMPLATE.format(version=version), encoding="utf-8")
    return path


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    latest = latest_version()
    nxt = latest + 1
    folder = book_folder(nxt)

    if cmd == "status":
        print(f"Latest_Book_Version = {latest} (book_{latest})")
        print(f"Next book folder    = book_{nxt}{'' if folder.is_dir() else ' (not created yet)'}")
    elif cmd == "latest":
        if not book_folder(latest).is_dir():
            sys.exit(f"ERROR: book_{latest} does not exist")
        print(f"book_{latest}")
    elif cmd == "ensure-next":
        if folder.is_dir():
            print(f"EXISTS book_{nxt}")
        else:
            create_folder(folder)
            print(f"CREATED book_{nxt}")
        notes = ensure_notes_template(nxt)
        print(f"NOTES TEMPLATE story_notes/{notes.name}" if notes else "NOTES already present in story_notes/")
    elif cmd == "bump":
        if not folder.is_dir():
            sys.exit(f"ERROR: book_{nxt} does not exist; run ensure-next first")
        ROOT_VERSION.write_text(f"Latest_Book_Version = {nxt}\n", encoding="utf-8")
        print(f"Latest_Book_Version = {nxt} (book_{nxt})")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

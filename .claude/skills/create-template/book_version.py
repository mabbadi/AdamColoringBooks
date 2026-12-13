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
SUBFOLDERS = ["kid_drawings", "print_pages", "story_notes"]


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
    elif cmd == "bump":
        if not folder.is_dir():
            sys.exit(f"ERROR: book_{nxt} does not exist; run ensure-next first")
        ROOT_VERSION.write_text(f"Latest_Book_Version = {nxt}\n", encoding="utf-8")
        print(f"Latest_Book_Version = {nxt} (book_{nxt})")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

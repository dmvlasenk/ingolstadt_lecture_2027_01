"""Copy the decks ppt/projects/<deck>/<deck>.pptx to Google Drive.

The environment variable GOOGLE_DRIVE names the local Google Drive folder;
the decks go into the lecture folder below it, which must exist.
The copies keep the deck's file name and overwrite older copies there.
Without --deck every deck is copied.
"""

import argparse
import os
import shutil
import sys
from pathlib import Path

PROJECTS = Path(__file__).resolve().parent.parent / "projects"
DRIVE_VARIABLE = "GOOGLE_DRIVE"
TARGET = Path("cv_bewerbung/current/2026_10_ingolstadt/probe_vorlesung")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--deck", nargs="+", metavar="NAME",
                        help="copy only these decks (folder names in ppt/projects/)")
    args = parser.parse_args()

    drive = os.environ.get(DRIVE_VARIABLE, "").strip()
    if not drive:
        parser.error(f"environment variable {DRIVE_VARIABLE} is not set; "
                     "it must name the local Google Drive folder")
    dest = Path(drive) / TARGET
    if not dest.is_dir():
        parser.error(f"{dest} is not a folder (check {DRIVE_VARIABLE})")

    names = args.deck or sorted(p.name for p in PROJECTS.iterdir() if p.is_dir())
    failed = False
    for name in names:
        src = PROJECTS / name / f"{name}.pptx"
        if not src.exists():
            print(f"Skipped {name}: {src} does not exist")
            failed = failed or bool(args.deck)
            continue
        dst = dest / src.name
        try:
            shutil.copy2(src, dst)
        except PermissionError:
            print(f"Not copied {name}: {dst} is locked (open in PowerPoint?)")
            failed = True
            continue
        print(f"Copied {src.name} -> {dst}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

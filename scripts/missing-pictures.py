#!/usr/bin/env python3
"""List lessons with no pictures, and equation blocks with no picture next to them.

The picture rule (COURSE-STANDARD.md, "Diagrams"): every lesson has pictures, and
every equation block points at a picture of what it describes, in the same bite or
the one right next to it. This finds the places that break it, so the sweep can be
tracked subject by subject.

    python3 scripts/missing-pictures.py                    # summary per subject
    python3 scripts/missing-pictures.py mechatronics       # one subject (or any path prefix)
    python3 scripts/missing-pictures.py -v mechatronics    # every lesson and bite it flags

What counts as a picture: a markdown image `![...](...)`, an `<img` or `<svg` tag, or
a ```mermaid block. What counts as an equation block: a display-maths `$$ ... $$`
block (inline `$x$` maths doesn't count). A bite is one `##` section; an equation
passes when its own bite, the bite before or the bite after has a picture.

Sections that never become bites (Check your understanding, Related, About this
lesson and the rest of SKIPPED) are ignored, because quiz answers often hold
working without needing a picture of their own.

Lessons are found with the same rules as scripts/lesson-ids.py. Stubs and papers
(question banks, checkpoints, mocks, guides) are left out.

Exit code is 0 even when it finds things: this is a to-do list, not a check.
Run from the vault root.
"""

import importlib.util
import pathlib
import re
import sys
from collections import defaultdict

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location(
    "lesson_ids", pathlib.Path(__file__).with_name("lesson-ids.py"))
lesson_ids = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lesson_ids)

SKIPPED = {"related", "about this course", "about this lesson", "before moving on",
           "before you start", "further reading", "sources", "references", "see also",
           "next", "flashcards", "check your understanding", "end-of-lesson questions"}

# alt text may hold balanced brackets, e.g. df["plates_sold"]
PICTURE = re.compile(r"!\[(?:[^\[\]]|\[[^\]]*\])*\]\([^)]+\)|<img\b|<svg\b|^\s*```mermaid", re.M)
FENCE = re.compile(r"^\s*(```|~~~)")


def split_bites(text: str) -> list[tuple[str, str]]:
    """(heading, body) for each ## section, ignoring ## inside code fences."""
    out, head, body, in_code = [], "(intro)", [], False
    for line in text.split("\n"):
        if FENCE.match(line):
            in_code = not in_code
        if not in_code and line.startswith("## "):
            out.append((head, "\n".join(body)))
            head, body = line[3:].strip(), []
        else:
            body.append(line)
    out.append((head, "\n".join(body)))
    return out


def count_equations(body: str) -> int:
    """Number of $$ display blocks outside code fences."""
    n, in_code = 0, False
    for line in body.split("\n"):
        if FENCE.match(line):
            in_code = not in_code
            continue
        if not in_code:
            n += line.count("$$")
    return n // 2


def check(path: pathlib.Path):
    text = path.read_text(encoding="utf-8")
    bites = [(h, b) for h, b in split_bites(text)
             if h.lower().rstrip(":") not in SKIPPED]
    has_pic = [bool(PICTURE.search(b)) for _, b in bites]
    no_pictures = not any(has_pic)
    lonely = []
    for i, (h, b) in enumerate(bites):
        eqs = count_equations(b)
        if not eqs:
            continue
        near = has_pic[i] or (i > 0 and has_pic[i - 1]) or (i + 1 < len(bites) and has_pic[i + 1])
        if not near:
            lonely.append((h, eqs))
    return no_pictures, lonely


def subject_of(path: pathlib.Path) -> str:
    return path.relative_to(pathlib.Path(".").resolve()).parts[0]


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    verbose = "-v" in sys.argv
    prefix = args[0].rstrip("/") if args else ""
    root = pathlib.Path(".").resolve()

    per_subject = defaultdict(lambda: [0, 0, 0])  # lessons, without pictures, lonely equations
    details = defaultdict(list)
    for path in lesson_ids.all_lessons():
        rel = path.resolve().relative_to(root).as_posix()
        if prefix and not rel.startswith(prefix):
            continue
        text = path.read_text(encoding="utf-8")
        if lesson_ids.is_stub(text) or lesson_ids.page_kind(text):
            continue
        no_pics, lonely = check(path)
        s = per_subject[rel.split("/")[0]]
        s[0] += 1
        s[1] += no_pics
        s[2] += sum(n for _, n in lonely)
        if no_pics or lonely:
            details[rel.split("/")[0]].append((rel, no_pics, lonely))

    print(f"{'subject':40} {'lessons':>8} {'no pics':>8} {'lonely eqs':>11}")
    for subj in sorted(per_subject, key=lambda k: (-per_subject[k][1] - per_subject[k][2], k)):
        n, np_, le = per_subject[subj]
        print(f"{subj:40} {n:8} {np_:8} {le:11}")
        if verbose:
            for rel, no_pics, lonely in details[subj]:
                print(f"  {rel}{'   NO PICTURES' if no_pics else ''}")
                for h, eqs in lonely:
                    print(f"      {eqs} equation{'s' if eqs > 1 else ''} with no picture near: {h}")
    tot = [sum(v[i] for v in per_subject.values()) for i in range(3)]
    print(f"\n{tot[0]} lessons checked; {tot[1]} have no pictures; "
          f"{tot[2]} equation blocks have no picture in their bite or the next one.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

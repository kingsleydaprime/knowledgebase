"""Check (and assemble) per-lesson project stage snapshots.

A subject that lets learners download or browse the project folder at a
lesson stage keeps the real files in <subject>/project/: one delta folder per
lesson (001/, 002/, ...) holding the complete new version of each file that
lesson creates or changes, plus manifest.json declaring, per lesson, which
delta files are `embedded` (printed in full in the lesson) and which are
`assembled` (built from fragments, earlier code, or a Practice spec — the
manifest notes say why). See COURSE-STANDARD §8 item 6.

Usage, from the vault root:
    python3 scripts/project-snapshots.py                    Express (default)
    python3 scripts/project-snapshots.py backend/frameworks/express
    python3 scripts/project-snapshots.py --assemble 005 DEST   write stage 005 to DEST

Checks, for every stage in lesson order:
  - the delta folder holds exactly the manifest's embedded + assembled files;
  - every embedded file still appears verbatim in its lesson (labs/run.py style);
  - every file in the lesson's \"Your project so far\" tree exists in the stage
    overlay (package-lock.json and node_modules/ excepted: npm regenerates
    them, so they are never in a stage), and no delta file is absent from its
    lesson's tree (files a tree simply stops listing are carried over, as in
    lessons 003/004 omitting .gitignore);
  - no delta file is forbidden (.env* except .env.example, keys, node_modules,
    package-lock.json);
  - every `remove` entry names a file an earlier stage created.
"""
import json
import pathlib
import re
import shutil
import sys

VAULT = pathlib.Path(__file__).resolve().parent.parent
BRANCH = re.compile(r"^([│\s]*?)(├──|└──)\s+(\S+)(.*)$")
GENERATED = {"package-lock.json"}


def forbidden(rel: str) -> bool:
    parts = pathlib.PurePosixPath(rel).parts
    name = parts[-1]
    return (
        "node_modules" in parts
        or name in GENERATED
        or (name.startswith(".env") and name != ".env.example")
        or name.endswith((".pem", ".key"))
        or name.startswith("id_rsa")
    )


def tree_files(lesson_text: str) -> set[str] | None:
    """Files named by the ```text tree under '## Your project so far', or None."""
    idx = lesson_text.find("## Your project so far")
    if idx < 0:
        return None
    m = re.search(r"```text\n(.*?)```", lesson_text[idx:], re.S)
    if not m:
        return None
    files: set[str] = set()
    stack: list[str] = []
    for line in m.group(1).splitlines():
        b = BRANCH.match(line)
        if not b:
            continue
        depth = round(len(b.group(1).replace("│", " ")) / 4)
        token = b.group(3)
        is_dir = token.endswith("/")
        name = token[:-1] if is_dir else token
        while len(stack) <= depth:
            stack.append("")
        stack[depth] = name
        del stack[depth + 1:]
        if not is_dir:
            files.add("/".join(stack))
    return files


def load(subject_rel: str):
    project = VAULT / subject_rel / "project"
    manifest = json.loads((project / "manifest.json").read_text())
    return project, manifest


def overlay(project: pathlib.Path, manifest: dict, upto: str) -> dict[str, pathlib.Path]:
    """Project-relative path -> delta file giving its stage-`upto` version."""
    files: dict[str, pathlib.Path] = {}
    for stage in sorted(manifest["stages"]):
        if stage > upto:
            break
        delta = project / stage
        for f in sorted(delta.rglob("*")):
            if f.is_file():
                files[f.relative_to(delta).as_posix()] = f
        for rel in manifest["stages"][stage].get("remove", []):
            files.pop(rel, None)
    return files


def check(subject_rel: str) -> list[str]:
    project, manifest = load(subject_rel)
    problems: list[str] = []
    for stage, spec in sorted(manifest["stages"].items()):
        lesson_rel = spec["lesson"]
        lesson_text = (VAULT / lesson_rel).read_text()
        delta = project / stage
        delta_files = (
            {f.relative_to(delta).as_posix() for f in delta.rglob("*") if f.is_file()}
            if delta.is_dir()
            else set()
        )
        declared = set(spec.get("embedded", [])) | set(spec.get("assembled", []))
        if delta_files != declared:
            problems.append(
                f"{stage}: delta files differ from manifest "
                f"(only on disk: {sorted(delta_files - declared)}, "
                f"only in manifest: {sorted(declared - delta_files)})"
            )
        for rel in sorted(delta_files):
            if forbidden(rel):
                problems.append(f"{stage}: forbidden file in snapshot: {rel}")
        for rel in spec.get("embedded", []):
            f = delta / rel
            if f.is_file() and f.read_text().strip() not in lesson_text:
                problems.append(f"{stage}: embedded {rel} is no longer verbatim in {lesson_rel}")
        prior = overlay(project, manifest, stage)
        stages_sorted = sorted(manifest["stages"])
        before = (
            overlay(project, manifest, stages_sorted[stages_sorted.index(stage) - 1])
            if stages_sorted.index(stage) > 0
            else {}
        )
        for rel in spec.get("remove", []):
            if rel not in before and rel not in delta_files:
                problems.append(f"{stage}: remove names {rel}, which no earlier stage creates")
        tree = tree_files(lesson_text)
        if tree is None:
            problems.append(f"{stage}: no parsable 'Your project so far' tree in {lesson_rel}")
            continue
        tree_files_ok = {t for t in tree if t not in GENERATED and not t.startswith("node_modules/")}
        stage_files = set(prior)
        for rel in sorted(tree_files_ok - stage_files):
            problems.append(f"{stage}: tree lists {rel} but the stage has no such file")
        for rel in sorted(delta_files - tree_files_ok - GENERATED):
            if not rel.startswith("node_modules/"):
                problems.append(f"{stage}: delta file {rel} is not in the lesson's tree")
    return problems


def assemble(subject_rel: str, stage: str, dest: pathlib.Path) -> int:
    project, manifest = load(subject_rel)
    if stage not in manifest["stages"]:
        print(f"no stage {stage} in {subject_rel}/project/manifest.json", file=sys.stderr)
        return 2
    dest.mkdir(parents=True, exist_ok=True)
    files = overlay(project, manifest, stage)
    for rel, src in files.items():
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, out)
    print(f"stage {stage} -> {dest} ({len(files)} files)")
    return 0


def main(argv: list[str]) -> int:
    if "--assemble" in argv:
        i = argv.index("--assemble")
        subject = argv[i + 3] if len(argv) > i + 3 else "backend/frameworks/express"
        return assemble(subject, argv[i + 1], pathlib.Path(argv[i + 2]))
    args = [a for a in argv[1:] if not a.startswith("--")]
    subject = args[0] if args else "backend/frameworks/express"
    problems = check(subject)
    if problems:
        print(f"{len(problems)} problem(s):")
        for p in problems:
            print(f"  - {p}")
        return 1
    _, manifest = load(subject)
    print(f"OK: {len(manifest['stages'])} stage(s) in {subject}/project/ — "
          "embedded files verbatim, trees match, nothing forbidden")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

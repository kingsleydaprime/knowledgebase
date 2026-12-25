# Mama Put API — stage snapshots (Express pilot)

Real cumulative project files for the Express subject, one delta folder per
lesson: `001/`, `002/`, … Each folder holds the **complete new version** of
every project file that lesson creates or changes, at its project-relative
path (`src/server.ts`, `package.json`, …). A lesson's stage is those folders
overlaid in lesson-number order (a stage's `remove` list in `manifest.json`
deletes paths an earlier stage created). This folder is the subject-level
layout COURSE-STANDARD §8 item 6 allows for flat-file subjects like the
frameworks; folder-style subjects keep `labs/project/` beside the lesson.

Rules (COURSE-STANDARD §8 item 6):

- A stage is the project after the lesson's main steps, as its
  "Your project so far" tree describes it — plus Practice work only where a
  later lesson's starting point assumes it. The per-stage `notes` in
  `manifest.json` say exactly what was assembled and why.
- `embedded` files are printed in full in their lesson and must still match
  the lesson verbatim; `assembled` files are built from fragments, earlier
  lessons' code, or a Practice spec, and say so in the notes. Nothing is
  silently one or the other.
- Never `.env` or secrets (`.env.example` placeholders only), never
  `node_modules/`, never `package-lock.json` — npm regenerates the last two.

Check / assemble, from the vault root:

```bash
python3 scripts/project-snapshots.py            # drift + tree checks, all stages
python3 scripts/project-snapshots.py --assemble 005 /tmp/opencode/mama-put-005
```

EruditeMe serves these (content submodule): the tree browser shows each
file's contents at the stage and offers the whole folder as a zip
(FEATURES §19/§20 there). The learner still types every file first; a
download is for comparing and getting unstuck afterwards.

Pilot so far: [[backend/frameworks/express/01-getting-set-up/001-installing-and-setting-up-express|lesson 001]]–[[backend/frameworks/express/02-the-core-backend/005-structuring-an-express-app|lesson 005]] (through Structuring an Express App), each
assembled and run-checked (`npm run check` clean; the stage-005 server
answers the lessons' curl checks). Next stages extend chapter 02.

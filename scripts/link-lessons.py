"""Turn plain "lesson 02" mentions into links, so EruditeMe shows its own lesson number.
(It numbers lessons by position in the subject, so a typed number can be wrong there.)

    python3 scripts/link-lessons.py control-theory            # dry run: counts, and what needs a look
    python3 scripts/link-lessons.py control-theory -v         # dry run: every mention, with its target
    python3 scripts/link-lessons.py control-theory --write    # make the changes
    python3 scripts/link-lessons.py . --except languages/17-webassembly --write   # the whole vault
    python3 scripts/link-lessons.py old-unilag-systems-engineering/500l/ecn-451-mock-exam-1.md --as engineering-economics
                                                              # the numbers mean another folder's lessons

Takes any folders. Handles "lesson 02", "lesson 4", "Lessons 02, 12 and 15", "lessons 08 to 10" and
"lesson 09's". Which lesson a number means: the lessons beside the page, or the whole subject when its
numbers run on through its sections (backend/frameworks). A page in `interview/` means the subject above it.

Left alone: frontmatter, headings, code, maths, HTML, existing links, pictures' alt text, "lesson 87 of
122", "lesson 2 of the ... section", a page's mention of itself, notes about a page's old version
("pre-conversion lesson 03"), and index.md pages that aren't lessons (EruditeMe takes the lesson order
from the links there). SKIPPED, for a look by hand: numbers with no lesson, numbers that two lessons
in the folder share, and mentions of another subject ("Canvas lesson 23").

A link makes an old, wrong number worse, and numbers go stale when a lesson is added in the middle.
So read the -v output of a subject that was renumbered before --write. In a series ("Real Time 1" to 5),
"lesson 4" may mean part 4.
"""
import collections
import importlib.util
import os
import pathlib
import re
import sys

args = sys.argv[1:]
write, verbose = '--write' in args, '-v' in args
leave = []
if '--except' in args:
    leave = args[args.index('--except') + 1].rstrip('/').split(',')
    del args[args.index('--except'):args.index('--except') + 2]
other = None
if '--as' in args:
    other = args[args.index('--as') + 1].rstrip('/')
    del args[args.index('--as'):args.index('--as') + 2]
roots = [os.path.normpath(a) for a in args if not a.startswith('-')]
if not roots:
    sys.exit(__doc__)

spec = importlib.util.spec_from_file_location('lesson_ids', pathlib.Path(__file__).with_name('lesson-ids.py'))
ids = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ids)
inside = lambda f, d: d == '.' or f == d or f.startswith(d + '/')


def number(f):
    m = re.match(r'(\d{2,3}[a-z]?)-', os.path.basename(os.path.dirname(f) if f.endswith('/index.md') else f))
    return m and m[1]


def folder(f):
    return os.path.dirname(os.path.dirname(f) if f.endswith('/index.md') else f)


lessons = {str(p) for p in ids.all_lessons()
           if 'interview' not in p.parts and number(str(p)) and not ids.page_kind(p.read_text(errors='ignore'))}
beside = collections.defaultdict(dict)
for f in lessons:
    here = beside[folder(f)]
    here[number(f)] = None if number(f) in here else f  # None: two lessons share the number


def numbered(d):
    """{number: lesson} for pages in folder d: the widest folder above it whose numbers never repeat."""
    best = beside[d]
    up = os.path.dirname(d)
    while up:
        under = [f for f in lessons if inside(f, up)]
        if len({number(f) for f in under}) < len(under):
            break
        best, up = {number(f): f for f in under}, os.path.dirname(up)
    return best


scopes = {d: numbered(d) for d in list(beside)}


def scope(f):
    d = folder(f) if f in lessons else os.path.dirname(f)
    while d:
        if d in scopes:
            return scopes[d]
        below = [scopes[k] for k in scopes if inside(k, d)]
        if below:  # a subject split into sections: only if they share one run of numbers
            return below[0] if all(b == below[0] for b in below) else {}
        d = os.path.dirname(d)
    return {}


NUM = r'\d{1,3}[a-z]?'
MENTION = re.compile(rf"\b(lessons?) ({NUM}(?:(?:, and |, | and | or | to |–|-){NUM})*)(?![\w.]*\d)(?!\w)", re.I)
# pieces of a line that are never touched
KEEP = re.compile(r'(`+[^`]*`+|\$\$.*?\$\$|\$[^$]+\$|<!--.*?-->|<[^>]+>|!\[[^\]]*\]\([^)]*\)|\[\[[^\]]*\]\]|\[[^\]]*\]\([^)]*\))')
NAMES = (r"core|capstone|canvas|three\.js|express|fastapi|flask|axum|net/http|gin|django|spring boot|nestjs|drogon|maths|mathematics|"
         r"calculus|algebra|statistics|mechatronics|machine learning|ML|AI|embedded|simulation|physics|control theory|godot|unity|unreal|"
         r"pygame|raylib|postgresql|mysql|sqlite|redis|mongodb|dsa|git|docker|node|python|java|go|rust|typescript|javascript|sql|other subject")
BEFORE = re.compile(rf"\b({NAMES})(['’]s)?( (build|subject|course|section|version|track)(['’]s)?)? $|pre-conversion $", re.I)
AFTER = re.compile(r"\W{0,2} ?(there\b|(of|in) (section \d|(this|that|the|its)\b[\w -]{0,30}?(section|subject|course|track)))|\W{0,2} ?(of|in) (the )?\[\[|, part \d| of \d", re.I)
done, files, skipped = 0, 0, []


def pages():
    for s in ids.subjects():
        for p in sorted(s.rglob('*.md')):
            f = str(p)
            if ('node_modules' in p.parts or 'labs' in p.parts or (p.name == 'index.md' and f not in lessons)
                    or not any(inside(f, r) for r in roots) or any(inside(f, x) for x in leave)):
                continue
            yield f


for f in pages():
    src = open(f).read()
    path, own = scopes[other] if other else scope(f), number(f) if f in lessons and not other else None
    known = {int(n): n for n in path if n.isdigit() and path[n]}
    real = lambda n: n if path.get(n) else known.get(int(n)) if n.isdigit() else None
    out, code, maths, front = [], False, False, src.startswith('---\n')
    for i, line in enumerate(src.split('\n')):
        if front:
            front = not (i and line == '---')
        elif re.match(r'\s*(>\s*)*(```|~~~)', line):
            code = not code
        elif line.count('$$') % 2:
            maths = not maths
        elif not (code or maths or line.startswith('#')):
            bar = '\\|' if re.match(r'\s*(>\s*)*\|', line) else '|'
            parts, at = KEEP.split(line), 0
            for j, part in enumerate(parts):
                if j % 2 == 0:
                    def repl(m):
                        global done
                        nums = re.findall(NUM, m[2])
                        a, b = at + m.start(), at + m.end()
                        look = f'{f}:{i + 1}: …{line[max(0, a - 50):b + 50]}'
                        if AFTER.match(line[b:]) or [real(n) for n in nums] == [own]:
                            return m[0]
                        if not all(real(n) for n in nums) or BEFORE.search(line[:a]):
                            skipped.append(look)
                            return m[0]
                        done += 1
                        if verbose:
                            print(look + '   -> ' + ', '.join(path[real(n)] for n in nums))
                        first, word = True, m[1][:-1] if m[1].lower().endswith('s') else m[1]

                        def link(q):
                            nonlocal first
                            text = m[0] if len(nums) == 1 else (word if first else 'lesson') + ' ' + q[0]
                            first = False
                            return f'[[{path[real(q[0])][:-3]}{bar}{text}]]'
                        return re.sub(NUM, link, m[2])
                    parts[j] = MENTION.sub(repl, part)
                at += len(part)
            line = ''.join(parts)
        out.append(line)
    new = '\n'.join(out)
    if new != src:
        files += 1
        if write:
            open(f, 'w').write(new)
print(f"{done} mentions in {files} files {'linked' if write else 'would be linked'}, {len(skipped)} SKIPPED")
for s in skipped:
    print('  SKIPPED', s)

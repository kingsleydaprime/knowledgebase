"""Turn plain "lesson 02" mentions into links, so they open the right lesson in EruditeMe
(which numbers lessons by position, so the typed number alone can be wrong there).

    python3 scripts/link-lessons.py control-theory          # dry run: counts, and what needs a look
    python3 scripts/link-lessons.py control-theory -v       # dry run: every mention, with its target
    python3 scripts/link-lessons.py control-theory --write  # make the changes

Handles "lesson 02", "Lessons 02, 12 and 15", "lessons 08 to 10" and "lesson 09's". It works on one
folder of numbered lessons at a time; numbers mean that folder's lessons.

Left alone: frontmatter, headings, code, maths, HTML comments, existing links, pictures' alt text,
"lesson 87 of 122", a page's mention of itself, and the subject's index.md (EruditeMe takes the lesson
order from the links there). Read the -v output before --write: a link makes an old, wrong number worse. Listed as SKIPPED for a look by hand: numbers with
no lesson, and lines that name another subject next to the mention.
"""
import glob
import os
import re
import sys

args = [a for a in sys.argv[1:] if not a.startswith('-')]
write, verbose = '--write' in sys.argv, '-v' in sys.argv
d = args[0].rstrip('/')
path = {}
for p in sorted(glob.glob(d + '/[0-9]*')):
    m = re.match(r'(\d{2,3}[a-z]?)-', os.path.basename(p))
    if m and p.endswith('.md'):
        path[m.group(1)] = p[:-3]
    elif m and os.path.exists(p + '/index.md'):
        path[m.group(1)] = p + '/index'

NUM = r'\d{2,3}[a-z]?'
MENTION = re.compile(rf"\b(lessons?) ({NUM}(?:(?:, and |, | and | or | to |–|-){NUM})*)(?![\w.]*\d)", re.I)
# pieces of a line that are never touched
KEEP = re.compile(r'(`+[^`]*`+|\$\$.*?\$\$|\$[^$]+\$|<!--.*?-->|!\[[^\]]*\]\([^)]*\)|\[\[[^\]]*\]\]|\[[^\]]*\]\([^)]*\))')
OTHER = re.compile(r"\b(maths|mathematics|calculus|algebra|statistics|mechatronics|machine learning|ML|embedded|simulation|physics|other subject)\b[^.;:,]{0,25}$", re.I)
done, skipped = 0, []


def link(n, text, table):
    return f"[[{path[n]}{chr(92) if table else ''}|{text}]]"


for f in sorted([p for p in glob.glob(d + '/*.md') if not p.endswith('/index.md')] + glob.glob(d + '/[0-9]*/index.md')):
    src = open(f).read()
    own = next((k for k, v in path.items() if v + '.md' == f), None)
    out, code, maths, front = [], False, False, src.startswith('---\n')
    for i, line in enumerate(src.split('\n')):
        if front:
            front = not (i and line == '---')
        elif re.match(r'\s*(```|~~~)', line):
            code = not code
        elif line.count('$$') % 2:
            maths = not maths
        elif not (code or maths or line.startswith('#')):
            table = line.lstrip().startswith('|')

            def repl(m, before=''):
                global done
                nums = re.findall(NUM, m.group(2))
                where = f'{f}:{i + 1}: '
                ctx = line[max(0, line.find(m.group(0)) - 50):line.find(m.group(0)) + 60]
                if re.match(r' of \d', m.string[m.end():]) or set(nums) == {own}:
                    return m.group(0)
                if any(n not in path for n in nums) or OTHER.search(m.string[:m.start()]):
                    skipped.append(where + ctx)
                    return m.group(0)
                done += 1
                if verbose:
                    print(where + m.group(0) + ' -> ' + ', '.join(os.path.basename(path[n]) for n in nums) + '   …' + ctx)
                if len(nums) == 1:
                    return link(nums[0], m.group(0), table)
                k = iter(range(len(nums)))
                word = m.group(1)[:-1] if m.group(1).lower().endswith('s') else m.group(1)
                return re.sub(NUM, lambda q: link(q.group(), (word if next(k) == 0 else 'lesson') + ' ' + q.group(), table), m.group(2))
            parts = KEEP.split(line)
            line = ''.join(p if j % 2 else MENTION.sub(repl, p) for j, p in enumerate(parts))
        out.append(line)
    if write and '\n'.join(out) != src:
        open(f, 'w').write('\n'.join(out))
print(f"{done} mentions {'linked' if write else 'would be linked'}, {len(skipped)} SKIPPED")
for s in skipped:
    print('  SKIPPED', s)

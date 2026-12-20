"""Split long lessons into numbered parts and renumber the subject, in one pass.

    python3 scripts/split-lessons.py plan.json            # dry run: prints what it would do
    python3 scripts/split-lessons.py plan.json --write    # writes the files
    python3 scripts/lesson-ids.py --assign                # then give the new parts and bites ids

Follows COURSE-STANDARD, "When a topic is too big for one lesson", rules 2–5:

- Each split lesson is cut before the `##` headings named in `cuts`. Teaching
  sections keep their bite ids wherever they land. Quiz questions go to the part
  named in the plan's `quiz` spec, renumbered from 1.
- The part with the most words keeps the old lesson `id` and the bite ids of its
  Before you start, quiz, Before moving on, Related and About sections; the other
  parts get them from `lesson-ids.py --assign`.
- The first part keeps the old lead line and Before you start; later parts get the
  plan's `lead` and a Before you start naming the part before. The last part keeps
  the old Before moving on; earlier parts get the plan's `handoff`. Related is copied
  (later parts' "Previous:" points at the part before), About gets the part's line as
  its Covers.
- Families (`<slug>-<n>.md`, `# <Family> <n>: …`) are renumbered so their parts
  count 1, 2, 3… in reading order; every lesson file number is reassigned in order.
- Folder lessons (`NN-slug/index.md`) split into one folder per part; the part named by
  the plan's `assets` (default: the last) takes the old folder, with its labs and companion
  pages, and links into `labs/` or `in-other-languages` go to it. Numbered teaching headings
  ("## 4. Clustered indexes") count from 1 again in each part, and anchors follow them.
  `"index_labels": "title"` labels the index's new items with the plain title.
- Every `<subject>/NN-slug` path (two or three digits) in the vault's text files is rewritten (links
  without an anchor go to the first part, `#Heading` links to the part holding that
  heading), `NN — Title` and bare `NN` link labels are refreshed, "lesson N" numbers
  in the subject's own files are remapped (a range end goes to the last part), the
  subject index gets one list item per part, and each About's "Where it sits" line
  is rebuilt.

Plan format (JSON):
  {"subject": "control-theory",
   "splits": {"14-time-response-1.md": {
       "family": "Time Response",          # optional for files already named <slug>-<n>
       "base": "time-response",            # optional, slug without the number
       "cuts": ["Second-order systems: the two numbers"],
       "subs": ["First-Order Systems", "Second-Order Systems and Step Specifications"],
       "lines": ["index line for part 1", "index line for part 2"],
       "leads": ["question under the title of part 2"],          # one per later part, {prev} = part-before name
       "handoffs": ["Before moving on text for part 1, {next} = link to the next part"],
       "quiz": {"default": "byname" | "A", "B": ["id prefix", …], "A": […]},
       "pick": "first"}}}                  # optional: for a teaching / worked-examples split,
                                           # unanchored links go to part 1 unless the sentence
                                           # says "worked example N of lesson …"
  "byname": "Check your understanding" stays in part A, "…: worked problems" goes to
  the last part. Letters A, B, C… name the parts.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPECIAL = {'before you start', 'before moving on', 'related', 'about this lesson'}
IGNORE = {'.git', 'node_modules', 'quartz', 'workspace', 'sources', 'public', '.obsidian', 'target', 'bin', 'obj'}
TEXT_EXT = ('.md', '.py', '.ts', '.tsx', '.js', '.yml', '.yaml', '.txt', '.json')


def stem(f):
    """a lesson's path without .md: `03-slug` for a file, `04-slug` for a folder lesson."""
    return f[:-3] if f.endswith('.md') else f


def fnum(f):
    """the lesson number a file name starts with (two or three digits)."""
    return int(f.split('-', 1)[0])


def parse(text):
    """frontmatter, head (H1 + lead), list of [heading, bite_line_or_None, body]."""
    fm = ''
    if text.startswith('---\n'):
        end = text.index('\n---\n', 4) + 5
        fm, text = text[:end], text[end:]
    lines = text.split('\n')
    head, sections, cur, in_code = [], [], None, False
    for line in lines:
        if line.startswith('```'):
            in_code = not in_code
        if not in_code and line.startswith('## '):
            cur = [line[3:].strip(), None, []]
            sections.append(cur)
            continue
        if cur is None:
            head.append(line)
        elif cur[1] is None and not cur[2] and line.startswith('<!-- bite:'):
            cur[1] = line
        else:
            cur[2].append(line)
    return fm, '\n'.join(head), [[h, b, '\n'.join(body)] for h, b, body in sections]


def kind(heading):
    name = re.sub(r'[*_`]', '', heading).strip().lower()
    if name in SPECIAL:
        return name
    if name.startswith('check your understanding'):
        return 'quiz'
    return 'teach'


def quiz_items(body):
    """intro text and list of (id, item text without its number)."""
    parts = re.split(r'(?m)^(?=\d+\. <!-- q:)', body)
    intro, items = parts[0], []
    for p in parts[1:]:
        m = re.search(r'id="([^"]+)"', p.split('\n', 1)[0])
        items.append((m.group(1) if m else '', re.sub(r'^\d+\. ', '', p, count=1)))
    return intro, items


def section_text(h, b, body):
    return f'## {h}\n' + (b + '\n' if b else '') + body


def lower_family(fam):
    return ' '.join(w if w.isupper() else w.lower() for w in fam.split())


def main(plan_path, write):
    plan = json.load(open(plan_path))
    subj = plan['subject']
    sdir = os.path.join(ROOT, subj)
    splits = plan['splits']
    def is_folder_lesson(f):
        idx = os.path.join(sdir, f, 'index.md')
        return (re.match(r'\d{2,3}-[a-z0-9-]+$', f) and os.path.isfile(idx)
                and '<!-- bite:' in open(idx, encoding='utf-8').read())
    files = sorted((f for f in os.listdir(sdir)
                    if re.match(r'\d{2,3}-.*\.md$', f) or is_folder_lesson(f)), key=fnum)
    dirs = {f for f in files if not f.endswith('.md')}
    for f in splits:
        assert f in files, f'{f} not in {subj}'

    def src(f):
        return os.path.join(sdir, f, 'index.md') if f in dirs else os.path.join(sdir, f)
    texts = {f: open(src(f), encoding='utf-8').read() for f in files}
    lesson_rels = {os.path.relpath(src(f), ROOT) for f in files}

    # 1. the new reading order: one entry per part
    entries = []  # dicts: old, part, nparts, family, base, sub
    for f in files:
        slug = stem(f).split('-', 1)[1]
        h1 = re.search(r'(?m)^# (.+)$', texts[f]).group(1)
        m = re.match(r'(.+?) (\d+): (.+)$', h1)
        fm_ = re.match(r'(.+)-(\d+)$', slug)
        sp = splits.get(f)
        if sp:
            fam = sp.get('family') or m.group(1)
            base = sp.get('base') or fm_.group(1)
            for i, sub in enumerate(sp['subs']):
                entries.append(dict(old=f, part=i, nparts=len(sp['subs']), family=fam, base=base, sub=sub))
        elif m and fm_:
            entries.append(dict(old=f, part=0, nparts=1, family=m.group(1), base=fm_.group(1), sub=m.group(3)))
        else:
            entries.append(dict(old=f, part=0, nparts=1, family=None, base=slug, sub=h1))
    fam_count, fam_seen = {}, {}
    for e in entries:
        if e['family']:
            fam_count[e['base']] = fam_count.get(e['base'], 0) + 1
    start = fnum(files[0])
    for i, e in enumerate(entries):
        e['num'] = start + i
        if e['family']:
            fam_seen[e['base']] = fam_seen.get(e['base'], 0) + 1
            e['fi'] = fam_seen[e['base']]
            e['fk'] = fam_count[e['base']]
            e['slug'] = f"{e['num']:02d}-{e['base']}-{e['fi']}"
            e['title'] = f"{e['family']} {e['fi']}: {e['sub']}"
        else:
            e['slug'] = f"{e['num']:02d}-{e['base']}"
            e['title'] = e['sub']
    last_num = entries[-1]['num']
    by_old = {}
    for e in entries:
        by_old.setdefault(e['old'], []).append(e)

    # 2. where each heading of a split lesson lands, and quiz assignment
    letters = 'ABCDEFG'
    layout = {}  # old -> dict(sections=[(sec, part or 'special'/'quiz')], keep=int)
    for f, sp in splits.items():
        fm, head, secs = parse(texts[f])
        names = [s[0] for s in secs]
        for c in sp['cuts']:
            assert c in names, f'{f}: no heading {c!r}'
        cut_idx = [names.index(c) for c in sp['cuts']]
        assign = []
        for i, s in enumerate(secs):
            k = kind(s[0])
            if k == 'teach':
                assign.append(sum(1 for c in cut_idx if i >= c))
            else:
                assign.append(k)
        words = [0] * len(sp['subs'])
        for s, a in zip(secs, assign):
            if isinstance(a, int):
                words[a] += len(s[2].split())
        # numbered teaching headings ("## 4. Clustered indexes") count from 1 again in each part
        hmap, seen = {}, {}
        for s, a in zip(secs, assign):
            mm = re.match(r'(\d+)\. (.*)$', s[0])
            if isinstance(a, int) and mm:
                key = seen.setdefault(a, {})
                n = key.setdefault(mm.group(1), len(key) + 1)
                hmap[s[0]] = f'{n}. {mm.group(2)}'
        layout[f] = dict(fm=fm, head=head, secs=secs, assign=assign, keep=words.index(max(words)), words=words, hmap=hmap)

    def part_of_heading(f, heading):
        L = layout[f]
        for s, a in zip(L['secs'], L['assign']):
            if s[0] == heading:
                return a if isinstance(a, int) else (0 if a == 'before you start' else len(by_old[f]) - 1)
        return 0

    # 3. rewriting old paths, labels and lesson numbers
    num_first = {fnum(f): by_old[f][0]['num'] for f in files}
    num_last = {fnum(f): by_old[f][-1]['num'] for f in files}
    old_slugs = {stem(f): f for f in files}
    link_re = re.compile(r'(\[\[)?' + re.escape(subj) + r'/(\d{2,3}-[a-z0-9-]+)(/index)?(\.md)?(#[^|\]\n"\')]*)?(\|[^\]\n]*)?(\]\])?')

    def assets_part(f):
        """the part of a folder lesson that keeps its labs and companion pages."""
        if f not in splits:
            return 0
        return splits[f].get('assets', len(splits[f]['subs'])) - 1
    cur_folder = ['']  # the old folder lesson whose own files are being rewritten

    # words that belong to one part only (from its title and teaching headings),
    # used to pick the part an unanchored reference means from its paragraph
    vocab = {}
    for f in splits:
        L = layout[f]
        bags = [set() for _ in splits[f]['subs']]
        for s, a in zip(L['secs'], L['assign']):
            if isinstance(a, int):
                bags[a] |= set(re.findall(r'[a-z][a-z-]{4,}', s[0].lower()))
        for i, sub in enumerate(splits[f]['subs']):
            bags[i] |= set(re.findall(r'[a-z][a-z-]{4,}', sub.lower()))
        common = set.intersection(*bags) if len(bags) > 1 else set()
        vocab[f] = [b - common - {'worked', 'example', 'continued', 'seeing'} for b in bags]
    chosen = []

    def clean(line):
        return re.sub(r'\[\[[^\]]*\]\]', ' ', line)

    def context_of(lines, i):
        own = clean(lines[i])
        if len(re.findall(r'[A-Za-z]{3,}', own)) < 8:
            own = ' '.join(clean(l) for l in lines[max(0, i - 12):i]) + ' ' + own
        return lines[i][:14] + ' ' + own

    def pick(old_f, context):
        parts = by_old[old_f]
        if old_f not in splits or len(parts) == 1:
            return parts[0]
        if '**Next:**' in context or 'Next:' in context[:12]:
            return parts[0]
        if context.lstrip().startswith('- Previous:'):
            return parts[-1]
        if context.startswith('**Where it sit'):
            return parts[-1]
        if splits[old_f].get('pick') == 'first':
            if re.search(r'worked example \d+ (of|in) (lesson|\[\[)', context, re.I):
                chosen.append((old_f, len(parts), context.strip()[:140]))
                return parts[-1]
            return parts[0]
        words = re.findall(r'[a-z][a-z-]{4,}', context.lower())
        scores = [sum(w in bag for w in words) for bag in vocab[old_f]]
        best = scores.index(max(scores))
        if max(scores) and scores.count(max(scores)) == 1 and best:
            chosen.append((old_f, best + 1, context.strip()[:140]))
            return parts[best]
        return parts[0]

    def new_entry(old_f, anchor, context=''):
        parts = by_old[old_f]
        if anchor and old_f in splits:
            return parts[part_of_heading(old_f, anchor[1:])]
        return pick(old_f, context)

    def fix_links(text):
        lines = text.split('\n')
        return '\n'.join(fix_links_line(l, context_of(lines, i)) for i, l in enumerate(lines))

    def fix_links_line(text, ctx):
        def rep(m):
            opn, slug, idx, ext, anchor, label, cls = m.groups()
            if slug not in old_slugs:
                return m.group(0)
            old_f = old_slugs[slug]
            tail = m.string[m.end():m.end() + 25]
            if old_f in dirs and not anchor and (cur_folder[0] == old_f or not idx and re.match(r'/(labs|in-other-languages)', tail)):
                e = by_old[old_f][assets_part(old_f)]
            else:
                e = new_entry(old_f, anchor, ctx)
            if anchor and old_f in splits:
                anchor = '#' + layout[old_f]['hmap'].get(anchor[1:], anchor[1:])
            out = (opn or '') + f"{subj}/{e['slug']}" + (idx or '') + (ext or '') + (anchor or '')
            if label:
                lab = label[1:]
                pm = re.match(r'^((?:[A-Z][\w.]* )?)\d{2,3} — ', lab)
                if pm and opn:  # "07 — Title" or "Redis 07 — Title"
                    lab = f"{pm.group(1)}{e['num']:02d} — {e['title']}"
                elif re.match(r'^\d{2,3}$', lab) and opn:
                    lab = f"{e['num']:02d}"
                out += '|' + lab
            return out + (cls or '')
        return link_re.sub(rep, text)

    num_re = re.compile(r'\b([Ll]essons?) (\d{1,3})((?:(?:\s*[–-]\s*|, | and | or | to )\d{1,3}\b)*)')

    cur_line = ['']

    def fix_numbers(text):
        changes = []

        def rep(m):
            word, first, rest = m.groups()
            if int(first) not in num_first:
                return m.group(0)
            old_f = next(f for f in files if fnum(f) == int(first))
            nf = pick(old_f, cur_line[0])['num'] if not rest else num_first[int(first)]
            out = f'{word} {nf:02d}' if len(first) == 2 else f'{word} {nf}'

            def rrep(mm):
                sep, n = mm.group(1), int(mm.group(2))
                if n not in num_first:
                    return mm.group(0)
                new = num_last[n] if '–' in sep or '-' in sep or 'to' in sep else num_first[n]
                return f'{sep}{new:02d}' if len(mm.group(2)) == 2 else f'{sep}{new}'
            out += re.sub(r'(\s*[–-]\s*|, | and | or | to )(\d{1,3})\b', rrep, rest)
            if out != m.group(0):
                changes.append((m.group(0), out))
            return out
        new = []
        all_lines = text.split('\n')
        for i, line in enumerate(all_lines):
            cur_line[0] = context_of(all_lines, i)
            line = num_re.sub(rep, line)
            if line.startswith('**Where it sits:**'):
                line = re.sub(r'\((\d{1,3})–(\d{1,3})\)',
                              lambda mm: f'({num_first.get(int(mm.group(1)), int(mm.group(1)))}–{num_last.get(int(mm.group(2)), int(mm.group(2)))})', line)
            new.append(line)
        return '\n'.join(new), changes

    # 4. rewrite every text file outside the subject's lessons
    import subprocess
    tracked = set(subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True).stdout.split('\n'))
    outside = {}
    for dirpath, dirnames, fnames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in IGNORE]
        for fn in fnames:
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, ROOT)
            if not fn.endswith(TEXT_EXT) or rel == 'lesson-ids.json' or rel not in tracked:
                continue
            if rel in lesson_rels:
                continue
            folder = next((f for f in dirs if rel.startswith(f'{subj}/{f}/')), '')
            cur_folder[0] = folder
            if rel.startswith('scripts/split-lessons'):
                continue
            try:
                t = open(p, encoding='utf-8').read()
            except UnicodeDecodeError:
                continue
            if subj + '/' not in t:
                if not (os.path.dirname(rel) == subj):
                    continue
            n = fix_links(t)
            if os.path.dirname(rel) == subj:
                n, _ = fix_numbers(n)
            if n != t:
                outside[p] = n
    all_changes = []
    for f in files:
        t, ch = fix_numbers(fix_links(texts[f]))
        all_changes += [(f, a, b) for a, b in ch]
        texts[f] = t
    for f in splits:  # re-parse the rewritten text
        fm, head, secs = parse(texts[f])
        layout[f].update(fm=fm, head=head, secs=secs)

    for e in entries:
        e['dir'] = e['old'] in dirs

    def link(e, label=None):
        return f"[[{subj}/{e['slug']}{'/index' if e['dir'] else ''}|{label or str(e['num']).zfill(2) + ' — ' + e['title']}]]"

    def short(e):
        return f"{e['family']} {e['fi']}" if e['family'] else e['title']

    # 5. build every new file
    out = {}
    for f in files:
        parts = by_old[f]
        if f not in splits:
            e = parts[0]
            t = texts[f]
            if e['family']:
                t = re.sub(r'(?m)^# .+$', '# ' + e['title'].replace('\\', r'\\'), t, count=1)
            out[e['slug'] + ('/index.md' if e['dir'] else '.md')] = (e, t)
            continue
        sp, L = splits[f], layout[f]
        fm_lines = L['fm']
        fm_no_id = re.sub(r'(?m)^id: .*\n', '', fm_lines)
        if fm_no_id.strip() == '---\n---'.strip() or fm_no_id == '---\n---\n':
            fm_no_id = ''
        qspec = sp.get('quiz', {'default': 'byname'})
        for pi, e in enumerate(parts):
            keep = pi == L['keep']
            chunks = []
            fm = fm_lines if keep else fm_no_id
            if pi == 0:
                head = re.sub(r'(?m)^# .+$', '# ' + e['title'].replace('\\', r'\\'), L['head'], count=1)
            else:
                lead = sp['leads'][pi - 1].replace('{prev}', short(parts[pi - 1]))
                head = f"\n# {e['title']}\n\n{lead}\n"
            for (h, b, body), a in zip(L['secs'], L['assign']):
                bite = b if keep else None
                if isinstance(a, int):
                    if a == pi:
                        chunks.append(section_text(L['hmap'].get(h, h), b, body))
                elif a == 'quiz':
                    intro, items = quiz_items(body)
                    worked = 'worked' in h.lower()
                    mine = []
                    for qid, itxt in items:
                        dest = None
                        for letter, ids in qspec.items():
                            if letter in letters and any(qid.startswith(x) for x in ids):
                                dest = letters.index(letter)
                        if dest is None:
                            if qspec.get('default') == 'byname':
                                dest = len(parts) - 1 if worked else 0
                            else:
                                dest = letters.index(qspec.get('default', 'A'))
                        if dest == pi:
                            mine.append(itxt)
                    if mine:
                        # a quiz that moves whole keeps its bite id wherever it goes
                        qbite = b if (keep or len(mine) == len(items)) else None
                        body2 = intro + ''.join(f'{i}. {x}' for i, x in enumerate(mine, 1))
                        chunks.append(section_text(h, qbite, body2))
                elif a == 'before you start':
                    if pi == 0:
                        chunks.append(section_text(h, bite, body))
                    else:
                        p = parts[pi - 1]
                        chunks.append(section_text(h, bite, f"\nYou should have read {link(p)}, which covered {sp['lines'][pi - 1].rstrip('.')}. This lesson carries straight on from it.\n"))
                elif a == 'before moving on':
                    if pi == len(parts) - 1:
                        chunks.append(section_text(h, bite, body))
                    else:
                        txt = sp['handoffs'][pi].replace('{next}', link(parts[pi + 1]))
                        chunks.append(section_text(h, bite, f'\n{txt}\n'))
                elif a == 'related':
                    rb = body
                    if pi > 0:
                        p = parts[pi - 1]
                        prev = f"- Previous: {link(p)} — {sp['lines'][pi - 1].rstrip('.')}."
                        if re.search(r'(?m)^- Previous:.*$', rb):
                            rb = re.sub(r'(?m)^- Previous:.*$', prev.replace('\\', r'\\'), rb, count=1)
                        else:
                            rb = prev + '\n' + rb
                    chunks.append(section_text(h, bite, rb))
                elif a == 'about this lesson':
                    line = sp['lines'][pi].rstrip('.')
                    cov = '**Covers:** ' + line[0].upper() + line[1:] + '.'
                    ab = re.sub(r'\*\*Covers:\*\*[^\n]*', cov.replace('\\', r'\\'), body, count=1)
                    chunks.append(section_text(h, bite, ab))
            if not fm:
                head = head.lstrip('\n')
            text = fm + head.rstrip('\n') + '\n\n' + '\n'.join(c.rstrip('\n') + '\n' for c in chunks)
            out[e['slug'] + ('/index.md' if e['dir'] else '.md')] = (e, text)

    # 6. Where it sits
    for name, (e, t) in list(out.items()):
        def where(m):
            line = m.group(0)
            line = re.sub(r'lesson \d+ of \d+', f"lesson {e['num']} of {last_num}", line, count=1)
            if e['family']:
                part = f"part {e['fi']} of {e['fk']} on {lower_family(e['family'])}"
                n = re.subn(r'part \d+ of \d+ on [^.,;\n]+|part \d+ of the [a-z -]+? lessons', part, line, count=1)
                line = n[0]
                if not n[1]:
                    line = re.sub(r'(lesson \d+ of \d+)', r'\1, ' + part, line, count=1)
            return line
        out[name] = (e, re.sub(r'(?m)^\*\*Where it sits:\*\*.*$', where, t))

    # 7. the subject index: one item per part, list numbers from the file number
    idx_path = os.path.join(sdir, 'index.md')
    idx = outside.get(idx_path) or open(idx_path, encoding='utf-8').read()
    new_idx = []
    for line in idx.split('\n'):
        m = re.match(r'^(\d+)\. \[\[' + re.escape(subj) + r'/(\d{2,3}-[a-z0-9-]+)(?:/index)?\|[^\]]*\]\](.*)$', line)
        if m:
            ent = next((e for e in entries if e['slug'] == m.group(2)), None)
            if ent and ent['old'] in splits:
                sp = splits[ent['old']]
                for e in by_old[ent['old']]:
                    lab = e['title'] if plan.get('index_labels') == 'title' else None
                    new_idx.append(f"{e['num']}. {link(e, lab)}: {sp['lines'][e['part']]}")
                continue
            if ent:
                line = f"{ent['num']}. " + line[len(m.group(1)) + 2:]
        new_idx.append(line)
    outside[idx_path] = '\n'.join(new_idx)

    # report
    for f in splits:
        L = layout[f]
        counts = [sum(1 for a, s in zip(L['assign'], L['secs']) if a == i) for i in range(len(splits[f]['subs']))]
        print(f"{f}: bites {counts}, words {L['words']}, id stays with part {L['keep'] + 1}")
    renamed = sum(1 for n, (e, _) in out.items() if stem(n.replace('/index.md', '')) != stem(e['old']))
    print(f'{len(files)} lessons -> {len(out)}; {renamed} new paths; {len(outside)} other files rewritten')
    for f, a, b in all_changes:
        print(f'  number: {f}: {a!r} -> {b!r}')
    for old_f, part, ctx in chosen:
        print(f'  part {part} of {old_f}: {ctx}')
    if not write:
        print('dry run: nothing written (add --write)')
        return
    staged = {}
    for f in files:
        if f in dirs:  # move the folder aside; its assets part takes it back below
            staged[f] = os.path.join(sdir, '.split-tmp-' + f)
            os.rename(os.path.join(sdir, f), staged[f])
            os.remove(os.path.join(staged[f], 'index.md'))
        else:
            os.remove(os.path.join(sdir, f))
    moved = {}  # old folder path -> its new path
    for name, (e, t) in out.items():
        if e['dir']:
            d = os.path.join(sdir, name[:-len('/index.md')])
            if e['part'] == assets_part(e['old']):
                os.rename(staged.pop(e['old']), d)
                moved[os.path.join(sdir, e['old']) + os.sep] = d + os.sep
            else:
                os.makedirs(d)
        open(os.path.join(sdir, name), 'w', encoding='utf-8').write(t)
    assert not staged, staged
    for p, t in outside.items():
        for old, new in moved.items():  # files that lived inside a moved folder
            if p.startswith(old):
                p = new + p[len(old):]
        open(p, 'w', encoding='utf-8').write(t)
    print('written')


if __name__ == '__main__':
    main(sys.argv[1], '--write' in sys.argv)

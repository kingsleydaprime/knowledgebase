"""Find working that breaks the "formula first, one operation per line" rules of COURSE-STANDARD, and open up squeezed arithmetic.

    python3 scripts/check-working.py                    a table with one row per subject
    python3 scripts/check-working.py chemistry [...]    every fault in these folders or files, with its line
    python3 scripts/check-working.py --expand FILE ...  write the missing arithmetic lines into these files

Run from the vault root. The faults:

    last-note   the answer line carries a note (a note names the NEXT step, so the last line has none)
    no-note     a line above the answer has no note
    squeezed    more than one operation between two lines, or a note such as "work it out"
    no-formula  the block starts with numbers instead of the equation
    no-unknown  a worked example, answer or exam part with a calculation, but without "= ?"
    in-text     a sum worked inside a sentence instead of a block

It reads LaTeX with simple rules, so a few of its finds are false alarms: look before changing anything. --expand only touches a
line it can calculate, keeps the answer as it stands, and leaves a line alone when the steps don't reach that answer.
"""
import collections
import glob
import math
import multiprocessing
import os
import re
import sys

VAGUE = re.compile(r'work (it|this|them|both|everything) out|tidy|simplif|solve|calculate|evaluate|compute|\band (add|subtract|multiply|divide|take|square)', re.I)
BLOCK = re.compile(r'\\begin\{(aligned|align\*?)\}(.*?)\\end\{\1\}', re.S)
SKIP = {'node_modules', 'workspace', 'content', 'public', '.git', 'projects', 'sources', 'quartz', 'quartz-plugins', '.obsidian'}


# ------------------------------------------------------------------ reading numbers written in LaTeX
class No(Exception):
    pass


TOK = re.compile(r'''\s*(?:(?P<num>\d+(?:(?:\{,\}|\\,)\d{3})*(?:\.\d+)?|\.\d+)(?P<sci>\s*\\times\s*10\^(?:\{-?\d+\}|\d))?(?P<pc>\\%)?
 |(?P<cmd>\\(?:dfrac|tfrac|frac|sqrt|times|cdot|div|pi|sin|cos|tan|ln|log|left|right|circ|lbrack|rbrack|exp|quad|Big[lr]?|big[lr]?))|(?P<sp>\\[,;:! ])|(?P<c>[-+(){}^_=/\[\]e]))''', re.X)


def lex(t):
    out, i = [], 0
    t = t.rstrip().replace('°', r'^\circ')
    while i < len(t):
        m = TOK.match(t, i)
        if not m or m.end() == i:
            raise No(t[i:i + 12])
        i = m.end()
        if m['num']:
            v = float(re.sub(r'\{,\}|\\,', '', m['num']))
            if m['sci']:
                v *= 10.0 ** int(re.search(r'10\^\{?(-?\d+)', m['sci'])[1])
            out.append(('n', v, m[0].strip(), bool(m['pc'])))
        elif m['cmd'] and m['cmd'] not in (r'\left', r'\right', r'\quad') and 'ig' not in m['cmd']:
            out.append((m['cmd'],))
        elif m['c']:
            out.append((m['c'],))
    return out


class P:
    def __init__(self, t):
        self.t, self.i = lex(t), 0

    def pk(self):
        return self.t[self.i][0] if self.i < len(self.t) else None

    def eat(self, k=None):
        x = self.t[self.i] if self.i < len(self.t) else (None,)
        if k and x[0] != k:
            raise No(k)
        self.i += 1
        return x

    def add(self):
        xs = []
        s = 1
        if self.pk() in '+-' if self.pk() else False:
            s = -1 if self.eat()[0] == '-' else 1
        xs.append((s, self.mul()))
        while self.pk() in ('+', '-'):
            s = -1 if self.eat()[0] == '-' else 1
            xs.append((s, self.mul()))
        return xs[0][1] if len(xs) == 1 and xs[0][0] == 1 else ('add', xs)

    def mul(self):
        xs = [self.pw()]
        while self.pk() and self.pk() not in ('+', '-', ')', '}', '=', r'\rbrack', ']'):
            if self.pk() in (r'\times', r'\cdot'):
                self.eat()
                if self.pk() == '-':
                    raise No('minus')
            elif self.pk() == '/':
                self.eat()
                xs = [('frac', xs[0] if len(xs) == 1 else ('mul', xs), self.pw())]
                continue
            elif self.pk() == r'\div':
                raise No('div')
            xs.append(self.pw())
        return xs[0] if len(xs) == 1 else ('mul', xs)

    def grp(self):
        if self.pk() == '{':
            self.eat()
            a = self.add()
            self.eat('}')
            return a
        x = self.eat()
        if x[0] != 'n':
            raise No('grp')
        if re.fullmatch(r'\d+', x[2]) and len(x[2]) > 1:     # \frac12 is one over two
            self.i -= 1
            self.t[self.i] = ('n', float(x[2][1:]), x[2][1:], False)
            return ('n', float(x[2][0]), x[2][0], False)
        return x

    def pw(self):
        a = self.atom()
        if self.pk() == '^':
            self.eat()
            if self.pk() == '{' and self.i + 1 < len(self.t) and self.t[self.i + 1][0] == r'\circ' or self.pk() == r'\circ':
                br = self.pk() == '{'
                self.eat(), self.eat() if br else None
                if br:
                    self.eat('}')
                if a[0] != 'n':
                    raise No('deg')
                return ('deg', a[1], a[2] + r'^\circ')
            return ('pow', a, self.grp())
        return a

    def atom(self):
        k = self.pk()
        if k == 'n':
            return self.eat()
        if k == '(' or k == r'\lbrack':
            self.eat()
            a = self.add()
            self.eat(')' if k == '(' else r'\rbrack')
            return a if a[0] == 'n' else ('par', a)
        if k and k.endswith('frac'):
            self.eat()
            a = self.grp()
            return ('frac', a, self.grp())
        if k == r'\sqrt':
            self.eat()
            if self.pk() == '[':
                raise No('root')
            return ('sqrt', self.grp())
        if k == r'\pi':
            self.eat()
            return ('n', math.pi, r'\pi', False)
        if k == 'e':
            self.eat()
            if self.pk() != '^':
                raise No('e')
            return ('n', math.e, 'e', False)
        if k in (r'\sin', r'\cos', r'\tan', r'\ln', r'\log', r'\exp'):
            self.eat()
            if self.pk() == '_':
                self.eat(), self.grp()
                k = r'\log_{10}'
            if self.pk() == '^' and self.i + 1 < len(self.t) and self.t[self.i + 1][0] == 'n':        # cos²x
                self.eat()
                m = self.t[self.i]
                self.i += 1
                if len(m[2]) > 1:
                    raise No('power')
                return ('pow', ('par', ('fn', k, self.pw())), m)
            if self.pk() == '^':
                self.eat(), self.eat('{'), self.eat('-'), self.eat(), self.eat('}')
                k += '^{-1}'
            return ('fn', k, self.pw())
        raise No(str(k))


def read(t):
    p = P(t)
    a = p.add()
    if p.pk():
        raise No(p.pk())
    return a


UNIT = r'(?:\\[ ,;]|~|\s)*(?:\^\\circ(?:\\text\{C\})?|\\text\{[^{}]*\})?(?:\\[ ,;]|\s)*$'


def bare(r):
    """Take \\mathbf, a unit at the end and a final full stop away."""
    r = r.strip()
    m = re.fullmatch(r'\\mathbf\{(.*)\}[.,]?', r, re.S)
    r = m[1] if m else r
    r = re.sub(r'\\mathbf\{((?:[^{}]|\{[^{}]*\})*)\}', r'\1', r)
    return re.sub(r'\\text\{[^{}]*\}(\^\{?-?\d\}?)?[.,]?$', '', re.sub(r'(\\[ ,;]|\s)+$', '', r)).strip().rstrip('.,').rstrip('\\').strip()


def ops(a):
    k = a[0]
    if k in ('n', 'deg'):
        return 0
    if k == 'par':
        return ops(a[1])
    if k == 'add':
        return len(a[1]) - 1 + sum(ops(x) for _, x in a[1])
    if k == 'mul':
        return len(a[1]) - 1 + sum(ops(x) for x in a[1])
    if k in ('frac', 'pow'):
        return 1 + ops(a[1]) + ops(a[2])
    return 1 + ops(a[-1])


def single(a, note):
    """One operation, though it takes away more than one sign: a sum of plain numbers, a sum of fractions, or cancelling."""
    if 'cancel' in (note or ''):
        return True
    if a[0] == 'frac' and not ops(a[2]):
        a = a[1]
        return a[0] == 'add' and all(not ops(x) for _, x in a[1])
    return a[0] == 'add' and all(not ops(x) or x[0] == 'frac' and ops(x) == 1 for _, x in a[1])


# ------------------------------------------------------------------ doing one operation
def show(v, sf):
    if v == 0:
        return '0'
    for n in range(1, max(sf, 6) + 1):
        if abs(float(f'%.{n}g' % v) - v) <= 1e-11 * abs(v):
            break
    else:
        n = sf
    r = float(f'%.{n}g' % v)
    e = math.floor(math.log10(abs(r)))
    if e >= 5 and not (n <= 8 and r == int(r) and e < 7) or e < -3:
        m = f'%.{max(n - 1, 0)}f' % (r / 10.0 ** e)
        return f'{m} \\times 10^{{{e}}}' if e > 9 or e < 0 else f'{m} \\times 10^{e}'
    s = f'%.{max(n - 1 - e, 0)}f' % r
    if abs(r) >= 1000:
        w, _, d = s.lstrip('-').partition('.')
        w = re.sub(r'(?<=\d)(?=(\d{3})+$)', r'\\,', w) if len(w) > 4 else w
        s = ('-' if r < 0 else '') + w + ('.' + d if d else '')
    return s


def num(v, sf, pc=False):
    t = show(v, sf)
    return ('n', float(re.sub(r'\\,', '', t.split(' ')[0])) * (10.0 ** int(re.search(r'10\^\{?(-?\d+)', t)[1]) if '10^' in t else 1), t + (r'\%' if pc else ''), pc)


def res(v, sf, *parts):
    """The result of an operation; it stays an angle, or a percentage, when a part of it was one."""
    if any(x[0] == 'deg' for x in parts):
        n = num(v, sf)
        return ('deg', n[1], n[2] + r'^\circ')
    return num(v, sf, any(x[3] for x in parts if x[0] == 'n'))


def tex(a, up=''):
    k = a[0]
    if k in ('n', 'deg'):
        return f'({a[2]})' if k == 'n' and a[1] < 0 and up else f'({a[2]})' if k == 'n' and up == 'pow' and ('times' in a[2]) else a[2]
    if k == 'par':
        i = tex(a[1])
        tall = 'frac' in i
        return (r'\left(' if tall else '(') + i + (r'\right)' if tall else ')')
    if k == 'add':
        o = ''
        for i, (s, x) in enumerate(a[1]):
            o += ('-' if s < 0 else '') if i == 0 else (' - ' if s < 0 else ' + ')
            o += tex(x, 'add' if i or s < 0 else '')
        return o
    if k == 'mul':
        o = tex(a[1][0], 'mul')
        for p, x in zip(a[1], a[1][1:]):
            tight = x[0] in ('par', 'fn', 'sqrt') or x[0] == 'n' and x[2] in (r'\pi', 'e') or x[0] == 'pow' and x[1][0] == 'n' and x[1][2] in (r'\pi', 'e')
            o += (' ' if tight else r' \times ') + tex(x, 'mul')
        return o
    if k == 'frac':
        return r'\frac{%s}{%s}' % (tex(a[1]), tex(a[2]))
    if k == 'pow':
        return '%s^{%s}' % (tex(a[1], 'pow'), tex(a[2]))
    if k == 'sqrt':
        return r'\sqrt{%s}' % tex(a[1])
    x = tex(a[2])
    return a[1] + (x if x.startswith(('(', r'\left(')) else ' ' + x if a[2][0] == 'deg' else (r'\left(%s\right)' if 'frac' in x else '(%s)') % x)


PLAIN = re.compile(r'-?\d+(\.\d+)?')


def say(x):
    t = x[2].replace(r'^\circ', '°').replace(r'\pi', 'π').replace(r'\,', ' ').replace('{,}', ',').replace(r'\%', '%')
    return t if re.fullmatch(r"-?[\d ,.π°%e]+", t) else None


FN = {r'\sin': math.sin, r'\cos': math.cos, r'\tan': math.tan}


def step(a, sf, many, where=''):
    """Do the first operation that is ready. Gives (new tree, the words for the note)."""
    k = a[0]
    leaf = lambda x: x[0] in ('n', 'deg')  # noqa: E731
    if leaf(a):
        return None
    if k == 'par':
        r = step(a[1], sf, many, where or ' in the bracket')
        return (r[0] if r[0][0] == 'n' else ('par', r[0]), r[1]) if r else (a[1], None)
    if k in ('add', 'mul'):
        xs = a[1]
        for i, x in enumerate(xs):
            y = x[1] if k == 'add' else x
            if not leaf(y):
                r = step(y, sf, many, where)
                xs = xs[:i] + [(x[0], r[0]) if k == 'add' else r[0]] + xs[i + 1:]
                return (k, xs), r[1]
        if k == 'add':
            if len(xs) == 1:
                return res(xs[0][0] * xs[0][1][1], sf, xs[0][1]), None
            (s, x), (r, y) = xs[:2]
            v = res(s * x[1] + r * y[1], sf, x, y)
            w = 'add' if r > 0 else 'subtract'
            if len(xs) > 2:
                w = f'add {say(y)}' if r > 0 and say(y) else f'subtract {say(y)}' if say(y) else w + ' the first two'
            rest = [(1, v)] + xs[2:]
        else:
            x, y = xs[:2]
            v = res(x[1] * y[1], sf, x, y)
            w = 'multiply'
            if len(xs) > 2 or many:
                w = f'multiply {say(x)} by {say(y)}' if say(x) and say(y) else 'multiply the first two numbers' if len(xs) > 2 else w
            rest = [v] + xs[2:]
        return (v if len(rest) == 1 else (k, rest)), w + (where if 'by' not in w else '')
    if k == 'frac':
        fac = [x[1] if x[0] == 'mul' else [x] for x in a[1:]]
        for q in (r'\pi',):
            at = [[i for i, y in enumerate(f) if y[0] == 'n' and y[2] == q] for f in fac]
            if at[0] and at[1]:
                rest = [f[:i[0]] + f[i[0] + 1:] or [('n', 1.0, '1', False)] for f, i in zip(fac, at)]
                return ('frac', *[r[0] if len(r) == 1 else ('mul', r) for r in rest]), 'cancel π'
        for i, w in ((1, ' on top'), (2, ' below')):
            if not leaf(a[i]):
                r = step(a[i], sf, many, w)
                return (('frac', r[0], a[2]) if i == 1 else ('frac', a[1], r[0])), r[1]
        if a[2][1] == 0:
            raise No('zero')
        x, y = say(a[1]), say(a[2])
        return res(a[1][1] / a[2][1], sf, a[1]), f'divide {x} by {y}' if many and x and y else 'divide'
    if k == 'pow':
        for i in (2, 1):
            if not leaf(a[i]):
                r = step(a[i], sf, many, ' in the power' if i == 2 else where)
                return (('pow', a[1], r[0]) if i == 2 else ('pow', r[0], a[2])), r[1]
        b = say(a[1])
        w = {2: f'square {b}' if b else 'square', 3: f'cube {b}' if b else 'cube'}.get(a[2][1], 'work out the power')
        return num(a[1][1] ** a[2][1], sf), w
    if k == 'sqrt':
        if not leaf(a[1]):
            r = step(a[1], sf, many, ' under the root')
            return ('sqrt', r[0]), r[1]
        return num(math.sqrt(a[1][1]), sf), 'take the square root'
    if not leaf(a[2]):
        if a[2][0] == 'par' and ops(a[2]) == 0:
            return ('fn', a[1], num(a[2][1][1][0][0] * a[2][1][1][0][1][1], sf)), None
        r = step(a[2], sf, many, ' in the bracket')
        return ('fn', a[1], r[0]), r[1]
    x, f = a[2], a[1]
    inv = f.endswith('{-1}')
    g = f.replace('^{-1}', '')
    if inv:
        v = math.degrees({r'\sin': math.asin, r'\cos': math.acos, r'\tan': math.atan}[g](x[1]))
        t = num(v, sf)
        return ('deg', t[1], t[2] + r'^\circ'), 'find the angle'
    if g in FN:
        v = FN[g](math.radians(x[1]) if x[0] == 'deg' else x[1])
        return num(v, sf), f'find {g[1:]} {say(x)}' if say(x) else f'find the {g[1:]}'
    v = {r'\ln': math.log, r'\log': math.log10, r'\log_{10}': math.log10, r'\exp': math.exp}[g](x[1])
    return num(v, sf), 'take the log' if 'log' in g else 'take ln' if g == r'\ln' else 'work out the power'


def chain(src, ans):
    """The lines between a sum and its answer: ([(words that go on the line above, line)], last words), or None."""
    want = read(ans)
    if want[0] == 'add' and len(want[1]) == 1:
        want = ('n', want[1][0][0] * want[1][0][1][1], ans, False)
    if want[0] not in ('n', 'deg'):
        return None
    m = re.search(r'\.(\d+)', ans)
    ten = float('1e' + (re.search(r'10\^\{?(-?\d+)', ans) or [0, '0'])[1])
    tol = .5 * 10.0 ** -(len(m[1]) if m else 0) * ten
    if not m and ten == 1:                                  # 1930 may be rounded to tens
        z = re.sub(r'\D', '', ans)
        tol = .5 * 10 ** (len(z) - len(z.rstrip('0')))
    for sf in range(4, 9):
        a, out = read(src), []
        while a[0] not in ('n', 'deg'):
            b, w = step(a, sf, ops(a) > 2)
            if w is None:
                a = b
                continue
            out.append((w, tex(b)))
            a = b
        if abs(a[1] - want[1]) <= tol * 1.02:
            return out
    return None


# ------------------------------------------------------------------ the blocks
def lines(body):
    return [x for x in re.split(r'\\\\(?:\[[^\]]*\])?[ \t]*\n', body.strip('\n')) if x.strip()]


def cut(line):
    """(left side, right side, note) of one line of working."""
    m = re.match(r'(.*?)(?:\s*&&\s*\\text\{(.*)\}[^{}&]*)?\s*$', line, re.S)  # a note may end in maths: \text{divide by } x
    l, eq, r = m[1].partition('=')
    return (l.replace('&', '').strip(), r.strip(), m[2]) if eq else (None, m[1].replace('&', '').strip(), m[2])


def tree(r):
    try:
        return read(bare(r))
    except (No, IndexError, KeyError, ValueError, TypeError):
        return None


def has_letters(t):
    """A symbol, or words, that stand for a quantity (units and functions don't count)."""
    t = re.sub(r'\\text\{\s*(m|s|g|kg|N|J|W|V|A|C|K|cm|mm|km|mol|Hz|Pa|kJ|kN|kW|rad|or|and|for|h|min|years?|days?)?\s*[²³/a-zA-Z³⁻¹ ]{0,8}\}', '', t) if '=' not in t else t
    t = re.sub(r'\\(begin|end)\{[^}]*\}|\\mathbf|\\(d|t)?frac|\\sqrt|\\times|\\cdot|\\left|\\right|\\pi|\\circ|\\(sin|cos|tan|ln|log)|\\q?quad|\\approx|\\le|\\ge', '', t)
    return bool(re.search(r'[A-Za-z]', t))


def faults(path):
    t = open(path, encoding='utf-8').read()
    out = []
    at = lambda i: t.count('\n', 0, i) + 1  # noqa: E731
    for m in BLOCK.finditer(t):
        if r'\\' not in m[2]:
            continue
        L, n = lines(m[2]), at(m.start())
        C = [cut(x) for x in L]
        if len(C) < 2 or not any(re.search(r'\d', x) for x in L):
            continue
        notes = [c[2] for c in C]
        if notes[-1]:
            out.append((n, 'last-note', notes[-1]))
        if any(x is None for x in notes[:-1]):
            out.append((n, 'no-note', L[0].strip()[:70]))
        T = [tree(c[1]) for c in C]
        for i, x in enumerate(notes[:-1]):
            if x and VAGUE.search(x):
                out.append((n + i + 1, 'squeezed', x))
            elif T[i] and T[i + 1] and ops(T[i]) - ops(T[i + 1]) > 1 and not single(T[i], x):
                out.append((n + i + 1, 'squeezed', C[i][1][:70]))
        if T[0] is not None and ops(T[0]) > 0:
            out.append((n, 'no-formula', L[0].strip()[:70]))
    for m in re.finditer(r'(?<![\\$])\$(?!\$)([^$\n]+)\$(?!\$)', t):
        p = m[1].split('=')
        if len(p) >= 3 and re.search(r'\\times|frac|[-+]|\\cdot|\\sqrt', '='.join(p[1:-1])) and sum(tree(x) is not None for x in p) >= 2 and any(tree(x) and ops(tree(x)) for x in p[1:-1] + p[:1]):
            out.append((at(m.start()), 'in-text', m[1][:70]))
    for m in re.finditer(r'(?ms)^(?:## Worked example|### \(|\d+\. <!-- q: exact).*?(?=^## |^### |^\d+\. <!-- |\Z)', t):
        if BLOCK.search(m[0]) and re.search(r'\d', BLOCK.search(m[0])[2]) and not re.search(r'=\s*(\\text\{)?\s*\?', m[0]):
            out.append((at(m.start()), 'no-unknown', m[0].split('\n')[0][:70]))
    return sorted(out)


def expand(path):
    t = open(path, encoding='utf-8').read()
    done = left = 0

    def block(m):
        nonlocal done, left
        ind = re.search(r'\n([ \t]*)$', t[:m.start()] or '\n')
        ind = ind[1] if ind else ''
        k = m[2]
        L = lines(k)
        C, out = [cut(x) for x in L], []
        change = False
        for i, x in enumerate(L):
            y = x.strip()
            if i + 1 < len(L) and C[i][2]:
                a, b = tree(C[i][1]), tree(C[i + 1][1])
                if a and b and ops(a) - ops(b) > 1 or a and b and VAGUE.search(C[i][2]) and ops(b) == 0 and ops(a):
                    s = None
                    try:
                        s = chain(bare(C[i][1]), bare(C[i + 1][1])) if ops(b) == 0 else None
                    except (No, IndexError, KeyError, ValueError, TypeError, ZeroDivisionError, OverflowError):
                        pass
                    if s:
                        if '°' in k:
                            s = [(w, z.replace(r'^\circ', '°')) for w, z in s]
                        done, change = done + 1, True
                        y = re.sub(r'&&\s*\\text\{.*\}\s*$', lambda _: r'&&\text{%s}' % s[0][0], y, flags=re.S)
                        out.append(y)
                        for (w, ln), (nx, _) in zip(s, s[1:]):
                            out.append(r'&= %s &&\text{%s}' % (ln, nx))
                        continue
                    left += 1
            out.append(y)
        if not change:
            return m[0]
        return '\\begin{%s}\n' % m[1] + ' \\\\\n'.join(ind + z for z in out) + '\n' + ind + '\\end{%s}' % m[1]
    n = BLOCK.sub(block, t)
    if n != t:
        open(path, 'w', encoding='utf-8').write(n)
    print(f'{path}: {done} opened up, {left} left for you')


def files(args):
    for a in args:
        if os.path.isdir(a):
            for d, ds, fs in os.walk(a):
                ds[:] = sorted(x for x in ds if x not in SKIP and not x.startswith('.'))
                yield from (os.path.join(d, f) for f in sorted(fs) if f.endswith('.md'))
        else:
            yield from sorted(glob.glob(a))


KINDS = ('last-note', 'no-note', 'squeezed', 'no-formula', 'no-unknown', 'in-text')


def main():
    args = sys.argv[1:]
    if args[:1] == ['--expand']:
        for f in files(args[1:]):
            expand(f)
        return
    tops = args or sorted(d for d in os.listdir('.') if os.path.isdir(d) and d not in SKIP and not d.startswith('.'))
    total = collections.Counter()
    every = {top: list(files([top])) for top in tops}
    with multiprocessing.Pool(min(4, os.cpu_count() or 1)) as pool:
        flat = [f for fs in every.values() for f in fs]
        found = dict(zip(flat, pool.map(faults, flat, chunksize=20)))
    for top in tops:
        c, bad = collections.Counter(), 0
        for f in every[top]:
            x = found[f]
            bad += bool(x)
            c.update(k for _, k, _ in x)
            if args:
                for ln, k, w in x:
                    print(f'{f}:{ln}  {k}  {w}')
        total += c
        if sum(c.values()) and not args:
            print(f'{top[:44]:<44} {bad:>4} files  ' + '  '.join(f'{k} {c[k]}' for k in KINDS if c[k]))
    print('total: ' + ', '.join(f'{k} {total[k]}' for k in KINDS))


if __name__ == '__main__':
    main()

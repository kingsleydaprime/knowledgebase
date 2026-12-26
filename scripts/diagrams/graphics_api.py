"""Check the numbers of computer-graphics/48 (graphics API programming), then draw its pictures.

    python3 scripts/diagrams/graphics_api.py

Run from the vault root. The lesson's program is read and compiled for syntax, and its corners are taken from it, but it is never
run: that needs a window. Output: computer-graphics/images/cgapi-*.svg.
"""
import math
import re

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, GRID, INK, ORANGE, RED, SAND, SKY, Pic

OUT = 'computer-graphics/images'
LESSON = 'computer-graphics/48-graphics-api-programming.md'
FLOAT = 4
SIGN = [(-.5, -.5), (.5, -.5), (0, .5)]
XS, YS = (-.9, -.3, .3, .9), (-.6, .6)
PAPER = '#e5e7eb'


def pixel(v, size):
    return (v + 1) / 2 * size


def mix(cols, ws):
    return tuple(sum(w * c[i] for w, c in zip(ws, cols)) for i in range(3))


def rgb(c):
    return '#' + ''.join(f'{round(255 * v):02x}' for v in c)


def heat(v, lo, hi):
    t = (v - lo) / (hi - lo)
    return (t, 0, 1 - t)


def turned(p, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return c * p[0] - s * p[1], s * p[0] + c * p[1]


def check():
    t = open(LESSON, encoding='utf-8').read()
    prog = re.search(r'```python\n(# sign\.py\n.*?)```', t, re.S)[1]
    compile(prog, 'sign.py', 'exec')
    env = {}
    exec(re.search(r'^CORNERS = \[.*?^\]', prog, re.S | re.M)[0], env)   # the list of numbers only
    row = env['CORNERS']
    assert len(row) == 15 and [tuple(row[i:i + 2]) for i in (0, 5, 10)] == SIGN and all(row[i + 2:i + 5] == [1, 0, 0] for i in (0, 5, 10))
    for sh in ('position', 'shade'):                                   # the shaders shown alone are the ones in the program
        s = next(x for x in re.findall(r'```glsl\n(.*?)```', t, re.S) if f'{"in vec2 position" if sh == "position" else "in vec3 shade"}' in x)
        assert s in prog, sh
    assert (pixel(.5, 600), pixel(-.5, 600)) == (450, 150)
    assert (pixel(.5, 800) - pixel(-.5, 800), pixel(.5, 600) - pixel(-.5, 600)) == (400, 300)
    assert ((2 + 3) * FLOAT, 2 * FLOAT, 3 * 5 * FLOAT) == (20, 8, 60) and 'STRIDE = 20' in prog and 'c_void_p(8)' in prog
    assert (3 * 4 * 20 + 3 * 2 * 3 * 2, 3 * 2 * 3 * 20) == (276, 360)
    assert (90 / 60, 90 / 30, 1.5 * 30) == (1.5, 3, 45)
    assert heat(40, 20, 100) == (.25, 0, .75) and mix([(1, 0, 0), (1, 1, 0)], (.5, .5)) == (1, .5, 0)
    assert pixel(.5, 1280) == 960 and 8 * FLOAT == 32 and 6 * FLOAT == 24 and (60 - 30) / (80 - 30) == .6 and 120 / 30 == 4
    for v in (r'\mathbf{450}', r'\mathbf{150}', r'\mathbf{400 \text{ pixels}}', r'\mathbf{300 \text{ pixels}}', r'\mathbf{20 \text{ bytes}}', r'\mathbf{8 \text{ bytes}}',
              r'\mathbf{60 \text{ bytes}}', r'\mathbf{276 \text{ bytes}}', r'\mathbf{360 \text{ bytes}}', r'\mathbf{1.5°}', r'\mathbf{45°}', r'\mathbf{(0.25,\ 0,\ 0.75)}'):
        assert v in t, v
    n = prog.rstrip().count('\n') + 1
    assert 85 <= n <= 100, n
    print('lesson 48: numbers agree; the program is', n, 'lines and compiles')


def window(s, x, y, w, h, name='Caution'):
    s.rect(x, y, w, h, PAPER, INK, 2)
    s.rect(x, y - 22, w, 22, '#374151', INK, 2)
    s.text(x + 10, y - 6, name, size=12.5, color='#ffffff', anchor='start')
    return lambda p: (x + pixel(p[0], w), y + h - pixel(p[1], h))


def shaded(s, P, pts, cols, n=18):
    """A triangle with its corner colours mixed across it, in small flat triangles."""
    B = lambda i, j: tuple(sum(w * p[k] for w, p in zip((i / n, j / n, 1 - (i + j) / n), pts)) for k in (0, 1))  # noqa: E731
    for i in range(n):
        for j in range(n - i):
            for tri in ([(i, j), (i + 1, j), (i, j + 1)], [(i + 1, j), (i + 1, j + 1), (i, j + 1)]):
                if tri[1][0] + tri[1][1] > n:
                    continue
                a, b = sum(q[0] for q in tri) / 3 / n, sum(q[1] for q in tri) / 3 / n
                c = rgb(mix(cols, (a, b, 1 - a - b)))
                s.poly([P(B(*q)) for q in tri], c, c, .7)


def chain():
    s = Pic(720, 150, 'From your program to the window')
    for i, (a, b, c) in enumerate((('Your program', 'Python or C++', SKY), ('Graphics API', 'OpenGL', '#fde68a'), ('Driver', 'from the card maker', PAPER), ('GPU', 'fills the pixels', '#dcfce7'), ('Window', 'what you see', '#fee2e2'))):
        x = 14 + 142 * i
        s.rect(x, 40, 122, 66, c, INK, 2), s.t(x + 61, 69, a, size=15), s.text(x + 61, 91, b, size=12.5)
        if i:
            arrow(s, x - 20, 73, x - 2, 73, INK, 2.2)
    s.t(85, 134, 'you write this', BLUE, 13), s.t(217, 134, 'you call this', BLUE, 13)
    s.save('cgapi-chain.svg', OUT)


def steps():
    s = Pic(720, 300, 'The six steps of a drawing program')
    s.t(14, 26, 'Once', GREY, 15, 'start')
    for i, n in enumerate(('1 Window', '2 Vertex buffer', '3 Layout', '4 Shaders')):
        x = 14 + 178 * i
        s.rect(x, 38, 152, 46, SKY, INK, 2), s.t(x + 76, 66, n, size=15)
        if i:
            arrow(s, x - 26, 61, x - 2, 61, INK, 2.2)
    s.rect(14, 124, 686, 92, '#fff7ed', ORANGE, 2)
    s.t(118, 146, '5 Loop, 60 times a second', ORANGE, 15, 'start')
    s.line(624, 84, 624, 104, INK, 2.2), s.line(624, 104, 100, 104, INK, 2.2), arrow(s, 100, 104, 100, 156, INK, 2.2)
    for i, n in enumerate(('clear', 'bind', 'draw', 'swap')):
        x = 34 + 168 * i
        s.rect(x, 158, 134, 40, '#ffffff', INK, 2), s.t(x + 67, 183, n, size=15)
        if i:
            arrow(s, x - 34, 178, x - 2, 178, INK, 2.2)
    s.line(605, 198, 605, 208, ORANGE, 2.2), s.line(605, 208, 130, 208, ORANGE, 2.2), arrow(s, 130, 208, 130, 200, ORANGE, 2.2)
    arrow(s, 357, 216, 357, 240, INK, 2.2)
    s.rect(281, 242, 152, 44, SAND, INK, 2), s.t(357, 269, '6 Close', size=15)
    s.save('cgapi-steps.svg', OUT)


def screen():
    s = Pic(520, 410, 'The window from -1 to 1')
    x, y, w = 90, 24, 330
    P = lambda p: (x + pixel(p[0], w), y + w - pixel(p[1], w))  # noqa: E731
    s.rect(x, y, w, w, '#f8fafc', INK, 2)
    for v in (-.5, 0, .5):
        s.line(*P((v, -1)), *P((v, 1)), GRID if v else GREY, 1.2), s.line(*P((-1, v)), *P((1, v)), GRID if v else GREY, 1.2)
    s.poly([P(p) for p in SIGN], '#ef4444', RED, 2, .85)
    s.circle(*P((0, 0)), 4.5, INK), s.t(*(a + b for a, b in zip(P((0, 0)), (9, -8))), '(0, 0)', INK, 14, 'start')
    s.circle(*P((.5, -.5)), 6, INK), s.t(P((.5, -.5))[0] + 6, P((.5, -.5))[1] + 24, '(0.5, −0.5)', INK, 14)
    for v in (-1, -.5, 0, .5, 1):
        l = f'{v:g}'.replace('-', '−')
        s.text(P((v, 0))[0], y + w + 19, l, size=13), s.text(x - 9, P((0, v))[1] + 5, l, size=13, anchor='end')
    s.t(x + w / 2, y + w + 42, 'x', GREY, 14), s.t(x - 48, y + w / 2 + 5, 'y', GREY, 14)
    s.save('cgapi-screen.svg', OUT)


def stretch():
    s = Pic(640, 300, 'A window that is not square stretches the sign')
    for x, w, W, side in ((30, 210, 600, 300), (310, 280, 800, 400)):
        P = window(s, x, 40, w, 210)
        s.poly([P(p) for p in SIGN], '#ef4444', RED, 2)
        s.t(x + w / 2, 226, f'{side} px', INK, 14), s.t(x + w / 2, 276, f'window {W} by 600: sign {side} by 300', INK, 13.5)
    s.save('cgapi-stretch.svg', OUT)


def buffer():
    s = Pic(740, 190, 'The vertex buffer of the sign')
    vals = [v for p in SIGN for v in (*p, 1, 0, 0)]
    k = 47
    for i, v in enumerate(vals):
        x = 16 + k * i
        s.rect(x, 62, k, 42, SKY if i % 5 < 2 else '#fee2e2', INK, 1.6)
        s.t(x + k / 2, 88, f'{v:g}'.replace('-', '−'), size=14)
        s.text(x + k / 2, 120, 'x y red green blue'.split()[i % 5], size=12, color=GREY)
        if i % 5 == 0:
            s.line(x, 52, x, 106, INK, 3), s.text(x + 2, 136, f'byte {i * FLOAT}', size=12, anchor='start')
    a, b = 16, 16 + 5 * k
    s.line(a, 38, b, 38, ORANGE, 2.4), arrow(s, b - 20, 38, b - 1, 38, ORANGE, 2.4), arrow(s, a + 20, 38, a + 1, 38, ORANGE, 2.4)
    s.t((a + b) / 2, 28, 'stride 20 bytes', ORANGE, 14)
    c = a + 2 * k
    s.line(a, 154, c, 154, GREEN, 2.4), arrow(s, c - 20, 154, c - 1, 154, GREEN, 2.4)
    s.t(c + 8, 159, 'offset of the colour: 8 bytes', GREEN, 14, 'start')
    s.save('cgapi-buffer.svg', OUT)


def sign():
    s = Pic(340, 330, 'What sign.py should show')
    P = window(s, 40, 44, 260, 260)
    s.poly([P(p) for p in SIGN], '#ff0000', '#ff0000', 1)
    s.save('cgapi-sign.svg', OUT)
    s = Pic(440, 330, 'The sign with a yellow tip')
    P = window(s, 40, 44, 260, 260)
    shaded(s, P, SIGN, [(1, 0, 0), (1, 0, 0), (1, 1, 0)])
    s.circle(*P((-.25, 0)), 5, INK), s.line(*P((.25, 0)), 318, 150, INK, 1.6), s.circle(*P((.25, 0)), 5, INK)
    s.t(322, 148, 'half-way:', INK, 14, 'start'), s.t(322, 168, '(1, 0.5, 0)', INK, 14, 'start')
    s.save('cgapi-blend.svg', OUT)


def flag():
    s = Pic(600, 350, 'The flag as three strips')
    X = lambda v: 300 + v * 250  # noqa: E731
    Y = lambda v: 170 - v * 200  # noqa: E731
    for i in range(3):
        a, b = XS[i], XS[i + 1]
        s.rect(X(a), Y(.6), X(b) - X(a), Y(-.6) - Y(.6), '#008751' if i != 1 else '#ffffff', INK, 2)
        s.line(X(a), Y(-.6), X(b), Y(.6), ORANGE, 2, '7 4')
        for j, (x, y) in enumerate(((a, -.6), (b, -.6), (b, .6), (a, .6))):
            d = 13 if x == a else -13
            c = '#008751' if i != 1 else '#ffffff'
            s.circle(X(x) + d, Y(y) + (18 if y < 0 else -18), 12, c, INK)
            s.text(X(x) + d, Y(y) + (23 if y < 0 else -13), 4 * i + j, size=12.5, color='#ffffff' if i != 1 else INK, weight='700')
    for v in XS:
        s.text(X(v), 334, f'{v:g}'.replace('-', '−'), size=13)
    s.t(X(-.9) - 10, Y(.6) + 5, '0.6', INK, 13, 'end'), s.t(X(-.9) - 10, Y(-.6) + 5, '−0.6', INK, 13, 'end')
    s.save('cgapi-flag.svg', OUT)


def turn():
    s = Pic(700, 270, 'The sign after one second')
    for i, (deg, a, b) in enumerate(((90, 'worked from time', 'both laptops'), (90, '1.5° in each frame', 'new laptop, 60 frames'), (45, '1.5° in each frame', 'old laptop, 30 frames'))):
        x = 20 + 228 * i
        P = lambda p, x=x: (x + pixel(p[0], 200), 214 - pixel(p[1], 200))  # noqa: E731
        s.rect(x, 14, 200, 200, PAPER, INK, 2)
        s.poly([P(p) for p in SIGN], 'none', GREY, 1.6)
        s.poly([P(turned(p, deg)) for p in SIGN], '#ef4444', RED, 2, .85)
        s.t(x + 100, 34, f'{deg}°', INK if deg == 90 else RED, 17)
        s.t(x + 100, 236, a, size=14), s.text(x + 100, 256, b, size=13, color=GREY)
    s.save('cgapi-turn.svg', OUT)


def stress():
    s = Pic(560, 320, 'A triangle coloured by its stress')
    pts, v = [(60, 250), (400, 250), (170, 50)], (20, 100, 40)
    shaded(s, lambda p: p, pts, [heat(x, 20, 100) for x in v])
    s.poly(pts, 'none', INK, 2)
    for p, x, d, a in zip(pts, v, ((0, 24), (0, 24), (0, -14)), ('middle',) * 3):
        s.circle(*p, 5, INK), s.t(p[0] + d[0], p[1] + d[1], f'{x} MPa', INK, 15, a)
    for i in range(40):
        c = rgb(heat(100 - 2 * i, 20, 100))
        s.rect(460, 50 + 5 * i, 28, 5.4, c)
    s.rect(460, 50, 28, 200, 'none', INK, 1.6)
    for x in (20, 40, 60, 80, 100):
        y = 250 - (x - 20) / 80 * 200
        s.line(488, y, 494, y, INK, 1.5), s.text(500, y + 5, x, size=13, anchor='start')
    s.t(474, 276, 'MPa', GREY, 13)
    s.save('cgapi-stress.svg', OUT)


if __name__ == '__main__':
    check()
    for f in (chain, steps, screen, stretch, buffer, sign, flag, turn, stress):
        f()

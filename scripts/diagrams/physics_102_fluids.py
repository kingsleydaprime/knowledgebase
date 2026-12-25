"""The fluids pictures for physics_102.py: pressure, buoyancy, Bernoulli, surface tension and viscosity. Run physics_102.py."""
import math
import random

import society_kit as K
from physics_102 import (BLUE, GREEN, GREY, HOT, IMG, INK, METAL, ORANGE, PURPLE, RED, SAND, SKY, WATER, WOOD, Plot, S, arrow, at, cos, near, out, pi, rad, rows, sin,  # noqa: F401
                         sqrt, tick)

STEEL, HG, OIL = '#94a3b8', '#9ca3af', '#fde68a'


def tank(s, x, y, w, h, f, c=WATER):
    """An open tank, filled to the fraction f. Gives back the height of the surface."""
    q = y + h * (1 - f)
    s.rect(x, q, w, h * f, c, 'none'), s.line(x, q, x + w, q, BLUE, 2), s.rope((x, y), (x, y + h), (x + w, y + h), (x + w, y), w=3.4)
    return q


def tube(s, pts, w=20, c=WATER):
    """A pipe of width w along the points."""
    d = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    s.add(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 5}" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>')


def utube(s, x, y, w, h, l, r, c, t=16):
    """A U-tube: the liquid stands l above the bend on the left and r on the right."""
    b = y + h
    for q, u in ((t + 5, INK), (t, '#ffffff')):
        s.add(f'<path d="M {x} {y} L {x} {b} Q {x} {b + 34} {x + w / 2} {b + 34} Q {x + w} {b + 34} {x + w} {b} L {x + w} {y}" fill="none" stroke="{u}" stroke-width="{q}"/>')
    s.add(f'<path d="M {x} {b - l} L {x} {b} Q {x} {b + 34} {x + w / 2} {b + 34} Q {x + w} {b + 34} {x + w} {b} L {x + w} {b - r}" fill="none" stroke="{c}" stroke-width="{t}"/>')


def pipe(s, x, y, L, h1, h2, a=.38, b=.62, back=False, c=WATER):
    """A level pipe around the line y that goes from height h1 to h2 between the shares a and b of its length; with back it widens again."""
    top = [(x, y - h1 / 2), (x + a * L, y - h1 / 2), (x + b * L, y - h2 / 2)] + ([])
    top += [(x + (b + .14) * L, y - h2 / 2), (x + (b + .14 + b - a) * L, y - h1 / 2), (x + 1.2 * L, y - h1 / 2)] if back else [(x + L, y - h2 / 2)]
    bot = [(p, 2 * y - q) for p, q in top]
    s.poly(top + bot[::-1], c, 'none'), s.rope(*top, w=3), s.rope(*bot, w=3)


def stone(s, x, y, k=1.0, c='#a8a29e'):
    s.poly([(x + k * a, y + k * b) for a, b in ((-30, 4), (-20, -18), (4, -24), (26, -14), (32, 8), (14, 24), (-14, 22))], c)


def balance(s, x, y, L, t):
    """A spring balance that hangs from y and reads t."""
    s.line(x - 26, y, x + 26, y, INK, 4), s.rect(x - 15, y + 12, 30, 62, '#ffffff', INK, 1.8), s.line(x, y, x, y + 12, INK, 2), s.line(x, y + 74, x, y + 74 + L, INK, 2), s.t(x + 24, y + 48, t, RED, 15, 'start')


# ------------------------------------------------------------------ 09 pressure
def pressure():
    s = S(420, 270, 'A bottle under water')
    q = tank(s, 40, 20, 300, 220, .85)
    s.rect(150, 90, 80, 110, '#ecfdf5', GREEN, 2.4), s.rect(176, 72, 28, 18, '#ecfdf5', GREEN, 2.4), s.t(190, 150, 'air', GREY)
    for i in range(4):
        y = 104 + 28 * i
        n = (y - q) * .32
        arrow(s, 146 - n, y, 146, y, RED, 2.4), arrow(s, 234 + n, y, 234, y, RED, 2.4)
    for x in (165, 190, 215):
        arrow(s, x, 204 + (200 - q) * .16, x, 203, RED, 2.4)
    out(s, 'pre-bottle')
    s = S(480, 230, 'The same force, two areas')
    for x, w in ((110, 130), (330, 22)):
        s.rect(x - 45, 60, 90, 56, WOOD, INK, 2), s.rect(x - w / 2, 116, w, 30, METAL, INK, 2), s.ground(x - 90, x + 90, 146), s.arr(x, 14, -90, 40, None, RED), s.t(x + 14, 32, 'F', RED, 15, 'start')
    s.t(110, 190, 'big area: low pressure', BLUE), s.t(330, 190, 'small area: high pressure', RED), out(s, 'pre-area')
    rows('pre-ex1', 'Who presses harder?', [('one heel', 6e6, RED, '6,000,000 Pa'), ("an elephant's foot", 1e5, GREEN, '100,000 Pa')], W=700)
    s = S(420, 260, 'A column of liquid')
    q = tank(s, 40, 20, 280, 200, .85)
    s.rect(150, q, 60, 220 - q - 2, '#7dd3fc', BLUE, 1.8)
    s.dim(228, q, 228, 218, 'h', -8), s.t(180, 238, 'area A'), s.arr(180, 110, -90, 60, None, RED), s.t(180, 100, 'mg', RED), out(s, 'pre-column')
    s = S(560, 250, 'Joined vessels')
    lv = 70
    s.rect(40, 180, 470, 26, WATER), s.rect(50, lv, 90, 112, WATER), s.rect(200, lv, 16, 112, WATER), s.poly([(270, 182), (330, 182), (370, lv), (240, lv)], WATER, 'none'), s.poly([(420, 182), (438, 182), (490, lv), (472, lv)], WATER, 'none')
    s.rope((50, 30), (50, 180), (40, 180), (40, 206), (510, 206), (510, 180), (438, 180), (508, 30), w=3), s.rope((140, 30), (140, 180), (200, 180), (200, 30), w=3), s.rope((216, 30), (216, 180), (270, 180), (226, 30), w=3), s.rope((384, 30), (330, 180), (420, 180), (490, 30), w=3)
    s.line(20, lv, 530, lv, BLUE, 1.8, '7 5'), s.t(280, 232, 'one level'), out(s, 'pre-vessels')
    s = S(460, 260, 'Gauge and absolute pressure')
    s.rect(80, 130, 90, 90, SKY, INK, 2), s.rect(80, 50, 90, 80, '#60a5fa', INK, 2), s.t(125, 180, 'air: p₀'), s.t(125, 95, 'ρgh', '#ffffff', 16), s.dim(190, 50, 190, 130, 'gauge pressure', -10, BLUE), s.dim(66, 50, 66, 220, 'absolute', 8, RED), out(s, 'pre-gauge')
    s = S(460, 250, 'A tank of water')
    q = tank(s, 40, 20, 200, 190, .9)
    s.dim(258, q, 258, 210, '5.0 m', -10), s.circle(140, 200, 6, RED), s.t(340, 170, 'gauge: 49,000 Pa', BLUE, 15, 'start'), s.t(340, 198, 'absolute: 150,000 Pa', RED, 15, 'start'), out(s, 'pre-ex2')
    s = S(480, 260, 'Oil on water')
    tank(s, 40, 20, 200, 210, .92), s.rect(42, 37, 196, 77, OIL, 'none'), s.line(42, 114, 238, 114, INK, 1.4), s.t(140, 80, 'oil'), s.t(140, 176, 'water'), s.dim(258, 37, 258, 114, '2.0 m', -10), s.dim(258, 114, 258, 230, '3.0 m', -10), s.t(330, 80, '15,680 Pa', ORANGE, 15, 'start'), s.t(330, 176, '+ 29,400 Pa', BLUE, 15, 'start'), s.t(330, 226, '= 45,080 Pa', RED, 16, 'start'), out(s, 'pre-ex3')
    s = S(620, 300, 'Manometer and barometer')
    utube(s, 100, 30, 80, 170, 40, 120, BLUE), s.t(100, 20, 'gas'), s.t(180, 20, 'air'), s.line(100, 160, 220, 160, GREY, 1.2, '5 4'), s.dim(212, 80, 212, 160, 'h', -8), s.t(140, 270, 'manometer')
    s.rect(390, 200, 150, 40, HG), s.rope((390, 180), (390, 240), (540, 240), (540, 180), w=3), s.rect(455, 24, 20, 200, '#ffffff', INK, 2.2), s.rect(457, 62, 16, 162, HG), s.t(484, 44, 'vacuum', GREY, 13, 'start'), s.dim(500, 62, 500, 200, '76 cm', -8)
    for x in (415, 525):
        s.arr(x, 160, -90, 34, None, RED)
    s.t(415, 152, 'air', RED, 13), s.t(465, 270, 'barometer'), out(s, 'pre-tubes')
    s = S(400, 280, 'A mercury manometer')
    utube(s, 100, 30, 90, 170, 40, 130, HG), s.t(100, 20, 'cooking gas', ORANGE), s.t(190, 20, 'air'), s.line(100, 160, 236, 160, GREY, 1.2, '5 4'), s.dim(226, 70, 226, 160, '15 cm of mercury', -10), s.t(240, 200, '20,000 Pa', RED, 17, 'start'), out(s, 'pre-ex4')
    for n, a, b, d in (('pre-pascal', 'F₁', 'F₂', None), ('pre-ex5', '500 N', '15,000 N', 1)):
        s = S(560, 280, 'A hydraulic lift')
        s.poly([(90, 110), (120, 110), (120, 200), (290, 200), (290, 130), (450, 130), (450, 240), (90, 240)], OIL, 'none'), s.rope((90, 60), (90, 240), (450, 240), (450, 80), w=3), s.rope((120, 60), (120, 200), (290, 200), (290, 80), w=3), s.rect(92, 98, 26, 14, STEEL, INK), s.rect(292, 118, 156, 14, STEEL, INK), s.arr(105, 50, -90, 42, None, RED), s.t(105, 40, a, RED, 15), s.t(270, 226, 'oil: the same pressure', GREY, 13)
        if d:
            s.rect(318, 86, 104, 22, '#ef4444', INK), s.poly([(336, 86), (350, 66), (392, 66), (406, 86)], '#bfdbfe'), s.circle(340, 110, 9, '#1f2937', INK), s.circle(400, 110, 9, '#1f2937', INK), s.t(370, 54, b, RED, 15), s.t(76, 110, '30 cm', GREY, 14, 'end'), s.t(466, 110, '1 cm', GREY, 14, 'start')
        else:
            s.arr(370, 112, 90, 66, None, RED, w=6), s.t(370, 36, b, RED, 16), s.t(105, 264, 'A₁', BLUE, 15), s.t(370, 264, 'A₂', BLUE, 15)
        out(s, n)
    s = S(460, 260, 'A gate')
    s.rect(40, 40, 200, 170, WATER), s.line(40, 40, 240, 40, BLUE, 2), s.rect(240, 20, 18, 190, STEEL, INK, 2), s.line(30, 210, 420, 210, INK, 3), s.line(240, 40, 130, 210, RED, 1.6, '5 4')
    for i in range(1, 7):
        y = 40 + 170 * i / 6.3
        arrow(s, 240 - 110 * (y - 40) / 170, y, 238, y, RED, 2.4)
    s.dim(276, 40, 276, 210, '3.0 m', -10), s.t(180, 234, '29,400 Pa at the bottom', RED), s.arr(350, 150, 0, 60, None, RED, w=6), s.t(384, 136, '176,000 N', RED, 15), out(s, 'pre-ex6')


# ------------------------------------------------------------------ 10 buoyancy
def buoyancy():
    s = S(560, 270, 'A stone in air and in water')
    stone(s, 110, 90), s.arr(110, 118, -90, 70, 'W', RED), s.t(110, 40, 'in the air')
    tank(s, 280, 50, 230, 190, .88), stone(s, 395, 140), s.arr(395, 168, -90, 56, None, RED), s.t(410, 210, 'W', RED, 15, 'start'), s.arr(395, 112, 90, 34, None, BLUE), s.t(410, 100, 'U', BLUE, 15, 'start'), s.t(395, 40, 'in water'), out(s, 'buo-stone')
    s = S(460, 280, 'Pressure on a box')
    q = tank(s, 40, 20, 300, 230, .9)
    s.rect(140, 90, 100, 90, WOOD, INK, 2), s.dim(262, 90, 262, 180, 'h', -8)
    for x in (156, 190, 224):
        arrow(s, x, 64, x, 87, RED, 2.4), arrow(s, x, 238, x, 183, RED, 3)
    s.t(190, 58, 'small push down', RED, 13), s.t(190, 140, 'V = A h'), s.t(358, 226, 'bigger push up', RED, 13, 'start'), out(s, 'buo-box')
    s = S(520, 280, "Archimedes' can")
    s.rect(120, 90, 130, 150, WATER), s.rope((120, 70), (120, 240), (250, 240), (250, 100), w=3), s.rope((250, 92), (300, 112), w=3), s.rope((250, 104), (296, 122), w=3), s.line(185, 10, 185, 150, INK, 2), stone(s, 185, 170), s.arr(185, 142, 90, 40, None, BLUE), s.t(196, 126, 'U', BLUE, 15, 'start'), s.path('M 298 118 Q 330 124 334 190', BLUE, 5)
    s.rect(300, 200, 80, 40, WATER), s.rope((300, 180), (300, 240), (380, 240), (380, 180), w=3), s.t(394, 214, 'displaced water:', BLUE, 14, 'start'), s.t(394, 234, 'its weight is U', BLUE, 14, 'start'), out(s, 'buo-can')
    for n, a, b in (('buo-apparent', 'W', 'W − U'),):
        s = S(500, 290, 'Apparent weight')
        balance(s, 100, 20, 30, a), stone(s, 100, 148), tank(s, 260, 110, 170, 150, .85), balance(s, 340, 20, 90, b), stone(s, 340, 208), s.t(100, 276, 'in the air'), s.t(340, 284, 'in water'), out(s, n)
    s = S(420, 310, 'The forces on the stone')
    tank(s, 60, 90, 250, 180, .85), s.line(185, 30, 185, 160, INK, 2), stone(s, 185, 180), s.arr(170, 158, 90, 50, None, BLUE), s.t(160, 144, 'U = 29.4 N', BLUE, 15, 'end'), s.arr(185, 206, -90, 46, None, RED), s.t(200, 246, 'W = 76.4 N', RED, 15, 'start'), s.t(200, 50, 'string: 47.0 N', GREEN, 15, 'start'), out(s, 'buo-ex1')
    K.OUT = IMG
    K.chain('buo-density', 'Density from two weighings', [('1. in the air', 'W'), ('2. in water', 'W − U'), ('3. subtract', 'U'), ('4. divide', 'W ÷ U, times 1000')], h=74, W=700)
    rows('buo-ex2', 'Is it gold?', [('the ring', 10000, ORANGE, '10,000 kg/m³'), ('real gold', 19300, '#ca8a04', '19,300 kg/m³')], W=700)
    s = S(560, 260, 'Float, stay, sink')
    q = tank(s, 30, 40, 490, 180, .85)
    s.rect(80, q - 24, 80, 60, WOOD, INK, 2), s.rect(235, 116, 80, 60, '#93c5fd', INK, 2), s.rect(390, 158, 80, 60, STEEL, INK, 2)
    for x, t in ((120, 'less dense: floats'), (275, 'same: stays'), (430, 'denser: sinks')):
        s.t(x, 246, t)
    out(s, 'buo-float')
    s = S(420, 230, 'A cube of wood')
    q = tank(s, 40, 20, 300, 180, .6)
    s.rect(130, q - 48, 120, 120, WOOD, INK, 2), s.line(130, q, 250, q, BLUE, 1.6, '6 4'), s.dim(266, q, 266, q + 72, '12 cm', -8, BLUE), s.dim(266, q - 48, 266, q, '8 cm', -8), out(s, 'buo-ex3')
    s = S(520, 250, 'A lump and a bowl of steel')
    q = tank(s, 30, 30, 450, 180, .72)
    s.rect(100, 170, 60, 38, STEEL, INK, 2), s.path(f'M 270 {q - 26} Q 280 {q + 40} 350 {q + 40} Q 420 {q + 40} 430 {q - 26} L 421 {q - 26} Q 412 {q + 31} 350 {q + 31} Q 288 {q + 31} 279 {q - 26} Z', INK, 1.8, STEEL), s.path(f'M 279 {q - 24} Q 288 {q + 31} 350 {q + 31} Q 412 {q + 31} 421 {q - 24} Z', '#ffffff', .5, '#ffffff'), s.t(350, q + 12, 'air', GREY), s.t(130, 236, 'a lump sinks'), s.t(350, 236, 'the same steel floats'), out(s, 'buo-ship')
    s = S(600, 230, 'A canoe')
    s.rect(20, 110, 540, 80, WATER), s.line(20, 110, 560, 110, BLUE, 2), s.rect(120, 74, 340, 52, '#c08457', INK, 2.2), s.rect(120, 110, 340, 16, '#7dd3fc', INK, 1, opacity=.5)
    from society_kit import person
    for x in (200, 290, 380):
        person(s, x, 84, .62)
    s.rect(120, 74, 340, 52, '#c08457', INK, 2.2), s.line(120, 110, 460, 110, BLUE, 1.8, '6 4'), s.dim(478, 110, 478, 126, '9.1 cm', -8, RED), s.dim(120, 150, 460, 150, '4.0 m', 14), s.t(290, 98, '80 kg + 3 × 70 kg', '#ffffff'), out(s, 'buo-ex4')
    rows('buo-ex5', 'Two upthrusts on one stone', [('in water (1000)', 2.0, BLUE, '2.0 N'), ('in the oil (800)', 1.6, ORANGE, '1.6 N')])
    s = S(600, 280, 'Balloon and hydrometer')
    s.add(f'<ellipse cx="110" cy="90" rx="62" ry="72" fill="{HOT}" stroke="{INK}" stroke-width="2"/>'), s.line(90, 158, 98, 200, INK, 1.4), s.line(130, 158, 122, 200, INK, 1.4), s.rect(94, 200, 32, 24, WOOD, INK, 2), s.arr(190, 120, 90, 60, 'U', BLUE), s.arr(190, 140, -90, 44, 'W', RED), s.t(110, 262, 'less dense than air')
    for x, d, t, c in ((330, 60, 'thin liquid', WATER), (480, 20, 'dense liquid', '#a5b4fc')):
        q = tank(s, x - 45, 70, 90, 160, .84, c)
        y = q + d
        s.rect(x - 5, y - 90, 10, 100, '#ffffff', INK, 1.6), s.add(f'<ellipse cx="{x}" cy="{y + 24}" rx="14" ry="24" fill="#ffffff" stroke="{INK}" stroke-width="1.8"/>'), s.circle(x, y + 36, 8, '#475569'), s.t(x, 262, t)
        for i in range(8):
            s.line(x - 4, y - 84 + 11 * i, x + (4 if i % 2 else 1), y - 84 + 11 * i, INK, 1)
    out(s, 'buo-hydro')
    s = S(620, 130, 'What the air can carry')
    x = 20
    for v, t, c in ((.72, 'helium 0.72', '#a5b4fc'), (.9, 'skin 0.90', '#fca5a5'), (3.18, 'load 3.18 kg', '#86efac')):
        w = v * 115
        s.rect(x, 60, w, 40, c, INK, 1.6), s.t(x + w / 2, 85, t, size=13), setattr(s, '_', None)
        x += w
    s.rect(20, 14, 4.8 * 115, 36, WATER, INK, 1.6), s.t(20 + 2.4 * 115, 37, '4.80 kg of air pushed aside', BLUE), out(s, 'buo-ex6')


# ------------------------------------------------------------------ 11 Bernoulli
def gauge(s, x, y, t, c=RED):
    s.line(x, y, x, y - 30, INK, 4), s.circle(x, y - 48, 18, '#ffffff', INK), s.line(x, y - 48, x + 9, y - 58, c, 2.4), s.t(x, y - 76, t, c)


def bernoulli():
    s = S(460, 280, 'Two sheets of paper')
    s.path('M 150 30 Q 150 110 214 200', INK, 4), s.path('M 330 30 Q 330 110 266 200', INK, 4)
    for x in (215, 240, 265):
        s.arr(x, 20, -90, 90, None, BLUE, w=3)
    s.arr(70, 120, 0, 84, None, RED, w=5), s.arr(410, 120, 180, 84, None, RED, w=5), s.t(240, 230, 'fast air: low pressure', BLUE), s.t(66, 100, 'still air', RED), s.t(414, 100, 'still air', RED), out(s, 'ber-paper')
    s = S(620, 190, 'Streamline and turbulent')
    for x in (20, 330):
        s.rect(x, 30, 260, 100, WATER, INK, 2)
    for i in range(5):
        arrow(s, 30, 48 + 16 * i, 268, 48 + 16 * i, BLUE, 2)
    for cx, cy, r, d in ((380, 60, 18, 1), (440, 98, 22, -1), (500, 58, 20, 1), (550, 96, 18, -1), (400, 108, 12, 1)):
        p = [at(cx, cy, d * 14 * i, r * (1 - i / 34)) for i in range(28)]
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in p), BLUE, 2), arrow(s, *p[-3], *p[-1], BLUE, 2)
    s.t(150, 160, 'streamline'), s.t(460, 160, 'turbulent'), out(s, 'ber-ideal')
    s = S(600, 220, 'Continuity')
    pipe(s, 30, 90, 500, 110, 44)
    s.rect(70, 37, 40, 106, '#60a5fa', INK, 1.2, opacity=.8), s.rect(390, 69, 100, 42, '#60a5fa', INK, 1.2, opacity=.8), s.arr(116, 90, 0, 40, 'v₁', RED), s.arr(494, 90, 0, 80, 'v₂', RED), s.t(90, 176, 'A₁'), s.t(440, 176, 'A₂'), s.t(300, 204, 'the same volume in each second', GREY), out(s, 'ber-cont')
    s = S(600, 180, 'A hose')
    pipe(s, 30, 70, 460, 80, 40), s.arr(90, 70, 0, 34, None, RED), s.arr(400, 70, 0, 136, None, RED), s.t(110, 140, '2.0 cm wide: 1.5 m/s'), s.t(440, 140, '1.0 cm wide: 6.0 m/s'), out(s, 'ber-ex1')
    s = S(480, 260, 'Filling a bucket')
    s.rope((60, 40), (170, 40), (170, 70), color=STEEL, w=18), s.rect(166, 72, 9, 80, '#60a5fa'), s.arr(196, 84, -90, 50, None, RED), s.t(212, 110, '2.0 m/s', RED, 15, 'start'), s.poly([(110, 150), (230, 150), (214, 236), (126, 236)], '#e2e8f0'), s.poly([(116, 180), (224, 180), (214, 235), (126, 235)], WATER, 'none'), s.t(260, 180, '10 litres in 20 s', BLUE, 15, 'start'), s.t(260, 206, '0.50 litre each second', GREY, 14, 'start'), out(s, 'ber-ex2')
    s = S(620, 330, 'Energy at two places')
    tube(s, [(40, 240), (200, 240), (330, 130), (560, 130)], 34), s.arr(70, 240, 0, 60, 'v₁', RED), s.arr(440, 130, 0, 60, 'v₂', RED), s.line(30, 290, 580, 290, GREY, 1.6), s.dim(150, 258, 150, 290, 'h₁', -8), s.dim(400, 148, 400, 290, 'h₂', -8)
    for x, y, v in ((60, 60, (66, 18, 36)), (440, -34, (22, 18, 80))):
        q = 190 if x == 60 else 90
        for h, c in zip(v[::-1], (ORANGE, GREEN, BLUE)):
            s.rect(x, q - h, 40, h, c, '#ffffff', 1)
            q -= h
    for i, (t, c) in enumerate((('pressure', BLUE), ('speed', GREEN), ('height', ORANGE))):
        s.rect(200, 20 + 24 * i, 14, 14, c), s.t(222, 32 + 24 * i, t, c, 14, 'start')
    s.t(80, 60, 'total', GREY, 13), out(s, 'ber-energy')
    s = S(620, 290, 'Work on a plug of fluid')
    tube(s, [(40, 210), (220, 210), (360, 100), (580, 100)], 40), s.rect(130, 190, 60, 40, '#60a5fa', INK, 1.2), s.rect(440, 80, 60, 40, '#60a5fa', INK, 1.2), s.arr(54, 210, 0, 70, None, RED, w=5), s.arr(576, 100, 180, 70, None, RED, w=5), s.t(84, 176, 'p₁ pushes', RED), s.t(560, 66, 'p₂ holds back', RED), s.t(160, 215, 'V', '#ffffff'), s.t(470, 105, 'V', '#ffffff'), s.line(30, 262, 590, 262, GREY, 1.6), s.dim(250, 210, 250, 262, 'h₁', -8), s.dim(420, 122, 420, 262, 'h₂', -8), out(s, 'ber-derive')
    s = S(600, 250, 'A pipe gets narrow')
    pipe(s, 30, 150, 500, 100, 44), gauge(s, 120, 100, '150,000 Pa'), gauge(s, 440, 128, '134,000 Pa'), s.arr(80, 150, 0, 40, None, BLUE), s.t(110, 180, '2.0 m/s', BLUE), s.arr(370, 150, 0, 120, None, BLUE), s.t(440, 196, '6.0 m/s', BLUE), out(s, 'ber-ex3')
    rows('ber-ex4', 'Where the pressure goes', [('at the ground', 200000, BLUE, '200,000 Pa'), ('lost to more speed', 6000, GREEN, '6,000 Pa'), ('lost to height', 49000, ORANGE, '49,000 Pa'), ('left upstairs', 145000, BLUE, '145,000 Pa')], W=700)
    for n, a, b in (('ber-torr', 'h', 'v'), ('ber-ex5', '2.5 m', '7.0 m/s')):
        s = S(480, 290, 'A hole in a tank')
        q = tank(s, 40, 20, 160, 220, .88)
        y = 160
        s.rect(196, y - 5, 10, 10, WATER)
        pts = [(202 + 7 * i, y + .19 * i * i) for i in range(21)]
        s.path('M ' + ' L '.join(f'{u} {v:.1f}' for u, v in pts), '#60a5fa', 7), s.arr(214, y - 16, 0, 70, None, RED), s.t(292, y - 11, b, RED, 16, 'start'), s.dim(176, q, 176, y, a, 10), s.line(20, 240, 400, 240, INK, 2.4), s.t(120, q - 8, 'v ≈ 0', GREY, 13), out(s, n)
    for n, d in (('ber-venturi', None), ('ber-ex6', 1)):
        s = S(660, 270, 'A Venturi meter')
        pipe(s, 30, 170, 480, 90, 46, .28, .42, True)
        for x, h, y in ((110, 84, 126), (300, 34, 148)):
            s.rect(x - 8, 20, 16, y - 20, '#ffffff', INK, 2), s.rect(x - 6, y - h, 12, h + 4, '#60a5fa')
        s.line(118, 42, 330, 42, GREY, 1.2, '5 4'), s.line(308, 114, 330, 114, GREY, 1.2, '5 4'), s.dim(326, 42, 326, 114, '6000 Pa less' if d else 'pressure drop', -10, RED)
        s.arr(60, 170, 0, 40, None, RED), s.arr(256, 170, 0, 80, None, RED), s.t(110, 240, '2.0 m/s' if d else 'wide: slow'), s.t(300, 240, '4.0 m/s' if d else 'throat: fast'), out(s, n)
    s = S(560, 270, 'A roof in a storm')
    s.rect(130, 120, 260, 120, '#fef3c7', INK, 2.4), s.rect(120, 106, 280, 14, STEEL, INK, 2), s.rect(240, 180, 40, 60, WOOD, INK, 2)
    for y in (40, 62, 84):
        arrow(s, 60, y, 460, y, BLUE, 2.6)
    s.t(500, 66, '30 m/s', BLUE, 15), s.t(330, 200, 'still air', GREY)
    for x in (165, 215, 305, 355):
        s.arr(x, 172, 90, 46, None, RED, w=4)
    s.t(420, 150, '54,000 N up', RED, 15, 'start'), s.line(90, 240, 480, 240, INK, 2.4), out(s, 'ber-ex7')


# ------------------------------------------------------------------ 12 surface tension
def tension():
    s = S(460, 220, 'A needle on water')
    s.path('M 20 90 L 150 90 Q 200 92 208 118 A 24 24 0 0 0 252 118 Q 260 92 310 90 L 440 90 L 440 190 L 20 190 Z', BLUE, 2, WATER), s.circle(230, 104, 24, STEEL, INK), arrow(s, 208, 116, 168, 78, RED, 3), arrow(s, 252, 116, 292, 78, RED, 3), s.arr(230, 104, -90, 58, None, INK), s.t(244, 166, 'W', INK, 15, 'start'), s.t(230, 50, 'the skin pulls up on both sides', RED), out(s, 'ten-needle')
    s = S(560, 270, 'Why there is a skin')
    s.rect(20, 50, 500, 200, WATER, 'none'), s.line(20, 50, 520, 50, BLUE, 2.6)
    q = random.Random(6)
    for i in range(13):
        for j in range(5):
            s.circle(40 + 38 * i + q.uniform(-5, 5), 66 + 40 * j + q.uniform(-5, 5), 8, '#60a5fa')
    for x, y, A in ((370, 160, range(0, 360, 60)), (150, 58, (180, 210, 250, 290, 330, 360))):
        s.circle(x, y, 13, RED, INK)
        for a in A:
            arrow(s, *at(x, y, a, 15), *at(x, y, a, 42), INK, 2.2)
    s.t(370, 274, 'inside: the pulls cancel'), s.t(150, 30, 'surface: pulled in', RED), out(s, 'ten-why')
    s = S(480, 230, 'A film on a frame')
    s.rect(60, 40, 210, 130, '#e0f2fe', 'none'), s.rope((330, 40), (60, 40), (60, 170), (330, 170), w=5), s.line(270, 30, 270, 180, ORANGE, 6)
    for y in (66, 105, 144):
        s.arr(262, y, 180, 50, None, BLUE)
    s.arr(276, 105, 0, 70, None, RED, w=5), s.t(352, 110, '0.0030 N', RED, 15, 'start'), s.t(130, 110, 'film'), s.t(270, 204, '5.0 cm wide', GREY), out(s, 'ten-ex1')
    s = S(460, 200, 'The pull on a needle')
    s.rect(20, 80, 400, 90, WATER, BLUE, 1.6), s.rect(80, 104, 280, 12, STEEL, INK, 2)
    for x in range(100, 360, 40):
        arrow(s, x, 100, x, 66, RED, 2.2), arrow(s, x + 14, 120, x + 14, 76, RED, 2.2)
    s.dim(80, 136, 360, 136, '4.0 cm', 14), s.t(220, 50, 'both sides pull: 2 × 4.0 cm', RED), out(s, 'ten-ex2')
    s = S(600, 260, 'Contact angles')
    for x, c, up, t, a in ((40, WATER, 1, 'water: adhesion wins', 'small angle'), (350, HG, 0, 'mercury: cohesion wins', '140°')):
        s.rect(x, 20, 14, 190, '#e0f2fe', INK, 2)
        yy = 60 if up else 130
        s.path(f'M {x + 14} {yy} Q {x + 26 if up else x + 34} {100 if up else 92} {x + 110} {100 if up else 90} L {x + 200} {100 if up else 90} L {x + 200} 210 L {x + 14} 210 Z', INK, 2, c)
        d = (14, 46) if up else (30, -56)
        n = math.hypot(*d)
        s.line(x + 14, yy, x + 14 + d[0] / n * 66, yy + d[1] / n * 66, RED, 2.2), s.line(x + 14, yy, x + 14, yy + 60, RED, 2.2)
        ang = math.degrees(math.atan2(-d[1], d[0]))
        s.arc(x + 14, yy, 30, -90, ang, RED), s.t(x + (44 if up else 60), yy + (54 if up else 26), 'θ', RED, 16), s.t(x + 110, 236, t)
    out(s, 'ten-angle')
    s = S(640, 270, 'Tubes in water and in mercury')
    s.rect(20, 160, 330, 80, WATER), s.line(20, 160, 350, 160, BLUE, 2)
    for x, w, h in ((80, 44, 26), (180, 22, 52), (270, 11, 104)):
        s.rect(x - w / 2, 30, w, 180, '#ffffff', INK, 2), s.rect(x - w / 2 + 2, 160 - h, w - 4, 49 + h, '#7dd3fc')
    s.rect(420, 120, 180, 120, HG), s.line(420, 120, 600, 120, INK, 2)
    for x, w, h in ((465, 30, 20), (550, 13, 46)):
        s.rect(x - w / 2, 30, w, 190, '#ffffff', INK, 2), s.rect(x - w / 2 + 2, 120 + h, w - 4, 99 - h, '#6b7280')
    s.t(185, 262, 'water climbs'), s.t(510, 262, 'mercury drops'), out(s, 'ten-tubes')
    s = S(440, 300, 'The rise in a tube')
    s.rect(40, 200, 300, 70, WATER), s.line(40, 200, 340, 200, BLUE, 2), s.rect(160, 30, 60, 220, '#ffffff', INK, 2.4), s.path('M 162 70 Q 190 104 218 70 L 218 249 L 162 249 Z', BLUE, 1.6, '#7dd3fc'), s.arr(161, 72, 90, 44, None, RED), s.arr(219, 72, 90, 44, None, RED), s.t(234, 46, 'pull: γ × 2πr', RED, 15, 'start'), s.arr(190, 130, -90, 54, None, INK), s.t(190, 122, 'weight', size=13), s.dim(140, 84, 140, 200, 'h', 8), s.dim(190, 262, 220, 262, 'r', 13), out(s, 'ten-rise')
    for n, h, c, t in (('ten-ex3', 2.9, '#7dd3fc', '2.9 cm up'), ('ten-ex4', -1.1, '#6b7280', '1.1 cm down')):
        s = S(420, 280, 'A thin tube')
        y = 160 if h > 0 else 90
        s.rect(40, y, 260, 230 - y, WATER if h > 0 else HG), s.line(40, y, 300, y, INK, 2), s.rect(160, 20, 20, 190, '#ffffff', INK, 2.2), s.rect(162, y - 38 * h, 16, 209 - y + 38 * h, c), s.dim(204, *sorted((y - 38 * h, y))[:1], 204, max(y - 38 * h, y), t, -10, RED), out(s, n)
    s = S(480, 260, 'Half a drop')
    s.path('M 90 130 A 90 90 0 0 0 270 130 Z', BLUE, 2, WATER), s.add(f'<ellipse cx="180" cy="130" rx="90" ry="20" fill="#e0f2fe" stroke="{RED}" stroke-width="3"/>')
    for x in (91, 269):
        s.arr(x, 128, 90, 56, None, RED)
    for x in (140, 180, 220):
        s.arr(x, 96, -90, 36, None, INK)
    s.t(180, 88, 'Δp on πr²'), s.t(284, 92, 'γ on 2πr', RED, 15, 'start'), s.t(180, 246, 'half a drop', GREY), out(s, 'ten-drop')
    s = S(460, 240, 'A drop and a bubble')
    s.circle(80, 110, 12, '#60a5fa', INK), s.t(80, 160, '1.0 mm drop'), s.t(80, 186, '144 Pa', RED, 18), s.circle(300, 100, 78, '#f0f9ff', BLUE), s.circle(300, 100, 73, '#ffffff', BLUE), s.t(300, 106, '6.0 Pa', RED, 18), s.t(300, 210, '2.0 cm soap bubble'), out(s, 'ten-ex5')
    s = S(420, 240, 'Two surfaces')
    s.circle(120, 110, 90, '#dbeafe', BLUE), s.circle(120, 110, 80, '#ffffff', ORANGE), s.dim(120, 110, 200, 110, '5.0 cm', 14), s.t(230, 60, 'outer surface', BLUE, 14, 'start'), s.t(230, 86, 'inner surface', ORANGE, 14, 'start'), s.t(230, 150, '1.9 mJ of work', GREEN, 17, 'start'), out(s, 'ten-ex6')


# ------------------------------------------------------------------ 30 viscosity
def plate(n, F, v, d, labels=True):
    s = S(560, 230, 'A plate on a film')
    s.rect(80, 60, 300, 22, STEEL, INK, 2), s.rect(80, 82, 300, 90, OIL, 'none'), s.ground(40, 420, 172)
    for i in range(5):
        y = 90 + 18 * i
        if i < 4:
            s.arr(110, y, 0, 120 * (172 - y) / 90 + 6, None, ORANGE, w=2.2)
    s.arr(384, 71, 0, 60, None, RED, w=5), s.t(452, 76, F, RED, 16, 'start'), s.t(230, 48, v, BLUE), s.dim(396, 84, 396, 172, d, -10), out(s, n)


def viscosity():
    s = S(520, 280, 'Water and honey')
    for x, c, t in ((110, '#60a5fa', 'water'), (340, '#f59e0b', 'honey')):
        s.poly([(x - 60, 40), (x + 20, 10), (x + 36, 52), (x - 44, 82)], '#f8fafc'), s.poly([(x + 28, 31 - 14), (x + 60, 14), (x + 66, 32), (x + 36, 45)], '#f8fafc'), s.t(x + 20, 266, t)
    s.path('M 172 26 Q 196 40 198 220', '#60a5fa', 14), s.add('<ellipse cx="190" cy="228" rx="74" ry="10" fill="#60a5fa"/>')
    s.path('M 402 26 Q 416 36 416 90', '#f59e0b', 9), s.circle(416, 96, 10, '#f59e0b'), s.line(60, 238, 480, 238, INK, 2.2), out(s, 'vis-honey')
    s = S(520, 240, 'Layers')
    s.rect(80, 40, 320, 18, STEEL, INK, 2), s.ground(40, 440, 202)
    for i in range(8):
        y = 58 + 18 * i
        s.rect(80 + 44 * (1 - i / 7.5), y, 300, 18, ('#fde68a', '#fef3c7')[i % 2], GREY, 1), s.arr(130 + 44 * (1 - i / 7.5), y + 9, 0, 140 * (1 - (i + .4) / 8) + 6, None, ORANGE, w=2.2)
    s.arr(404, 49, 0, 50, None, RED, w=5), s.t(462, 54, 'v', RED, 17, 'start'), s.t(452, 198, 'still', GREY, 14, 'start'), out(s, 'vis-layers')
    plate('vis-newton', 'F', 'area A, speed v', 'd'), plate('vis-ex1', '5.0 N', '0.10 m² at 0.20 m/s', '2.0 mm'), plate('vis-ex2', '2.0 N', '0.050 m² at 0.30 m/s', '1.5 mm')
    s = S(640, 240, 'Viscosity and temperature')
    for x, f, c, t in ((50, lambda u: 4.6 * math.exp(-u / 2) + .3, BLUE, 'a liquid'), (370, lambda u: 1.4 * sqrt(1 + u), ORANGE, 'a gas')):
        p = Plot(s, (x, 30, 200, 150), (0, 5), (0, 5), (), (), 'T')
        p.curve(f, 0, 4.8, c, 3.2), s.t(x, 20, 'η', size=16), s.t(x + 100, 212, t, c)
    out(s, 'vis-heat')
    s = S(620, 310, 'A falling ball')
    s.rect(30, 20, 180, 260, '#fef3c7', INK, 2.4), s.ball(120, 140, 26, None, STEEL), s.arr(120, 168, -90, 84, None, RED), s.t(132, 262, 'weight', RED, 14, 'start'), s.arr(106, 114, 90, 32, None, BLUE), s.t(98, 92, 'upthrust', BLUE, 13, 'end'), s.arr(134, 114, 90, 52, None, ORANGE), s.t(144, 74, 'drag', ORANGE, 13, 'start')
    p = Plot(s, (310, 50, 250, 180), (0, 6), (0, 5), (), (), 'time')
    p.curve(lambda t: 4 * (1 - math.exp(-t)), 0, 5.8, BLUE, 3.2), p.seg(0, 4, 5.8, 4, RED), s.t(440, p.P(0, 4)[1] - 8, 'terminal velocity', RED, 13.5), s.t(310, 40, 'v', size=16), out(s, 'vis-stokes')
    s = S(420, 230, 'A fog droplet')
    s.ball(120, 110, 30, None, WATER), s.arr(120, 142, -90, 50, None, RED), s.t(136, 184, 'weight', RED, 15, 'start'), s.arr(120, 78, 90, 50, None, ORANGE), s.t(136, 46, 'drag: just as big', ORANGE, 15, 'start'), s.t(200, 116, '1.2 cm each second', BLUE, 16, 'start'), out(s, 'vis-ex3')
    s = S(520, 220, 'Speed across a tube')
    s.rect(40, 30, 420, 130, WATER, 'none'), s.line(40, 30, 460, 30, INK, 4), s.line(40, 160, 460, 160, INK, 4), s.line(120, 30, 120, 160, GREY, 1.4, '5 4')
    f = lambda y: 200 * (1 - ((y - 95) / 65) ** 2)  # noqa: E731
    s.path('M ' + ' L '.join(f'{120 + f(y):.1f} {y}' for y in range(30, 161, 5)), BLUE, 2)
    for y in range(43, 160, 13):
        arrow(s, 120, y, 120 + f(y), y, BLUE, 2.2)
    s.t(390, 100, 'fastest', BLUE), s.t(250, 190, 'still at the wall', GREY), out(s, 'vis-tube')
    s = S(480, 280, 'A drip')
    s.rect(60, 20, 90, 100, '#e0f2fe', INK, 2.2), s.rope((105, 120), (105, 200), color=BLUE, w=5), s.rope((105, 200), (170, 236), color=STEEL, w=3.4), s.t(180, 70, '8000 Pa', RED, 16, 'start'), s.t(190, 216, 'needle: 4.0 cm long, 0.20 mm radius', GREY, 14, 'start'), s.t(190, 244, '0.126 cm³ each second', BLUE, 16, 'start'), out(s, 'vis-ex4')
    s = S(620, 200, 'Reynolds number')
    for x in (20, 330):
        s.rect(x, 30, 260, 90, WATER, 'none'), s.line(x, 30, x + 260, 30, INK, 3), s.line(x, 120, x + 260, 120, INK, 3)
    for i in range(5):
        arrow(s, 30, 45 + 15 * i, 268, 45 + 15 * i, BLUE, 2)
    for cx, cy, r, d in ((370, 55, 15, 1), (425, 92, 19, -1), (485, 58, 18, 1), (545, 90, 18, -1)):
        p = [at(cx, cy, d * 14 * i, r * (1 - i / 34)) for i in range(28)]
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in p), BLUE, 2), arrow(s, *p[-3], *p[-1], BLUE, 2)
    s.t(150, 150, 'Re below 2000: streamline', GREEN), s.t(460, 150, 'Re above 4000: turbulent', RED), out(s, 'vis-re')
    s = S(640, 170, 'Two Reynolds numbers')
    X = lambda v: 60 + 90 * (math.log10(v) + 1)  # noqa: E731
    s.rect(X(.1), 60, X(2000) - X(.1), 24, '#bbf7d0'), s.rect(X(2000), 60, X(4000) - X(2000), 24, '#fde68a'), s.rect(X(4000), 60, X(1e5) - X(4000), 24, '#fecaca')
    for e in range(-1, 6):
        s.line(X(10 ** e), 84, X(10 ** e), 92, INK, 1.6), s.t(X(10 ** e), 108, f'{10 ** e:,g}' if e < 5 else '100,000', GREY, 12.5)
    for v, t, c in ((.28, 'honey: 0.28', ORANGE), (1e4, 'water: 10,000', BLUE)):
        arrow(s, X(v), 34, X(v), 58, c, 3), s.t(X(v), 26, t, c)
    s.t((X(.1) + X(2000)) / 2, 140, 'streamline', GREEN), s.t((X(4000) + X(1e5)) / 2, 140, 'turbulent', RED), out(s, 'vis-ex5')

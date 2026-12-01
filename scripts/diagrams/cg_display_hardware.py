"""Draw the pictures for computer-graphics lessons 01 (command based vs interactive
computing) and 02 (the CRT, raster scan, random scan) as small SVG files.

    python3 scripts/diagrams/cg_display_hardware.py      # run from the vault root

Files are prefixed computing-, crt-, raster- and random-. The numbers the lessons
use (16.7 ms at 60 Hz, the frame-buffer row the beam paints, the display-file
commands, the lines-versus-refresh sums) are asserted before anything is drawn.
Output: computer-graphics/images/*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, GRID, PIX, TRUE, ACCENT, Svg  # noqa: E402
from computer_graphics import ORANGE, OUT, arrow, arrow_defs  # noqa: E402

GREY = '#9aa5b1'
YOU = '#fef3c7'       # the person's work
PC = '#dbeafe'        # the computer's work
WAIT = '#f3f4f6'
SCREEN = '#f8fafc'


def mono(s, x, y, text, size=12, color=INK, weight='normal'):
    text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    s.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" font-weight="{weight}" '
          f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{text}</text>')


def box(s, x, y, w, h, fill, label=None, size=12, sub=None, stroke=INK, dash=None, color=INK):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    s.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="5" fill="{fill}" '
          f'stroke="{stroke}" stroke-width="1.2"{d}/>')
    if label:
        cy = y + h / 2 + (size * 0.35 if not sub else -2)
        s.text(x + w / 2, cy, label, size, color, weight='bold' if sub else 'normal')
    if sub:
        s.text(x + w / 2, y + h / 2 + 13, sub, 10, color)


# ---------- lesson 01: command based and interactive computing ----------

LANE_X0, LANE_X1 = 110, 600
YOU_Y, PC_Y, LANE_H = 62, 132, 36


def lanes(s):
    s.text(20, YOU_Y + 23, 'You', 13, anchor='start', weight='bold')
    s.text(20, PC_Y + 23, 'Computer', 13, anchor='start', weight='bold')
    arrow(s, LANE_X0, 200, LANE_X1, 200, GREY, 1.2)
    s.text(LANE_X1, 216, 'time', 11, GREY, 'end')


def command_based():
    # (start, end, who, what): the turns alternate, so one side always waits
    turns = [(110, 215, 'you', 'type a command'), (215, 375, 'pc', 'do the task'),
             (375, 480, 'you', 'read, think'), (480, 600, 'pc', 'do the task')]
    for (a0, a1, w0, _), (b0, b1, w1, _) in zip(turns, turns[1:]):
        assert a1 == b0 and w0 != w1, 'turns must hand over, never overlap'
    s = Svg(620, 260, 'Command based computing as two timelines: you type a command while the computer waits, '
                      'then the computer does the task while you wait, then you read the result; only one side '
                      'is busy at a time')
    arrow_defs(s)
    s.text(310, 30, 'Command based: you and the computer take turns', 14, weight='bold')
    lanes(s)
    for x0, x1, who, what in turns:
        y, other = (YOU_Y, PC_Y) if who == 'you' else (PC_Y, YOU_Y)
        box(s, x0 + 2, y, x1 - x0 - 4, LANE_H, YOU if who == 'you' else PC, what)
        box(s, x0 + 2, other, x1 - x0 - 4, LANE_H, WAIT, 'waiting', 11, stroke=GREY, dash='4 3', color=GREY)
    for x, down, word in ((215, True, 'command'), (375, False, 'result'), (480, True, 'command')):
        if down:
            arrow(s, x, YOU_Y + LANE_H + 2, x, PC_Y - 2, INK, 1.6)
        else:
            arrow(s, x, PC_Y - 2, x, YOU_Y + LANE_H + 2, ACCENT, 1.6)
        s.text(x + 6, (YOU_Y + LANE_H + PC_Y) / 2 + 4, word, 10, ACCENT if not down else INK, 'start')
    s.text(310, 244, 'Only one side is busy at a time, and you see the result only after the task finishes.', 11)
    s.save('computing-command-based.svg', OUT)


def interactive():
    s = Svg(620, 260, 'Interactive computing as two timelines: you drag and draw without stopping while the computer '
                      'redraws the picture without stopping; many small arrows go both ways all the time')
    arrow_defs(s)
    s.text(310, 30, 'Interactive: both sides busy at the same time', 14, weight='bold')
    lanes(s)
    box(s, LANE_X0 + 2, YOU_Y, LANE_X1 - LANE_X0 - 4, LANE_H, YOU, 'drag, draw, point … never stops')
    box(s, LANE_X0 + 2, PC_Y, LANE_X1 - LANE_X0 - 4, LANE_H, PC, 'redraw the picture … never stops')
    n = 0
    for x in range(128, 590, 34):
        arrow(s, x, YOU_Y + LANE_H + 2, x, PC_Y - 2, INK, 1.3)
        arrow(s, x + 17, PC_Y - 2, x + 17, YOU_Y + LANE_H + 2, ACCENT, 1.3)
        n += 1
    assert n >= 12
    s.text(310, 236, 'Black arrows: your actions going in. Green arrows: the updated picture coming back.', 11)
    s.text(310, 252, 'The feedback never stops, so the picture keeps up with your hand.', 11)
    s.save('computing-interactive.svg', OUT)


def architect_loop():
    s = Svg(660, 300, 'Visual problem solving is a loop of look, try an idea, see the result, adjust. In the same '
                      'stretch of time, command based computing gives the architect three tries, each costing a '
                      'full turn of type, wait, read; interactive computing gives her a new picture continuously '
                      'as she drags the wall')
    arrow_defs(s)
    cx, cy, r = 150, 160, 82
    s.text(cx, 28, 'Visual problem solving is a loop', 13, weight='bold')
    steps = ['look', 'try an idea', 'see the result', 'adjust']
    pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    for (x, y), name in zip(pts, steps):
        box(s, x - 50, y - 15, 100, 30, YOU, name, 12)
    # arrows between neighbouring boxes, going clockwise
    for i in range(4):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % 4]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        dx, dy = (x1 - x0) / 2, (y1 - y0) / 2
        a = (mx - dx * 0.45 + (dx > 0) * 0, my - dy * 0.45)
        b = (mx + dx * 0.45, my + dy * 0.45)
        s.path(f'M {a[0]:.1f} {a[1]:.1f} Q {mx + (mx - cx) * 0.35:.1f} {my + (my - cy) * 0.35:.1f} '
               f'{b[0]:.1f} {b[1]:.1f}', INK, 1.5)
        arrow(s, b[0] - dx * 0.05, b[1] - dy * 0.05, b[0], b[1], INK, 1.5)

    x0, x1 = 320, 640
    s.text((x0 + x1) / 2, 28, 'The same stretch of time, two ways', 13, weight='bold')
    # command based: three tries, each a full turn
    s.text(x0, 62, 'Command based: every try is a full turn', 11, anchor='start', weight='bold')
    seg = (x1 - x0) / 3
    parts = [('type', 0.3, YOU), ('wait', 0.45, WAIT), ('read', 0.25, YOU)]
    assert abs(sum(p[1] for p in parts) - 1) < 1e-9
    for k in range(3):
        x = x0 + k * seg
        for name, frac, fill in parts:
            w = seg * frac
            s.rect(x + 1, 72, w - 2, 30, fill, INK if fill != WAIT else GREY, 1)
            s.text(x + w / 2, 91, name, 10, INK if fill != WAIT else GREY)
            x += w
        s.text(x0 + k * seg + seg / 2, 118, f'try {k + 1}', 10, ACCENT, weight='bold')
    s.text(x0, 140, '3 tries. Most of the time goes on waiting.', 10, GREY, 'start')
    # interactive: a fresh picture as she drags
    s.text(x0, 180, 'Interactive: she drags the wall, the picture follows', 11, anchor='start', weight='bold')
    box(s, x0 + 1, 190, x1 - x0 - 2, 24, YOU, 'dragging the wall', 10)
    ticks = list(range(x0 + 6, x1, 10))
    for x in ticks:
        s.rect(x - 2, 220, 4, 18, ACCENT)
    assert len(ticks) > 3 * 8, 'interactive must show many more updates than three tries'
    s.text(x0, 256, 'Each green tick is a new picture of the wall: a try', 10, GREY, 'start')
    s.text(x0, 270, 'she gets without stopping to type or wait.', 10, GREY, 'start')
    arrow(s, x0, 282, x1, 282, GREY, 1.2)
    s.text(x1, 296, 'time', 10, GREY, 'end')
    s.save('computing-architect-loop.svg', OUT)


# ---------- lesson 02: the CRT ----------

def quad(p0, p1, p2, t):
    return tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t ** 2 * c for a, b, c in zip(p0, p1, p2))


def crt_cross_section():
    s = Svg(700, 340, 'Side view of a cathode ray tube. On the left in the narrow neck, the electron gun: heater, '
                      'cathode, control grid and accelerating anode. Then the focusing system, the vertical deflection '
                      'plates and the horizontal deflection plates. The beam bends and hits the phosphor-coated screen '
                      'on the right, where a spot glows')
    arrow_defs(s)
    yc = 170
    # glass outline: narrow neck, then the cone out to the screen
    s.path(f'M 40 {yc - 30} L 330 {yc - 30} L 590 45 M 40 {yc + 30} L 330 {yc + 30} L 590 295 M 40 {yc - 30} '
           f'L 40 {yc + 30}', INK, 1.6)
    glass = ((590, 45), (622, yc), (590, 295))
    s.path('M 590 45 Q 622 170 590 295', INK, 1.6)
    phos = ((585, 50), (616, yc), (585, 290))
    s.path('M 585 50 Q 616 170 585 290', ACCENT, 5)
    # electron gun
    s.path(f'M 50 {yc} l 3 -8 l 3 16 l 3 -16 l 3 16 l 3 -8', ORANGE, 1.8)              # heater
    s.rect(70, yc - 12, 8, 24, '#6b7280')                                               # cathode
    for x, w, fill in ((94, 8, '#9ca3af'), (120, 10, '#9ca3af'), (152, 26, '#a5b4fc')):  # grid, anode, focus
        s.rect(x, yc - 26, w, 18, fill)
        s.rect(x, yc + 8, w, 18, fill)
    s.rect(205, yc - 22, 40, 5, '#f59e0b')                                              # vertical deflection
    s.rect(205, yc + 17, 40, 5, '#f59e0b')
    s.rect(265, yc - 14, 40, 28, '#fde68a', '#f59e0b', 1, 0.6)                          # horizontal deflection
    # the beam: straight through the gun, bent by the plates, onto the phosphor
    t = 0.0
    while quad(*phos, t)[1] < 105:   # find where the curved screen sits at height 105
        t += 0.001
    hit = quad(*phos, t)
    s.path(f'M 78 {yc} L 222 {yc} Q 300 {yc - 4} {hit[0]:.1f} {hit[1]:.1f}', TRUE, 2)
    s.circle(hit[0], hit[1], 9, '#bbf7d0')
    s.circle(hit[0], hit[1], 4, ACCENT)
    # labels with leader lines: above the tube
    for x, y, top, name in ((74, 118, yc - 13, 'cathode'), (125, 96, yc - 27, 'accelerating anode'),
                            (225, 118, yc - 23, 'vertical deflection plates')):
        s.text(x, y, name, 11)
        s.line(x, y + 4, x, top, GREY, 1)
    # below the tube
    for x, y, top, name in ((58, 230, yc + 9, 'heater'), (98, 250, yc + 27, 'control grid'),
                            (165, 230, yc + 27, 'focusing system'), (285, 250, yc + 15, 'horizontal deflection plates')):
        s.text(x, y, name, 11)
        s.line(x, y - 12, x, top, GREY, 1)
    s.text(285, 264, '(one in front of the beam, one behind)', 9, GREY)
    # the four steps of the lesson
    s.path('M 48 72 L 48 64 L 134 64 L 134 72', INK, 1.2)
    s.text(91, 56, '① electron gun', 12, weight='bold')
    s.path('M 150 72 L 150 64 L 306 64 L 306 72', INK, 1.2)
    s.text(228, 56, '② focused, then aimed', 12, weight='bold')
    s.text(430, 160, 'beam of electrons', 10, TRUE)
    s.text(430, 172, '(the cathode ray)', 10, TRUE)
    s.text(650, 30, '③ the phosphor glows where the beam hits', 12, anchor='end', weight='bold')
    s.line(hit[0], 36, hit[0], hit[1] - 11, GREY, 1)
    s.text(690, 318, 'phosphor-coated screen', 11, ACCENT, 'end')
    s.line(640, 306, 604, 262, GREY, 1)
    s.text(300, 318, '④ the glow fades in a moment, so the beam must', 11, anchor='middle')
    s.text(300, 333, 'come back and redraw it again and again (refreshing)', 11, anchor='middle')
    s.save('crt-cross-section.svg', OUT)


def crt_aiming():
    s = Svg(460, 290, 'The CRT screen seen from the front. The horizontal deflection plates move the beam left or '
                      'right, the vertical deflection plates move it up or down, and together they land the spot '
                      'at any point on the screen')
    arrow_defs(s)
    x0, y0, w, h = 60, 30, 300, 210
    s.add(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="18" fill="{SCREEN}" stroke="{INK}" '
          f'stroke-width="1.6"/>')
    cx, cy = x0 + w / 2, y0 + h / 2
    s.line(cx - 8, cy, cx + 8, cy, GREY, 1)
    s.line(cx, cy - 8, cx, cy + 8, GREY, 1)
    s.text(cx - 6, cy + 22, 'beam with no deflection', 10, GREY, 'end')
    spot = (cx + 95, cy - 60)
    arrow(s, cx, cy, spot[0], cy, PIX, 2)
    arrow(s, spot[0], cy, spot[0], spot[1] + 8, ORANGE, 2)
    s.circle(spot[0], spot[1], 9, '#bbf7d0')
    s.circle(spot[0], spot[1], 4, ACCENT)
    s.text(cx + 48, cy + 18, 'left–right', 11, PIX, weight='bold')
    s.text(spot[0] + 8, cy - 26, 'up–down', 11, ORANGE, 'start', 'bold')
    s.text(spot[0], spot[1] - 14, 'spot glows here', 10, ACCENT, weight='bold')
    s.text(400, 92, 'horizontal', 11, PIX, 'middle', 'bold')
    s.text(400, 106, 'plates', 11, PIX)
    s.text(400, 122, 'move it', 10, PIX)
    s.text(400, 136, 'left–right', 10, PIX)
    s.text(400, 170, 'vertical', 11, ORANGE, 'middle', 'bold')
    s.text(400, 184, 'plates', 11, ORANGE)
    s.text(400, 200, 'move it', 10, ORANGE)
    s.text(400, 214, 'up–down', 10, ORANGE)
    s.text(210, 266, 'Change the voltage on both pairs of plates and the spot can land anywhere.', 11)
    s.text(210, 282, 'This is how the beam is “aimed at specific positions”.', 11)
    s.save('crt-aiming.svg', OUT)


def crt_glow_refresh():
    period60, period20 = 1000 / 60, 1000 / 20
    assert round(period60, 1) == 16.7 and period20 == 50
    s = Svg(620, 320, 'How bright one phosphor spot is over 100 milliseconds. Redrawn 60 times a second it is lit '
                      'again every 16.7 ms and the eye sees a steady picture; redrawn 20 times a second there are '
                      '50 ms gaps where it has faded to dark, and the eye sees flicker')
    arrow_defs(s)
    X = lambda t: 70 + t * 5           # 0..100 ms -> 70..570 px
    tau = 4.0                          # drawn slowly on purpose, so the fade is visible

    def row(top, period, title, verdict, colour):
        base = top + 90
        s.text(70, top - 8, title, 12, anchor='start', weight='bold')
        s.line(X(0), base, X(100), base, INK, 1)
        s.line(X(0), top, X(0), base, INK, 1)
        s.text(62, top + 8, 'bright', 9, GREY, 'end')
        s.text(62, base, 'dark', 9, GREY, 'end')
        flashes = [k * period for k in range(int(100 / period + 1e-6) + 1)]
        pts, t = [], 0.0
        while t <= 100.0001:
            last = max(f for f in flashes if f <= t + 1e-9)
            b = math.exp(-(t - last) / tau)
            pts.append(f'{X(t):.1f} {base - 82 * b:.1f}')
            t += 0.25
        s.add(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{colour}" stroke-width="2"/>')
        for f in flashes:
            s.line(X(f), base, X(f), base + 5, INK, 1)
            s.text(X(f), base + 17, f'{f:.1f}'.rstrip('0').rstrip('.'), 9)
        s.text(590, top + 50, verdict, 11, colour, 'end', 'bold')
        return flashes

    f60 = row(42, period60, 'Redrawn 60 times a second: a new glow every 16.7 ms', 'looks steady', ACCENT)
    f20 = row(180, period20, 'Redrawn 20 times a second: a new glow every 50 ms', 'flickers', TRUE)
    assert len(f60) == 7 and len(f20) == 3
    s.text(320, 300, 'time (ms)', 10, GREY)
    s.text(320, 314, 'Shape only: the fade is drawn slowly here so you can see it. The point is the gap between redraws.',
           9, GREY)
    s.save('crt-glow-refresh.svg', OUT)


# ---------- lesson 02: raster scan ----------

def raster_beam_path():
    s = Svg(620, 310, 'Raster scan beam path on a screen of 8 scan lines: the beam sweeps each line left to right '
                      'with the beam on, returns to the start of the next line with the beam off (horizontal '
                      'retrace), and after the last line returns from the bottom right to the top left with the beam '
                      'off (vertical retrace)')
    arrow_defs(s)
    x0, y0, w, h = 50, 30, 340, 230
    s.rect(x0, y0, w, h, SCREEN, INK, 1.3)
    xl, xr, n, gap = x0 + 18, x0 + w - 18, 8, 26
    ys = [y0 + 24 + i * gap for i in range(n)]
    assert len(ys) == 8 and ys[-1] < y0 + h
    for i, y in enumerate(ys):
        arrow(s, xl, y, xr, y, PIX, 1.8)
        s.text(xl - 6, y + 4, str(i + 1), 9, GREY, 'end')
        if i < n - 1:
            s.line(xr, y, xl, y + gap, GREY, 1, '3 3')
    s.line(xr, ys[-1], xl, ys[0], ORANGE, 1.6, '6 4')
    s.circle(xl, ys[0], 4, INK)
    # notes on the right, pointing at the picture
    notes = [(ys[0], xr + 4, 'scan line 1: beam ON,', 'intensity switched on and off', PIX),
             ((ys[2] + ys[3]) / 2, xr - 4, 'horizontal retrace: beam OFF,', 'back to the start of the next line', GREY),
             ((ys[5] + ys[6]) / 2, None, 'vertical retrace: beam OFF,', 'bottom right back to top left', ORANGE),
             (ys[-1], xr + 4, 'scan line 8: the last one', '', PIX)]
    for y, xs, a, b, colour in notes:
        if xs is None:   # start the leader on the orange diagonal itself
            xs = xr - (ys[-1] - y) / (ys[-1] - ys[0]) * (xr - xl)
            s.circle(xs, y, 3, ORANGE)
        s.line(xs, y, 412, y, colour, 1)
        s.text(418, y + 4, a, 11, colour if colour != GREY else INK, 'start', 'bold')
        if b:
            s.text(418, y + 18, b, 10, INK, 'start')
    s.text(xl, y0 - 8, 'start of a frame', 10, INK, 'start')
    s.text(x0 + w / 2, 286, 'One full pass, top to bottom, is one frame. Then it starts again: that is refreshing.', 11)
    s.text(x0 + w / 2, 302, 'The beam visits every point on every pass, whether or not anything is drawn there.', 10, GREY)
    s.save('raster-scan-beam-path.svg', OUT)


def triangle_bitmap(cols=10, rows=8):
    """1 where the pixel centre is inside the triangle, rows counted from the top."""
    A, B, C = (1, 7.6), (9, 7.6), (5, 0.4)

    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    bm = []
    for r in range(rows):
        row = []
        for c in range(cols):
            p = (c + 0.5, r + 0.5)
            d = [side(A, B, p), side(B, C, p), side(C, A, p)]
            row.append(1 if all(v <= 0 for v in d) or all(v >= 0 for v in d) else 0)
        bm.append(row)
    return bm


BITMAP = triangle_bitmap()
SCAN_ROW = 4
assert BITMAP[SCAN_ROW] == [0, 0, 0, 1, 1, 1, 1, 0, 0, 0], BITMAP[SCAN_ROW]


def raster_frame_buffer():
    s = Svg(700, 310, 'Raster scan from memory to screen. The frame buffer holds a 1 or 0 for each of 10 by 8 pixels, '
                      'making a triangle. The video controller reads row 4 left to right, and the beam paints that row '
                      'of the screen, on for each 1 and off for each 0')
    arrow_defs(s)
    c, rows, cols = 22, len(BITMAP), len(BITMAP[0])
    fx, fy, sx, sy = 40, 60, 450, 60

    def grid(x0, y0, screen):
        for r in range(rows):
            for col in range(cols):
                on = BITMAP[r][col]
                fill = (PIX if on else '#ffffff') if screen else ('#dbeafe' if on else '#ffffff')
                s.rect(x0 + col * c, y0 + r * c, c, c, fill, GRID, 1)
                if not screen:
                    s.text(x0 + col * c + c / 2, y0 + r * c + 15, on, 11, INK if on else GREY)
        for r in range(rows):
            s.text(x0 - 6, y0 + r * c + 15, r, 9, GREY, 'end')
        s.rect(x0, y0 + SCAN_ROW * c, cols * c, c, 'none', ORANGE, 2.5)

    grid(fx, fy, False)
    grid(sx, sy, True)
    s.text(fx + cols * c / 2, 34, 'Frame buffer (memory)', 13, weight='bold')
    s.text(fx + cols * c / 2, 50, 'one value per pixel: 1 = on, 0 = off', 10)
    s.text(sx + cols * c / 2, 34, 'Screen', 13, weight='bold')
    s.text(sx + cols * c / 2, 50, 'the beam is painting row 4 now', 10, ORANGE)
    # the beam's position in the row being painted
    bx = sx + 5 * c + c / 2
    s.circle(bx, sy + SCAN_ROW * c + c / 2, 4, ORANGE)
    arrow(s, bx + 6, sy + SCAN_ROW * c + c / 2, bx + 40, sy + SCAN_ROW * c + c / 2, ORANGE, 1.6)
    # the video controller in the middle
    box(s, 295, 135, 130, 54, '#e5e7eb', 'Video controller', 12, sub='reads row by row')
    ry = fy + SCAN_ROW * c + c / 2
    arrow(s, fx + cols * c + 4, ry, 293, 160, ORANGE, 1.6)
    arrow(s, 427, 160, sx - 4, ry, ORANGE, 1.6)
    s.text(360, 120, 'row 4: 0001111000', 10, ORANGE, weight='bold')
    s.text(350, 262, 'Rows are counted from the top here, because that is the order the beam scans them.', 10, GREY)
    s.text(350, 284, 'Every refresh, the controller reads the whole frame buffer, row 0 to row 7,', 11)
    s.text(350, 300, 'and the beam paints each row in turn. Changing the picture means changing the memory.', 11)
    s.save('raster-scan-frame-buffer.svg', OUT)


def raster_one_line():
    row = BITMAP[SCAN_ROW]
    s = Svg(640, 250, 'Row 4 of the frame buffer, 0001111000, and below it the beam intensity over time as it '
                      'sweeps that row: off for the first three pixels, on for four, off for three, then off during '
                      'the horizontal retrace')
    arrow_defs(s)
    c, x0 = 40, 110
    s.text(x0 + 5 * c, 24, 'One scan line: the row in memory becomes the beam’s on/off pattern', 13, weight='bold')
    s.text(x0 - 10, 64, 'row 4', 11, ORANGE, 'end', 'bold')
    for i, v in enumerate(row):
        s.rect(x0 + i * c, 42, c, 34, PIX if v else '#ffffff', GRID, 1)
        s.text(x0 + i * c + c / 2, 64, v, 13, '#ffffff' if v else GREY, weight='bold')
    hi, lo = 120, 176
    s.text(x0 - 10, hi + 4, 'beam on', 11, INK, 'end')
    s.text(x0 - 10, lo + 4, 'beam off', 11, INK, 'end')
    d, prev = f'M {x0} {lo if not row[0] else hi}', row[0]
    for i, v in enumerate(row):
        y = hi if v else lo
        if v != prev:
            d += f' L {x0 + i * c} {y}'
        d += f' L {x0 + (i + 1) * c} {y}'
        prev = v
        s.line(x0 + i * c, 80, x0 + i * c, lo + 6, GRID, 1, '2 3')
    s.line(x0 + len(row) * c, 80, x0 + len(row) * c, lo + 6, GRID, 1, '2 3')
    s.path(d, PIX, 2.5)
    rx = x0 + len(row) * c
    s.line(rx, lo, rx + 70, lo, GREY, 2.5, '5 4')
    s.text(rx + 35, lo - 8, 'retrace', 10, GREY)
    assert d.count(f'L {x0 + 3 * c} {hi}') == 1 and d.count(f'L {x0 + 7 * c} {lo}') == 1
    arrow(s, x0, 206, rx + 70, 206, GREY, 1.2)
    s.text(rx + 70, 222, 'time, as the beam moves left to right', 10, GREY, 'end')
    s.text(x0 + 5 * c, 242, 'The beam never stops moving. Only its intensity changes, pixel by pixel.', 11)
    s.save('raster-scan-one-line.svg', OUT)


def raster_interlaced():
    s = Svg(680, 250, 'Interlaced scan on a 10-line screen: pass 1 draws the odd lines 1, 3, 5, 7, 9; pass 2 draws '
                      'the even lines 2, 4, 6, 8, 10; the two passes together make one full frame')
    arrow_defs(s)
    n, w, h, gap = 10, 180, 160, 30
    odd = list(range(1, n + 1, 2))
    even = list(range(2, n + 1, 2))
    assert odd + even != [] and sorted(odd + even) == list(range(1, n + 1))
    panels = [('Pass 1: odd lines', odd, PIX), ('Pass 2: even lines', even, ORANGE), ('Together: one frame', None, None)]
    for k, (title, lines, colour) in enumerate(panels):
        x0, y0 = 34 + k * (w + gap), 40
        s.rect(x0, y0, w, h, SCREEN, INK, 1.3)
        s.text(x0 + w / 2, 30, title, 12, weight='bold')
        ys = {i: y0 + 8 + (i - 1) * 16 for i in range(1, n + 1)}
        drawn = lines if lines else range(1, n + 1)
        for j, i in enumerate(drawn):
            col = colour or (PIX if i % 2 else ORANGE)
            s.line(x0 + 14, ys[i], x0 + w - 14, ys[i], col, 2.4)
            if k == 0 or k == 2:
                pass
            if lines and j < len(lines) - 1:
                s.line(x0 + w - 14, ys[i], x0 + 14, ys[lines[j + 1]], GREY, 1, '3 3')
        for i in range(1, n + 1):
            if k == 0:
                s.text(x0 - 4, ys[i] + 3, i, 8, GREY, 'end')
        if k < 2:
            s.text(x0 + w + gap / 2, y0 + h / 2 + 5, '+' if k == 0 else '=', 20, INK, weight='bold')
    s.text(344, 226, 'Each pass skips every other line, so the screen is refreshed twice per frame,', 11)
    s.text(344, 242, 'half the lines at a time. That cuts visible flicker without sending the whole picture each pass.', 11)
    s.save('raster-interlaced.svg', OUT)


# ---------- lesson 02: random scan ----------

HOUSE = [('MOVE', 1, 1), ('LINE', 5, 1), ('LINE', 5, 4), ('LINE', 3, 6), ('LINE', 1, 4), ('LINE', 1, 1),
         ('MOVE', 2.5, 2), ('LINE', 3.5, 2), ('LINE', 3.5, 3), ('LINE', 2.5, 3), ('LINE', 2.5, 2)]


def random_display_file():
    lines = sum(1 for op, *_ in HOUSE if op == 'LINE')
    assert lines == 9 and HOUSE[5][1:] == HOUSE[0][1:] and HOUSE[10][1:] == HOUSE[6][1:]
    s = Svg(720, 370, 'Random scan: the display file lists commands to draw a house with a window: MOVE with the '
                      'beam off, then LINE commands with the beam on, then JUMP back to the first command. The '
                      'display processor reads them one at a time and the beam traces each line in that order')
    arrow_defs(s)
    # the display file
    lx, ly, lh = 24, 58, 20
    s.text(lx + 100, 32, 'Display file (memory)', 13, weight='bold')
    s.text(lx + 100, 48, 'a list of drawing commands', 10)
    s.rect(lx, ly - 4, 200, lh * (len(HOUSE) + 1) + 10, '#ffffff', INK, 1.2)
    fmt = lambda v: f'{v:g}'
    for i, (op, x, y) in enumerate(HOUSE):
        colour = GREY if op == 'MOVE' else INK
        mono(s, lx + 10, ly + 14 + i * lh, f'{i + 1:>2}  {op} {fmt(x)},{fmt(y)}', 12, colour)
        if op == 'MOVE':
            mono(s, lx + 128, ly + 14 + i * lh, 'beam off', 10, GREY)
    j = len(HOUSE)
    mono(s, lx + 10, ly + 14 + j * lh, f'{j + 1:>2}  JUMP 1', 12, ORANGE, 'bold')
    mono(s, lx + 112, ly + 14 + j * lh, 'start again', 10, ORANGE)
    # the display processor
    box(s, 262, 160, 130, 56, '#e5e7eb', 'Display processor', 12, sub='one command at a time')
    arrow(s, lx + 202, 188, 260, 188, INK, 1.6)
    arrow(s, 394, 188, 446, 188, INK, 1.6)
    # the screen: units 0..6, 34 px each
    sx, sy, u = 450, 40, 42
    s.rect(sx, sy, 260, 285, SCREEN, INK, 1.3)
    s.text(sx + 130, 32, 'Screen: the beam follows the list', 13, weight='bold')
    P = lambda x, y: (sx + 4 + x * u, sy + 300 - y * u)
    cur = None
    for i, (op, x, y) in enumerate(HOUSE):
        nxt = P(x, y)
        if cur is not None:
            if op == 'MOVE':
                s.line(*cur, *nxt, GREY, 1.2, '4 3')
            else:
                arrow(s, *cur, *nxt, TRUE, 2.2)
            mx, my = (cur[0] + nxt[0]) / 2, (cur[1] + nxt[1]) / 2
            # push the number away from the house's middle so it doesn't sit on another line
            cx, cy = P(3, 3.5) if i < 6 else P(3, 2.5)
            dx, dy = mx - cx, my - cy
            L = math.hypot(dx, dy) or 1
            off = 13 if i < 6 else -0.0
            nx, ny = (mx + dx / L * off, my + dy / L * off) if i < 6 else (mx, my)
            if i >= 6:   # window: put labels outside the little square
                ox, oy = {7: (0, 13), 8: (13, 0), 9: (0, -13), 10: (-13, 0)}.get(i, (-12, 12))
                if i == 6:
                    ox, oy = (-14, 6)
                nx, ny = mx + ox, my + oy
            s.circle(nx, ny, 7, '#ffffff', GREY if op == 'MOVE' else TRUE)
            s.text(nx, ny + 3.5, i + 1, 9, GREY if op == 'MOVE' else TRUE, weight='bold')
        cur = nxt
    s.circle(*P(1, 1), 4, INK)
    s.text(P(1, 1)[0] - 4, P(1, 1)[1] + 18, '1: MOVE here first', 9, GREY, 'start')
    s.text(360, 346, 'Red: beam on, drawing a line. Grey dashed: MOVE, beam off. Number = the command that drew it.', 10)
    s.text(360, 362, 'After command 12 the processor jumps back to 1 and draws it all again. That is the refresh.', 10, ORANGE)
    s.save('random-scan-display-file.svg', OUT)


def random_flicker():
    t_line = 20e-6                 # an example figure: 20 microseconds to draw one line
    hz = lambda n: 1 / (n * t_line)
    assert round(hz(500)) == 100 and round(hz(1000)) == 50 and round(hz(2000)) == 25
    s = Svg(600, 320, 'Random scan refresh rate against the number of lines, if each line takes 20 microseconds: '
                      '500 lines refresh 100 times a second, 1000 lines 50 times, 2000 lines only 25 times; below about '
                      '50 Hz the picture flickers')
    arrow_defs(s)
    X = lambda n: 112 + n / 3000 * 440
    Y = lambda f: 260 - f / 200 * 210
    s.rect(X(0), Y(50), X(3000) - X(0), Y(0) - Y(50), '#fee2e2')
    s.text(X(3000) - 6, Y(50) + 46, 'flickers', 12, TRUE, 'end', 'bold')
    s.line(X(0), Y(50), X(3000), Y(50), TRUE, 1.2, '6 4')
    s.text(X(0) + 8, Y(50) + 40, 'about 50 Hz: below this the eye sees flicker', 10, TRUE, 'start')
    arrow(s, X(0), Y(0), X(3000) + 10, Y(0), INK, 1.2)
    arrow(s, X(0), Y(0), X(0), Y(200) - 12, INK, 1.2)
    for n in range(0, 3001, 500):
        s.line(X(n), Y(0), X(n), Y(0) + 5, INK, 1)
        s.text(X(n), Y(0) + 18, n, 10)
    for f in range(0, 201, 50):
        s.line(X(0) - 5, Y(f), X(0), Y(f), INK, 1)
        s.text(X(0) - 8, Y(f) + 4, f, 10, INK, 'end')
    s.text(X(1500), Y(0) + 36, 'number of lines in the picture', 11)
    s.text(52, Y(100), 'refreshes', 11, INK, 'middle')
    s.text(52, Y(100) + 14, 'per second', 11, INK, 'middle')
    s.text(52, Y(100) + 28, '(Hz)', 11, INK, 'middle')
    pts = ' '.join(f'{X(n):.1f} {Y(hz(n)):.1f}' for n in range(250, 3001, 25))
    s.add(f'<polyline points="{pts}" fill="none" stroke="{PIX}" stroke-width="2.4"/>')
    for n, dx, anchor in ((500, 10, 'start'), (1000, 10, 'start'), (2000, 0, 'middle')):
        f = hz(n)
        s.circle(X(n), Y(f), 4.5, PIX)
        dy = -10 if n != 2000 else -12
        s.text(X(n) + dx, Y(f) + dy, f'{n} lines → {f:.0f} Hz', 10, INK, anchor, 'bold')
    s.text(300, 22, 'Random scan: more lines, longer cycle, fewer refreshes', 13, weight='bold')
    s.text(300, 38, 'Example figure: each line takes 20 µs to draw, so refreshes per second = 1 ÷ (lines × 20 µs)', 10, GREY)
    s.save('random-scan-flicker.svg', OUT)


if __name__ == '__main__':
    command_based()
    interactive()
    architect_loop()
    crt_cross_section()
    crt_aiming()
    crt_glow_refresh()
    raster_beam_path()
    raster_frame_buffer()
    raster_one_line()
    raster_interlaced()
    random_display_file()
    random_flicker()

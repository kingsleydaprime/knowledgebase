"""Draw the pictures added in batch 2 of the machine learning picture sweep (2026-12-09), and check their numbers.

    python3 scripts/diagrams/ml_sweep2.py      # run from the vault root

Batch 1 (ml_sweep.py) covered evaluation, KNN, distances, LVQ and decision trees. This batch covers
Naive Bayes, Bayesian networks, kernels, clustering and the later lessons that had no pictures at all.
Every number a picture shows is computed here from the lesson's own data and asserted against the
value the lesson prints. Output: machine-learning/images/sweep-*.svg.
"""
import math
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from ml_sweep import (BLUE, FILL, GREEN, GREY, LIGHT, ORANGE, OUT, PURPLE, RED, Plot, arrow, box,  # noqa: E402
                      close, fmt, plot_path)


# ---------------------------------------------------------------- Naive Bayes

EMAILS = [("Win free cash prize now", 'Spam'), ("Claim your free money today", 'Spam'),
          ("Meeting scheduled for tomorrow morning", 'Normal'), ("Project report attached for review", 'Normal'),
          ("Urgent free bonus offer inside", 'Spam'), ("Lunch with team at noon", 'Normal')]


def words(t):
    return re.findall(r'\b\w\w+\b', t.lower())          # CountVectorizer's default tokens


def nb_counts():
    vocab = sorted({w for t, _ in EMAILS for w in words(t)})
    cnt = {c: Counter(w for t, k in EMAILS if k == c for w in words(t)) for c in ('Spam', 'Normal')}
    tot = {c: sum(cnt[c].values()) for c in cnt}
    assert len(vocab) == 27 and tot == {'Spam': 15, 'Normal': 15}
    return vocab, cnt, tot


def nb_posterior(msg, alpha=1):
    vocab, cnt, tot = nb_counts()
    score = {}
    for c in cnt:
        p = 3 / 6
        for w in words(msg):
            if w in vocab:
                p *= (cnt[c][w] + alpha) / (tot[c] + alpha * len(vocab))
        score[c] = p
    z = sum(score.values())
    return {c: v / z for c, v in score.items()}


def nb_score_chain():
    A = [0.5, 0.8, 0.5]
    B = [0.5, 0.2, 0.5]
    sa, sb = math.prod(A), math.prod(B)
    pa, pb = sa / (sa + sb), sb / (sa + sb)
    assert close(sa, 0.2) and close(sb, 0.05) and close(pa, 0.8) and close(pb, 0.2)
    s = Svg(780, 300, 'A naive Bayes score built stage by stage, with small made-up numbers. Both classes start at their '
                      'prior, 0.5. Class A is multiplied by 0.8 for feature 1 and 0.5 for feature 2, giving 0.4 then 0.2. '
                      'Class B is multiplied by 0.2 and 0.5, giving 0.1 then 0.05. The bigger score wins; dividing each '
                      'by the total, 0.25, turns them into probabilities 0.8 and 0.2')
    heads = ['P(class)', '× P(feature 1 | class)', '× P(feature 2 | class)', '÷ total of the scores']
    W = 130
    for j, h in enumerate(heads):
        s.text(120 + j * 160 + W / 2, 40, h, 12.5, weight='bold')
    for i, (lab, fac, col) in enumerate((('Class A', A, BLUE), ('Class B', B, ORANGE))):
        y = 75 + i * 95
        s.text(20, y + 22, lab, 14, col, 'start', 'bold')
        run = 1
        vals = []
        for j, f in enumerate(fac):
            run *= f
            vals.append((run, f))
        vals.append(((pa if i == 0 else pb), None))
        for j, (v, f) in enumerate(vals):
            x = 120 + j * 160
            s.rect(x, y, W, 34, LIGHT)
            s.rect(x, y, W * v, 34, col if j < 3 else GREEN, opacity=0.8)
            txt = fmt(v) if j == 0 else (f'× {fmt(f)} = {fmt(v)}' if j < 3 else f'{fmt(v)}')
            s.text(x + W / 2, y + 54, txt, 13, INK, weight='bold' if j in (2, 3) else 'normal')
            if j < 3:
                arrow(s, x + W + 4, y + 17, x + 156, y + 17, GREY, 1.4)
    s.text(390, 280, f'scores {fmt(sa)} and {fmt(sb)}: A wins; ÷ {fmt(sa + sb)} gives {fmt(pa)} and {fmt(pb)}, which add to 1',
           12.5, GREY)
    s.save('sweep-nb-score-chain.svg', OUT)


def nb2_dataset():
    vocab, cnt, tot = nb_counts()
    assert cnt['Spam']['free'] == 3 and cnt['Normal']['free'] == 0
    s = Svg(780, 330, 'The six training emails sorted by class. The three spam emails each contain the word free; none of '
                      'the three normal emails does. Each email has 5 words, so each class holds 15 words, and the six '
                      'emails use 27 different words between them')
    for j, c in enumerate(('Spam', 'Normal')):
        x = 30 + j * 380
        col = RED if c == 'Spam' else GREEN
        s.text(x + 170, 40, f'{c}: {sum(1 for _, k in EMAILS if k == c)} emails, {tot[c]} words', 14, col, weight='bold')
        for i, t in enumerate([t for t, k in EMAILS if k == c]):
            y = 60 + i * 66
            s.rect(x, y, 340, 50, col, stroke=col, width=1.2, opacity=0.08)
            ws = t.split()
            xx = x + 14
            for w in ws:
                wid = 7.6 * len(w) + 8
                if w.lower() == 'free':
                    s.rect(xx - 4, y + 12, wid, 26, ORANGE, opacity=0.45)
                s.text(xx, y + 31, w, 14, INK, 'start', 'bold' if w.lower() == 'free' else 'normal')
                xx += wid + 4
    s.text(390, 280, f'"free": {cnt["Spam"]["free"]} times in spam, {cnt["Normal"]["free"]} times in normal', 14, ORANGE,
           weight='bold')
    s.text(390, 306, f'vocabulary: {len(vocab)} different words across all six', 13, GREY)
    s.save('sweep-nb2-dataset.svg', OUT)


def nb2_bag_of_words():
    cols = ['win', 'free', 'cash', 'meeting', 'tomorrow']
    rows = [("Win free cash", None), ("Meeting tomorrow", None)]
    vec = [[Counter(words(t))[c] for c in cols] for t, _ in rows]
    assert vec == [[1, 1, 1, 0, 0], [0, 0, 0, 1, 1]]
    s = Svg(780, 280, 'Bag of words, stage by stage. The phrase Win free cash is split into its words, then each word adds '
                      '1 to its own column, giving the row 1, 1, 1, 0, 0 for win, free, cash, meeting, tomorrow. The phrase '
                      'Meeting tomorrow gives 0, 0, 0, 1, 1. With the full vocabulary every email becomes a row of 27 counts')
    s.text(90, 45, 'the phrase', 12.5, GREY)
    s.text(270, 45, 'its words', 12.5, GREY)
    s.text(560, 45, 'one count per vocabulary word', 12.5, GREY)
    for j, c in enumerate(cols):
        s.text(410 + j * 56 + 23, 75, c, 12, BLUE, weight='bold')
    s.text(410 + 5 * 56 + 6, 75, '+22 more', 11.5, GREY, 'start')
    for i, ((t, _), v) in enumerate(zip(rows, vec)):
        y = 95 + i * 80
        box(s, 20, y, 150, 44, f'"{t}"', PURPLE, 13)
        arrow(s, 174, y + 22, 200, y + 22, GREY, 1.4)
        xx = 206
        for w in words(t):
            s.rect(xx, y + 9, 9 * len(w) + 10, 26, LIGHT, stroke=GREY)
            s.text(xx + (9 * len(w) + 10) / 2, y + 27, w, 12.5)
            xx += 9 * len(w) + 16
        arrow(s, 380, y + 22, 404, y + 22, GREY, 1.4)
        for j, n in enumerate(v):
            x = 410 + j * 56
            s.rect(x, y + 4, 46, 36, BLUE if n else '#ffffff', stroke=BLUE, width=1.2, opacity=0.25 if n else 1)
            s.text(x + 23, y + 28, str(n), 15, INK, weight='bold')
        s.text(410 + 5 * 56 + 6, y + 28, '0 … 0', 13, GREY, 'start')
    s.text(390, 262, 'six emails become 6 rows × 27 columns of counts: the word order is thrown away, only the counts stay',
           12.5, GREY)
    s.save('sweep-nb2-bag-of-words.svg', OUT)


def nb3_priors():
    n = Counter(k for _, k in EMAILS)
    assert n['Spam'] == n['Normal'] == 3 and close(n['Spam'] / 6, 0.5)
    s = Svg(640, 230, 'Step 1, the priors. Of the six training emails, 3 are spam and 3 are normal, so P(Spam) = 3/6 = 0.5 '
                      'and P(Normal) = 3/6 = 0.5. Equal priors, so the words alone decide')
    for i, (_, k) in enumerate(sorted(EMAILS, key=lambda e: e[1] != 'Spam')):
        x = 40 + i * 95
        col = RED if k == 'Spam' else GREEN
        s.rect(x, 60, 70, 48, col, stroke=col, width=1.5, opacity=0.15)
        s.path(f'M {x} 60 L {x + 35} 88 L {x + 70} 60', col, 1.5)
        s.text(x + 35, 128, k, 12.5, col, weight='bold')
    s.text(170, 180, 'P(Spam) = 3/6 = 0.5', 15, RED, weight='bold')
    s.text(460, 180, 'P(Normal) = 3/6 = 0.5', 15, GREEN, weight='bold')
    s.text(320, 212, 'the prior is just how common each class is in the training emails', 12.5, GREY)
    s.save('sweep-nb3-priors.svg', OUT)


def nb3_smoothing():
    vocab, cnt, tot = nb_counts()
    ws = ['free', 'cash', 'bonus']
    den = tot['Spam'] + len(vocab)
    assert den == 42 and [cnt['Spam'][w] + 1 for w in ws] == [4, 2, 2] and [cnt['Normal'][w] + 1 for w in ws] == [1, 1, 1]
    s = Svg(760, 330, 'Step 2, add-one smoothing, for the words of Free cash bonus. Each bar is a word count plus 1, out of '
                      '15 + 27 = 42. In Spam: free 3 + 1 = 4, cash 1 + 1 = 2, bonus 1 + 1 = 2. In Normal all three counts are '
                      '0, so each is 0 + 1 = 1. Without the added 1, P(free given Normal) would be 0/15 = 0 and the whole '
                      'Normal score would be 0')
    P = Plot(s, 70, 260, 460, 200, (0, 3), (0, 4.6))
    P.axes([], [0, 1, 2, 3, 4], '', 'count + 1 (out of 42)', grid=True)
    for i, w in enumerate(ws):
        for j, c in enumerate(('Spam', 'Normal')):
            x = P.X(i + 0.18 + j * 0.33)
            bw = P.X(0.3) - P.X(0)
            n = cnt[c][w]
            col = RED if c == 'Spam' else GREEN
            if n:
                s.rect(x, P.Y(n), bw, P.Y(0) - P.Y(n), col, opacity=0.8)
            s.rect(x, P.Y(n + 1), bw, P.Y(0) - P.Y(1), col, opacity=0.3, stroke=col)
            s.text(x + bw / 2, P.Y(n + 1) - 6, f'{n + 1}/42', 11.5, col, weight='bold')
        s.text(P.X(i + 0.5), 280, w, 13.5, weight='bold')
    s.rect(560, 70, 16, 16, RED, opacity=0.8)
    s.text(584, 83, 'count in Spam', 12.5, anchor='start')
    s.rect(560, 96, 16, 16, GREEN, opacity=0.8)
    s.text(584, 109, 'count in Normal', 12.5, anchor='start')
    s.rect(560, 122, 16, 16, GREY, opacity=0.3, stroke=GREY)
    s.text(584, 135, 'the added 1', 12.5, anchor='start')
    s.text(560, 180, 'without the 1:', 12.5, RED, 'start', 'bold')
    s.text(560, 200, 'P(free | Normal) = 0/15 = 0', 12.5, anchor='start')
    s.text(560, 220, 'and the Normal score is 0', 12.5, anchor='start')
    s.text(380, 315, 'bottom of every fraction: 15 words in the class + 27 vocabulary words = 42', 12.5, GREY)
    s.save('sweep-nb3-smoothing.svg', OUT)


def nb4_pipeline():
    vocab, _, _ = nb_counts()
    p1, p2 = nb_posterior('Free cash bonus'), nb_posterior('Tomorrow project meeting')
    assert round(p1['Spam'], 3) == 0.941 and round(p2['Normal'], 3) == 0.889
    s = Svg(800, 300, f'The scikit-learn code, stage by stage. Six labelled emails go into CountVectorizer, which turns them '
                      f'into a table of 6 rows by {len(vocab)} word counts. MultinomialNB.fit counts each word per class and '
                      f'adds 1. For new emails, transform makes their counts with the same {len(vocab)} columns, and predict '
                      f'gives Spam for Free cash bonus with probability {p1["Spam"]:.3f} and Normal for Tomorrow project '
                      f'meeting with probability {p2["Normal"]:.3f}, the same as by hand')
    st = [('emails, labels', '6 texts, 3 Spam, 3 Normal', PURPLE), ('CountVectorizer', f'6 × {len(vocab)} counts', BLUE),
          ('MultinomialNB.fit', 'counts per class, + 1', ORANGE), ('predict', 'new emails', GREEN)]
    for i, (a, b, col) in enumerate(st):
        x = 18 + i * 196
        box(s, x, 60, 176, 64, a, col, 13.5, b)
        if i < 3:
            arrow(s, x + 178, 92, x + 194, 92, GREY, 1.8)
    s.text(70, 45, 'steps 1 and 2', 12, GREY)
    s.text(410, 45, 'step 3', 12, GREY)
    s.text(700, 45, 'step 4', 12, GREY)
    for i, (m, p, lab) in enumerate((('"Free cash bonus"', p1, 'Spam'), ('"Tomorrow project meeting"', p2, 'Normal'))):
        y = 160 + i * 52
        s.text(330, y + 20, m, 13.5, INK, 'end')
        arrow(s, 340, y + 15, 380, y + 15, GREY, 1.5)
        col = RED if lab == 'Spam' else GREEN
        s.rect(390, y, 300, 30, LIGHT)
        s.rect(390, y, 300 * p[lab], 30, col, opacity=0.75)
        s.text(400, y + 20, f'{lab}  {p[lab]:.3f}', 13.5, '#ffffff', 'start', 'bold')
    s.text(400, 280, 'predict_proba, worked by hand in the last lesson', 12.5, GREY)
    s.save('sweep-nb4-pipeline.svg', OUT)


# ---------------------------------------------------------------- Bayesian networks

SPRINKLER = {'C': (0.5,), 'S': {True: 0.1, False: 0.5}, 'R': {True: 0.8, False: 0.2},
             'W': {(True, True): 0.99, (True, False): 0.9, (False, True): 0.9, (False, False): 0.0}}


def pr(p, v):
    return p if v else 1 - p


def node(s, x, y, label, col=BLUE, hot=True, r=30, sub=None):
    s.circle(x, y, r, col if hot else '#ffffff', stroke=col)
    if hot:
        s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" fill-opacity="0.8" stroke="{col}" stroke-width="2"/>')
    s.text(x, y + 5, label, 14, INK, weight='bold')
    if sub:
        s.text(x, y + r + 18, sub, 12.5, col, weight='bold')


def edge(s, a, b, r=30, col=GREY):
    (x1, y1), (x2, y2) = a, b
    d = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    arrow(s, x1 + ux * r, y1 + uy * r, x2 - ux * (r + 2), y2 - uy * (r + 2), col, 1.8)


def dot_grid(s, x0, y0, cloudy_on, clear_on, hot='both', size=22):
    """100 days: 5 columns cloudy, 5 columns clear; the first cloudy_on / clear_on days have the sprinkler on."""
    for col in range(10):
        for row in range(10):
            idx = col * 10 + row
            cloudy = col < 5
            on = (idx < cloudy_on) if cloudy else (idx - 50 < clear_on)
            x, y = x0 + col * size + (8 if not cloudy else 0), y0 + row * size
            fill = (BLUE if cloudy else ORANGE) if on else '#ffffff'
            dim = (hot == 'cloudy' and not cloudy) or (hot == 'sprinkler' and not on)
            s.add(f'<circle cx="{x}" cy="{y}" r="{size * 0.36:.1f}" fill="{fill}" stroke="{BLUE if cloudy else ORANGE}" '
                  f'stroke-width="1.4" opacity="{0.2 if dim else 1}"/>')


def bn_bayes_grid():
    pc, ps_c, ps_nc = 0.5, 0.1, 0.5
    ps = pc * ps_c + (1 - pc) * ps_nc
    pc_s = ps_c * pc / ps
    assert close(ps, 0.3) and round(pc_s, 3) == 0.167
    s = Svg(780, 330, 'Bayes theorem as counting, on 100 days from the sprinkler tables. 50 days are cloudy (blue, left) and '
                      '50 clear (orange, right). The sprinkler is on (filled dots) on 5 of the cloudy days and 25 of the clear '
                      'ones, 30 in all. P(S given C) reads within the cloudy days: 5 of 50 = 0.1. P(C given S) reads within the '
                      'sprinkler days: 5 of 30 = 0.167. Same 5 days, different total: Bayes theorem flips one into the other')
    dot_grid(s, 40, 70, 5, 25)
    s.text(40 + 2 * 22, 45, 'cloudy: 50 days', 13, BLUE, 'middle', 'bold')
    s.text(48 + 7 * 22, 45, 'clear: 50 days', 13, ORANGE, 'middle', 'bold')
    s.text(158, 300, 'filled = sprinkler on: 5 + 25 = 30', 12.5, GREY)
    x = 330
    s.text(x, 90, 'P(S | C): count inside the 50 cloudy days', 13.5, BLUE, 'start', 'bold')
    s.text(x, 114, '5 / 50 = 0.1   (the Sprinkler table)', 13.5, INK, 'start')
    s.text(x, 160, 'P(C | S): count inside the 30 sprinkler days', 13.5, ORANGE, 'start', 'bold')
    s.text(x, 184, '5 / 30 = 0.167', 13.5, INK, 'start')
    s.text(x, 232, 'Bayes theorem gets the second from the first:', 13, GREY, 'start')
    s.text(x, 258, f'P(C | S) = P(S | C) P(C) / P(S) = 0.1 × 0.5 / {fmt(ps)} = {pc_s:.3f}', 13.5, INK, 'start', 'bold')
    s.save('sweep-bn-bayes-grid.svg', OUT)


def bn_bayes_overlap():
    both = 5
    assert close(both / 100, 0.1 * 0.5) and close(both / 100, (5 / 30) * 0.3)
    s = Svg(780, 340, 'Where Bayes theorem comes from, on the same 100 days. The cloudy-and-sprinkler days are the same 5 days '
                      'whichever way you count them. Starting from cloudy: 50 of 100 days, and 5 of those 50 have the sprinkler, '
                      'so P(C and S) = P(S given C) P(C) = 0.1 × 0.5 = 0.05. Starting from the sprinkler: 30 of 100 days, and 5 '
                      'of those 30 are cloudy, so P(C and S) = P(C given S) P(S) = 0.167 × 0.3 = 0.05. Setting the two equal and '
                      'dividing by P(S) gives Bayes theorem')
    for k, (hot, title, line, col) in enumerate((('cloudy', 'start from cloudy', 'P(S | C) P(C) = 5/50 × 50/100', BLUE),
                                                 ('sprinkler', 'start from the sprinkler', 'P(C | S) P(S) = 5/30 × 30/100', ORANGE))):
        x0 = 40 + k * 390
        s.text(x0 + 104, 40, title, 14, col, weight='bold')
        dot_grid(s, x0, 65, 5, 25, hot, 20)
        s.text(x0 + 104, 290, line, 13, INK)
        s.text(x0 + 104, 312, '= 5/100 = 0.05', 13.5, INK, weight='bold')
    s.text(390, 334, 'both are P(C ∩ S): divide by P(S) and you have Bayes theorem', 12.5, GREY)
    s.save('sweep-bn-bayes-overlap.svg', OUT)


def bn1_ex1_area():
    pcf, ps_cf = 0.5, 0.5
    assert close(pcf * ps_cf, 0.25)
    s = Svg(640, 320, 'Worked example 1 as an area. The square is every day, area 1. Its right half is the clear days, '
                      'P(C = F) = 0.5. Inside that half, the sprinkler is on in the lower half, P(S = T given C = F) = 0.5. '
                      'The shaded block is clear and sprinkler on: 0.5 wide times 0.5 tall, an area of 0.25')
    x0, y0, L = 60, 50, 230
    s.rect(x0, y0, L, L, '#ffffff', stroke=INK, width=1.5)
    s.rect(x0, y0, L / 2, L, BLUE, opacity=0.08)
    s.rect(x0 + L / 2, y0, L / 2, L, ORANGE, opacity=0.08)
    s.rect(x0 + L / 2, y0 + L / 2, L / 2, L / 2, ORANGE, opacity=0.7, stroke=ORANGE)
    s.line(x0 + L / 2, y0, x0 + L / 2, y0 + L, INK, 1.5)
    s.line(x0 + L / 2, y0 + L / 2, x0 + L, y0 + L / 2, INK, 1.2, '5 4')
    s.text(x0 + L / 4, y0 - 10, 'C = T: 0.5', 12.5, BLUE, weight='bold')
    s.text(x0 + 3 * L / 4, y0 - 10, 'C = F: 0.5', 12.5, ORANGE, weight='bold')
    s.text(x0 + 3 * L / 4, y0 + 3 * L / 4 + 5, '0.25', 16, '#ffffff', weight='bold')
    s.text(x0 + L + 10, y0 + 3 * L / 4 + 5, 'S = T: 0.5', 12.5, ORANGE, 'start', 'bold')
    s.text(x0 + L + 10, y0 + L / 4 + 5, 'S = F: 0.5', 12.5, GREY, 'start')
    x = 400
    s.text(x, 120, 'width: P(C = F) = 0.5', 13.5, INK, 'start')
    s.text(x, 150, 'height: P(S = T | C = F) = 0.5', 13.5, INK, 'start')
    s.text(x, 190, 'area: P(S = T ∩ C = F)', 13.5, ORANGE, 'start', 'bold')
    s.text(x, 214, '= 0.5 × 0.5 = 0.25', 13.5, ORANGE, 'start', 'bold')
    s.text(320, 306, 'a parent times its child given the parent is an area: width times height', 12.5, GREY)
    s.save('sweep-bn1-ex1-area.svg', OUT)


SPOS = {'C': (300, 70), 'S': (160, 170), 'R': (440, 170), 'W': (300, 270)}


def bn_factorised():
    s = Svg(640, 360, 'The sprinkler network with each node labelled by its own table: P(C) for Cloudy, which has no parents; '
                      'P(S given C) for Sprinkler and P(R given C) for Rain, whose parent is Cloudy; and P(W given S, R) for '
                      'WetGrass, whose parents are Sprinkler and Rain. The joint probability of all four is these four '
                      'multiplied together')
    for a, b in (('C', 'S'), ('C', 'R'), ('S', 'W'), ('R', 'W')):
        edge(s, SPOS[a], SPOS[b])
    labs = {'C': 'P(C)', 'S': 'P(S | C)', 'R': 'P(R | C)', 'W': 'P(W | S, R)'}
    off = {'C': (52, 5, 'start'), 'S': (-40, 5, 'end'), 'R': (40, 5, 'start'), 'W': (42, 5, 'start')}
    for k, (x, y) in SPOS.items():
        node(s, x, y, k)
        dx, dy, an = off[k]
        s.text(x + dx, y + dy, labs[k], 14, PURPLE, an, 'bold')
    s.text(320, 330, 'P(C, S, R, W) = P(C) × P(S | C) × P(R | C) × P(W | S, R)', 14, INK, weight='bold')
    s.text(320, 350, 'one factor per node: the node given only its parents', 12.5, GREY)
    s.save('sweep-bn-factorised.svg', OUT)


BPOS = {'B': (150, 70), 'E': (450, 70), 'A': (300, 160), 'J': (170, 260), 'M': (430, 260)}


def bn2_ex1_factors():
    f = {'J': 0.90, 'M': 0.70, 'A': 0.001, 'B': 1 - 0.001, 'E': 1 - 0.002}
    p = math.prod(f.values())
    assert round(p, 6) == 0.000628
    s = Svg(640, 370, 'Worked example 1 on the burglary network: each node gives one factor. John calls given the alarm, 0.90; '
                      'Mary calls given the alarm, 0.70; the alarm given no burglary and no earthquake, 0.001; no burglary, 0.999; '
                      'no earthquake, 0.998. Multiplied together: 0.000628')
    for a, b in (('B', 'A'), ('E', 'A'), ('A', 'J'), ('A', 'M')):
        edge(s, BPOS[a], BPOS[b])
    names = {'B': '¬B', 'E': '¬E', 'A': 'A', 'J': 'J', 'M': 'M'}
    labs = {'B': 'P(¬B) = 0.999', 'E': 'P(¬E) = 0.998', 'A': 'P(A | ¬B, ¬E) = 0.001', 'J': 'P(J | A) = 0.90',
            'M': 'P(M | A) = 0.70'}
    off = {'B': (-38, 5, 'end'), 'E': (38, 5, 'start'), 'A': (40, 5, 'start'), 'J': (-38, 5, 'end'), 'M': (38, 5, 'start')}
    for k, (x, y) in BPOS.items():
        node(s, x, y, names[k], RED if k in 'BE' else BLUE)
        dx, dy, an = off[k]
        s.text(x + dx, y + dy, labs[k], 13, PURPLE, an, 'bold')
    s.text(320, 330, '0.90 × 0.70 × 0.001 × 0.999 × 0.998 = 0.000628', 14, INK, weight='bold')
    s.text(320, 352, 'tiny, because a false alarm (0.001) is rare', 12.5, GREY)
    s.save('sweep-bn2-ex1-factors.svg', OUT)


def two_branch(name, title, root, branches, total, note=''):
    """branches: [(first edge label, middle node, second edge label, leaf text)]."""
    s = Svg(760, 300, title)
    box(s, 20, 120, 110, 50, root, PURPLE, 14)
    for i, (e1, mid, e2, leaf) in enumerate(branches):
        y = 60 + i * 150
        arrow(s, 132, 145, 236, y + 25, GREY, 1.6)
        s.text(176, 108 if i == 0 else 208, e1, 12.5, BLUE, 'end', 'bold')
        box(s, 240, y, 110, 50, mid, BLUE if i == 0 else GREY, 14)
        arrow(s, 352, y + 25, 440, y + 25, GREY, 1.6)
        s.text(396, y + 16, e2, 12.5, ORANGE, 'middle', 'bold')
        s.text(450, y + 30, leaf, 13.5, INK, 'start', 'bold')
    s.text(450, 160, total, 14, GREEN, 'start', 'bold')
    if note:
        s.text(380, 288, note, 12.5, GREY)
    s.save(name, OUT)


def bn2_john():
    pa = sum(pr(pb, b) * pr(pe, e) * {(1, 1): 0.95, (1, 0): 0.94, (0, 1): 0.29, (0, 0): 0.001}[(b, e)]
             for b in (1, 0) for e in (1, 0) for pb, pe in [(0.001, 0.002)])
    assert close(pa, 0.00251644, 1e-8)
    pj = 0.90 * pa + 0.05 * (1 - pa)
    assert round(0.90 * pa, 6) == 0.002265 and round(0.05 * (1 - pa), 6) == 0.049874 and round(pj, 5) == 0.05214
    two_branch('sweep-bn2-ex2-cases.svg',
               'Worked example 2 as two cases. John can call when the alarm has rung, with probability P(J given A) times '
               'P(A), or when it has not, P(J given not A) times P(not A). The two cases cannot both happen, so P(J) is '
               'their sum. P(A) is not in any table yet; step 2 finds it',
               'start', [('P(A)', 'alarm', 'P(J | A)', 'P(J | A) P(A)'),
                         ('P(¬A)', 'no alarm', 'P(J | ¬A)', 'P(J | ¬A) P(¬A)')],
               'P(J) = the two added', 'each path: multiply along it; then add the paths')
    two_branch('sweep-bn2-ex2-john.svg',
               'Worked example 2 with the numbers in. Alarm: 0.00251644 times 0.90 is 0.002265. No alarm: 0.99748 times 0.05 '
               'is 0.049874. Added, P(J) = 0.05214: almost all of John\'s calls come from the no-alarm path, because the alarm '
               'so rarely rings',
               'start', [('0.00251644', 'alarm', '× 0.90', f'= {0.90 * pa:.6f}'),
                         ('0.99748', 'no alarm', '× 0.05', f'= {0.05 * (1 - pa):.6f}')],
               f'P(J) = {pj:.5f}', 'the no-alarm path is 22 times bigger: John mostly calls by mistake')
    return pa


def bn2_alarm_cases(pa):
    rows = [('B, E', 0.95, 0.001, 0.002), ('¬B, E', 0.29, 0.999, 0.002), ('B, ¬E', 0.94, 0.001, 0.998),
            ('¬B, ¬E', 0.001, 0.999, 0.998)]
    prods = [a * b * c for _, a, b, c in rows]
    assert [round(p, 8) for p in prods] == [0.0000019, 0.00057942, 0.00093812, 0.00099700] and close(sum(prods), pa, 1e-15)
    s = Svg(760, 330, 'Worked example 2, step 2: the four ways the alarm can ring. Burglary and earthquake: 0.0000019, too '
                      'small to see. Earthquake only: 0.00057942. Burglary only: 0.00093812. Neither, a false alarm: 0.00099700, '
                      'the biggest. Added: P(A) = 0.00251644')
    P = Plot(s, 90, 260, 420, 200, (0, 4), (0, 0.0011))
    P.axes([], [], '', '', grid=True)
    for v, lab in ((0, '0'), (0.0005, '0.0005'), (0.001, '0.001')):
        s.text(P.X(0) - 7, P.Y(v) + 4, lab, 10.5, anchor='end')
        s.line(P.X(0), P.Y(v), P.X(4), P.Y(v), '#eef2f6', 1)
    for i, ((lab, a, b, c), p) in enumerate(zip(rows, prods)):
        x = P.X(i + 0.2)
        s.rect(x, P.Y(p), P.X(0.6) - P.X(0), max(P.Y(0) - P.Y(p), 1), [PURPLE, ORANGE, RED, GREY][i], opacity=0.8)
        s.text(P.X(i + 0.5), P.Y(p) - 8, f'{p:.8f}'.rstrip('0'), 11, INK, weight='bold')
        s.text(P.X(i + 0.5), 280, lab, 13, weight='bold')
        s.text(P.X(i + 0.5), 298, f'{a} × {b} × {c}', 10.5, GREY)
    s.text(530, 100, 'P(A) = sum of the four', 13.5, GREEN, 'start', 'bold')
    s.text(530, 124, f'= {pa:.8f}', 13.5, GREEN, 'start', 'bold')
    s.text(530, 170, 'the false alarm (¬B, ¬E) is', 12.5, GREY, 'start')
    s.text(530, 188, 'the biggest single case', 12.5, GREY, 'start')
    s.save('sweep-bn2-alarm-cases.svg', OUT)


def bn2_alarm_given_b():
    pab = 0.95 * 0.002 + 0.94 * 0.998
    assert close(pab, 0.94002)
    two_branch('sweep-bn2-ex3-alarm-given-b.svg',
               'Worked example 3, step 2: the alarm given a burglary, as two cases. With a burglary there may also be an '
               'earthquake: 0.002 times 0.95 is 0.0019. Or not: 0.998 times 0.94 is 0.93812. Added, P(A given B) = 0.94002',
               'burglary', [('E: 0.002', 'earthquake', '× 0.95', '= 0.0019'),
                            ('¬E: 0.998', 'no earthquake', '× 0.94', '= 0.93812')],
               f'P(A | B) = {pab:.5f}', 'the earthquake case hardly counts: earthquakes are rare too')


def sprinkler_leaves():
    out = []
    for c in (True, False):
        for sv in (True, False):
            for r in (True, False):
                p = 0.5 * pr(SPRINKLER['S'][c], sv) * pr(SPRINKLER['R'][c], r) * SPRINKLER['W'][(sv, r)]
                out.append((c, sv, r, p))
    return out


def bn2_joint_tree():
    leaves = sprinkler_leaves()
    tot = sum(p for *_, p in leaves)
    assert round(tot, 4) == 0.6471
    s = Svg(800, 380, 'P(W = T) by summing over every value of Cloudy, Sprinkler and Rain: a tree with 8 paths. Each path '
                      'multiplies P(C), P(S given C), P(R given C) and P(W = T given S, R). The paths give 0.0396, 0.009, 0.324, '
                      '0, 0.0495, 0.18, 0.045 and 0; their sum is 0.6471. Two paths are 0 because with neither sprinkler nor '
                      'rain the grass cannot be wet')
    xs = [60, 230, 420, 610]
    s.text(xs[0], 30, 'Cloudy', 12.5, GREY)
    s.text(xs[1], 30, 'Sprinkler', 12.5, GREY)
    s.text(xs[2], 30, 'Rain', 12.5, GREY)
    s.text(xs[3] + 60, 30, '× P(W = T | S, R)', 12.5, GREY)
    ys = [52 + i * 40 for i in range(8)]
    for i, (c, sv, r, p) in enumerate(leaves):
        y = ys[i]
        s.text(xs[2] + 20, y + 4, f'R = {"T" if r else "F"}  {fmt(pr(SPRINKLER["R"][c], r))}', 12, BLUE, 'start')
        s.text(xs[3] + 20, y + 4, f'× {fmt(SPRINKLER["W"][(sv, r)])} = {fmt(p, 4)}', 12.5, GREEN if p else GREY, 'start', 'bold')
    for j in range(4):
        y = (ys[2 * j] + ys[2 * j + 1]) / 2
        c, sv = leaves[2 * j][0], leaves[2 * j][1]
        s.text(xs[1] + 10, y + 4, f'S = {"T" if sv else "F"}  {fmt(pr(SPRINKLER["S"][c], sv))}', 12, ORANGE, 'start')
        for k in (0, 1):
            s.line(xs[1] + 100, y, xs[2] + 14, ys[2 * j + k], GREY, 1)
    for j in range(2):
        y = (ys[4 * j] + ys[4 * j + 3]) / 2
        s.text(xs[0], y + 4, f'C = {"T" if j == 0 else "F"}  0.5', 12.5, PURPLE, 'start', 'bold')
        for k in (0, 1):
            s.line(xs[0] + 80, y, xs[1] + 4, (ys[4 * j + 2 * k] + ys[4 * j + 2 * k + 1]) / 2, GREY, 1)
    s.line(xs[3] + 20, 362 - 22, xs[3] + 170, 362 - 22, INK, 1)
    s.text(xs[3] + 20, 362, f'sum: P(W = T) = {tot:.4f}', 13.5, GREEN, 'start', 'bold')
    s.text(260, 362, 'each path: multiply along it; then add all 8', 12.5, GREY)
    s.save('sweep-bn2-joint-tree.svg', OUT)
    return tot


def bn2_marginal_table():
    j = {(c, sv): 0.5 * pr(SPRINKLER['S'][c], sv) for c in (True, False) for sv in (True, False)}
    assert close([j[(True, True)], j[(True, False)], j[(False, True)], j[(False, False)]], [0.05, 0.45, 0.25, 0.25])
    st = j[(True, True)] + j[(False, True)]
    assert close(st, 0.30)
    s = Svg(700, 300, 'Summing out, on the joint table of Cloudy and Sprinkler from Bayesian Networks 1. The four cells are '
                      'P(C, S): cloudy and on 0.05, cloudy and off 0.45, clear and on 0.25, clear and off 0.25. Adding down the '
                      'S = T column sums out Cloudy: P(S = T) = 0.05 + 0.25 = 0.30. Adding along a row sums out Sprinkler: '
                      'P(C = T) = 0.05 + 0.45 = 0.5')
    x0, y0, cw, ch = 170, 60, 130, 56
    s.text(x0 + cw / 2, y0 - 12, 'S = T', 13, ORANGE, weight='bold')
    s.text(x0 + 1.5 * cw, y0 - 12, 'S = F', 13, GREY, weight='bold')
    s.text(x0 + 2 * cw + 60, y0 - 12, 'sum out S', 12.5, PURPLE, weight='bold')
    for i, c in enumerate((True, False)):
        s.text(x0 - 14, y0 + i * ch + ch / 2 + 5, f'C = {"T" if c else "F"}', 13, BLUE, 'end', 'bold')
        for k, sv in enumerate((True, False)):
            s.rect(x0 + k * cw, y0 + i * ch, cw, ch, ORANGE if sv else '#ffffff', stroke=INK, width=1.2,
                   opacity=0.25 if sv else 1)
            s.text(x0 + k * cw + cw / 2, y0 + i * ch + ch / 2 + 6, fmt(j[(c, sv)]), 16, weight='bold')
        s.text(x0 + 2 * cw + 60, y0 + i * ch + ch / 2 + 6, f'P(C = {"T" if c else "F"}) = {fmt(j[(c, True)] + j[(c, False)])}',
               13, PURPLE, weight='bold')
    s.text(x0 + cw / 2, y0 + 2 * ch + 28, f'P(S = T) = {fmt(st)}', 13.5, ORANGE, weight='bold')
    s.text(x0 + 1.5 * cw, y0 + 2 * ch + 28, f'P(S = F) = {fmt(1 - st)}', 13, GREY, weight='bold')
    s.text(x0 + cw / 2, y0 + 2 * ch + 48, 'sum out C: add down', 12, ORANGE)
    s.text(350, 280, 'P(X) = Σ_Y P(X, Y): keep the variable you want, add over every value of the one you drop', 12.5, GREY)
    s.save('sweep-bn2-marginal-table.svg', OUT)


def bn2_sum_cloudy():
    rows = []
    for sv in (True, False):
        for r in (True, False):
            cl = 0.5 * pr(0.1, sv) * pr(0.8, r)
            cr = 0.5 * pr(0.5, sv) * pr(0.2, r)
            rows.append((sv, r, cl, cr))
    assert close([v for *_, a, b in rows for v in (a, b)], [0.04, 0.05, 0.01, 0.20, 0.36, 0.05, 0.09, 0.20])
    assert close(sum(a + b for *_, a, b in rows), 1)
    s = Svg(760, 330, 'Worked example 4, step 1: summing out Cloudy for each of the four Sprinkler and Rain cases. Each bar is '
                      'the cloudy part plus the clear part. Both on: 0.04 + 0.05 = 0.09. Sprinkler only: 0.01 + 0.20 = 0.21. '
                      'Rain only: 0.36 + 0.05 = 0.41. Neither: 0.09 + 0.20 = 0.29. The four add to 1')
    P = Plot(s, 80, 260, 440, 200, (0, 4), (0, 0.45))
    P.axes([], [0, 0.1, 0.2, 0.3, 0.4], '', 'P(S, R)', grid=True)
    for i, (sv, r, cl, cr) in enumerate(rows):
        x, bw = P.X(i + 0.2), P.X(0.6) - P.X(0)
        s.rect(x, P.Y(cl), bw, P.Y(0) - P.Y(cl), BLUE, opacity=0.75)
        s.rect(x, P.Y(cl + cr), bw, P.Y(cl) - P.Y(cl + cr), ORANGE, opacity=0.75)
        s.text(P.X(i + 0.5), P.Y(cl + cr) - 8, f'{fmt(cl)} + {fmt(cr)} = {fmt(cl + cr)}', 11.5, INK, weight='bold')
        s.text(P.X(i + 0.5), 280, f'S = {"T" if sv else "F"}, R = {"T" if r else "F"}', 12.5, weight='bold')
    s.rect(560, 90, 16, 16, BLUE, opacity=0.75)
    s.text(584, 103, 'cloudy: 0.5 × P(S | C) × P(R | C)', 12, anchor='start')
    s.rect(560, 116, 16, 16, ORANGE, opacity=0.75)
    s.text(584, 129, 'clear: 0.5 × P(S | ¬C) × P(R | ¬C)', 12, anchor='start')
    s.text(560, 180, 'the four bars add to 1:', 12.5, GREY, 'start')
    s.text(560, 198, 'one of the four cases', 12.5, GREY, 'start')
    s.text(560, 216, 'always happens', 12.5, GREY, 'start')
    s.save('sweep-bn2-sum-cloudy.svg', OUT)


def naive_bayes():
    for fn in (nb_score_chain, nb2_dataset, nb2_bag_of_words, nb3_priors, nb3_smoothing, nb4_pipeline):
        fn()


def bayes_nets():
    for fn in (bn_bayes_grid, bn_bayes_overlap, bn1_ex1_area, bn_factorised, bn2_ex1_factors):
        fn()
    pa = bn2_john()
    bn2_alarm_cases(pa)
    bn2_alarm_given_b()
    bn2_joint_tree()
    bn2_marginal_table()
    bn2_sum_cloudy()


# ---------------------------------------------------------------- kernels, clustering, ILP, pattern recognition

def kernel_dot():
    x, y = (1, 2), (3, 1)
    prods = [a * b for a, b in zip(x, y)]
    assert prods == [3, 2] and sum(prods) == 5
    s = Svg(760, 300, 'What a kernel computes. The long way: map x and y with phi into more numbers, then take the dot product '
                      'of the two long lists. The kernel K(x, y) jumps straight to that same number. A dot product itself, on '
                      'x = (1, 2) and y = (3, 1): multiply position by position, 1 × 3 = 3 and 2 × 1 = 2, then add: 5')
    box(s, 20, 40, 120, 44, 'x and y', PURPLE, 14)
    arrow(s, 142, 62, 214, 62, GREY, 1.6)
    s.text(178, 52, 'φ', 15, BLUE, weight='bold')
    box(s, 218, 40, 170, 44, 'φ(x) and φ(y)', BLUE, 14, None)
    arrow(s, 390, 62, 462, 62, GREY, 1.6)
    s.text(426, 52, 'dot', 13, BLUE, weight='bold')
    box(s, 466, 40, 120, 44, 'one number', GREEN, 14)
    s.path('M 80 86 Q 300 150 520 88', ORANGE, 2, dash='6 4')
    s.text(300, 140, 'K(x, y): the same number, without building φ(x) and φ(y)', 12.5, ORANGE, weight='bold')
    s.text(303, 32, 'more numbers per point: more axes', 11.5, GREY)
    s.text(380, 182, 'a dot product, position by position', 13, INK, weight='bold')
    for i, (a, b, p) in enumerate(zip(x, y, prods)):
        cx = 250 + i * 150
        s.rect(cx - 50, 200, 46, 34, FILL, stroke=BLUE)
        s.text(cx - 27, 223, str(a), 15, weight='bold')
        s.text(cx + 4, 223, '×', 14, GREY)
        s.rect(cx + 14, 200, 46, 34, '#fef3c7', stroke=ORANGE)
        s.text(cx + 37, 223, str(b), 15, weight='bold')
        s.text(cx + 5, 258, f'= {p}', 14, INK, weight='bold')
    s.text(325, 258, '+', 15, GREY)
    s.text(560, 258, f'= {sum(prods)}', 16, GREEN, 'start', 'bold')
    s.text(380, 288, 'x = (1, 2) and y = (3, 1): 1 × 3 + 2 × 1 = 5', 12.5, GREY)
    s.save('sweep-km-kernel-dot.svg', OUT)


def silhouette_cases():
    cases = [(2, 5), (4, 3)]
    sv = [(b - a) / max(a, b) for a, b in cases]
    assert close(sv, [0.6, -0.25])
    s = Svg(760, 330, 'Silhouette, worked by hand. For each point, a is the average distance to its own cluster and b the '
                      'average distance to the nearest other cluster. Point 1: a = 2, b = 5, so s = (5 − 2) / 5 = 0.6: much '
                      'closer to its own cluster. Point 2: a = 4, b = 3, so s = (3 − 4) / 4 = −0.25: closer to the other '
                      'cluster, probably in the wrong one. The scale runs from −1 (wrong cluster) through 0 (on the border) to 1')
    for i, ((a, b), v) in enumerate(zip(cases, sv)):
        y = 50 + i * 90
        s.text(20, y + 10, f'point {i + 1}', 13.5, INK, 'start', 'bold')
        sc = 50
        s.rect(110, y - 4, a * sc, 16, BLUE, opacity=0.75)
        s.text(110 + a * sc + 8, y + 9, f'a = {a}  (own cluster)', 12.5, BLUE, 'start')
        s.rect(110, y + 18, b * sc, 16, ORANGE, opacity=0.75)
        s.text(110 + b * sc + 8, y + 31, f'b = {b}  (nearest other)', 12.5, ORANGE, 'start')
        s.text(560, y + 22, f's = ({b} − {a}) / {max(a, b)} = {fmt(v)}', 14, GREEN if v > 0 else RED, 'start', 'bold')
    P = Plot(s, 110, 270, 540, 0, (-1, 1), (0, 1))
    s.line(P.X(-1), 270, P.X(1), 270, INK, 1.4)
    for t, lab in ((-1, '−1: wrong cluster'), (0, '0: on the border'), (1, '1: well inside')):
        s.line(P.X(t), 264, P.X(t), 276, INK, 1.4)
        s.text(P.X(t), 296, lab, 12, GREY)
    for v in sv:
        col = GREEN if v > 0 else RED
        s.circle(P.X(v), 270, 7, col)
        s.text(P.X(v), 254, fmt(v), 13, col, weight='bold')
    s.text(380, 322, 's = (b − a) / max(a, b): positive when the point sits nearer its own cluster', 12.5, GREY)
    s.save('sweep-km-silhouette-cases.svg', OUT)


def dbscan(pts, eps, minpts):
    n = len(pts)
    nb = [[j for j in range(n) if math.dist(pts[i], pts[j]) <= eps] for i in range(n)]
    lab, c = [None] * n, 0
    for i in range(n):
        if lab[i] is not None or len(nb[i]) < minpts:
            continue
        lab[i], stack = c, list(nb[i])
        while stack:
            j = stack.pop()
            if lab[j] is None or lab[j] == -1:
                lab[j] = c
                if len(nb[j]) >= minpts:
                    stack += nb[j]
        c += 1
    return [-1 if v is None else v for v in lab], c


def cluster_density():
    import random
    rnd = random.Random(1)
    ring = [(5 + 3.2 * math.cos(t) + rnd.gauss(0, 0.15), 5 + 3.2 * math.sin(t) + rnd.gauss(0, 0.15))
            for t in [2 * math.pi * k / 46 for k in range(46)]]
    blob = [(5 + rnd.gauss(0, 0.4), 5 + rnd.gauss(0, 0.4)) for _ in range(22)]
    noise = [(0.6, 9.3), (9.4, 0.7), (9.3, 9.2), (0.8, 1.0)]
    pts = ring + blob + noise
    lab, k = dbscan(pts, 0.9, 3)
    nnoise = lab.count(-1)
    assert k == 2 and nnoise == 4 and len(set(lab[:46])) == 1 and len(set(lab[46:68])) == 1, (k, nnoise)
    s = Svg(640, 330, f'Density-based clustering, measured with DBSCAN written out in the script (radius 0.9, at least 3 '
                      f'neighbours). A ring of 46 points around a blob of 22, plus 4 scattered points. DBSCAN finds {k} '
                      f'clusters, the ring and the blob, without being told how many, and labels the {nnoise} lonely points '
                      f'as noise. K-means could not find a ring: it always makes round groups around a centre')
    P = Plot(s, 30, 310, 290, 290, (0, 10), (0, 10))
    cols = [BLUE, ORANGE]
    for (x, y), l in zip(pts, lab):
        if l == -1:
            s.text(P.X(x), P.Y(y) + 5, '×', 16, GREY, weight='bold')
        else:
            s.circle(P.X(x), P.Y(y), 4.5, cols[l])
    s.text(350, 80, f'{k} clusters, found from crowding:', 13.5, INK, 'start', 'bold')
    s.circle(360, 106, 5, BLUE)
    s.text(374, 111, 'the ring (46 points)', 13, BLUE, 'start')
    s.circle(360, 132, 5, ORANGE)
    s.text(374, 137, 'the blob (22 points)', 13, ORANGE, 'start')
    s.text(356, 165, '×', 16, GREY, weight='bold')
    s.text(374, 163, f'noise ({nnoise} points)', 13, GREY, 'start')
    s.text(350, 210, 'nobody said "2"; the ring is not round', 12.5, GREY, 'start')
    s.text(350, 228, 'around a centre, so k-means would cut it', 12.5, GREY, 'start')
    s.text(350, 266, 'measured: DBSCAN, radius 0.9,', 12, GREY, 'start')
    s.text(350, 282, 'at least 3 neighbours', 12, GREY, 'start')
    s.save('sweep-cl-density.svg', OUT)


def cluster_dendrogram():
    pts = {'1': 1, '2': 2, '4': 4, '9': 9, '10': 10}
    groups = {k: [v] for k, v in pts.items()}
    merges = []
    while len(groups) > 1:
        best = min(((a, b) for a in groups for b in groups if a < b),
                   key=lambda ab: min(abs(x - y) for x in groups[ab[0]] for y in groups[ab[1]]))
        a, b = best
        h = min(abs(x - y) for x in groups[a] for y in groups[b])
        merges.append((a, b, h))
        groups[a + '+' + b] = groups.pop(a) + groups.pop(b)
    assert [m[2] for m in merges] == [1, 1, 2, 5]
    s = Svg(700, 320, 'Hierarchical clustering, bottom-up, on five values: 1, 2, 4, 9 and 10. Each step joins the two closest '
                      'groups. First 1 and 2 (distance 1) and 9 and 10 (distance 1), then 4 joins 1 and 2 (distance 2), last the '
                      'two big groups join (distance 5). The dendrogram records every join at its height; cutting it at height 3 '
                      'gives two clusters')
    xs = {'1': 80, '2': 150, '4': 230, '9': 360, '10': 430}
    Y = lambda h: 270 - h * 42
    for k, x in xs.items():
        s.circle(x, 270, 6, BLUE)
        s.text(x, 296, k, 14, weight='bold')
    pos = dict((k, (x, 270)) for k, x in xs.items())
    for i, (a, b, h) in enumerate(merges):
        (xa, ya), (xb, yb) = pos[a], pos[b]
        y = Y(h)
        col = [PURPLE, PURPLE, ORANGE, GREEN][i]
        s.line(xa, ya, xa, y, col, 2)
        s.line(xb, yb, xb, y, col, 2)
        s.line(xa, y, xb, y, col, 2)
        s.text((xa + xb) / 2, y - 6, f'join at {h}', 11.5, col, weight='bold')
        pos[a + '+' + b] = ((xa + xb) / 2, y)
    s.line(40, Y(3), 470, Y(3), RED, 1.5, '6 4')
    s.text(476, Y(3) + 4, 'cut at 3: two clusters', 12.5, RED, 'start', 'bold')
    s.text(520, 196, 'steps, closest first:', 12.5, INK, 'start', 'bold')
    for i, (a, b, h) in enumerate(merges):
        s.text(520, 218 + i * 20, f'{i + 1}. {{{a.replace("+", ", ")}}} + {{{b.replace("+", ", ")}}}', 12, GREY, 'start')
    s.save('sweep-cl-dendrogram.svg', OUT)


def gauss(x, mu, var):
    return math.exp(-(x - mu) ** 2 / (2 * var)) / math.sqrt(2 * math.pi * var)


def cluster_gmm():
    pa, pb = gauss(3, 2, 1), gauss(3, 5, 1)
    ra = pa / (pa + pb)
    assert round(ra, 3) == 0.818
    s = Svg(700, 300, 'Distribution-based clustering on one feature. The data is modelled as two bell curves, cluster A '
                      'centred on 2 and cluster B centred on 5, both with variance 1. A point at 3 lies under both curves: '
                      'A\'s curve is 0.242 high there and B\'s 0.054, so the point belongs to A with probability 0.818 and to B '
                      'with 0.182. Membership is a probability, not a hard yes or no')
    P = Plot(s, 50, 250, 420, 200, (-1, 8), (0, 0.45))
    P.axes([0, 2, 3, 5, 7], [], '', '')
    xs = [-1 + i * 0.05 for i in range(181)]
    s.path(plot_path(P.X, P.Y, xs, [gauss(x, 2, 1) for x in xs]), BLUE, 2.5)
    s.path(plot_path(P.X, P.Y, xs, [gauss(x, 5, 1) for x in xs]), ORANGE, 2.5)
    s.line(P.X(3), P.Y(0), P.X(3), P.Y(pa), GREY, 1.4, '5 4')
    s.circle(P.X(3), P.Y(pa), 5, BLUE)
    s.circle(P.X(3), P.Y(pb), 5, ORANGE)
    s.text(P.X(3) + 8, P.Y(pa) - 4, f'{pa:.3f}', 12, BLUE, 'start', 'bold')
    s.text(P.X(3) + 8, P.Y(pb) - 4, f'{pb:.3f}', 12, ORANGE, 'start', 'bold')
    s.text(P.X(2), P.Y(0.42), 'cluster A', 12.5, BLUE, weight='bold')
    s.text(P.X(5), P.Y(0.42), 'cluster B', 12.5, ORANGE, weight='bold')
    s.text(500, 110, 'the point at 3 belongs', 13, INK, 'start', 'bold')
    s.text(500, 132, f'to A with {ra:.3f}', 13, BLUE, 'start', 'bold')
    s.text(500, 154, f'to B with {1 - ra:.3f}', 13, ORANGE, 'start', 'bold')
    s.text(500, 190, f'{pa:.3f} / ({pa:.3f} + {pb:.3f})', 12, GREY, 'start')
    s.save('sweep-cl-gmm.svg', OUT)


def cluster_fuzzy():
    c1, c2 = 2, 8
    xs = [3, 5, 7]
    u = [1 / (1 + (abs(x - c1) / abs(x - c2)) ** 2) for x in xs]
    assert [round(v, 2) for v in u] == [0.96, 0.5, 0.04]
    s = Svg(700, 300, 'Fuzzy clustering, as fuzzy c-means scores it, with centres at 2 and 8. A point at 3 belongs 0.96 to '
                      'the left cluster and 0.04 to the right; a point at 5, exactly between, belongs 0.5 to each; a point at 7 '
                      'belongs 0.04 to the left and 0.96 to the right. Each point\'s memberships add to 1')
    P = Plot(s, 60, 120, 580, 0, (0, 10), (0, 1))
    s.line(P.X(0), 120, P.X(10), 120, INK, 1.4)
    for c, col, lab in ((c1, BLUE, 'centre 1'), (c2, ORANGE, 'centre 2')):
        s.text(P.X(c), 126, '+', 26, col, weight='bold')
        s.text(P.X(c), 90, f'{lab} at {c}', 12.5, col, weight='bold')
    for x, v in zip(xs, u):
        s.circle(P.X(x), 120, 6, PURPLE)
        s.text(P.X(x), 146, str(x), 12.5, PURPLE, weight='bold')
        s.rect(P.X(x) - 50, 170, 100, 22, ORANGE, opacity=0.75)
        s.rect(P.X(x) - 50, 170, 100 * v, 22, BLUE, opacity=0.8)
        s.text(P.X(x), 212, f'{v:.2f} | {1 - v:.2f}', 13, INK, weight='bold')
    s.text(350, 250, 'blue: membership of cluster 1;  orange: membership of cluster 2;  each pair adds to 1', 12.5, GREY)
    s.text(350, 270, 'membership = 1 / (1 + (distance to 1 ÷ distance to 2)²), the fuzzy c-means rule with m = 2', 12, GREY)
    s.save('sweep-cl-fuzzy.svg', OUT)


def ilp_family():
    parent = {('ada', 'bola'), ('ada', 'ngozi'), ('bola', 'chidi'), ('ngozi', 'emeka')}
    people = {p for pair in parent for p in pair}

    def gp(x, y):
        return any((x, z) in parent and (z, y) in parent for z in people)
    pos, neg = [('ada', 'chidi'), ('ada', 'emeka')], [('bola', 'emeka'), ('chidi', 'ada')]
    assert all(gp(*e) for e in pos) and not any(gp(*e) for e in neg)
    s = Svg(780, 340, 'The four parts of an ILP problem on a small family. Background knowledge B: parent facts, Ada is '
                      'parent of Bola and Ngozi, Bola of Chidi, Ngozi of Emeka. Positive examples: Ada is grandparent of Chidi '
                      'and of Emeka. Negative examples: Bola is not grandparent of Emeka, Chidi is not grandparent of Ada. The '
                      'learned hypothesis H, grandparent(X, Y) if parent(X, Z) and parent(Z, Y), covers both positives and '
                      'neither negative')
    pos_xy = {'ada': (150, 60), 'bola': (80, 150), 'ngozi': (220, 150), 'chidi': (80, 240), 'emeka': (220, 240)}
    for a, b in parent:
        (x1, y1), (x2, y2) = pos_xy[a], pos_xy[b]
        arrow(s, x1, y1 + 18, x2, y2 - 20, GREY, 1.6)
    for k, (x, y) in pos_xy.items():
        box(s, x - 40, y - 17, 80, 34, k.title(), BLUE, 13)
    s.path('M 110 66 Q -40 150 58 222', GREEN, 2, dash='6 4')
    s.path('M 190 66 Q 340 150 242 222', GREEN, 2, dash='6 4')
    s.text(150, 300, 'B: parent facts (grey arrows)', 12.5, GREY)
    s.text(150, 318, 'green: grandparent, as the rule finds it', 12.5, GREEN)
    x = 340
    s.text(x, 60, 'E+ (must be covered)', 13, GREEN, 'start', 'bold')
    s.text(x, 82, 'grandparent(ada, chidi)   ✓', 13, INK, 'start')
    s.text(x, 102, 'grandparent(ada, emeka)   ✓', 13, INK, 'start')
    s.text(x, 140, 'E− (must not be covered)', 13, RED, 'start', 'bold')
    s.text(x, 162, 'grandparent(bola, emeka)   not covered', 13, INK, 'start')
    s.text(x, 182, 'grandparent(chidi, ada)    not covered', 13, INK, 'start')
    s.text(x, 222, 'H, the learned rule', 13, PURPLE, 'start', 'bold')
    s.rect(x - 6, 232, 430, 32, '#ede9fe', stroke=PURPLE)
    s.text(x + 4, 253, 'grandparent(X, Y) :- parent(X, Z), parent(Z, Y).', 13.5, INK, 'start', 'bold')
    s.text(x, 290, 'read ":-" as "if": X is a grandparent of Y if X is a', 12, GREY, 'start')
    s.text(x, 306, 'parent of some Z who is a parent of Y', 12, GREY, 'start')
    s.save('sweep-ilp-family.svg', OUT)


def pr_structural():
    s = Svg(760, 300, 'A structural model sees a pattern as parts and how they fit. The letter A is three primitives, two '
                      'slanted strokes and one flat stroke, with rules: the slanted strokes meet at the top, and the flat stroke '
                      'joins them in the middle. A house is a triangle above a square, sharing its top edge. Recognising means '
                      'finding the parts and checking the rules')
    # letter A
    s.path('M 60 230 L 110 60 L 160 230', INK, 6)
    s.line(82, 160, 138, 160, INK, 6)
    s.text(110, 262, 'the letter A', 13, weight='bold')
    arrow(s, 180, 150, 220, 150, GREY, 1.6)
    s.line(240, 120, 262, 60, BLUE, 5)
    s.text(251, 140, 'stroke /', 11.5, BLUE)
    s.line(300, 60, 322, 120, ORANGE, 5)
    s.text(311, 140, 'stroke \\', 11.5, ORANGE)
    s.line(350, 90, 390, 90, GREEN, 5)
    s.text(370, 112, 'stroke —', 11.5, GREEN)
    s.text(320, 180, '/ and \\ meet at the top', 12, INK)
    s.text(320, 198, '— joins them in the middle', 12, INK)
    s.text(320, 236, 'parts + rules = A', 13, PURPLE, weight='bold')
    # house
    s.path('M 520 130 L 590 70 L 660 130 Z', ORANGE, 3, fill='#fef3c7')
    s.rect(530, 130, 120, 90, FILL, stroke=BLUE, width=3)
    s.text(590, 252, 'a house: a triangle above', 12.5, INK)
    s.text(590, 270, 'a square, sharing its top edge', 12.5, INK)
    s.line(450, 40, 450, 280, LIGHT, 1.5)
    s.save('sweep-pr-structural.svg', OUT)


def pr_three_models():
    s = Svg(780, 300, 'One handwritten letter A, described three ways. Statistical: a few measured numbers, such as height, '
                      'width and number of strokes, compared with each class\'s typical values. Structural: parts and rules, two '
                      'slanted strokes meeting at the top joined by a flat one. Neural: the raw pixels go into a network whose '
                      'learned weights output A; nobody writes the rules')
    heads = [('statistical', 'numbers and probabilities', BLUE), ('structural', 'parts and rules', ORANGE),
             ('neural', 'learned weights', PURPLE)]
    for i, (h, sub, col) in enumerate(heads):
        x = 20 + i * 255
        s.rect(x, 30, 235, 240, col, stroke=col, width=1.5, opacity=0.06)
        s.text(x + 117, 56, h, 15, col, weight='bold')
        s.text(x + 117, 76, sub, 12, GREY)
    # statistical
    for j, (k, v) in enumerate((('height', '5.1 cm'), ('width', '4.2 cm'), ('strokes', '3'), ('closed loops', '1'))):
        s.text(45, 116 + j * 26, k, 13, INK, 'start')
        s.text(230, 116 + j * 26, v, 13, BLUE, 'end', 'bold')
    s.text(137, 240, 'closest to class A\'s averages', 12, GREY)
    # structural
    s.path('M 320 200 L 352 110 L 384 200', ORANGE, 4)
    s.line(334, 160, 370, 160, ORANGE, 4)
    s.text(448, 130, '/ and \\ meet', 12, INK)
    s.text(448, 148, 'at the top;', 12, INK)
    s.text(448, 166, '— in the middle', 12, INK)
    s.text(392, 240, 'the parts fit the rule for A', 12, GREY)
    # neural
    for r in range(5):
        for c in range(5):
            on = (r, c) in {(0, 2), (1, 1), (1, 3), (2, 1), (2, 2), (2, 3), (3, 0), (3, 4), (4, 0), (4, 4)}
            s.rect(545 + c * 11, 110 + r * 11, 10, 10, PURPLE if on else '#ffffff', stroke=LIGHT, opacity=0.8 if on else 1)
    for k in range(3):
        s.circle(640, 115 + k * 22, 7, '#ede9fe', stroke=PURPLE)
        s.line(602, 138, 633, 115 + k * 22, GREY, 0.8)
        s.line(647, 115 + k * 22, 690, 137, GREY, 0.8)
    s.circle(697, 137, 9, '#ede9fe', stroke=PURPLE)
    s.text(728, 142, 'A', 16, PURPLE, weight='bold')
    s.text(647, 240, 'pixels in, A out; no rules', 12, GREY)
    s.save('sweep-pr-three-models.svg', OUT)


def pnp_gaussian_verdict():
    A, B = [1, 2, 2, 9, 10], [5, 5, 6, 6, 7]

    def mv(d):
        m = sum(d) / len(d)
        return m, sum((v - m) ** 2 for v in d) / len(d)
    (ma, va), (mb, vb) = mv(A), mv(B)
    pa, pb = gauss(7.5, ma, va), gauss(7.5, mb, vb)
    assert close((ma, va, mb, vb), (4.8, 14.96, 5.8, 0.56)) and round(pa, 3) == 0.081 and round(pb, 3) == 0.040
    s = Svg(720, 320, 'The Gaussian\'s verdict at x = 7.5. Class A\'s points, 1, 2, 2, 9 and 10, give a wide bell with mean 4.8 '
                      'and variance 14.96; class B\'s points, 5, 5, 6, 6 and 7, a narrow one with mean 5.8 and variance 0.56. At '
                      '7.5 the A curve is 0.081 high and the B curve 0.040, so the parametric classifier says A, even though '
                      'the nearest point, 7, is a B')
    P = Plot(s, 60, 260, 440, 210, (0, 11), (0, 0.6))
    P.axes(range(0, 12), [0, 0.2, 0.4, 0.6], '', '')
    xs = [i * 0.05 for i in range(221)]
    s.path(plot_path(P.X, P.Y, xs, [gauss(x, ma, va) for x in xs]), BLUE, 2.5)
    s.path(plot_path(P.X, P.Y, xs, [gauss(x, mb, vb) for x in xs]), ORANGE, 2.5)
    for v in A:
        s.circle(P.X(v), P.Y(0) - 6 - 9 * A[:A.index(v)].count(v), 4.5, BLUE)
    for i, v in enumerate(B):
        s.circle(P.X(v), P.Y(0) - 6 - 9 * B[:i].count(v), 4.5, ORANGE)
    s.line(P.X(7.5), P.Y(0), P.X(7.5), P.Y(0.5), GREY, 1.4, '5 4')
    s.text(P.X(7.5), P.Y(0.52), 'x = 7.5', 12, GREY, weight='bold')
    s.circle(P.X(7.5), P.Y(pa), 5, BLUE)
    s.circle(P.X(7.5), P.Y(pb), 5, ORANGE)
    s.text(530, 90, f'A: μ = {fmt(ma)}, σ² = {fmt(va)}', 13, BLUE, 'start', 'bold')
    s.text(530, 112, f'p(7.5) = {pa:.3f}', 13, BLUE, 'start')
    s.text(530, 150, f'B: μ = {fmt(mb)}, σ² = {fmt(vb)}', 13, ORANGE, 'start', 'bold')
    s.text(530, 172, f'p(7.5) = {pb:.3f}', 13, ORANGE, 'start')
    s.text(530, 214, 'A is higher: the verdict is A', 13, INK, 'start', 'bold')
    s.text(530, 236, 'but the nearest point (7) is B', 12.5, RED, 'start')
    s.text(280, 300, 'dots: the training points; curves: the Gaussian fitted to each class', 12.5, GREY)
    s.save('sweep-pnp-gaussian-verdict.svg', OUT)


def kappa_line():
    po, pe = 0.70, 0.50
    k = (po - pe) / (1 - pe)
    assert close(k, 0.40)
    s = Svg(720, 250, 'Kappa as two gaps on the accuracy scale from 0 to 1, for a classifier with observed agreement 0.70 '
                      'and chance agreement 0.50. The gain over chance is 0.70 − 0.50 = 0.20. The most it could have gained '
                      'is 1 − 0.50 = 0.50. Kappa is the first gap over the second: 0.20 / 0.50 = 0.40')
    P = Plot(s, 60, 140, 600, 0, (0, 1), (0, 1))
    s.line(P.X(0), 140, P.X(1), 140, INK, 2)
    for t in (0, 0.25, 0.5, 0.75, 1):
        s.line(P.X(t), 134, P.X(t), 146, INK, 1.4)
        s.text(P.X(t), 166, fmt(t), 12)
    s.rect(P.X(pe), 100, P.X(1) - P.X(pe), 18, LIGHT, stroke=GREY)
    s.text((P.X(pe) + P.X(1)) / 2, 92, f'the most it could gain: 1 − {fmt(pe)} = {fmt(1 - pe)}', 12.5, GREY, weight='bold')
    s.rect(P.X(pe), 100, P.X(po) - P.X(pe), 18, GREEN, opacity=0.8)
    s.text((P.X(pe) + P.X(po)) / 2, 132, f'{fmt(po - pe)}', 12.5, GREEN, weight='bold')
    s.circle(P.X(pe), 140, 6, ORANGE)
    s.text(P.X(pe), 190, f'p_e = {fmt(pe)}: chance', 12.5, ORANGE, weight='bold')
    s.circle(P.X(po), 140, 6, BLUE)
    s.text(P.X(po) + 6, 190, f'p_o = {fmt(po)}: observed', 12.5, BLUE, 'start', 'bold')
    s.text(360, 232, f'κ = gain ÷ possible gain = {fmt(po - pe)} / {fmt(1 - pe)} = {fmt(k)}', 14, INK, weight='bold')
    s.save('sweep-pnp-kappa-line.svg', OUT)


def other_classical():
    for fn in (kernel_dot, silhouette_cases, cluster_density, cluster_dendrogram, cluster_gmm, cluster_fuzzy, ilp_family,
               pr_structural, pr_three_models, pnp_gaussian_verdict, kappa_line):
        fn()


# ---------------------------------------------------------------- the later sections (04, 07, 09–13)

def ev_spread():
    A, B = [48, 51, 49, 50, 52], [10, 90, 50, 5, 95]

    def stats(d):
        m = sum(d) / len(d)
        v = sum((x - m) ** 2 for x in d) / len(d)
        return m, v, math.sqrt(v)
    (ma, va, sa), (mb, vb, sb) = stats(A), stats(B)
    assert ma == mb == 50 and va == 2 and vb == 1450 and round(sa, 2) == 1.41 and round(sb, 1) == 38.1
    s = Svg(720, 300, 'Two sets with the same mean, 50, and very different spread. Set A, 48, 51, 49, 50 and 52, sits tight '
                      'round the mean: variance 2, standard deviation 1.41. Set B, 10, 90, 50, 5 and 95, is scattered: variance '
                      '1450, standard deviation 38.1. The shaded band is one standard deviation either side of the mean')
    for i, (d, m, v, sd, col, lab) in enumerate(((A, ma, va, sa, BLUE, 'A'), (B, mb, vb, sb, ORANGE, 'B'))):
        y = 90 + i * 110
        P = Plot(s, 60, y, 440, 0, (0, 100), (0, 1))
        s.rect(P.X(max(0, m - sd)), y - 26, P.X(min(100, m + sd)) - P.X(max(0, m - sd)), 40, col, opacity=0.12)
        s.line(P.X(0), y, P.X(100), y, INK, 1.4)
        for t in range(0, 101, 25):
            s.line(P.X(t), y - 4, P.X(t), y + 4, INK, 1.2)
            s.text(P.X(t), y + 20, str(t), 11)
        s.line(P.X(m), y - 32, P.X(m), y + 8, INK, 1.5, '4 3')
        for x in d:
            s.circle(P.X(x), y - 10, 6, col)
        s.text(20, y - 5, lab, 16, col, 'start', 'bold')
        s.text(530, y - 22, f'mean {fmt(m)}', 13, INK, 'start', 'bold')
        s.text(530, y - 2, f'variance {fmt(v)}', 13, col, 'start', 'bold')
        s.text(530, y + 18, f'std dev {sd:.3g}', 13, col, 'start', 'bold')
    s.text(360, 286, 'standard deviation = √variance, back in the units of the data', 12.5, GREY)
    s.save('sweep-ev-spread.svg', OUT)


def mat(s, x, y, M, hi_row=None, hi_col=None, hi_cell=None, col=BLUE, c=26):
    for i, row in enumerate(M):
        for j, v in enumerate(row):
            on = (i == hi_row) or (j == hi_col) or ((i, j) == hi_cell)
            s.rect(x + j * c, y + i * c, c, c, col if on else '#ffffff', stroke=GREY, opacity=0.3 if on else 1)
            s.text(x + j * c + c / 2, y + i * c + c / 2 + 5, str(v), 13, INK, weight='bold' if on else 'normal')


def mm_stages():
    X, Y = [[1, 2], [3, 4]], [[5, 6], [7, 8]]
    R = [[sum(X[i][k] * Y[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    assert R == [[19, 22], [43, 50]]
    W, x = [[1, 0], [0, -1], [2, 1]], [2, 3]
    assert [sum(a * b for a, b in zip(r, x)) for r in W] == [2, -3, 7]
    s = Svg(780, 330, 'X times Y, one entry at a time. Each entry of the result is the dot product of one row of X with one '
                      'column of Y. Row 0 with column 0: 1 × 5 + 2 × 7 = 19. Row 0 with column 1: 1 × 6 + 2 × 8 = 22. Row 1 '
                      'with column 0: 3 × 5 + 4 × 7 = 43. Row 1 with column 1: 3 × 6 + 4 × 8 = 50')
    for n, (i, j) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
        x0, y0 = 20 + (n % 2) * 385, 30 + (n // 2) * 150
        s.text(x0, y0 + 10, f'row {i} · column {j}', 12.5, GREY, 'start', 'bold')
        mat(s, x0, y0 + 24, X, hi_row=i, col=BLUE)
        s.text(x0 + 64, y0 + 55, '·', 18)
        mat(s, x0 + 76, y0 + 24, Y, hi_col=j, col=ORANGE)
        s.text(x0 + 144, y0 + 55, '=', 16)
        mat(s, x0 + 158, y0 + 24, R if n == 3 else [[R[a][b] if (a, b) <= (i, j) else '' for b in range(2)] for a in range(2)],
            hi_cell=(i, j), col=GREEN)
        terms = ' + '.join(f'{X[i][k]} × {Y[k][j]}' for k in range(2))
        s.text(x0 + 230, y0 + 55, f'{terms} = {R[i][j]}', 13, INK, 'start', 'bold')
    s.text(390, 318, 'four entries, four separate dot products: none waits for another, which is why a GPU can do them at once',
           12.5, GREY)
    s.save('sweep-mm-stages.svg', OUT)


def loss2(w):
    return w[0] ** 2 + 3 * w[1] ** 2


def grad2(w):
    return (2 * w[0], 6 * w[1])


def contour_plot(s, P, levels):
    for c in levels:
        a, b = math.sqrt(c), math.sqrt(c / 3)
        s.add(f'<ellipse cx="{P.X(0):.1f}" cy="{P.Y(0):.1f}" rx="{P.X(a) - P.X(0):.1f}" ry="{P.Y(0) - P.Y(b):.1f}" '
              f'fill="none" stroke="#cbd5e1" stroke-width="1.3"/>')
    s.circle(P.X(0), P.Y(0), 4, GREEN)


def grad_contour():
    w = (2, 1)
    g = grad2(w)
    step = (w[0] - 0.1 * g[0], w[1] - 0.1 * g[1])
    assert g == (4, 6) and loss2(w) == 7 and close(step, (1.6, 0.4)) and close(loss2(step), 3.04)
    s = Svg(720, 330, 'A loss with two parameters, loss = w1 squared + 3 w2 squared, drawn as contour lines, rings of equal '
                      'loss around the lowest point at the centre. At w = (2, 1) the loss is 7 and the gradient is (4, 6): it '
                      'points straight uphill, across the rings. A step of 0.1 times the gradient in the opposite direction '
                      'moves w to (1.6, 0.4), where the loss is 3.04')
    P = Plot(s, 40, 300, 400, 250, (-4, 4), (-2.5, 2.5))
    contour_plot(s, P, [1, 3.04, 7, 12])
    s.line(P.X(-4), P.Y(0), P.X(4), P.Y(0), LIGHT, 1)
    s.line(P.X(0), P.Y(-2.5), P.X(0), P.Y(2.5), LIGHT, 1)
    s.text(P.X(3.9), P.Y(0) - 6, 'w1', 12, GREY, 'end')
    s.text(P.X(0) + 6, P.Y(2.35), 'w2', 12, GREY, 'start')
    arrow(s, P.X(w[0]), P.Y(w[1]), P.X(w[0] + 0.25 * g[0]), P.Y(w[1] + 0.25 * g[1]), RED, 2.2)
    arrow(s, P.X(w[0]), P.Y(w[1]), P.X(step[0]), P.Y(step[1]), BLUE, 2.6)
    s.circle(P.X(w[0]), P.Y(w[1]), 5, INK)
    s.circle(P.X(step[0]), P.Y(step[1]), 5, BLUE)
    x = 470
    s.text(x, 80, 'at w = (2, 1): loss 7', 13, INK, 'start', 'bold')
    s.text(x, 104, 'gradient (4, 6): uphill', 13, RED, 'start', 'bold')
    s.text(x, 128, 'steepest increase, across the rings', 12, GREY, 'start')
    s.text(x, 168, 'step: w − 0.1 × (4, 6)', 13, BLUE, 'start', 'bold')
    s.text(x, 192, '= (1.6, 0.4): loss 3.04', 13, BLUE, 'start', 'bold')
    s.text(x, 232, 'grey rings: equal loss', 12, GREY, 'start')
    s.text(x, 250, 'green dot: the lowest point', 12, GREEN, 'start')
    s.save('sweep-grad-contour.svg', OUT)


def grad_steps():
    w, path = (2.0, 1.0), []
    for _ in range(6):
        path.append((w, loss2(w), grad2(w)))
        g = grad2(w)
        w = (w[0] - 0.1 * g[0], w[1] - 0.1 * g[1])
    losses = [p[1] for p in path]
    assert all(a > b for a, b in zip(losses, losses[1:])) and close(losses[:3], [7, 3.04, 1.7152])
    s = Svg(760, 330, 'Gradient descent, step by step, on the same loss. The gradient is recomputed at every point, and its '
                      'direction changes: at first it points mostly along w2, where the bowl is steep, later mostly along w1. '
                      f'The loss falls 7, 3.04, 1.72, {losses[3]:.2f}, {losses[4]:.2f}, {losses[5]:.2f}')
    P = Plot(s, 40, 290, 400, 240, (-0.5, 2.5), (-0.6, 1.2))
    contour_plot(s, P, [0.5, 1.7152, 3.04])
    for i, ((a, b), L, g) in enumerate(path):
        if i + 1 < len(path):
            (c, d) = path[i + 1][0]
            arrow(s, P.X(a), P.Y(b), P.X(c), P.Y(d), BLUE, 2)
        n = math.hypot(*g)
        s.line(P.X(a), P.Y(b), P.X(a + 0.25 * g[0] / n), P.Y(b + 0.25 * g[1] / n), RED, 1.6)
        s.circle(P.X(a), P.Y(b), 4, INK)
    Q = Plot(s, 500, 280, 220, 190, (0, 6), (0, 7.5))
    Q.axes([], [0, 2, 4, 6], '', '')
    s.text(610, 70, 'loss at each step', 12.5, INK, weight='bold')
    for i, L in enumerate(losses):
        s.rect(Q.X(i + 0.15), Q.Y(L), Q.X(0.7) - Q.X(0), Q.Y(0) - Q.Y(L), BLUE, opacity=0.75)
        s.text(Q.X(i + 0.5), Q.Y(L) - 5, f'{L:.2f}', 10.5, INK)
        s.text(Q.X(i + 0.5), 296, str(i), 11)
    s.text(610, 318, 'step', 11.5, GREY)
    s.text(230, 320, 'red ticks: the gradient\'s direction at each point', 12, RED)
    s.save('sweep-grad-steps.svg', OUT)


def cv_preprocess():
    px = (200, 120, 40)
    mean, std = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)
    t = [v / 255 for v in px]
    z = [(a - m) / sd for a, m, sd in zip(t, mean, std)]
    assert [round(v, 3) for v in t] == [0.784, 0.471, 0.157] and [round(v, 2) for v in z] == [1.31, 0.07, -1.11]
    s = Svg(780, 280, 'One pixel through the preprocessing, stage by stage. Resize makes every image 224 by 224. ToTensor '
                      'divides each channel by 255: the orange pixel (200, 120, 40) becomes (0.784, 0.471, 0.157). Normalize '
                      'subtracts each channel\'s mean and divides by its standard deviation: (1.31, 0.07, −1.11), so every '
                      'channel is on the same scale, centred near 0')
    st = [('any size', 'e.g. 640 × 480', PURPLE), ('Resize', '224 × 224', BLUE), ('ToTensor', '÷ 255 → 0 to 1', ORANGE),
          ('Normalize', '(x − mean) ÷ std', GREEN)]
    for i, (a, b, col) in enumerate(st):
        x = 18 + i * 192
        box(s, x, 40, 172, 56, a, col, 14, b)
        if i < 3:
            arrow(s, x + 174, 68, x + 190, 68, GREY, 1.8)
    s.rect(60, 130, 40, 40, 'rgb(200,120,40)')
    s.text(80, 190, 'one pixel', 12, GREY)
    rows = [('R', px[0], t[0], z[0], RED), ('G', px[1], t[1], z[1], GREEN), ('B', px[2], t[2], z[2], BLUE)]
    s.text(300, 128, 'raw', 12, GREY)
    s.text(490, 128, '÷ 255', 12, GREY)
    s.text(680, 128, 'normalized', 12, GREY)
    for i, (ch, a, b, c, col) in enumerate(rows):
        y = 152 + i * 28
        s.text(200, y, ch, 13, col, 'middle', 'bold')
        s.text(300, y, str(a), 13.5, INK, weight='bold')
        s.text(490, y, f'{b:.3f}', 13.5, INK, weight='bold')
        s.text(680, y, f'{c:+.2f}', 13.5, INK, weight='bold')
    s.text(390, 262, 'means (0.485, 0.456, 0.406) and stds (0.229, 0.224, 0.225): measured once, on the training images',
           12, GREY)
    s.save('sweep-cv-preprocess.svg', OUT)


FISH = ['............', '....XXX.....', '..XXXXXXX..X', '.XXOXXXXXXXX', '.XXXXXXXXXXX', '..XXXXXXX..X', '....XXX.....',
        '............']


def fish(s, x0, y0, rows, col, eye=INK, rot=0, c=9):
    cx, cy = x0 + 6 * c, y0 + 4 * c
    if rot:
        s.add(f'<g transform="rotate({rot} {cx} {cy})">')
    for i, r in enumerate(rows):
        for j, ch in enumerate(r):
            if ch != '.':
                s.rect(x0 + j * c, y0 + i * c, c, c, eye if ch == 'O' else col)
    if rot:
        s.add('</g>')


def cv_augment():
    flipped = [r[::-1] for r in FISH]
    assert flipped[3].index('O') == 11 - FISH[3].index('O') and all(len(r) == 12 for r in FISH)
    s = Svg(760, 250, 'Data augmentation on one tiny training image, a fish drawn in pixels. Each time the image is loaded it '
                      'can come out flipped left to right, turned by up to 15 degrees, or brighter or darker. Every version is '
                      'still a fish, so the label stays the same, and the model sees a slightly different image each epoch')
    vers = [('original', FISH, BLUE, 0), ('RandomHorizontalFlip', flipped, BLUE, 0), ('RandomRotation(15)', FISH, BLUE, 15),
            ('ColorJitter: brighter', FISH, '#93c5fd', 0)]
    for i, (lab, rows, col, rot) in enumerate(vers):
        x = 30 + i * 185
        s.rect(x, 50, 150, 110, '#f8fafc', stroke=LIGHT)
        fish(s, x + 21, 69, rows, col, INK, rot)
        s.text(x + 75, 184, lab, 12, INK, weight='bold')
        s.text(x + 75, 202, 'label: fish', 11.5, GREEN)
    s.text(380, 236, 'training set only: validation and test images are left as they are', 12.5, GREY)
    s.save('sweep-cv-augment.svg', OUT)


def tl_freeze():
    total, fc_old = 11_689_512, 512 * 1000 + 1000
    backbone = total - fc_old
    fc_new = 512 * 3 + 3
    assert backbone == 11_176_512 and fc_new == 1539
    s = Svg(780, 360, 'Transfer learning with ResNet-18, whose early layers detect edges and textures and whose later layers '
                      'detect object parts. Strategy 1, feature extraction: freeze all 11,176,512 pretrained weights and train '
                      'only a new final layer, 1,539 weights for 3 new classes. Strategy 2, fine-tuning: also unfreeze the last '
                      'block, layer4, and train it with a low learning rate')
    layers = [('conv1', 'edges, colours'), ('layer1', 'textures'), ('layer2', 'simple shapes'), ('layer3', 'parts'),
              ('layer4', 'object parts'), ('fc', 'classes')]
    cols = [('pretrained on ImageNet', None), ('strategy 1: feature extraction', 1), ('strategy 2: fine-tuning', 2)]
    for k, (title, mode) in enumerate(cols):
        x = 30 + k * 250
        s.text(x + 100, 34, title, 13, INK, weight='bold')
        for i, (name, what) in enumerate(layers):
            y = 290 - i * 44
            if mode is None:
                fill, lab = BLUE, name + ('  1000 classes' if name == 'fc' else '')
            elif name == 'fc':
                fill, lab = GREEN, 'new fc: 3 classes'
            elif mode == 2 and name == 'layer4':
                fill, lab = ORANGE, 'layer4: trained, low lr'
            else:
                fill, lab = GREY, name + ': frozen'
            s.rect(x, y, 200, 36, fill, stroke=fill, width=1.5, opacity=0.2)
            s.text(x + 100, y + 23, lab, 12.5, INK, weight='bold')
            if mode is None:
                s.text(x - 6, y + 23, '', 11)
        if mode is None:
            s.text(x + 100, 345, 'bottom: generic; top: specific', 12, GREY)
    s.text(380, 345, f'trains {fc_new:,}; {backbone:,} frozen', 12, GREEN)
    s.text(630, 345, 'trains layer4 + the new fc', 12, ORANGE)
    s.save('sweep-tl-freeze.svg', OUT)


def chips(s, x, y, toks, col, dim=()):
    for t in toks:
        w = 8.2 * len(t) + 16
        off = t in dim
        s.rect(x, y, w, 26, '#ffffff' if off else col, stroke=col, width=1.2, opacity=1 if off else 0.18)
        s.text(x + w / 2, y + 18, t, 12.5, GREY if off else INK)
        if off:
            s.line(x + 4, y + 13, x + w - 4, y + 13, RED, 1.4)
        x += w + 8
    return x


def nlp_preprocess():
    text = 'The studies are running better'
    toks = text.lower().split()
    stems = {'studies': 'studi', 'running': 'run'}
    lemmas = {'studies': 'study', 'running': 'run', 'better': 'good', 'are': 'be'}
    stop = {'the', 'be', 'are'}
    st = [stems.get(t, t) for t in toks]
    lm = [lemmas.get(t, t) for t in toks]
    kept = [t for t in lm if t not in stop]
    assert toks == ['the', 'studies', 'are', 'running', 'better'] and kept == ['study', 'run', 'good']
    s = Svg(760, 310, 'Text preprocessing, stage by stage, on "The studies are running better". Normalising lowercases it; '
                      'tokenizing splits it into 5 tokens. Stemming chops by rule: studies becomes studi and running becomes run. '
                      'Lemmatizing uses the dictionary: studies becomes study, are becomes be, better becomes good. Removing stop '
                      'words drops the and be, leaving study, run, good')
    rows = [('text', None), ('normalise + tokenize', toks), ('stemming (rules)', st), ('lemmatizing (dictionary)', lm),
            ('stop-word removal', lm)]
    s.text(200, 48, f'"{text}"', 15, PURPLE, 'start', 'bold')
    s.text(30, 48, 'text', 12.5, GREY, 'start', 'bold')
    for i, (lab, tk) in enumerate(rows[1:]):
        y = 76 + i * 50
        s.text(30, y + 18, lab, 12.5, GREY, 'start', 'bold')
        chips(s, 200, y, tk, [BLUE, ORANGE, GREEN, GREEN][i], dim=stop if i == 3 else ())
    s.text(380, 300, 'stemming is fast but crude (studi); lemmatizing gives real words (study, good)', 12.5, GREY)
    s.save('sweep-nlp-preprocess.svg', OUT)


def cos(a, b):
    return sum(x * y for x, y in zip(a, b)) / (math.hypot(*a) * math.hypot(*b))


def nlp_embeddings():
    E = {'jollof': (0.9, 0.3), 'rice': (0.8, 0.45), 'amala': (0.75, 0.2), 'football': (0.2, 0.9), 'goal': (0.3, 0.85),
         'match': (0.15, 0.75)}
    c1, c2 = cos(E['jollof'], E['rice']), cos(E['jollof'], E['goal'])
    assert c1 > 0.95 and c2 < 0.65
    s = Svg(720, 320, f'Word embeddings as points, with made-up 2-number vectors so they can be drawn. Food words, jollof, rice '
                      f'and amala, land near each other; football words, football, goal and match, land near each other. Nearness '
                      f'is measured by cosine similarity: jollof and rice {c1:.2f}, jollof and goal {c2:.2f}. Real embeddings '
                      f'have hundreds of numbers, but nearness means the same thing')
    P = Plot(s, 60, 290, 260, 250, (0, 1), (0, 1))
    P.axes([0, 0.5, 1], [0, 0.5, 1], '', '')
    for w, (a, b) in E.items():
        col = ORANGE if w in ('jollof', 'rice', 'amala') else BLUE
        s.line(P.X(0), P.Y(0), P.X(a), P.Y(b), col, 1, '3 3')
        s.circle(P.X(a), P.Y(b), 5, col)
        s.text(P.X(a) + 8, P.Y(b) + 4, w, 12.5, col, 'start', 'bold')
    x = 380
    s.text(x, 70, 'cosine similarity: the angle between arrows', 13, INK, 'start', 'bold')
    s.text(x, 100, f'jollof · rice: {c1:.2f}  (small angle, similar)', 12.5, ORANGE, 'start', 'bold')
    s.text(x, 124, f'jollof · goal: {c2:.2f}  (wide angle, different)', 12.5, BLUE, 'start', 'bold')
    s.text(x, 170, 'made-up 2-number vectors,', 12, GREY, 'start')
    s.text(x, 188, 'so they fit on a page; real ones', 12, GREY, 'start')
    s.text(x, 206, 'have hundreds of numbers', 12, GREY, 'start')
    s.save('sweep-nlp-embeddings.svg', OUT)


def vicsek(seed=3, n=70, L=10.0, r=1.5, v=0.15, eta=0.35, steps=150):
    import random
    rnd = random.Random(seed)
    pos = [(rnd.uniform(0, L), rnd.uniform(0, L)) for _ in range(n)]
    ang = [rnd.uniform(-math.pi, math.pi) for _ in range(n)]
    snaps, order = {}, []
    for t in range(steps + 1):
        order.append(math.hypot(sum(math.cos(a) for a in ang), sum(math.sin(a) for a in ang)) / n)
        if t in (0, 15, steps):
            snaps[t] = (list(pos), list(ang))
        new = []
        for i in range(n):
            sx = sy = 0
            for j in range(n):
                dx = (pos[i][0] - pos[j][0] + L / 2) % L - L / 2
                dy = (pos[i][1] - pos[j][1] + L / 2) % L - L / 2
                if dx * dx + dy * dy <= r * r:
                    sx += math.cos(ang[j])
                    sy += math.sin(ang[j])
            new.append(math.atan2(sy, sx) + rnd.uniform(-eta / 2, eta / 2))
        ang = new
        pos = [((x + v * math.cos(a)) % L, (y + v * math.sin(a)) % L) for (x, y), a in zip(pos, ang)]
    return snaps, order


def sos_flock():
    snaps, order = vicsek()
    assert order[0] < 0.3 and order[-1] > 0.9, (order[0], order[15], order[-1])
    s = Svg(780, 300, f'Self-organisation, measured: 70 simulated birds, each turning only towards the average heading of '
                      f'the birds within 1.5 units, plus a little random wobble. No bird sees the whole flock. Alignment, '
                      f'from 0 for random headings to 1 for all the same, starts at {order[0]:.2f}, is {order[15]:.2f} after '
                      f'15 steps and {order[-1]:.2f} after 150: order emerges from local rules')
    for k, t in enumerate(sorted(snaps)):
        x0 = 20 + k * 255
        pos, ang = snaps[t]
        s.rect(x0, 40, 220, 220, '#f8fafc', stroke=LIGHT)
        for (x, y), a in zip(pos, ang):
            px, py = x0 + x * 22, 40 + 220 - y * 22
            arrow(s, px, py, px + 12 * math.cos(a), py - 12 * math.sin(a), BLUE, 1.4)
        s.text(x0 + 110, 280, f'step {t}: alignment {order[t]:.2f}', 13, INK, weight='bold')
    s.save('sweep-sos-flock.svg', OUT)
    return order


def sos_rule90():
    W, H = 63, 30
    rows = [[0] * W]
    rows[0][W // 2] = 1
    for _ in range(H - 1):
        p = rows[-1]
        rows.append([p[(j - 1) % W] ^ p[(j + 1) % W] for j in range(W)])
    assert all(sum(rows[n]) == 2 ** bin(n).count('1') for n in range(H))
    s = Svg(720, 340, 'A cellular automaton, rule 90, run in the script. Each row is one time step. A cell is on next step '
                      'when exactly one of its two neighbours is on now. Starting from a single cell, this local rule grows '
                      'a large triangle pattern made of smaller copies of itself. The count of cells on in row n is always 2 to '
                      'the power of the number of ones in n written in binary')
    c = 9
    x0 = (720 - W * c) / 2
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            if v:
                s.rect(x0 + j * c, 20 + i * c, c - 1, c - 1, PURPLE)
    s.text(360, 330, 'one rule, applied by every cell to its two neighbours: the triangles are nobody\'s plan', 12.5, GREY)
    s.save('sweep-sos-rule90.svg', OUT)


def sos_aco(seed=5):
    import random
    rnd = random.Random(seed)
    tau = {'short': 1.0, 'long': 1.0}
    length = {'short': 1, 'long': 2}
    share = []
    for t in range(60):
        p = tau['short'] / (tau['short'] + tau['long'])
        share.append(p)
        ants = [('short' if rnd.random() < p else 'long') for _ in range(20)]
        for k in tau:
            tau[k] *= 0.9
        for a in ants:
            tau[a] += 1 / length[a]
    assert abs(share[0] - 0.5) < 1e-9 and share[-1] > 0.95, share[-1]
    s = Svg(760, 300, f'Ant colony optimisation, measured: 20 ants a step choose between a short path and one twice as long, '
                      f'in proportion to the pheromone on each. Each ant leaves pheromone, more on the short path because it '
                      f'gets back sooner, and 10% of all pheromone evaporates each step. The share choosing the short path starts '
                      f'at 0.50 and reaches {share[-1]:.2f} after 60 steps: positive feedback builds the short path, evaporation '
                      f'clears the long one')
    s.circle(60, 150, 18, ORANGE)
    s.text(60, 155, 'nest', 11, INK, weight='bold')
    s.circle(300, 150, 18, GREEN)
    s.text(300, 155, 'food', 11, INK, weight='bold')
    ws = tau['short'] / (tau['short'] + tau['long'])
    s.path('M 78 140 Q 180 95 282 140', BLUE, 2 + 8 * ws)
    s.path('M 74 166 Q 180 300 286 166', BLUE, 2 + 8 * (1 - ws))
    s.text(180, 98, 'short path', 12.5, BLUE, weight='bold')
    s.text(180, 255, 'long path (twice as long)', 12.5, GREY, weight='bold')
    s.text(180, 50, 'after 60 steps: line width = pheromone', 12, GREY)
    P = Plot(s, 420, 250, 300, 180, (0, 60), (0, 1))
    P.axes([0, 20, 40, 60], [0, 0.5, 1], '', '', grid=True)
    s.path(plot_path(P.X, P.Y, range(60), share), BLUE, 2.5)
    s.text(570, 50, 'share of ants on the short path', 12.5, INK, weight='bold')
    s.text(570, 284, 'step', 11.5, GREY)
    s.text(P.X(59), P.Y(share[-1]) - 8, f'{share[-1]:.2f}', 12, BLUE, 'end', 'bold')
    s.save('sweep-sos-aco.svg', OUT)
    return share


def arch_families():
    s = Svg(760, 330, 'Start from the shape of the data. Images are grids of pixels: convolutional layers or vision '
                      'transformers. Text, time series and audio are sequences: transformers, or recurrent layers for small '
                      'tasks. Tables have unordered columns: plain fully-connected layers, or classic ML. Molecules and '
                      'social networks are graphs: graph neural networks')
    rows = [('grid: images', 'convolutional layers, vision transformers'),
            ('sequence: text, audio, time series', 'transformers (or recurrent, if small)'),
            ('table: unordered columns', 'fully-connected layers, or classic ML'),
            ('graph: molecules, social networks', 'graph neural networks')]
    for i, (data, arch) in enumerate(rows):
        y = 30 + i * 74
        x = 30
        if i == 0:
            for r in range(4):
                for c in range(4):
                    s.rect(x + c * 13, y + 4 + r * 13, 12, 12, BLUE, opacity=0.25 + 0.15 * ((r + c) % 3))
        elif i == 1:
            for c in range(5):
                s.rect(x + c * 12, y + 20, 10, 18, ORANGE, opacity=0.6)
                if c:
                    arrow(s, x + c * 12 - 3, y + 29, x + c * 12, y + 29, GREY, 0.8)
        elif i == 2:
            for r in range(3):
                for c in range(3):
                    s.rect(x + c * 18, y + 6 + r * 14, 17, 13, '#ffffff', stroke=GREEN)
        else:
            pts = [(x + 8, y + 10), (x + 40, y + 8), (x + 24, y + 30), (x + 52, y + 40), (x + 6, y + 44)]
            for a, b in ((0, 1), (0, 2), (1, 2), (2, 3), (2, 4), (1, 3)):
                s.line(*pts[a], *pts[b], GREY, 1.2)
            for p in pts:
                s.circle(*p, 5, PURPLE)
        s.text(100, y + 32, data, 13.5, INK, 'start', 'bold')
        arrow(s, 380, y + 28, 420, y + 28, GREY, 1.6)
        s.text(430, y + 32, arch, 13.5, BLUE, 'start')
    s.save('sweep-arch-families.svg', OUT)


def mlp_params(widths):
    sizes = [784] + widths + [10]
    return sum(a * b + b for a, b in zip(sizes, sizes[1:]))


def arch_params():
    assert mlp_params([128, 128]) == 118_282
    wid = [(w, mlp_params([w, w])) for w in (64, 128, 256, 512)]
    dep = [(d, mlp_params([256] * d)) for d in (1, 2, 3, 4)]
    s = Svg(760, 320, 'Depth and width cost parameters, counted for a network that reads a 28 by 28 image (784 numbers) and '
                      'outputs 10 classes. Two hidden layers, widening from 64 to 512: ' +
                      ', '.join(f'{p:,}' for _, p in wid) + ' parameters; doubling the width roughly doubles to quadruples the '
                      'count. Width 256, deepening from 1 to 4 layers: ' + ', '.join(f'{p:,}' for _, p in dep) +
                      '; each extra layer adds 256 × 256 + 256 = 65,792')
    for k, (data, title, lab, col) in enumerate(((wid, 'width (2 hidden layers)', 'width', BLUE),
                                                 (dep, 'depth (width 256)', 'layers', ORANGE))):
        P = Plot(s, 70 + k * 370, 250, 280, 180, (0, 4), (0, 700_000))
        P.axes([], [], '', '')
        for v in (0, 200_000, 400_000, 600_000):
            s.text(P.X(0) - 6, P.Y(v) + 4, f'{v // 1000}k', 10.5, anchor='end')
            s.line(P.X(0), P.Y(v), P.X(4), P.Y(v), '#eef2f6', 1)
        for i, (x, p) in enumerate(data):
            s.rect(P.X(i + 0.18), P.Y(p), P.X(0.64) - P.X(0), P.Y(0) - P.Y(p), col, opacity=0.75)
            s.text(P.X(i + 0.5), P.Y(p) - 6, f'{p / 1000:.0f}k', 11.5, INK, weight='bold')
            s.text(P.X(i + 0.5), 268, str(x), 12)
        s.text(P.X(2), 50, title, 13.5, col, weight='bold')
        s.text(P.X(2), 290, lab, 12, GREY)
    s.save('sweep-arch-params.svg', OUT)


def stack(s, x, y, labels, fills, w=170, h=32):
    for i, (lab, f) in enumerate(zip(labels, fills)):
        yy = y - i * (h + 6)
        s.rect(x, yy, w, h, f, stroke=f, width=1.5, opacity=0.22)
        s.text(x + w / 2, yy + 21, lab, 12.5, INK, weight='bold')


def scratch_vs_ft():
    s = Svg(760, 330, 'Training from scratch against fine-tuning. From scratch, every layer starts as random numbers and must '
                      'learn everything, from edges and grammar up to the task, so it needs a very large dataset and a lot of '
                      'compute. Fine-tuning starts from a pretrained model whose layers already hold the general patterns, and '
                      'only adapts them to the task with a small dataset')
    L = ['general patterns', 'mid-level patterns', 'task-specific']
    s.text(150, 40, 'from scratch', 15, RED, weight='bold')
    stack(s, 65, 200, ['random → general', 'random → mid-level', 'random → task'], [GREY, GREY, GREY])
    s.text(150, 250, 'learns all of it', 12.5, INK)
    s.text(150, 272, 'needs: huge dataset, big compute', 12.5, RED, weight='bold')
    s.text(530, 40, 'fine-tuning', 15, GREEN, weight='bold')
    stack(s, 445, 200, [L[0] + ' (kept)', L[1] + ' (kept)', L[2] + ' (adapted)'], [BLUE, BLUE, GREEN])
    s.text(530, 250, 'starts from what it already knows', 12.5, INK)
    s.text(530, 272, 'needs: small dataset, little compute', 12.5, GREEN, weight='bold')
    s.line(380, 50, 380, 290, LIGHT, 1.5)
    s.text(380, 318, 'grey: random start; blue: pretrained; green: changed for your task', 12, GREY)
    s.save('sweep-scratch-vs-ft.svg', OUT)


def lora_params():
    d, r = 4096, 8
    full, lora = d * d, 2 * d * r
    assert full == 16_777_216 and lora == 65_536 and round(100 * lora / full, 2) == 0.39
    s = Svg(760, 320, f'LoRA, counted for one 4096 by 4096 weight matrix. Full fine-tuning trains all {full:,} weights. LoRA '
                      f'freezes them and trains two thin matrices beside them: B, 4096 by 8, and A, 8 by 4096, {lora:,} weights '
                      f'in all, 0.39% of the full count. At inference the frozen matrix plus B times A is used')
    s.rect(40, 60, 200, 200, GREY, stroke=GREY, width=1.5, opacity=0.25)
    s.text(140, 155, 'W: 4096 × 4096', 13.5, INK, weight='bold')
    s.text(140, 175, 'frozen', 12.5, GREY)
    s.text(140, 285, f'{full:,} weights', 12.5, INK)
    s.text(268, 165, '+', 22, INK)
    s.rect(300, 60, 10, 200, GREEN, stroke=GREEN, opacity=0.5)
    s.text(305, 285, 'B: 4096 × 8', 12, GREEN, weight='bold')
    s.text(328, 165, '×', 18, INK)
    s.rect(345, 155, 200, 10, GREEN, stroke=GREEN, opacity=0.5)
    s.text(445, 145, 'A: 8 × 4096', 12, GREEN, weight='bold')
    s.text(445, 195, f'trained: {lora:,} weights', 12.5, GREEN, weight='bold')
    s.text(600, 90, 'full fine-tuning', 12.5, INK, 'start', 'bold')
    s.rect(600, 100, 130, 18, GREY, opacity=0.6)
    s.text(600, 140, 'LoRA, rank 8', 12.5, INK, 'start', 'bold')
    s.rect(600, 150, max(1.5, 130 * lora / full), 18, GREEN)
    s.text(606 + 2, 164, '  0.39%', 12, GREEN, 'start', 'bold')
    s.text(380, 312, 'rank 8: B and A are 8 numbers thick, so they hold far fewer weights than W', 12, GREY)
    s.save('sweep-lora-params.svg', OUT)


def shapley(f, x, base):
    from itertools import combinations
    n = len(x)
    phi = []
    for i in range(n):
        tot = 0
        others = [j for j in range(n) if j != i]
        for k in range(n):
            for S in combinations(others, k):
                w = math.factorial(k) * math.factorial(n - k - 1) / math.factorial(n)
                with_i = [x[j] if (j in S or j == i) else base[j] for j in range(n)]
                without = [x[j] if j in S else base[j] for j in range(n)]
                tot += w * (f(with_i) - f(without))
        phi.append(tot)
    return phi


def xai_shap():
    def rent(v):                       # thousand naira a year
        beds, km, gen = v
        return 300 + 80 * (beds - 2) - 15 * (km - 5) + 40 * gen + 20 * (beds - 2) * gen
    base, flat = [2, 5, 0], [3, 2, 1]
    phi = shapley(rent, flat, base)
    assert rent(base) == 300 and rent(flat) == 485 and close(phi, [90, 45, 50]) and close(sum(phi), 185)
    s = Svg(760, 310, 'SHAP for one prediction, computed exactly from Shapley values. A made-up rent model predicts 300 '
                      'thousand naira for an average flat. For a 3-bedroom flat 2 km from campus with a generator it predicts '
                      '485. SHAP shares the extra 185 out fairly: bedrooms +90, distance +45, generator +50. Bedrooms and the '
                      'generator also work together (+20), and that shared part is split equally between them')
    steps = [('average flat', 300, None), ('3 bedrooms', 90, BLUE), ('2 km away', 45, ORANGE), ('generator', 50, GREEN)]
    P = Plot(s, 150, 270, 0, 200, (0, 1), (250, 500))
    run = 0
    for i, (lab, v, col) in enumerate(steps):
        x = 160 + i * 130
        lo, hi = (250, v) if col is None else (run, run + v)
        s.rect(x, P.Y(hi), 90, P.Y(lo) - P.Y(hi), col or GREY, opacity=0.75)
        s.text(x + 45, P.Y(hi) - 6, f'{v}' if col is None else f'+{v}', 13, INK, weight='bold')
        s.text(x + 45, 290, lab, 12.5, weight='bold')
        run = hi
    s.rect(160 + 4 * 130, P.Y(485), 90, P.Y(250) - P.Y(485), PURPLE, opacity=0.75)
    s.text(160 + 4 * 130 + 45, P.Y(485) - 6, '485', 13, INK, weight='bold')
    s.text(160 + 4 * 130 + 45, 290, 'this flat', 12.5, weight='bold')
    for v in (300, 400, 500):
        s.text(140, P.Y(v) + 4, str(v), 11, anchor='end')
    s.text(60, 60, 'rent,', 12, GREY)
    s.text(60, 76, '₦ thousand', 12, GREY)
    s.save('sweep-xai-shap.svg', OUT)


def mlops_tracking():
    runs = [(3, 0.86), (5, 0.91), (8, 0.89), (12, 0.84)]
    best = max(runs, key=lambda r: r[1])
    assert best == (5, 0.91)
    s = Svg(760, 280, 'Experiment tracking. Four logged runs of the same model with different max_depth: 3 gives a validation '
                      'AUC of 0.86, 5 gives 0.91, 8 gives 0.89 and 12 gives 0.84. Because every run is logged, the best one, '
                      'max_depth 5, can be found, registered, and moved from staging to production, with a record of exactly '
                      'how it was made. Example numbers')
    s.text(150, 40, 'logged runs', 14, INK, weight='bold')
    for j, h in enumerate(('run', 'max_depth', 'val_auc')):
        s.text(60 + j * 90, 70, h, 12.5, GREY, weight='bold')
    for i, (d, a) in enumerate(runs):
        y = 96 + i * 32
        hot = (d, a) == best
        if hot:
            s.rect(25, y - 20, 250, 28, GREEN, opacity=0.15, stroke=GREEN)
        for j, v in enumerate((f'#{i + 1}', str(d), f'{a:.2f}')):
            s.text(60 + j * 90, y, v, 13, INK, weight='bold' if hot else 'normal')
    arrow(s, 280, 130, 340, 130, GREEN, 2)
    s.text(310, 118, 'best', 12, GREEN, weight='bold')
    for k, (lab, col) in enumerate((('registry: model v1', BLUE), ('staging', ORANGE), ('production', GREEN))):
        x = 350 + k * 140
        box(s, x, 108, 120, 44, lab, col, 12.5)
        if k < 2:
            arrow(s, x + 122, 130, x + 138, 130, GREY, 1.6)
    s.text(560, 190, 'each version links back to its run:', 12.5, GREY)
    s.text(560, 208, 'params, metrics, data, code', 12.5, GREY)
    s.text(380, 262, 'example numbers; the code above logs run #2', 12, GREY)
    s.save('sweep-mlops-tracking.svg', OUT)


def mlops_dag():
    s = Svg(780, 260, 'A retraining pipeline as a DAG, the way an orchestrator such as Airflow runs it. Ingest new data, '
                      'validate it, build features, train, then evaluate. If the new model beats the current one it is '
                      'registered; if not, someone is alerted. A failed step is retried before the run is marked failed, and '
                      'each step starts only when the steps before it have finished')
    st = [('ingest', PURPLE), ('validate', BLUE), ('features', BLUE), ('train', ORANGE), ('evaluate', ORANGE)]
    for i, (lab, col) in enumerate(st):
        x = 20 + i * 122
        box(s, x, 100, 100, 44, lab, col, 13)
        if i < 4:
            arrow(s, x + 102, 122, x + 120, 122, GREY, 1.6)
    box(s, 660, 50, 105, 40, 'register', GREEN, 13)
    box(s, 660, 150, 105, 40, 'alert', RED, 13)
    arrow(s, 610, 115, 658, 75, GREEN, 1.6)
    arrow(s, 610, 130, 658, 168, RED, 1.6)
    s.text(628, 70, 'better', 11.5, GREEN, 'end', 'bold')
    s.text(628, 182, 'worse', 11.5, RED, 'end', 'bold')
    s.path('M 400 100 C 400 60 440 60 440 98', GREY, 1.4, dash='4 3')
    s.text(420, 56, 'retry', 11.5, GREY)
    s.text(390, 232, 'scheduled (say, every night); each arrow is a dependency, so steps run in order', 12.5, GREY)
    s.save('sweep-mlops-dag.svg', OUT)


def skew_measured():
    import random
    rnd = random.Random(7)

    def make(n):
        xs = [rnd.uniform(20, 100) for _ in range(n)]
        ys = [int(x > 60) if rnd.random() > 0.05 else 1 - int(x > 60) for x in xs]
        return xs, ys
    xtr, ytr = make(2000)
    xte, yte = make(1000)
    m = sum(xtr) / len(xtr)
    sd = math.sqrt(sum((x - m) ** 2 for x in xtr) / len(xtr))
    zs = [(x - m) / sd for x in xtr]
    cands = sorted(zs)[::20]
    t = max(cands, key=lambda c: sum((z > c) == y for z, y in zip(zs, ytr)))

    def acc(feat):
        return sum((f > t) == y for f, y in zip(feat, yte)) / len(yte)
    good = acc([(x - m) / sd for x in xte])
    lo, hi = min(xtr), max(xtr)
    bad = acc([(x - lo) / (hi - lo) for x in xte])
    assert good > 0.9 and bad < 0.6, (good, bad)
    s = Svg(760, 300, f'Training-serving skew, measured. A one-feature model learned its threshold on z-scores, (x − mean) ÷ '
                      f'std. On 1000 test rows prepared the same way it is right {good:.0%} of the time. If the serving code '
                      f'scales the same feature with min-max scaling instead, every input lands between 0 and 1, the model '
                      f'sees numbers unlike its training data, and accuracy drops to {bad:.0%}, with no error raised')
    for i, (lab, sub, a, col) in enumerate((('training path', 'z-score: (x − mean) ÷ std', good, GREEN),
                                            ('serving path, with the bug', 'min-max: (x − min) ÷ (max − min)', bad, RED))):
        y = 60 + i * 100
        box(s, 20, y, 150, 50, 'raw feature x', PURPLE, 12.5)
        arrow(s, 172, y + 25, 200, y + 25, GREY, 1.6)
        box(s, 204, y, 230, 50, lab, col, 12.5, sub)
        arrow(s, 436, y + 25, 464, y + 25, GREY, 1.6)
        box(s, 468, y, 90, 50, 'model', BLUE, 12.5)
        s.rect(585, y + 10, 150, 30, LIGHT)
        s.rect(585, y + 10, 150 * a, 30, col, opacity=0.8)
        s.text(592, y + 31, f'accuracy {a:.0%}', 13, INK, 'start', 'bold')
    s.text(380, 282, 'measured on 1000 synthetic test rows; the fix is one shared feature function for both paths', 12, GREY)
    s.save('sweep-mlops-skew.svg', OUT)
    return good, bad


def mlops_rollout():
    stages = [5, 25, 50, 100]
    s = Svg(760, 290, 'A gradual rollout. The new model first gets 5% of real traffic while the old model keeps 95%. If its '
                      'live numbers hold up, its share rises to 25%, then 50%, then 100%. If they drop at any stage, traffic goes '
                      'back to the old model')
    for i, p in enumerate(stages):
        x = 30 + i * 180
        s.rect(x, 80, 150, 34, LIGHT)
        s.rect(x, 80, 150 * (100 - p) / 100, 34, GREY, opacity=0.6)
        s.rect(x + 150 * (100 - p) / 100, 80, 150 * p / 100, 34, GREEN, opacity=0.8)
        s.text(x + 75, 66, f'new model: {p}%', 13, GREEN, weight='bold')
        s.text(x + 75, 138, f'old: {100 - p}%', 12, GREY)
        if i < 3:
            arrow(s, x + 152, 97, x + 178, 97, GREY, 1.6)
            s.text(x + 165, 166, 'live numbers OK?', 10.5, GREY)
    s.path('M 640 190 Q 400 270 120 190', RED, 1.6, dash='6 4')
    s.text(380, 272, 'worse at any stage: roll back to the old model', 12.5, RED, weight='bold')
    s.save('sweep-mlops-rollout.svg', OUT)


def psi(a, b, edges):
    def hist(d):
        h = [0] * (len(edges) - 1)
        for v in d:
            for i in range(len(edges) - 1):
                if edges[i] <= v < edges[i + 1]:
                    h[i] += 1
                    break
        return [max(c / len(d), 1e-4) for c in h]
    p, q = hist(a), hist(b)
    return sum((y - x) * math.log(y / x) for x, y in zip(p, q)), p, q


def drift_psi():
    import random
    rnd = random.Random(2)
    train = [rnd.gauss(50, 10) for _ in range(5000)]
    same = [rnd.gauss(50, 10) for _ in range(2000)]
    live = [rnd.gauss(58, 12) for _ in range(2000)]
    edges = [-1e9] + [20 + 6 * i for i in range(11)] + [1e9]
    p_same, _, _ = psi(train, same, edges)
    p_live, p, q = psi(train, live, edges)
    assert p_same < 0.1 and p_live > 0.25, (p_same, p_live)
    s = Svg(760, 320, f'Data drift, measured. A feature\'s distribution in training (blue) and in live traffic (orange), '
                      f'where users have shifted upward. The population stability index compares the two histograms: '
                      f'{p_live:.2f} here, above the usual alarm level of 0.25. A fresh sample from the training distribution '
                      f'scores {p_same:.2f}, well under 0.1. No right answers are needed to compute it')
    P = Plot(s, 60, 260, 440, 200, (0, len(p)), (0, max(p + q) * 1.15))
    P.axes([], [], '', '')
    for i, (a, b) in enumerate(zip(p, q)):
        s.rect(P.X(i + 0.1), P.Y(a), P.X(0.38) - P.X(0), P.Y(0) - P.Y(a), BLUE, opacity=0.75)
        s.rect(P.X(i + 0.5), P.Y(b), P.X(0.38) - P.X(0), P.Y(0) - P.Y(b), ORANGE, opacity=0.75)
    s.text(P.X(0.5), 280, '< 20', 10.5)
    s.text(P.X(len(p) - 0.5), 280, '≥ 80', 10.5)
    s.text(280, 300, 'feature value, in bins of 6', 12, GREY)
    x = 530
    s.rect(x, 70, 14, 14, BLUE, opacity=0.75)
    s.text(x + 22, 82, 'training data', 12.5, anchor='start')
    s.rect(x, 94, 14, 14, ORANGE, opacity=0.75)
    s.text(x + 22, 106, 'live traffic', 12.5, anchor='start')
    s.text(x, 150, f'PSI, live vs training: {p_live:.2f}', 13, RED, 'start', 'bold')
    s.text(x, 174, f'PSI, fresh training-like: {p_same:.2f}', 13, GREEN, 'start', 'bold')
    s.text(x, 210, 'rule of thumb: under 0.1 fine,', 12, GREY, 'start')
    s.text(x, 228, 'over 0.25 a real shift', 12, GREY, 'start')
    s.save('sweep-mlops-drift.svg', OUT)
    return p_live


def quantization():
    import random
    rnd = random.Random(9)
    w = [rnd.gauss(0, 0.05) for _ in range(10000)]
    scale = max(abs(v) for v in w) / 127
    q = [round(v / scale) for v in w]
    err = [abs(v - k * scale) for v, k in zip(w, q)]
    mae = sum(err) / len(err)
    assert max(err) <= scale / 2 + 1e-12 and all(-127 <= k <= 127 for k in q)
    n = 100_000_000
    assert n * 4 // 10 ** 6 == 400 and n // 10 ** 6 == 100
    s = Svg(760, 300, f'Quantization, measured on 10,000 random weights. Each 32-bit weight is replaced by a whole number from '
                      f'−127 to 127 times one shared scale, {scale:.5f}. Every weight moves at most half a step; the average '
                      f'error is {mae:.5f}, about {100 * mae / (sum(abs(v) for v in w) / len(w)):.1f}% of an average weight\'s '
                      f'size. Storage falls from 4 bytes to 1 per weight: a 100-million-weight model goes from 400 MB to 100 MB')
    P = Plot(s, 40, 120, 420, 0, (0, 6), (0, 1))
    s.line(P.X(0), 120, P.X(6), 120, INK, 1.2)
    for k in range(7):
        s.line(P.X(k), 112, P.X(k), 128, GREY, 1.2)
        s.text(P.X(k), 146, f'{k}×scale', 10.5, GREY)
    for v in (0.7, 1.4, 2.55, 3.2, 4.45, 5.1):
        k = round(v)
        s.circle(P.X(v), 96, 5, BLUE)
        arrow(s, P.X(v), 101, P.X(k), 116, ORANGE, 1.2)
    s.text(250, 70, 'each weight snaps to the nearest step', 12.5, INK, weight='bold')
    s.text(250, 176, f'measured: largest error {max(err):.5f} (half a step), average {mae:.5f}', 12, GREY)
    s.text(560, 60, 'size of 100M weights', 12.5, INK, weight='bold')
    for i, (lab, mb, col) in enumerate((('float32', 400, GREY), ('int8', 100, GREEN))):
        y = 80 + i * 50
        s.rect(510, y, 220 * mb / 400, 30, col, opacity=0.75)
        s.text(516, y + 20, f'{lab}: {mb} MB', 12.5, INK, 'start', 'bold')
    s.text(380, 240, 'smaller and faster for a phone or a camera; a small accuracy cost', 12.5, GREY)
    s.save('sweep-edge-quantization.svg', OUT)


def bn2_ex1_symbols():
    s = Svg(640, 350, 'Worked example 1, the formula on the burglary network: one factor from each node. P(not B) and P(not E) '
                      'from the two root nodes, P(A given not B, not E) from the alarm, and P(J given A) and P(M given A) from '
                      'John and Mary. Step 2 looks up each number')
    for a, b in (('B', 'A'), ('E', 'A'), ('A', 'J'), ('A', 'M')):
        edge(s, BPOS[a], BPOS[b])
    names = {'B': '¬B', 'E': '¬E', 'A': 'A', 'J': 'J', 'M': 'M'}
    labs = {'B': 'P(¬B)', 'E': 'P(¬E)', 'A': 'P(A | ¬B, ¬E)', 'J': 'P(J | A)', 'M': 'P(M | A)'}
    off = {'B': (-38, 5, 'end'), 'E': (38, 5, 'start'), 'A': (40, 5, 'start'), 'J': (-38, 5, 'end'), 'M': (38, 5, 'start')}
    for k, (x, y) in BPOS.items():
        node(s, x, y, names[k], RED if k in 'BE' else BLUE)
        dx, dy, an = off[k]
        s.text(x + dx, y + dy, labs[k], 13.5, PURPLE, an, 'bold')
    s.text(320, 330, 'each node given its parents, all five multiplied', 13.5, INK, weight='bold')
    s.save('sweep-bn2-ex1-symbols.svg', OUT)


def later_sections():
    for fn in (ev_spread, mm_stages, grad_contour, grad_steps, cv_preprocess, cv_augment, tl_freeze, nlp_preprocess,
               nlp_embeddings, sos_flock, sos_rule90, sos_aco, arch_families, arch_params, scratch_vs_ft, lora_params,
               xai_shap, mlops_tracking, mlops_dag, skew_measured, mlops_rollout, drift_psi, quantization, bn2_ex1_symbols):
        fn()


if __name__ == '__main__':
    naive_bayes()
    bayes_nets()
    other_classical()
    later_sections()
    print('machine learning sweep diagrams (batch 2): done')

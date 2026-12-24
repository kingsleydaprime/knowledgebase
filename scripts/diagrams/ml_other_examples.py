"""Draw the pictures for the worked examples in machine-learning/11-other-architectures
(autoencoders and GANs, recommendation systems, reinforcement learning, self-organising
maps, rational decision making 1 and 2).

    python3 scripts/diagrams/ml_other_examples.py      # run from the vault root

Each function computes its example's numbers, asserts what the lesson prints, then
draws. If an assert fails, the lesson is wrong: fix the lesson, not the picture.
Output: machine-learning/images/ag-*, rs-*, rl-*, so-*, rd-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from machine_learning import ORANGE, OUT, Plot  # noqa: E402
from ml_more_examples import GREY, FAINT, PURPLE, r  # noqa: E402
from svgkit import INK, PIX, ACCENT, TRUE, Svg  # noqa: E402


def hbars(s, x0, y0, items, scale, h=24, gap=12, fmt='{:g}', zero=None):
    """items: (label, value, colour). Negative values draw left of x0 (zero line)."""
    for k, (lab, v, col) in enumerate(items):
        y = y0 + k * (h + gap)
        s.text(x0 - 8 - (zero or 0), y + 16, lab, 11, INK, 'end', 'bold')
        if v >= 0:
            s.rect(x0, y, v * scale, h, col)
            s.text(x0 + v * scale + 6, y + 16, fmt.format(v), 11, col, 'start', 'bold')
        else:
            s.rect(x0 + v * scale, y, -v * scale, h, col)
            s.text(x0 + v * scale - 6, y + 16, fmt.format(v), 11, col, 'end', 'bold')


def signed_bars(s, label_x, zero_x, y0, items, scale, fmt, h=24, gap=12):
    """Labels in a column ending at label_x; bars grow left (negative) or right (positive) of zero_x."""
    for k, (lab, v, col) in enumerate(items):
        y = y0 + k * (h + gap)
        s.text(label_x, y + 16, lab, 11, INK, 'end', 'bold')
        if v >= 0:
            s.rect(zero_x, y, max(v * scale, 2), h, col)
            s.text(zero_x + v * scale + 6, y + 16, fmt.format(v) if v else '0', 11, col, 'start', 'bold')
        else:
            s.rect(zero_x + v * scale, y, -v * scale, h, col)
            s.text(zero_x + 6, y + 16, fmt.format(v), 11, col, 'start', 'bold')
    s.line(zero_x, y0 - 8, zero_x, y0 + len(items) * (h + gap), INK, 1.2)


def mse(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) / len(a)


# ---------- Autoencoders and GANs ----------

def autoencoders():
    n_in, n_lat = 28 * 28, 32
    enc, dec = n_in * n_lat + n_lat, n_lat * n_in + n_in
    assert n_in == 784 and n_in / n_lat == 24.5 and enc == 25120 and dec == 25872 and enc + dec == 50992
    s = Svg(560, 230, 'Autoencoder example 1: a 28 × 28 image is 784 numbers; the bottleneck holds 32, 24.5 times fewer. '
                      'The encoder layer has 784 × 32 + 32 = 25,120 parameters and the decoder layer 32 × 784 + 784 = 25,872')
    s.rect(30, 40, 60, 140, '#eff6ff', PIX, 1.5)
    s.text(60, 115, '784', 13, PIX, 'middle', 'bold')
    s.add(f'<polygon points="95,40 250,95 250,125 95,180" fill="{PIX}" fill-opacity="0.12" stroke="{PIX}"/>')
    s.text(172, 205, 'encoder: 25,120', 11, PIX, 'middle', 'bold')
    s.rect(255, 95, 50, 30, '#fff7ed', ORANGE, 1.5)
    s.text(280, 115, '32', 13, ORANGE, 'middle', 'bold')
    s.add(f'<polygon points="310,95 465,40 465,180 310,125" fill="{ACCENT}" fill-opacity="0.12" stroke="{ACCENT}"/>')
    s.text(388, 205, 'decoder: 25,872', 11, ACCENT, 'middle', 'bold')
    s.rect(470, 40, 60, 140, '#ecfdf5', ACCENT, 1.5)
    s.text(500, 115, '784', 13, ACCENT, 'middle', 'bold')
    s.text(60, 30, 'image', 10, GREY)
    s.text(280, 85, 'bottleneck', 10, GREY)
    s.text(500, 30, 'rebuilt', 10, GREY)
    s.text(280, 225, '784 ÷ 32 = 24.5 times fewer numbers in the middle', 11, INK, 'middle', 'bold')
    s.save('ag-ex1-bottleneck.svg', OUT)

    a_in, a_out = (1, 0, 1, 1), (0.9, 0.1, 0.8, 1.0)
    b_in, b_out = (1, 1, 0, 0), (0.2, 0.9, 0.7, 0.1)
    ea, eb = mse(a_in, a_out), mse(b_in, b_out)
    assert r(ea, 6) == 0.015 and r(eb, 6) == 0.2875
    s = Svg(560, 250, 'Autoencoder example 2: input A (1, 0, 1, 1) is rebuilt as (0.9, 0.1, 0.8, 1.0), error 0.015. Input B '
                      '(1, 1, 0, 0) is rebuilt as (0.2, 0.9, 0.7, 0.1), error 0.2875. With a threshold of 0.1, B is flagged '
                      'as an anomaly')
    for k, (name, xi, xo, e) in enumerate((('A', a_in, a_out, ea), ('B', b_in, b_out, eb))):
        x0 = 40 + k * 270
        s.text(x0 + 100, 24, f'input {name}', 12, INK, 'middle', 'bold')
        for j, (u, v) in enumerate(zip(xi, xo)):
            bx = x0 + j * 50
            s.rect(bx, 140 - u * 90, 18, u * 90, PIX)
            s.rect(bx + 20, 140 - v * 90, 18, v * 90, ORANGE)
        s.line(x0 - 6, 140, x0 + 196, 140, INK, 1)
        bad = e > 0.1
        s.text(x0 + 100, 170, f'MSE = {e:g}', 12, TRUE if bad else ACCENT, 'middle', 'bold')
        s.text(x0 + 100, 190, 'above 0.1: anomaly' if bad else 'below 0.1: normal', 11, TRUE if bad else ACCENT,
               'middle', 'bold')
    s.rect(170, 212, 12, 12, PIX)
    s.text(188, 222, 'input', 10, INK, 'start')
    s.rect(240, 212, 12, 12, ORANGE)
    s.text(258, 222, 'reconstruction', 10, INK, 'start')
    s.text(280, 244, 'Trained on normal data, the autoencoder rebuilds normal inputs well and odd ones badly.', 10, GREY)
    s.save('ag-ex2-reconstruction.svg', OUT)

    rounds = ((0.9, 0.2), (0.9, 0.6))
    vals = []
    for dr, df in rounds:
        d_loss = -math.log(dr) - math.log(1 - df)
        g_loss = -math.log(df)
        vals.append((d_loss, g_loss))
    assert [(r(a, 4), r(b, 4)) for a, b in vals] == [(0.3285, 1.6094), (1.0217, 0.5108)]
    assert r(-math.log(0.9), 4) == 0.1054 and r(-math.log(0.8), 4) == 0.2231 and r(-math.log(0.4), 4) == 0.9163
    s = Svg(560, 250, 'GAN example: early on, the discriminator gives a real image 0.9 and a fake 0.2. Its loss is −ln 0.9 − ln '
                      '0.8 = 0.3285 and the generator\'s loss is −ln 0.2 = 1.6094. Later the fake gets 0.6: the discriminator\'s '
                      'loss rises to 1.0217 and the generator\'s falls to 0.5108')
    for k, ((dr, df), (dl, gl), title) in enumerate(zip(rounds, vals, ('early: D(fake) = 0.2', 'later: D(fake) = 0.6'))):
        x0 = 130 + k * 270
        s.text(x0 + 40, 26, title, 12, INK, 'middle', 'bold')
        hbars(s, x0, 50, (('discriminator', dl, PIX), ('generator', gl, ORANGE)), 70, fmt='{:.4f}')
    s.text(280, 150, 'Discriminator loss = −ln D(real) − ln(1 − D(fake))', 11, PIX, 'middle', 'bold')
    s.text(280, 172, 'Generator loss = −ln D(fake)', 11, ORANGE, 'middle', 'bold')
    s.text(280, 206, 'As the fakes get more convincing, one network\'s loss falls while the other\'s rises.', 11, INK,
           'middle')
    s.text(280, 228, 'That tug of war is the whole of GAN training.', 10, GREY)
    s.save('ag-ex3-discriminator.svg', OUT)


# ---------- Recommendation systems ----------

def cos(a, b):
    return sum(x * y for x, y in zip(a, b)) / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


def recsys():
    you, ada, ben = (5, 3, 4), (4, 3, 5), (1, 5, 2)
    ca, cb = cos(you, ada), cos(you, ben)
    assert sum(x * y for x, y in zip(you, ada)) == 49 and sum(x * y for x, y in zip(you, ben)) == 28
    assert sum(x * x for x in you) == 50 == sum(x * x for x in ada) and sum(x * x for x in ben) == 30
    assert r(ca, 3) == 0.98 and r(cb, 3) == 0.723
    s = Svg(560, 240, 'Recommendation example 1: you rated three films 5, 3, 4; Ada rated them 4, 3, 5; Ben 1, 5, 2. Cosine '
                      'similarity: you and Ada 49 / 50 = 0.98; you and Ben 28 / √1500 ≈ 0.723. Ada is more like you')
    films = ('Film 1', 'Film 2', 'Film 3')
    for j, f in enumerate(films):
        x0 = 60 + j * 120
        s.text(x0 + 45, 26, f, 11, GREY, 'middle', 'bold')
        for i, (vec, col) in enumerate(((you, PIX), (ada, ACCENT), (ben, ORANGE))):
            h = vec[j] * 22
            s.rect(x0 + i * 30, 150 - h, 26, h, col)
            s.text(x0 + i * 30 + 13, 146 - h, str(vec[j]), 10, INK, 'middle', 'bold')
    s.line(50, 150, 410, 150, INK, 1)
    for i, (lab, col) in enumerate((('you', PIX), ('Ada', ACCENT), ('Ben', ORANGE))):
        s.rect(430, 50 + i * 24, 12, 12, col)
        s.text(448, 60 + i * 24, lab, 11, INK, 'start', 'bold')
    s.text(280, 186, 'cos(you, Ada) = (20 + 9 + 20) / (√50 × √50) = 49 / 50 = 0.98', 11, ACCENT, 'middle', 'bold')
    s.text(280, 208, 'cos(you, Ben) = (5 + 15 + 8) / (√50 × √30) ≈ 28 / 38.73 ≈ 0.723', 11, ORANGE, 'middle', 'bold')
    s.text(280, 232, 'Ada\'s bars rise and fall with yours; Ben\'s go the other way.', 10, GREY)
    s.save('rs-ex1-cosine.svg', OUT)

    pred = (ca * 5 + cb * 2) / (ca + cb)
    assert r(pred, 2) == 3.73 and r(0.98 * 5 + 0.723 * 2, 3) == 6.346 and r(0.98 + 0.723, 3) == 1.703
    s = Svg(560, 210, 'Recommendation example 2: Ada (similarity 0.98) rated film 4 a 5, Ben (0.723) rated it a 2. The '
                      'predicted rating for you is (0.98 × 5 + 0.723 × 2) / (0.98 + 0.723) ≈ 3.73')
    X = lambda v: 60 + (v - 1) * 110
    s.line(X(1), 100, X(5), 100, INK, 1.2)
    for t in range(1, 6):
        s.line(X(t), 95, X(t), 105, INK, 1)
        s.text(X(t), 124, str(t), 11, GREY)
    for v, col, lab in ((5, ACCENT, 'Ada: 5 (weight 0.98)'), (2, ORANGE, 'Ben: 2 (weight 0.723)'), (pred, PIX, 'you: ≈ 3.73')):
        s.circle(X(v), 100, 8 if col == PIX else 6, col)
        s.text(X(v), 80 if col != PIX else 150, lab, 11, col, 'middle', 'bold')
    s.text(280, 30, 'rating for film 4 (1 to 5 stars)', 11, GREY)
    s.text(280, 184, 'A weighted average: the more similar user pulls the prediction towards their rating.', 11, INK,
           'middle')
    s.save('rs-ex2-predict.svg', OUT)

    user, action, romance = (1.2, 0.5), (2, 0.1), (0.3, 1.8)
    sa, sr = sum(a * b for a, b in zip(user, action)), sum(a * b for a, b in zip(user, romance))
    assert r(sa, 3) == 2.45 and r(sr, 3) == 1.26
    s = Svg(460, 330, 'Recommendation example 3: user vector (1.2, 0.5), action film (2, 0.1), romance film (0.3, 1.8). Dot '
                      'products: 2.4 + 0.05 = 2.45 for the action film and 0.36 + 0.9 = 1.26 for the romance. Recommend the '
                      'action film')
    p_ = Plot(s, 60, 20, 260, 260, (0, 2.2), (0, 2.2))
    p_.axes('taste 1 (action)', 'taste 2 (romance)', xticks=(0, 1, 2), yticks=(0, 1, 2))
    for v, col, lab in ((user, PIX, 'user'), (action, ACCENT, 'action film'), (romance, ORANGE, 'romance film')):
        s.line(p_.X(0), p_.Y(0), p_.X(v[0]), p_.Y(v[1]), col, 2.4)
        p_.dot(*v, col, 5)
        s.text(p_.X(v[0]) + 8, p_.Y(v[1]) - 8, f'{lab} {v}', 10, col, 'start', 'bold')
    s.text(340, 100, 'user · action', 11, INK, 'start', 'bold')
    s.text(340, 118, '= 2.45', 12, ACCENT, 'start', 'bold')
    s.text(340, 160, 'user · romance', 11, INK, 'start', 'bold')
    s.text(340, 178, '= 1.26', 12, ORANGE, 'start', 'bold')
    s.save('rs-ex3-dot-product.svg', OUT)


# ---------- Reinforcement learning ----------

def rl():
    g = 0.9
    ret_a = sum(rw * g ** k for k, rw in enumerate((0, 0, 10)))
    ret_b = sum(rw * g ** k for k, rw in enumerate((0, 0, 0, 12)))
    assert r(ret_a, 3) == 8.1 and r(ret_b, 3) == 8.748
    assert r(10 * 0.5 ** 2, 3) == 2.5 and r(12 * 0.5 ** 3, 3) == 1.5
    s = Svg(560, 260, 'Reinforcement example 1, discounted return with γ = 0.9: plan A gets 10 at step 3, worth 0.81 × 10 = 8.1 '
                      'now; plan B gets 12 at step 4, worth 0.729 × 12 = 8.748. With γ = 0.5 they are worth 2.5 and 1.5')
    for k, (name, rews) in enumerate((('plan A', (0, 0, 10)), ('plan B', (0, 0, 0, 12)))):
        y0 = 40 + k * 90
        s.text(60, y0 + 22, name, 12, INK, 'end', 'bold')
        for j, rw in enumerate(rews):
            x = 80 + j * 80
            s.rect(x, y0, 70, 34, '#fff7ed' if rw else '#f8fafc', ORANGE if rw else FAINT, 1)
            s.text(x + 35, y0 + 15, f'step {j + 1}', 9, GREY)
            s.text(x + 35, y0 + 29, f'reward {rw}', 10, INK, 'middle', 'bold')
            s.text(x + 35, y0 + 50, f'× 0.9^{j}' if j else '× 1', 9, GREY)
        val = ret_a if k == 0 else ret_b
        s.text(470, y0 + 22, f'= {val:g}', 13, ACCENT, 'middle', 'bold')
    s.text(280, 220, 'γ = 0.9: waiting for 12 pays (8.748 > 8.1). γ = 0.5: take the 10 (2.5 > 1.5).', 11, INK, 'middle',
           'bold')
    s.text(280, 244, 'γ sets how much the agent cares about later rewards.', 10, GREY)
    s.save('rl-ex1-return.svg', OUT)

    q, a, rw, gm, mq = 2, 0.5, 1, 0.9, 4
    target = rw + gm * mq
    new = q + a * (target - q)
    assert r(target, 3) == 4.6 and r(new, 3) == 3.3
    s = Svg(540, 200, 'Reinforcement example 2, one Q-learning update: Q = 2, reward 1, best Q in the next state 4, γ = 0.9, '
                      'α = 0.5. Target 1 + 0.9 × 4 = 4.6; Q moves half way from 2 towards 4.6, to 3.3')
    X = lambda v: 50 + v * 90
    s.line(X(0), 100, X(5), 100, INK, 1.2)
    for t in range(6):
        s.line(X(t), 95, X(t), 105, INK, 1)
        s.text(X(t), 124, str(t), 11, GREY)
    for v, col, lab, dy in ((q, GREY, 'old Q = 2', -16), (new, ACCENT, 'new Q = 3.3', -16), (target, ORANGE, 'target 4.6', -16)):
        s.circle(X(v), 100, 7, col)
        s.text(X(v), 100 + dy, lab, 11, col, 'middle', 'bold')
    s.line(X(q) + 8, 140, X(new) - 4, 140, ACCENT, 2)
    s.text((X(q) + X(new)) / 2, 158, 'α × (4.6 − 2) = 1.3', 10, ACCENT, 'middle', 'bold')
    s.text(270, 30, 'target = reward + γ × (best Q next) = 1 + 0.9 × 4 = 4.6', 11, INK, 'middle', 'bold')
    s.text(270, 190, 'Q only moves part of the way: one experience is not the whole truth.', 10, GREY)
    s.save('rl-ex2-q-update.svg', OUT)

    eps, n = 0.1, 4
    best = 1 - eps + eps / n
    other = eps / n
    assert r(best, 3) == 0.925 and r(other, 3) == 0.025 and r(best + 3 * other, 9) == 1
    s = Svg(520, 230, 'Reinforcement example 3, ε-greedy with ε = 0.1 and four actions: the best-known action is chosen with '
                      'probability 0.9 + 0.1 / 4 = 0.925, and each of the other three with 0.1 / 4 = 0.025')
    for j in range(n):
        p = best if j == 0 else other
        x = 80 + j * 100
        s.rect(x, 170 - p * 140, 60, p * 140, ACCENT if j == 0 else ORANGE)
        s.text(x + 30, 164 - p * 140, f'{p:g}', 11, INK, 'middle', 'bold')
        s.text(x + 30, 188, 'best action' if j == 0 else f'action {j + 1}', 10, GREY)
    s.line(70, 170, 470, 170, INK, 1)
    s.text(260, 214, '90% of the time exploit; 10% pick at random (which can still land on the best one).', 11, INK,
           'middle')
    s.save('rl-ex3-epsilon.svg', OUT)


def rl_street():
    """Worked examples 4 and 5: Q-learning over several trips along one street."""
    alpha, gm, reward = 0.5, 0.8, 10
    q = {1: 0.0, 2: 0.0, 3: 0.0}          # value of "go right" at each stop; stop 4 is the buka
    table = []
    for _ in range(3):
        for st in (1, 2, 3):
            target = reward if st == 3 else gm * q[st + 1]
            q[st] += alpha * (target - q[st])
        table.append([r(q[k], 4) for k in (1, 2, 3)])
    assert table == [[0, 0, 5], [0, 2, 7.5], [0.8, 4, 8.75]]
    left = 0 + alpha * (0 + gm * max(q[2], 0) - 0)
    assert r(left, 4) == 1.6
    long = dict(q)
    for _ in range(200):
        for st in (1, 2, 3):
            long[st] += alpha * ((reward if st == 3 else gm * long[st + 1]) - long[st])
    assert [r(long[k], 3) for k in (1, 2, 3)] == [6.4, 8, 10]
    # quiz: A -> B -> charger, reward 8, gamma 0.5, alpha 0.5, two trips
    a = b = 0.0
    for _ in range(2):
        a += 0.5 * (0.5 * b - a)
        b += 0.5 * (8 - b)
    assert (a, b) == (1, 6)

    def street(s, y, vals, size=64):
        names = ['stop 1', 'stop 2', 'stop 3', 'buka']
        for k, nm in enumerate(names):
            x = 100 + k * 120
            v = vals[k] if k < 3 else None
            fill = '#fff7ed' if k == 3 else ('#dcfce7' if v else '#f8fafc')
            s.rect(x, y, size + 16, 40, fill, ORANGE if k == 3 else FAINT, 1.2)
            s.text(x + 40, y + 16, nm, 10, GREY)
            s.text(x + 40, y + 32, 'reward 10' if k == 3 else f'{v:g}', 12, ORANGE if k == 3 else INK, 'middle', 'bold')
            if k < 3:
                s.line(x + 84, y + 20, x + 112, y + 20, ACCENT, 1.8)
                s.line(x + 112, y + 20, x + 106, y + 15, ACCENT, 1.8)
                s.line(x + 112, y + 20, x + 106, y + 25, ACCENT, 1.8)

    s = Svg(580, 290, 'Reinforcement example 4: the value of going right at stops 1, 2 and 3 after each trip to the buka. '
                      'Trip 1: 0, 0, 5. Trip 2: 0, 2, 7.5. Trip 3: 0.8, 4, 8.75')
    s.text(290, 26, 'The value of "go right" at each stop', 12, INK, 'middle', 'bold')
    for k, vals in enumerate([[0, 0, 0]] + table):
        y = 44 + k * 54
        s.text(84, y + 25, 'start' if k == 0 else f'trip {k}', 12, INK, 'end', 'bold')
        street(s, y, vals)
    s.text(290, 276, 'Green stops know something. The news moves back one stop on every trip.', 11, GREY)
    s.save('rl-ex4-street.svg', OUT)

    s = Svg(540, 170, 'Reinforcement example 5: at stop 3, going right is worth 8.75 and going left is worth 1.6')
    s.text(270, 28, 'At stop 3, after trying both ways', 12, INK, 'middle', 'bold')
    hbars(s, 130, 52, [('go right', 8.75, ACCENT), ('go left', r(left, 4), GREY)], 38)
    s.text(270, 150, 'The bigger value wins, so Ada goes right.', 11, GREY)
    s.save('rl-ex5-left-or-right.svg', OUT)


# ---------- Self-organising systems 2 ----------

def som():
    nodes = [(1, 1), (3, 3), (5, 5)]
    x = (0, 2)
    d2 = [(x[0] - a) ** 2 + (x[1] - b) ** 2 for a, b in nodes]
    assert d2 == [2, 10, 34]
    mv = lambda w, rate: (w[0] + rate * (x[0] - w[0]), w[1] + rate * (x[1] - w[1]))
    after = [mv(nodes[0], 0.5), mv(nodes[1], 0.25), nodes[2]]
    assert after == [(0.5, 1.5), (2.25, 2.75), (5, 5)]
    s = Svg(440, 400, 'SOM example 2: input (0, 2). Squared distances 2, 10 and 34, so node 1 at (1, 1) wins. It moves half '
                      'way to (0.5, 1.5). Its only neighbour, node 2, moves a quarter of the way to (2.25, 2.75). Node 3 is not '
                      'a neighbour of node 1 and stays at (5, 5)')
    p_ = Plot(s, 60, 20, 320, 320, (-0.5, 5.5), (-0.5, 5.5))
    p_.axes('', '', xticks=range(0, 6), yticks=range(0, 6))
    p_.curve(nodes, FAINT, 2, '5 4')
    p_.curve(after, ACCENT, 2.4)
    for w, w2, lab in zip(nodes, after, ('node 1 (winner)', 'node 2', 'node 3')):
        p_.dot(*w, FAINT, 6)
        p_.dot(*w2, ACCENT, 6)
        s.text(p_.X(w2[0]) + 10, p_.Y(w2[1]) + 16, f'{lab} → {w2}', 10, ACCENT, 'start', 'bold')
    p_.dot(*x, ORANGE, 7)
    s.text(p_.X(0) + 10, p_.Y(2) - 8, 'input (0, 2)', 11, ORANGE, 'start', 'bold')
    s.text(220, 392, 'Grey: before. Green: after. An end node has only one neighbour to drag.', 10, GREY)
    s.save('so-ex2-edge-winner.svg', OUT)

    w, x = (3, 3), (4, 2)
    steps = [w]
    for a in (0.5, 0.25):
        w = (w[0] + a * (x[0] - w[0]), w[1] + a * (x[1] - w[1]))
        steps.append(w)
    gaps = [math.dist(p, x) for p in steps]
    assert steps == [(3, 3), (3.5, 2.5), (3.625, 2.375)] and [r(g_, 3) for g_ in gaps] == [1.414, 0.707, 0.53]
    s = Svg(440, 380, 'SOM example 3: the same input (4, 2) reaches the winner at (3, 3) twice. With α = 0.5 it moves to '
                      '(3.5, 2.5), gap 0.707; then with α shrunk to 0.25 it moves only to (3.625, 2.375), gap 0.530')
    p_ = Plot(s, 60, 20, 300, 300, (2.5, 4.5), (1.5, 3.5))
    p_.axes('', '', xticks=(3, 3.5, 4), yticks=(2, 2.5, 3))
    p_.curve(steps, ACCENT, 2)
    for k, (p, gp) in enumerate(zip(steps, gaps)):
        p_.dot(*p, ACCENT if k else FAINT, 6)
        s.text(p_.X(p[0]) + 10, p_.Y(p[1]) + (-8 if k < 2 else 18), f'{p}, gap {gp:.3f}'.replace('0.530', '0.53'), 10,
               INK, 'start', 'bold')
    p_.dot(*x, ORANGE, 7)
    s.text(p_.X(4) + 8, p_.Y(2) - 8, 'input (4, 2)', 11, ORANGE, 'start', 'bold')
    s.text(220, 372, 'Step 1 (α = 0.5) halves the gap; step 2 (α = 0.25) only takes a quarter.', 10, GREY)
    s.save('so-ex3-shrinking-alpha.svg', OUT)


# ---------- Rational decision making 1 ----------

def rdm1():
    cars = (('Corolla', 6000, 8000), ('Taurus', 4000, 3000), ('Sonata', 2500, 2000))
    nets = [b - c for _, b, c in cars]
    assert nets == [-2000, 1000, 500] and max(range(3), key=lambda i: nets[i]) == 1
    s = Svg(520, 200, 'Decision example 1: net benefit = benefit − cost. Corolla 6,000 − 8,000 = −2,000; Taurus 4,000 − 3,000 = '
                      '1,000; Sonata 2,500 − 2,000 = 500. Choose the Taurus')
    signed_bars(s, 180, 380, 30, [(f'{n}: {b:,} − {c:,}', v / 1000, TRUE if v < 0 else ACCENT if v == 1000 else PIX)
                                  for (n, b, c), v in zip(cars, nets)], 90, '{:+g}k')
    s.text(260, 170, 'Never pick a negative net benefit; among the rest, pick the highest.', 11, INK, 'middle', 'bold')
    s.text(260, 192, 'Net benefit in thousands of dollars.', 10, GREY)
    s.save('rd-ex1-cars.svg', OUT)

    phones = (('Phone A', 500, 600), ('Phone B', 300, 350), ('Phone C', 200, 220))
    nets = [b - c for _, b, c in phones]
    assert nets == [-100, -50, -20] and all(v < 0 for v in nets)
    s = Svg(520, 220, 'Decision example 3: three phones with net benefits 500 − 600 = −100, 300 − 350 = −50 and 200 − 220 = '
                      '−20. All are negative, so the rational choice is to buy none, with net benefit 0')
    signed_bars(s, 180, 380, 30, [(f'{n}: {b} − {c}', v, TRUE) for (n, b, c), v in zip(phones, nets)] +
                [('buy nothing', 0, ACCENT)], 1.6, '{:+g}')
    s.text(260, 196, 'Every phone leaves you worse off. Doing nothing (0) beats all three.', 11, INK, 'middle', 'bold')
    s.save('rd-ex3-buy-none.svg', OUT)

    mb, mc = (5000, 3000, 2000, 1000), 2000
    net = [b - mc for b in mb]
    assert net == [3000, 1000, 0, -1000] and sum(1 for v in net if v > 0) == 2
    s = Svg(520, 280, 'Decision example 4: extra lesson hours with marginal benefits 5,000, 3,000, 2,000 and 1,000 naira and '
                      'a cost of 2,000 naira an hour. Hours 1 and 2 pay; hour 3 exactly breaks even; hour 4 loses. Take 2 '
                      'hours')
    p_ = Plot(s, 70, 20, 380, 200, (0.4, 4.6), (0, 5500))
    p_.axes('hour of lessons', 'naira', xticks=(1, 2, 3, 4), yticks=(0, 1000, 2000, 3000, 4000, 5000))
    for k, b in enumerate(mb, start=1):
        col = ACCENT if b > mc else ORANGE if b == mc else TRUE
        s.rect(p_.X(k) - 25, p_.Y(b), 50, p_.Y(0) - p_.Y(b), col)
        s.text(p_.X(k), p_.Y(b) - 6, f'{b:,}', 10, INK, 'middle', 'bold')
    s.line(p_.X(0.4), p_.Y(mc), p_.X(4.6), p_.Y(mc), PURPLE, 2, '6 4')
    s.text(p_.X(4.55), p_.Y(mc) - 6, 'cost 2,000 an hour', 10, PURPLE, 'end', 'bold')
    s.text(260, 274, 'Green: benefit above cost. Orange: equal, so it adds nothing. Red: a loss.', 10, GREY)
    s.save('rd-ex4-lessons.svg', OUT)


# ---------- Rational decision making 2 ----------

def rdm2():
    ranks = {'BH': (1, 4, 4), 'S': (4, 1, 1), 'IS': (2, 3, 2), 'R': (3, 2, 3)}
    tot = lambda w: {k: round(sum(a * b for a, b in zip(v, w)), 6) for k, v in ranks.items()}
    t1 = tot((0.6, 0.3, 0.1))
    assert t1 == {'BH': 2.2, 'S': 2.8, 'IS': 2.3, 'R': 2.7} and min(t1, key=t1.get) == 'BH'
    t2 = tot((0.4, 0.4, 0.2))
    assert t2 == {'BH': 2.8, 'S': 2.2, 'IS': 2.4, 'R': 2.6} and min(t2, key=t2.get) == 'S'

    for name, w, t, title in (
            ('rd-ex5-family.svg', (0.6, 0.3, 0.1), t1,
             'Decision example 5: weighted totals with LS 0.6, T 0.3, C 0.1. BH 2.2, S 2.8, IS 2.3, R 2.7. Rank 1 is best, '
             'so the lowest total, BH at 2.2, wins'),
            ('rd-ex7-weights-flip.svg', (0.4, 0.4, 0.2), t2,
             'Decision example 7: the same ranks with weights LS 0.4, T 0.4, C 0.2. BH 2.8, S 2.2, IS 2.4, R 2.6. Now better '
             'storage, S at 2.2, wins')):
        s = Svg(540, 250, title)
        cols = (PIX, ORANGE, PURPLE)
        win = min(t, key=t.get)
        for k, key in enumerate(('BH', 'S', 'IS', 'R')):
            y = 40 + k * 40
            s.text(110, y + 17, key, 12, ACCENT if key == win else INK, 'end', 'bold')
            x = 120
            for j, (rk, wt) in enumerate(zip(ranks[key], w)):
                part = rk * wt
                s.rect(x, y, part * 110, 26, cols[j])
                x += part * 110
            s.text(x + 8, y + 18, f'{t[key]:g}' + ('  ← lowest wins' if key == win else ''), 11,
                   ACCENT if key == win else INK, 'start', 'bold')
        for j, (lab, wt) in enumerate(zip(('LS', 'T', 'C'), w)):
            s.rect(140 + j * 120, 214, 12, 12, cols[j])
            s.text(158 + j * 120, 224, f'{lab} rank × {wt:g}', 10, INK, 'start')
        s.text(270, 22, f'weights LS {w[0]:g} · T {w[1]:g} · C {w[2]:g}', 11, GREY, 'middle', 'bold')
        s.save(name, OUT)

    gens = {'A': (8, 4, 6), 'B': (5, 9, 7), 'C': (9, 3, 3)}
    w = (0.5, 0.3, 0.2)
    gt = {k: round(sum(a * b for a, b in zip(v, w)), 6) for k, v in gens.items()}
    assert gt == {'A': 6.4, 'B': 6.6, 'C': 6.0} and max(gt, key=gt.get) == 'B'
    s = Svg(540, 220, 'Decision example 6: generators scored out of 10, higher is better, with weights fuel 0.5, price 0.3 and '
                      'noise 0.2. A: 4 + 1.2 + 1.2 = 6.4; B: 2.5 + 2.7 + 1.4 = 6.6; C: 4.5 + 0.9 + 0.6 = 6.0. The highest, '
                      'B, wins')
    cols = (PIX, ORANGE, PURPLE)
    for k, key in enumerate(('A', 'B', 'C')):
        y = 40 + k * 44
        s.text(100, y + 17, f'generator {key}', 11, ACCENT if key == 'B' else INK, 'end', 'bold')
        x = 110
        for j, (pt, wt) in enumerate(zip(gens[key], w)):
            s.rect(x, y, pt * wt * 50, 26, cols[j])
            x += pt * wt * 50
        s.text(x + 8, y + 18, f'{gt[key]:g}' + ('  ← highest wins' if key == 'B' else ''), 11,
               ACCENT if key == 'B' else INK, 'start', 'bold')
    for j, (lab, wt) in enumerate(zip(('fuel', 'price', 'noise'), w)):
        s.rect(130 + j * 130, 186, 12, 12, cols[j])
        s.text(148 + j * 130, 196, f'{lab} points × {wt:g}', 10, INK, 'start')
    s.text(270, 22, 'points out of 10: higher is better', 11, GREY, 'middle', 'bold')
    s.save('rd-ex6-generators.svg', OUT)


def quiz_checks():
    assert r(mse((0, 1), (0.2, 0.6)), 6) == 0.1
    assert r(-math.log(0.5) - math.log(1 - 0.5), 3) == 1.386
    assert r(cos((1, 2), (2, 4)), 6) == 1 and r(cos((1, 0), (0, 1)), 6) == 0
    assert (3 * 1 + 1 * 2) == 5
    assert r(5 + 0.5 * 5, 6) == 7.5 and r(5 * 0.8 ** 2, 6) == 3.2
    assert r(3 + 0.1 * (2 + 0.5 * 6 - 3), 6) == 3.2
    assert r(1 - 0.2 + 0.2 / 5, 6) == 0.84
    assert ((1, 1)[0] + 0.5 * (3 - 1), 1 + 0.5 * (5 - 1)) == (2.0, 3.0)
    assert [b - c for b, c in ((900, 1000), (400, 300), (700, 650))] == [-100, 100, 50]
    assert sum(1 for b in (800, 600, 500, 300) if b > 450) == 3
    assert r(2 * 0.5 + 1 * 0.3 + 3 * 0.2, 6) == 1.9
    assert 64 * 64 / 128 == 32
    assert r((0.8 * 5 + 0.2 * 0) / (0.8 + 0.2), 6) == 4
    d2 = [(5 - a) ** 2 + (4 - b) ** 2 for a, b in ((1, 1), (3, 3), (5, 5))]
    assert d2 == [25, 5, 1] and d2.index(min(d2)) == 2
    assert r(7 * 0.5 + 5 * 0.3 + 10 * 0.2, 6) == 7
    x1, y1 = 1 * 0.7 + 3 * 0.3, 3 * 0.7 + 1 * 0.3
    x2, y2 = 1 * 0.3 + 3 * 0.7, 3 * 0.3 + 1 * 0.7
    assert (r(x1, 6), r(y1, 6), r(x2, 6), r(y2, 6)) == (1.6, 2.4, 2.4, 1.6)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    autoencoders()
    recsys()
    rl()
    rl_street()
    som()
    rdm1()
    rdm2()
    quiz_checks()
    print('Other-architectures example pictures written to', OUT)

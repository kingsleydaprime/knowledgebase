"""Draw the pictures for the worked examples in the deep-learning lessons
(machine-learning/08-deep-learning: neural network fundamentals, the training loop).

    python3 scripts/diagrams/ml_dl_examples.py      # run from the vault root

Each function computes its example's numbers, asserts what the lesson prints, then
draws. If an assert fails, the lesson is wrong: fix the lesson, not the picture.
Output: machine-learning/images/dl-*.svg and tl-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from machine_learning import ORANGE, OUT, Plot  # noqa: E402
from ml_more_examples import GREY, FAINT, PURPLE, r  # noqa: E402
from svgkit import INK, PIX, ACCENT, TRUE, Svg  # noqa: E402

relu = lambda z: max(0.0, z)
sigmoid = lambda z: 1 / (1 + math.exp(-z))


def node(s, x, y, label, col=PIX, rad=22, sub=None):
    s.circle(x, y, rad, 'white', col)
    s.circle(x, y, rad - 2, 'white', col)
    s.text(x, y + 4, label, 11, INK, 'middle', 'bold')
    if sub:
        s.text(x, y + rad + 14, sub, 10, GREY)


# ---------- Neural Network Fundamentals ----------

def fundamentals():
    x, w, b = (2, -1, 3), (0.5, 2, -1), 1
    z = sum(a * c for a, c in zip(x, w)) + b
    assert z == -3 and relu(z) == 0 and r(sigmoid(z), 3) == 0.047
    s = Svg(560, 250, 'Network example 1: one neuron with inputs 2, −1, 3, weights 0.5, 2, −1 and bias 1. The weighted sum is '
                      '1 − 2 − 3 + 1 = −3. ReLU gives 0; sigmoid gives 0.047')
    for i, (xi, wi) in enumerate(zip(x, w)):
        y = 50 + i * 70
        node(s, 50, y, f'x = {xi}'.replace('-', '−'), PIX, 26)
        s.line(76, y, 250, 120, FAINT, 1.4)
        s.text(130, y + (120 - y) * 0.31 - 7, f'w = {wi:g}'.replace('-', '−'), 11, ORANGE, 'middle', 'bold')
    node(s, 280, 120, 'z = −3', ORANGE, 32)
    s.text(280, 172, '+ bias 1', 10, GREY)
    s.line(312, 110, 400, 70, FAINT, 1.4)
    s.line(312, 130, 400, 170, FAINT, 1.4)
    s.text(460, 66, 'ReLU(−3) = 0', 12, ACCENT, 'middle', 'bold')
    s.text(460, 176, 'σ(−3) = 1 / (1 + e³)', 11, PURPLE, 'middle', 'bold')
    s.text(460, 194, '≈ 0.047', 12, PURPLE, 'middle', 'bold')
    s.text(280, 238, 'z = 2 × 0.5 + (−1) × 2 + 3 × (−1) + 1 = 1 − 2 − 3 + 1 = −3', 11, INK, 'middle', 'bold')
    s.save('dl-ex1-neuron.svg', OUT)

    xin = (1, 2)
    W1, b1 = ((1, -1), (0.5, 1)), (0.5, 0)
    z1 = [sum(a * c for a, c in zip(row, xin)) + bb for row, bb in zip(W1, b1)]
    h = [relu(v) for v in z1]
    yhat = 2 * h[0] + 0.4 * h[1] - 0.2
    assert z1 == [-0.5, 2.5] and h == [0, 2.5] and r(yhat, 6) == 0.8 and r((yhat - 1) ** 2, 6) == 0.04
    s = Svg(560, 270, 'Network example 2: inputs 1 and 2. Hidden neuron 1: 1 × 1 − 1 × 2 + 0.5 = −0.5, ReLU 0. Hidden neuron 2: '
                      '0.5 × 1 + 1 × 2 + 0 = 2.5, ReLU 2.5. Output: 2 × 0 + 0.4 × 2.5 − 0.2 = 0.8. With target 1, the squared '
                      'error is 0.04')
    pos_in, pos_h, pos_o = [(60, 70), (60, 170)], [(270, 70), (270, 170)], (470, 120)
    for (px, py), v in zip(pos_in, xin):
        node(s, px, py, f'{v}', PIX)
    for (hx, hy), zz, hh in zip(pos_h, z1, h):
        for (px, py) in pos_in:
            s.line(px + 22, py, hx - 26, hy, FAINT, 1.2)
        node(s, hx, hy, f'{hh:g}', ACCENT, 26, f'z = {zz:g} → ReLU')
        s.line(hx + 26, hy, pos_o[0] - 26, pos_o[1], FAINT, 1.2)
    node(s, *pos_o, '0.8', ORANGE, 26)
    for txt, (px, py), (hx, hy) in (('1', pos_in[0], pos_h[0]), ('−1', pos_in[1], pos_h[0]),
                                    ('0.5', pos_in[0], pos_h[1]), ('1', pos_in[1], pos_h[1])):
        ax, ay, bx, by = px + 22, py, hx - 26, hy
        tx, ty = ax + 0.25 * (bx - ax), ay + 0.25 * (by - ay)
        s.text(tx, ty - 6 if by <= ay else ty + 14, txt, 10, ORANGE, 'middle', 'bold')
    s.text(375, 84, '× 2', 10, ORANGE, 'middle', 'bold')
    s.text(375, 164, '× 0.4', 10, ORANGE, 'middle', 'bold')
    s.text(470, 165, '− 0.2', 10, GREY)
    s.text(60, 30, 'input', 11, GREY)
    s.text(270, 30, 'hidden (ReLU)', 11, GREY)
    s.text(470, 30, 'output', 11, GREY)
    s.text(280, 236, 'ŷ = 2 × 0 + 0.4 × 2.5 − 0.2 = 0.8', 12, INK, 'middle', 'bold')
    s.text(280, 258, 'Target 1: loss (0.8 − 1)² = 0.04', 11, TRUE, 'middle', 'bold')
    s.save('dl-ex2-forward-pass.svg', OUT)

    scores = (2, 1, 0.1)
    ex = [math.exp(v) for v in scores]
    p = [v / sum(ex) for v in ex]
    assert [r(v, 3) for v in ex] == [7.389, 2.718, 1.105] and r(sum(ex), 3) == 11.213
    assert [r(v, 3) for v in p] == [0.659, 0.242, 0.099] and r(-math.log(p[0]), 3) == 0.417
    s = Svg(560, 260, 'Network example 3: scores 2, 1 and 0.1 for cat, dog and bird. e to each score: 7.389, 2.718, 1.105, '
                      'total 11.213. Softmax probabilities 0.659, 0.242, 0.099. The true class is cat, so cross-entropy is '
                      '−ln 0.659 = 0.417')
    names = ('cat', 'dog', 'bird')
    for i, (nm, sc, e, pp) in enumerate(zip(names, scores, ex, p)):
        y = 40 + i * 50
        s.text(50, y + 16, nm, 12, INK, 'end', 'bold')
        s.text(100, y + 16, f'score {sc:g}', 11, INK, 'middle')
        s.text(190, y + 16, f'e^{sc:g} = {e:.3f}', 11, PIX, 'middle', 'bold')
        s.rect(270, y, 220, 24, '#f3f4f6', FAINT, 1)
        s.rect(270, y, 220 * pp, 24, ACCENT if i == 0 else FAINT)
        s.text(500, y + 16, f'{pp:.3f}', 11, ACCENT if i == 0 else INK, 'start', 'bold')
    s.text(380, 30, 'probability = e^score / 11.213', 10, GREY)
    s.text(280, 210, 'Probabilities add to 1. The true class is cat:', 11, INK, 'middle')
    s.text(280, 234, 'cross-entropy = −ln 0.659 ≈ 0.417', 12, TRUE, 'middle', 'bold')
    s.save('dl-ex3-softmax.svg', OUT)

    sizes = (3, 4, 4, 2)
    weights = [a * b for a, b in zip(sizes, sizes[1:])]
    biases = list(sizes[1:])
    assert weights == [12, 16, 8] and biases == [4, 4, 2] and sum(weights) + sum(biases) == 46
    assert 10 * 32 + 32 + 32 * 1 + 1 == 385
    s = Svg(560, 270, 'Network example 4: a 3-4-4-2 network. Weights between layers: 3 × 4 = 12, 4 × 4 = 16, 4 × 2 = 8, '
                      'total 36. Biases, one per neuron after the input: 4 + 4 + 2 = 10. Parameters: 46')
    xs = (60, 200, 340, 480)
    for k, (n, x) in enumerate(zip(sizes, xs)):
        for j in range(n):
            y = 130 + (j - (n - 1) / 2) * 40
            if k + 1 < len(sizes):
                m = sizes[k + 1]
                for jj in range(m):
                    s.line(x + 12, y, xs[k + 1] - 12, 130 + (jj - (m - 1) / 2) * 40, '#e5e7eb', 1)
            s.circle(x, y, 12, PIX if k == 0 else ORANGE if k == 3 else ACCENT)
        s.text(x, 225, f'{n} neurons', 10, GREY)
    for k in range(3):
        mx = (xs[k] + xs[k + 1]) / 2
        s.text(mx, 30, f'{sizes[k]} × {sizes[k + 1]} = {weights[k]}', 11, INK, 'middle', 'bold')
        s.text(mx, 46, f'+ {biases[k]} biases', 10, GREY)
    s.text(280, 250, 'Weights 12 + 16 + 8 = 36, biases 4 + 4 + 2 = 10: 46 parameters to learn', 12, INK, 'middle', 'bold')
    s.save('dl-ex4-parameters.svg', OUT)


# ---------- The Training Loop in PyTorch ----------

def training_loop():
    n, bs = 10000, 64
    full, last = divmod(n, bs)
    steps = math.ceil(n / bs)
    assert (full, last, steps, steps * 20) == (156, 16, 157, 3140)
    s = Svg(560, 190, 'Training example 1: 10,000 examples in batches of 64. 10,000 ÷ 64 = 156 remainder 16, so each epoch has '
                      '156 full batches and one batch of 16: 157 steps. 20 epochs make 3,140 steps')
    x = 30
    for i in range(12):
        s.rect(x + i * 36, 50, 33, 36, PIX)
    s.text(30 + 12 * 36 + 14, 74, '…', 16, INK, 'middle', 'bold')
    s.rect(30 + 12 * 36 + 34, 50, 33 * 16 / 64 + 4, 36, ORANGE)
    s.text(250, 38, '156 batches of 64', 11, PIX, 'middle', 'bold')
    s.text(500, 38, 'last: 16', 11, ORANGE, 'middle', 'bold')
    s.text(280, 120, '156 × 64 = 9,984, and 10,000 − 9,984 = 16 left over', 11)
    s.text(280, 144, 'Steps per epoch: 156 + 1 = 157   ·   20 epochs: 157 × 20 = 3,140 steps', 12, INK, 'middle', 'bold')
    s.text(280, 170, 'A DataLoader keeps the short last batch unless you pass drop_last=True.', 10, GREY)
    s.save('tl-ex1-steps.svg', OUT)

    L = lambda w: (2 * w - 6) ** 2
    g = lambda w: 2 * (2 * w - 6) * 2

    def path(w, lr, k):
        out = [w]
        for _ in range(k):
            w = w - lr * g(w)
            out.append(w)
        return out

    good = path(1, 0.05, 2)
    assert [r(v, 4) for v in good] == [1, 1.8, 2.28] and L(1) == 16 and g(1) == -16
    assert [r(L(v), 4) for v in good] == [16, 5.76, 2.0736] and r(g(1.8), 4) == -9.6
    bad = path(1, 0.3, 2)
    assert [r(v, 4) for v in bad] == [1, 5.8, -0.92] and [r(L(v), 2) for v in bad] == [16, 31.36, 61.47]

    for name, pts, lr, col, title in (
            ('tl-ex2-gd-step.svg', good, 0.05, ACCENT,
             'Training example 2: the loss (2w − 6)² starting at w = 1, loss 16, gradient −16. With learning rate 0.05 the '
             'steps go to w = 1.8 (loss 5.76) and w = 2.28 (loss 2.07), heading for the minimum at w = 3'),
            ('tl-ex3-lr-too-high.svg', bad, 0.3, TRUE,
             'Training example 3: the same loss with learning rate 0.3. From w = 1 the step jumps past the minimum to w = '
             '5.8 (loss 31.36), then to w = −0.92 (loss 61.47): the loss grows every step')):
        s = Svg(520, 330, title)
        p_ = Plot(s, 70, 20, 380, 230, (-2, 7), (0, 70))
        p_.axes('weight w', 'loss', xticks=(-2, 0, 1, 2, 3, 4, 6), yticks=(0, 20, 40, 60))
        p_.curve([(t / 50, L(t / 50)) for t in range(-100, 351) if L(t / 50) <= 70], PIX, 2)
        for a, b in zip(pts, pts[1:]):
            p_.curve([(a, L(a)), (b, L(b))], col, 1.6, '5 4')
        for k, v in enumerate(pts):
            p_.dot(v, L(v), col, 5)
            lab = f'w = {r(v, 2):g}, loss {r(L(v), 2):g}'.replace('-', '−')
            if v < 3:
                s.text(p_.X(v) + 8, p_.Y(L(v)) - 8, lab, 10, col, 'start', 'bold')
            else:
                s.line(p_.X(v), p_.Y(L(v)) + 6, p_.X(v), p_.Y(12) - 12, col, 1)
                s.text(p_.X(v), p_.Y(12), lab, 10, col, 'middle', 'bold')
        s.text(260, 300, f'learning rate {lr}: w ← w − {lr} × gradient', 12, INK, 'middle', 'bold')
        s.text(260, 320, 'Minimum at w = 3. Rates above 0.25 overshoot further every step.' if lr == 0.3 else
               'Minimum at w = 3. Each step closes 40% of the remaining gap.', 10, GREY)
        s.save(name, OUT)
    assert r(1 - 8 * 0.05, 6) == 0.6 and r(1 - 8 * 0.3, 6) == -1.4 and 1 - 8 * 0.25 == -1

    grads, lr = (0.4, 0.6, 0.5), 0.1
    right, acc, w1, w2, total = [2.0], [2.0], 2.0, 2.0, 0.0
    for gg in grads:
        w1 -= lr * gg
        total += gg
        w2 -= lr * total
        right.append(w1)
        acc.append(w2)
    assert [r(v, 4) for v in right] == [2, 1.96, 1.9, 1.85] and [r(v, 4) for v in acc] == [2, 1.96, 1.86, 1.71]
    s = Svg(520, 310, 'Training example 4: batch gradients 0.4, 0.6 and 0.5, learning rate 0.1, starting at w = 2. With '
                      'zero_grad the weight goes 1.96, 1.90, 1.85. Without it the gradients pile up to 0.4, 1.0 and 1.5, '
                      'and the weight goes 1.96, 1.86, 1.71')
    p_ = Plot(s, 70, 20, 380, 200, (0, 3), (1.6, 2.05))
    p_.axes('step', 'weight w', xticks=(0, 1, 2, 3), yticks=(1.7, 1.8, 1.9, 2.0))
    for pts, col, lab in ((right, ACCENT, 'with zero_grad'), (acc, TRUE, 'without zero_grad')):
        p_.curve(list(enumerate(pts)), col, 2.2)
        for k, v in enumerate(pts):
            p_.dot(k, v, col, 4.5)
            if k > 1 or (k == 1 and col == ACCENT):
                s.text(p_.X(k) + 6, p_.Y(v) + (-8 if col == ACCENT else 16), f'{v:.2f}', 10, col, 'start', 'bold')
        s.text(p_.X(3) - 4, p_.Y(pts[-1]) + (-24 if col == ACCENT else 30), lab, 11, col, 'end', 'bold')
    s.text(260, 276, 'Without zero_grad, step 3 uses 0.4 + 0.6 + 0.5 = 1.5 instead of 0.5.', 11, INK, 'middle', 'bold')
    s.text(260, 298, 'Old batches keep pushing, so the weight moves too far.', 10, GREY)
    s.save('tl-ex4-zero-grad.svg', OUT)


def quiz_checks():
    assert sigmoid(1 + 1 - 2) == 0.5
    assert 0.5 * relu(-1) + 2 * relu(3) + 1 == 7
    assert r(-math.log(0.25), 6) == r(math.log(4), 6) == 1.386294
    assert 4 * 5 + 5 + 5 * 3 + 3 == 43
    assert math.ceil(1000 / 32) == 32 and 1000 - 31 * 32 == 8
    assert 2 - 0.1 * (2 * (2 * 1 - 4) * 1) == 2.4
    assert r(1 - 0.5 * 0.2 - 0.5 * (0.2 + 0.3), 6) == 0.65 and r(1 - 0.5 * 0.2 - 0.5 * 0.3, 6) == 0.75


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    fundamentals()
    training_loop()
    quiz_checks()
    print('Deep-learning example pictures written to', OUT)

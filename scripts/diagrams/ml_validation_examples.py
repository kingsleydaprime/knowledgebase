"""Draw the pictures for the worked examples in the overfitting, regularization and
cross-validation lessons (machine-learning/05-model-evaluation).

    python3 scripts/diagrams/ml_validation_examples.py      # run from the vault root

Each function computes its example's numbers, asserts what the lesson prints, then
draws. If an assert fails, the lesson is wrong: fix the lesson, not the picture.
Output: machine-learning/images/of-*.svg and cv-*.svg.
"""
import math
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from machine_learning import ORANGE, OUT, Plot  # noqa: E402
from ml_more_examples import GREY, FAINT, PURPLE, r  # noqa: E402
from svgkit import INK, PIX, ACCENT, TRUE, Svg  # noqa: E402


def mse(actual, pred):
    return sum((a - p) ** 2 for a, p in zip(actual, pred)) / len(actual)


def lagrange(xs, ys, x):
    t = F(0)
    for i, (xi, yi) in enumerate(zip(xs, ys)):
        p = F(yi)
        for j, xj in enumerate(xs):
            if j != i:
                p *= F(x) - xj
                p /= xi - xj
        t += p
    return t


def pstd(v):
    m = sum(v) / len(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / len(v))


# ---------- Overfitting and Regularization 1 ----------

def of1():
    models = (('A', 0.62, 0.60), ('B', 0.90, 0.87), ('C', 1.00, 0.71))
    gaps = [r(tr - te, 2) for _, tr, te in models]
    assert gaps == [0.02, 0.03, 0.29]
    s = Svg(520, 280, 'Overfitting example 1: three models. A scores 0.62 on training and 0.60 on test, low on both: '
                      'under-fitting. B scores 0.90 and 0.87, high on both with a small gap: a good fit. C scores 1.00 and '
                      '0.71, a gap of 0.29: over-fitting')
    verdict = ('under-fitting', 'good fit', 'over-fitting')
    colour = (ORANGE, ACCENT, TRUE)
    base, top = 200, 40
    for k, ((name, tr, te), g) in enumerate(zip(models, gaps)):
        x0 = 70 + k * 150
        for j, (v, col, lab) in enumerate(((tr, PIX, 'train'), (te, ORANGE, 'test'))):
            h = (base - top) * v
            s.rect(x0 + j * 46, base - h, 40, h, col)
            s.text(x0 + j * 46 + 20, base - h - 6, f'{v:.2f}', 11, INK, 'middle', 'bold')
            s.text(x0 + j * 46 + 20, base + 16, lab, 10, GREY)
        s.text(x0 + 43, base + 36, f'Model {name}: gap {g:.2f}', 11, INK, 'middle', 'bold')
        s.text(x0 + 43, base + 54, verdict[k], 12, colour[k], 'middle', 'bold')
    s.line(50, base, 500, base, INK, 1.2)
    s.text(260, 272, 'Gap = training accuracy − test accuracy. Low on both means too simple.', 10, GREY)
    s.save('of-ex1-diagnose.svg', OUT)

    xs, ys = [1, 2, 3, 4], [3, 4, 8, 9]
    tx, ty = [F(3, 2), F(7, 2)], [F(9, 2), F(15, 2)]
    mean = sum(ys) / 4
    assert mean == 6
    line = lambda x: 2 * x + 1
    cubic = lambda x: lagrange(xs, ys, x)
    assert [line(x) for x in xs] == [3, 5, 7, 9] and [cubic(x) for x in xs] == ys
    assert [cubic(x) for x in tx] == [F(11, 4), F(37, 4)]
    tr = [mse(ys, [mean] * 4), mse(ys, [line(x) for x in xs]), mse(ys, [cubic(x) for x in xs])]
    te = [mse(ty, [mean] * 2), mse(ty, [line(x) for x in tx]), mse(ty, [cubic(x) for x in tx])]
    assert tr == [6.5, 0.5, 0] and te == [F(9, 4), F(1, 4), F(49, 16)] and r(float(te[2]), 2) == 3.06
    s = Svg(640, 300, 'Overfitting example 2: four training points (1, 3), (2, 4), (3, 8), (4, 9) and two test points '
                      '(1.5, 4.5), (3.5, 7.5). Always guessing 6: training MSE 6.5, test 2.25. The line 2x + 1: training '
                      '0.5, test 0.25. The cubic through every training point: training 0, test 3.06')
    fits = (('always 6', lambda x: 6, tr[0], te[0], ORANGE, 'under-fitting'),
            ('line 2x + 1', line, tr[1], te[1], ACCENT, 'good fit'),
            ('cubic through all 4', cubic, tr[2], te[2], TRUE, 'over-fitting'))
    for k, (name, f, a, b, col, verdict_) in enumerate(fits):
        p_ = Plot(s, 40 + k * 205, 30, 170, 170, (0.5, 4.5), (0, 11))
        p_.axes('', '', xticks=(1, 2, 3, 4), yticks=(0, 5, 10))
        p_.curve([(t / 100, float(f(F(t, 100)))) for t in range(70, 431, 2)], col, 2.2)
        for x, y in zip(xs, ys):
            p_.dot(x, y, PIX, 4.5)
        for x, y in zip(tx, ty):
            s.circle(p_.X(float(x)), p_.Y(float(y)), 5, 'white', ORANGE)
            s.circle(p_.X(float(x)), p_.Y(float(y)), 2, ORANGE)
        s.text(p_.X(2.5), 20, name, 12, INK, 'middle', 'bold')
        s.text(p_.X(2.5), 240, f'train MSE {float(a):g}', 11, PIX, 'middle', 'bold')
        s.text(p_.X(2.5), 258, f'test MSE {r(float(b), 2):g}', 11, ORANGE, 'middle', 'bold')
        s.text(p_.X(2.5), 278, verdict_, 12, col, 'middle', 'bold')
    s.text(320, 296, 'Blue dots: training points. Orange rings: test points.', 10, GREY)
    s.save('of-ex2-train-test-mse.svg', OUT)


# ---------- Overfitting and Regularization 2 ----------

def of2():
    A, B = dict(w=(3, -4), data=0.50), dict(w=(1, 1), data=0.70)
    tot = lambda m, lam: m['data'] + lam * sum(w * w for w in m['w'])
    assert sum(w * w for w in A['w']) == 25 and sum(w * w for w in B['w']) == 2
    assert r(tot(A, 0.1), 3) == 3.0 and r(tot(B, 0.1), 3) == 0.9
    assert r(tot(A, 0.001), 3) == 0.525 and r(tot(B, 0.001), 3) == 0.702
    s = Svg(560, 290, 'Regularization example 1, L2: model A has weights 3 and −4 and data loss 0.50; model B has weights 1 and '
                      '1 and data loss 0.70. With λ = 0.1 the totals are 3.0 and 0.9, so B wins. With λ = 0.001 they are '
                      '0.525 and 0.702, so A wins')
    scale = 100
    for k, lam in enumerate((0.1, 0.001)):
        x0 = 100 + k * 300
        s.text(x0 + 40, 22, f'λ = {lam:g}', 13, INK, 'middle', 'bold')
        for j, (name, m) in enumerate((('A', A), ('B', B))):
            y0 = 40 + j * 70
            pen = lam * sum(w * w for w in m['w'])
            s.text(x0 - 10, y0 + 18, f'model {name}', 11, INK, 'end', 'bold')
            s.rect(x0, y0, scale * m['data'] / 1, 26, PIX)
            s.rect(x0 + scale * m['data'], y0, min(scale * pen, 110), 26, ORANGE)
            win = tot(m, lam) == min(tot(A, lam), tot(B, lam))
            s.text(x0, y0 + 44, f"{m['data']:.2f} + {lam:g} × {sum(w * w for w in m['w'])} = {r(tot(m, lam), 3):g}",
                   11, ACCENT if win else INK, 'start', 'bold')
        s.text(x0 + 40, 196, f"{'B' if k == 0 else 'A'} has the lower total", 12, ACCENT, 'middle', 'bold')
    s.rect(150, 222, 14, 12, PIX)
    s.text(170, 232, 'data loss', 11, INK, 'start')
    s.rect(260, 222, 14, 12, ORANGE)
    s.text(280, 232, 'penalty λ × (sum of squared weights)', 11, INK, 'start')
    s.text(280, 262, 'A big λ favours small weights; with a tiny λ the lower data loss wins.', 11, INK, 'middle', 'bold')
    s.text(280, 282, "A's penalty bar at λ = 0.1 (2.5) is cut short to fit.", 10, GREY)
    s.save('of-ex3-l2-penalty.svg', OUT)

    val = [0.90, 0.70, 0.58, 0.52, 0.50, 0.51, 0.53]
    train = [0.88, 0.65, 0.50, 0.41, 0.34, 0.28, 0.23]
    best, wait, stop = None, 0, None
    for e, v in enumerate(val, start=1):
        if best is None or v < best[1]:
            best, wait = (e, v), 0
        else:
            wait += 1
            if wait == 2:
                stop = e
                break
    assert best == (5, 0.50) and stop == 7
    s = Svg(500, 330, 'Regularization example 2, early stopping with patience 2: validation loss by epoch is 0.90, 0.70, '
                      '0.58, 0.52, 0.50, 0.51, 0.53. The best is 0.50 at epoch 5; epochs 6 and 7 do not beat it, so '
                      'training stops after epoch 7 and the weights from epoch 5 are restored')
    p_ = Plot(s, 70, 20, 370, 220, (1, 7), (0, 1))
    p_.axes('epoch', 'loss', xticks=range(1, 8), yticks=(0, 0.25, 0.5, 0.75, 1))
    p_.curve(list(enumerate(train, start=1)), PIX, 2.2)
    p_.curve(list(enumerate(val, start=1)), ORANGE, 2.2)
    for e, v in enumerate(val, start=1):
        p_.dot(e, v, ORANGE, 4)
    s.line(p_.X(5), p_.Y(0), p_.X(5), p_.Y(1), ACCENT, 1.4, '5 4')
    s.text(p_.X(5), p_.Y(1) + 14, 'best: epoch 5, 0.50', 11, ACCENT, 'middle', 'bold')
    s.text(p_.X(6), p_.Y(0.51) + 20, 'wait 1', 10, TRUE, 'middle', 'bold')
    s.text(p_.X(7) + 4, p_.Y(0.53) - 12, 'wait 2: stop', 10, TRUE, 'end', 'bold')
    s.text(p_.X(2.2), p_.Y(0.40), 'training loss', 11, PIX, 'middle', 'bold')
    s.text(p_.X(2.6), p_.Y(0.78), 'validation loss', 11, ORANGE, 'middle', 'bold')
    s.text(250, 300, 'Stop after epoch 7 and restore the weights from epoch 5.', 12, INK, 'middle', 'bold')
    s.text(250, 320, 'Training loss was still falling: it can\'t tell you when to stop.', 10, GREY)
    s.save('of-ex4-early-stopping.svg', OUT)


# ---------- Validation and Tuning 1 ----------

def cv1():
    a = [0.80, 0.85, 0.90, 0.75, 0.80]
    b = [0.83, 0.82, 0.81, 0.82, 0.82]
    assert r(sum(a) / 5, 3) == 0.82 and r(sum(b) / 5, 3) == 0.82
    assert r(pstd(a), 3) == 0.051 and r(pstd(b), 3) == 0.006
    assert r(sum((x - 0.82) ** 2 for x in a), 4) == 0.013
    s = Svg(560, 270, 'Cross-validation example 1: model A scores 0.80, 0.85, 0.90, 0.75, 0.80 on the five folds, mean 0.82, '
                      'standard deviation 0.051. Model B scores 0.83, 0.82, 0.81, 0.82, 0.82, the same mean 0.82 but '
                      'standard deviation 0.006')
    for k, (name, v, sd) in enumerate((('model A', a, pstd(a)), ('model B', b, pstd(b)))):
        p_ = Plot(s, 60 + k * 270, 30, 200, 150, (0.5, 5.5), (0.7, 0.95))
        p_.axes('fold', '', xticks=range(1, 6), yticks=(0.7, 0.8, 0.9))
        for i, x in enumerate(v, start=1):
            s.rect(p_.X(i) - 14, p_.Y(x), 28, p_.Y(0.7) - p_.Y(x), PIX if k == 0 else ACCENT)
        s.line(p_.X(0.5), p_.Y(0.82), p_.X(5.5), p_.Y(0.82), ORANGE, 1.6, '5 4')
        s.text(p_.X(3), 20, name, 12, INK, 'middle', 'bold')
        s.text(p_.X(3), 238, f'mean 0.82 · std {sd:.3f}', 12, INK, 'middle', 'bold')
    s.text(280, 262, 'Same mean, but A swings from 0.75 to 0.90: its score depends on the split.', 11, INK, 'middle', 'bold')
    s.save('cv-ex1-fold-scores.svg', OUT)

    n, k = 103, 5
    sizes = [n // k + (1 if i < n % k else 0) for i in range(k)]
    assert sizes == [21, 21, 21, 20, 20] and sum(sizes) == 103
    assert sorted({n - x for x in sizes}) == [82, 83]
    s = Svg(560, 200, 'Cross-validation example 2: 103 rows in 5 folds. 103 = 5 × 20 + 3, so three folds get 21 rows and two '
                      'get 20. A model tested on a 21-row fold trains on 82 rows; one tested on a 20-row fold trains on 83')
    x = 30
    for i, sz in enumerate(sizes):
        w = sz * 4.8
        s.rect(x, 50, w - 3, 40, PIX if sz == 21 else ACCENT)
        s.text(x + w / 2, 75, f'fold {i + 1}: {sz}', 11, 'white', 'middle', 'bold')
        x += w
    s.text(280, 34, '103 rows', 12, INK, 'middle', 'bold')
    s.text(280, 120, '103 ÷ 5 = 20 remainder 3: the first 3 folds get one extra row.', 11, INK, 'middle', 'bold')
    s.text(280, 144, 'Test on a 21-row fold → train on 103 − 21 = 82 rows.', 11)
    s.text(280, 164, 'Test on a 20-row fold → train on 103 − 20 = 83 rows.', 11)
    s.text(280, 188, 'scikit-learn\'s KFold splits the same way.', 10, GREY)
    s.save('cv-ex2-fold-sizes.svg', OUT)

    rand = [9, 6, 3, 2, 0]
    strat = [4] * 5
    assert sum(rand) == 20 and sum(strat) == 20 and 20 / 100 * 20 == 4
    s = Svg(560, 270, 'Cross-validation example 3: 100 rows, 20 positive, in 5 folds of 20. An unlucky plain split puts 9, 6, '
                      '3, 2 and 0 positives in the folds, so fold 5 has none and its recall is 0/0. A stratified split puts '
                      '4 positives in every fold, 20% like the whole data')
    for k, (name, pos) in enumerate((('unlucky plain K-fold', rand), ('stratified K-fold', strat))):
        x0 = 50 + k * 270
        s.text(x0 + 110, 24, name, 12, INK, 'middle', 'bold')
        for i, p in enumerate(pos):
            bx = x0 + i * 46
            s.rect(bx, 40, 36, 160, '#f3f4f6', FAINT, 1)
            s.rect(bx, 200 - p * 8, 36, p * 8, TRUE if p == 0 else ORANGE)
            s.text(bx + 18, 196 - p * 8, str(p), 11, INK, 'middle', 'bold')
            s.text(bx + 18, 216, f'fold {i + 1}', 9, GREY)
    s.text(280, 240, 'Orange: positives in each 20-row fold. Fold 5 on the left has none: recall there is 0/0.', 11, INK,
           'middle', 'bold')
    s.text(280, 260, 'Stratified: 20 positives ÷ 5 folds = 4 each, 20% of every fold.', 11, ACCENT, 'middle', 'bold')
    s.save('cv-ex3-stratified.svg', OUT)


# ---------- Validation and Tuning 2 ----------

def cv2():
    depths, rates = (2, 4, 6), (0.05, 0.1)
    grid = {(2, 0.05): 0.78, (2, 0.1): 0.80, (4, 0.05): 0.85, (4, 0.1): 0.87, (6, 0.05): 0.86, (6, 0.1): 0.83}
    folds = [0.86, 0.88, 0.85, 0.89]
    assert r(sum(folds) / 4, 3) == grid[(4, 0.1)]
    assert max(grid, key=grid.get) == (4, 0.1)
    assert len(grid) * 4 == 24 and len(grid) * 4 + 1 == 25
    s = Svg(520, 300, 'Tuning example: max_depth 2, 4 or 6 and learning_rate 0.05 or 0.1, each scored by 4-fold cross-'
                      'validation. Mean scores: depth 2: 0.78 and 0.80; depth 4: 0.85 and 0.87; depth 6: 0.86 and 0.83. '
                      'The best is depth 4 with rate 0.1 at 0.87. 6 combinations × 4 folds = 24 fits, plus 1 refit = 25')
    x0, y0, w, h = 150, 50, 110, 44
    for j, lr in enumerate(rates):
        s.text(x0 + j * w + w / 2, y0 - 10, f'learning_rate {lr:g}', 11, GREY, 'middle', 'bold')
    for i, d in enumerate(depths):
        s.text(x0 - 10, y0 + i * h + h / 2 + 4, f'max_depth {d}', 11, GREY, 'end', 'bold')
        for j, lr in enumerate(rates):
            v = grid[(d, lr)]
            best = (d, lr) == (4, 0.1)
            shade = int(255 - (v - 0.75) / 0.13 * 120)
            s.rect(x0 + j * w, y0 + i * h, w - 4, h - 4, f'rgb({shade},{shade + 10 if shade < 245 else 255},255)',
                   ACCENT if best else FAINT, 3 if best else 1)
            s.text(x0 + j * w + (w - 4) / 2, y0 + i * h + h / 2 + 3, f'{v:.2f}', 13, INK, 'middle', 'bold')
    s.text(400, 100, 'best cell:', 11, INK, 'start', 'bold')
    s.text(400, 118, 'folds 0.86, 0.88,', 11, INK, 'start')
    s.text(400, 136, '0.85, 0.89', 11, INK, 'start')
    s.text(400, 154, 'mean = 3.48 / 4', 11, INK, 'start')
    s.text(400, 172, '= 0.87', 12, ACCENT, 'start', 'bold')
    s.text(260, 222, 'Pick the highest mean CV score: max_depth 4, learning_rate 0.1.', 12, INK, 'middle', 'bold')
    s.text(260, 246, 'Fits: 3 × 2 = 6 combinations × 4 folds = 24, then 1 refit on all training data = 25.', 11)
    s.text(260, 270, 'The test set is not used anywhere in this table.', 10, GREY)
    s.save('cv-ex4-grid-search.svg', OUT)


def quiz_checks():
    assert r(0.40 + 0.05 * (4 + 1 + 4), 3) == 0.85
    val = [0.80, 0.62, 0.55, 0.57, 0.54, 0.56, 0.58, 0.60]
    best, wait, stop = None, 0, None
    for e, v in enumerate(val, start=1):
        if best is None or v < best[1]:
            best, wait = (e, v), 0
        else:
            wait += 1
            if wait == 2:
                stop = e
                break
    assert best == (5, 0.54) and stop == 7
    assert mse([6, 7, 7, 11], [5, 7, 9, 11]) == 1.25
    assert r(sum([0.70, 0.75, 0.80, 0.75, 0.75]) / 5, 3) == 0.75
    assert [52 // 5 + (1 if i < 52 % 5 else 0) for i in range(5)] == [11, 11, 10, 10, 10]
    assert 30 / 5 == 6
    grid = {(1, 'a'): 0.71, (1, 'b'): 0.74, (2, 'a'): 0.79, (2, 'b'): 0.77}
    assert max(grid, key=grid.get) == (2, 'a') and 4 * 3 + 1 == 13


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    of1()
    of2()
    cv1()
    cv2()
    quiz_checks()
    print('Overfitting and validation example pictures written to', OUT)

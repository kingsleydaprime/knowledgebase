"""Draw the pictures for the worked examples in the evaluation-metrics lessons
(machine-learning/05-model-evaluation: classification metrics, log loss, ROC and AUC,
regression metrics).

    python3 scripts/diagrams/ml_eval_examples.py      # run from the vault root

Each function computes its example's numbers, asserts what the lesson prints, then
draws. If an assert fails, the lesson is wrong: fix the lesson, not the picture.
Output: machine-learning/images/em-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from machine_learning import ORANGE, OUT, Plot  # noqa: E402
from ml_more_examples import GREY, FAINT, PURPLE, r  # noqa: E402
from svgkit import INK, PIX, ACCENT, TRUE, Svg  # noqa: E402


def metrics(tp, fp, fn, tn):
    acc = (tp + tn) / (tp + fp + fn + tn)
    prec = tp / (tp + fp) if tp + fp else None
    rec = tp / (tp + fn)
    f1 = 2 * prec * rec / (prec + rec) if prec and rec else 0
    return acc, prec, rec, f1


def matrix(s, x0, y0, cells, rows=('Actual No', 'Actual Yes'), cols=('Pred No', 'Pred Yes'), w=70, h=40):
    """cells[i][j]: row = actual, column = predicted. Diagonal is right."""
    for j, c in enumerate(cols):
        s.text(x0 + 80 + j * w + w / 2, y0 - 6, c, 10, GREY, 'middle', 'bold')
    for i, rlab in enumerate(rows):
        s.text(x0 + 74, y0 + i * h + h / 2 + 4, rlab, 10, GREY, 'end', 'bold')
        for j in range(len(cols)):
            ok = i == j
            s.rect(x0 + 80 + j * w, y0 + i * h, w - 4, h - 4, '#ecfdf5' if ok else '#fee2e2', ACCENT if ok else TRUE, 1)
            s.text(x0 + 80 + j * w + (w - 4) / 2, y0 + i * h + h / 2 + 3, str(cells[i][j]), 13, INK, 'middle', 'bold')


def bars(s, x0, y0, items, width=200, h=22, gap=10):
    for k, (lab, v, col) in enumerate(items):
        y = y0 + k * (h + gap)
        s.text(x0 - 8, y + 15, lab, 11, INK, 'end', 'bold')
        s.rect(x0, y, width, h, '#f3f4f6', FAINT, 1)
        if v:
            s.rect(x0, y, width * v, h, col)
        s.text(x0 + width + 8, y + 15, 'none (0/0)' if v is None else f'{v:.3f}'.rstrip('0').rstrip('.') or '0', 11, col if v is not None else GREY, 'start', 'bold')


# ---------- Evaluation Metrics 1: classification ----------

def em1():
    acc, prec, rec, f1 = metrics(100, 10, 5, 50)
    assert (r(acc, 3), r(prec, 3), r(rec, 3), r(f1, 3)) == (0.909, 0.909, 0.952, 0.930)
    assert 150 / 165 == acc and 100 / 110 == prec
    s = Svg(500, 230, 'Classification example 1: from the N = 165 matrix (TN 50, FP 10, FN 5, TP 100), accuracy is 150/165 = '
                      '0.909, precision 100/110 = 0.909, recall 100/105 = 0.952 and F1 0.930')
    matrix(s, 0, 40, ((50, 10), (5, 100)))
    bars(s, 330, 30, (('accuracy', acc, PIX), ('precision', prec, ORANGE), ('recall', rec, ACCENT), ('F1', f1, PURPLE)), 110)
    s.text(250, 196, 'accuracy (100 + 50)/165 · precision 100/(100 + 10) · recall 100/(100 + 5)', 11, INK)
    s.text(250, 218, 'F1 = 2 × 0.909 × 0.952 / (0.909 + 0.952) ≈ 0.930', 11, INK, 'middle', 'bold')
    s.save('em-ex1-four-metrics.svg', OUT)

    acc, prec, rec, f1 = metrics(0, 0, 5, 95)
    assert acc == 0.95 and prec is None and rec == 0
    s = Svg(500, 230, 'Classification example 2: 100 patients, 5 sick, and a model that always says healthy: TN 95, FN 5, '
                      'no positives at all. Accuracy 0.95, recall 0, precision undefined')
    matrix(s, 0, 40, ((95, 0), (5, 0)), rows=('Healthy', 'Sick'), cols=('Says healthy', 'Says sick'), w=80)
    bars(s, 330, 40, (('accuracy', acc, PIX), ('recall', 0, ACCENT), ('precision', None, ORANGE)), 100)
    s.text(250, 196, '95 right out of 100, yet all 5 sick patients are missed.', 11, INK, 'middle', 'bold')
    s.text(250, 218, 'It never says "sick", so precision has nothing to divide: 0/0.', 11, GREY)
    s.save('em-ex2-imbalanced.svg', OUT)

    a = metrics(40, 2, 20, 38)
    b = metrics(55, 15, 5, 25)
    assert [r(v, 3) for v in a] == [0.78, 0.952, 0.667, 0.784] and [r(v, 3) for v in b] == [0.8, 0.786, 0.917, 0.846]
    assert r((a[1] + a[2]) / 2, 3) == 0.81
    s = Svg(520, 250, 'Classification example 3, two spam filters on the same 100 emails (60 spam). Filter A: precision 0.952, '
                      'recall 0.667, F1 0.784. Filter B: precision 0.786, recall 0.917, F1 0.846')
    for k, (name, m, cells) in enumerate((('Filter A: careful', a, 'TP 40 · FP 2 · FN 20 · TN 38'),
                                          ('Filter B: eager', b, 'TP 55 · FP 15 · FN 5 · TN 25'))):
        x0 = 110 + k * 260
        s.text(x0 + 40, 24, name, 12, INK, 'middle', 'bold')
        s.text(x0 + 40, 42, cells, 10, GREY)
        bars(s, x0, 60, (('precision', m[1], ORANGE), ('recall', m[2], ACCENT), ('F1', m[3], PURPLE)), 80)
    s.text(260, 186, 'A rarely blocks real mail but lets a third of the spam through.', 11)
    s.text(260, 206, 'B catches almost all spam but blocks 15 real emails.', 11)
    s.text(260, 234, 'Which is better depends on which mistake costs more.', 12, INK, 'middle', 'bold')
    s.save('em-ex3-tradeoff.svg', OUT)

    cm = ((8, 2, 0), (1, 6, 3), (0, 1, 9))
    n = sum(map(sum, cm))
    acc = sum(cm[i][i] for i in range(3)) / n
    prec = [cm[j][j] / sum(cm[i][j] for i in range(3)) for j in range(3)]
    rec = [cm[i][i] / sum(cm[i]) for i in range(3)]
    assert n == 30 and r(acc, 3) == 0.767
    assert [r(v, 3) for v in prec] == [0.889, 0.667, 0.75] and rec == [0.8, 0.6, 0.9]
    s = Svg(520, 260, 'Classification example 4, three classes: a 3 by 3 confusion matrix for cat, dog and rabbit. 23 of 30 '
                      'are right, accuracy 0.767. Precision per class: cat 0.889, dog 0.667, rabbit 0.75. Recall: cat 0.8, '
                      'dog 0.6, rabbit 0.9')
    matrix(s, 0, 40, cm, rows=('Actual cat', 'Actual dog', 'Actual rabbit'), cols=('cat', 'dog', 'rabbit'), w=60)
    s.text(170, 30 - 14, 'predicted', 10, GREY)
    names = ('cat', 'dog', 'rabbit')
    s.text(420, 40, 'precision   recall', 11, GREY, 'middle', 'bold')
    for i in range(3):
        s.text(330, 66 + i * 30, names[i], 11, INK, 'end', 'bold')
        s.text(385, 66 + i * 30, f'{prec[i]:.3f}'.rstrip('0'), 11, ORANGE, 'middle', 'bold')
        s.text(455, 66 + i * 30, f'{rec[i]:g}', 11, ACCENT, 'middle', 'bold')
    s.text(260, 200, 'Precision of a class: its diagonal cell ÷ its column. Recall: diagonal ÷ its row.', 11)
    s.text(260, 222, 'Accuracy = (8 + 6 + 9) / 30 ≈ 0.767. Dog is the weak class: 3 dogs called rabbits.', 11, INK, 'middle', 'bold')
    s.text(260, 246, 'Rows are the actual class, columns the predicted class.', 10, GREY)
    s.save('em-ex4-three-classes.svg', OUT)


# ---------- Evaluation Metrics 2: log loss, ROC and AUC ----------

def em2():
    samples = [(1, 0.9), (0, 0.2), (1, 0.6)]
    losses = [-math.log(p if y == 1 else 1 - p) for y, p in samples]
    assert [r(v, 3) for v in losses] == [0.105, 0.223, 0.511] and r(sum(losses) / 3, 3) == 0.28
    s = Svg(560, 240, 'Log loss example 1: three samples. True 1 given 0.9 loses −ln 0.9 = 0.105; true 0 given 0.2 for class 1 '
                      'loses −ln 0.8 = 0.223; true 1 given 0.6 loses −ln 0.6 = 0.511. The average is 0.280')
    for k, ((y, p), l) in enumerate(zip(samples, losses)):
        y0 = 30 + k * 46
        right = p if y == 1 else 1 - p
        s.text(150, y0 + 16, f'true {y}, P(1) = {p}', 11, INK, 'end', 'bold')
        s.rect(160, y0, 200, 22, '#f3f4f6', FAINT, 1)
        s.rect(160, y0, 200 * right, 22, ACCENT)
        s.text(370, y0 + 16, f'P(true) {right:g} → −ln = {l:.3f}', 11, TRUE, 'start', 'bold')
    s.text(240, 180, 'Green: the probability given to the true class. Only that one counts.', 11)
    s.text(240, 206, 'Log loss = (0.105 + 0.223 + 0.511) / 3 ≈ 0.280', 12, INK, 'middle', 'bold')
    s.text(240, 228, 'For a true 0, the probability of the true class is 1 − P(1).', 10, GREY)
    s.save('em-ex5-logloss.svg', OUT)

    vals = [-math.log(p) for p in (0.9, 0.9, 0.01)]
    assert r(vals[0], 3) == 0.105 and r(vals[2], 3) == 4.605 and r(sum(vals) / 3, 3) == 1.605
    s = Svg(470, 320, 'Log loss example 2: the loss −ln p against the probability p given to the true class. Two good '
                      'predictions at 0.9 lose 0.105 each, one confident wrong prediction at 0.01 loses 4.605, and the '
                      'average is 1.605')
    p_ = Plot(s, 70, 20, 370, 220, (0, 1), (0, 5))
    p_.axes('probability given to the true class', 'loss −ln p', xticks=(0, 0.2, 0.4, 0.6, 0.8, 1), yticks=(0, 1, 2, 3, 4, 5))
    p_.curve([(t / 1000, -math.log(t / 1000)) for t in range(7, 1001)], PIX, 2.2)
    p_.dot(0.9, vals[0], ACCENT, 6)
    s.text(p_.X(0.9), p_.Y(vals[0]) - 12, '0.9 → 0.105', 11, ACCENT, 'middle', 'bold')
    p_.dot(0.01, vals[2], TRUE, 6)
    s.text(p_.X(0.01) + 10, p_.Y(vals[2]) + 4, '0.01 → 4.605', 11, TRUE, 'start', 'bold')
    s.text(235, 290, 'Average of 0.105, 0.105 and 4.605 = 1.605: one confident mistake dominates.', 11, INK, 'middle', 'bold')
    s.text(235, 310, 'The curve shoots up as p → 0: a confident wrong answer is punished hardest.', 10, GREY)
    s.save('em-ex6-confident-wrong.svg', OUT)

    mc = [('B', (0.2, 0.7, 0.1)), ('C', (0.1, 0.3, 0.6))]
    ml = [-math.log(pr['ABC'.index(t)]) for t, pr in mc]
    assert [r(v, 3) for v in ml] == [0.357, 0.511] and r(sum(ml) / 2, 3) == 0.434
    s = Svg(480, 240, 'Log loss example 3, three classes: sample 1 is truly B and gets probabilities A 0.2, B 0.7, C 0.1, so it '
                      'loses −ln 0.7 = 0.357; sample 2 is truly C with A 0.1, B 0.3, C 0.6, so it loses −ln 0.6 = 0.511. '
                      'Average 0.434')
    for k, (t, pr) in enumerate(mc):
        x0 = 40 + k * 230
        s.text(x0 + 90, 24, f'sample {k + 1}: truly {t}', 12, INK, 'middle', 'bold')
        for j, (c, v) in enumerate(zip('ABC', pr)):
            h = v * 120
            s.rect(x0 + 20 + j * 55, 160 - h, 40, h, ACCENT if c == t else FAINT)
            s.text(x0 + 40 + j * 55, 156 - h, f'{v}', 10, INK, 'middle', 'bold')
            s.text(x0 + 40 + j * 55, 176, c, 11, INK, 'middle', 'bold')
        s.text(x0 + 90, 198, f'−ln {pr["ABC".index(t)]} = {ml[k]:.3f}', 11, TRUE, 'middle', 'bold')
    s.text(240, 228, 'Only the true class\'s bar (green) counts. Average = (0.357 + 0.511) / 2 ≈ 0.434', 11, INK, 'middle', 'bold')
    s.save('em-ex7-multiclass-logloss.svg', OUT)

    tp, fn, fp, tn = 30, 20, 10, 40
    rates = dict(TPR=tp / (tp + fn), TNR=tn / (tn + fp), FPR=fp / (fp + tn), FNR=fn / (fn + tp))
    assert rates == dict(TPR=0.6, TNR=0.8, FPR=0.2, FNR=0.4)
    s = Svg(500, 230, 'ROC example 1, the four rates: TP 30, FN 20, FP 10, TN 40. TPR = 30/50 = 0.6, FNR = 20/50 = 0.4, '
                      'TNR = 40/50 = 0.8, FPR = 10/50 = 0.2')
    matrix(s, 0, 40, ((tn, fp), (fn, tp)), rows=('Actual −', 'Actual +'), cols=('Pred −', 'Pred +'))
    s.text(380, 46, 'actual + row (50):', 11, GREY, 'middle', 'bold')
    s.text(380, 66, 'TPR = 30/50 = 0.6', 12, ACCENT, 'middle', 'bold')
    s.text(380, 86, 'FNR = 20/50 = 0.4', 12, TRUE, 'middle', 'bold')
    s.text(380, 116, 'actual − row (50):', 11, GREY, 'middle', 'bold')
    s.text(380, 136, 'TNR = 40/50 = 0.8', 12, ACCENT, 'middle', 'bold')
    s.text(380, 156, 'FPR = 10/50 = 0.2', 12, TRUE, 'middle', 'bold')
    s.text(250, 200, 'Each rate divides by a row: TPR + FNR = 1 and TNR + FPR = 1.', 11, INK, 'middle', 'bold')
    s.save('em-ex8-four-rates.svg', OUT)

    pos, neg = [0.9, 0.7, 0.4], [0.8, 0.3, 0.2]
    pairs = sum(1 for a in pos for b in neg if a > b)
    assert pairs == 7 and r(pairs / 9, 3) == 0.778
    pts = [(0, 0)]
    for t in sorted(pos + neg, reverse=True):
        pts.append((sum(b >= t for b in neg) / 3, sum(a >= t for a in pos) / 3))
    assert [(r(x, 3), r(y, 3)) for x, y in pts] == [(0, 0), (0, 0.333), (0.333, 0.333), (0.333, 0.667), (0.333, 1.0),
                                                    (0.667, 1.0), (1.0, 1.0)]
    area = sum((x2 - x1) * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:]))
    assert r(area, 3) == 0.778
    s = Svg(470, 360, 'ROC example 2: scores for positives 0.9, 0.7, 0.4 and negatives 0.8, 0.3, 0.2. Lowering the threshold '
                      'past each score traces the staircase (0, 0), (0, 1/3), (1/3, 1/3), (1/3, 2/3), (1/3, 1), (2/3, 1), '
                      '(1, 1). The area under it is 7/9 ≈ 0.778, the same as the 7 of 9 positive-negative pairs ranked '
                      'correctly')
    p_ = Plot(s, 60, 20, 280, 280, (0, 1), (0, 1))
    p_.axes('false positive rate', 'true positive rate', xticks=(0, 0.5, 1), yticks=(0, 0.5, 1))
    for t, lab in ((1 / 3, '1/3'), (2 / 3, '2/3')):
        s.text(p_.X(t), p_.Y(0) + 16, lab, 10, GREY)
        s.text(p_.X(0) - 8, p_.Y(t) + 4, lab, 10, GREY, 'end')
    poly = ' '.join(f'{p_.X(x):.1f},{p_.Y(y):.1f}' for x, y in
                    [(0, 0), (0, 1 / 3), (1 / 3, 1 / 3), (1 / 3, 1), (1, 1), (1, 0)])
    s.add(f'<polygon points="{poly}" fill="{PIX}" fill-opacity="0.15"/>')
    s.line(p_.X(0), p_.Y(0), p_.X(1), p_.Y(1), FAINT, 1.2, '5 4')
    p_.curve(pts, PIX, 2.4)
    labels = ['', '0.9 +', '0.8 −', '0.7 +', '0.4 +', '0.3 −', '0.2 −']
    for (x, y), lab in zip(pts, labels):
        p_.dot(x, y, ORANGE, 4.5)
        if lab:
            s.text(p_.X(x) + (-8 if x == 1 else 8), p_.Y(y) + 14, lab, 10, ORANGE, 'end' if x == 1 else 'start', 'bold')
    s.text(360, 80, 'AUC = area', 12, INK, 'start', 'bold')
    s.text(360, 100, '= 1/3 × 1/3', 11, INK, 'start')
    s.text(360, 118, '+ 2/3 × 1', 11, INK, 'start')
    s.text(360, 136, '= 7/9 ≈ 0.778', 12, PIX, 'start', 'bold')
    s.text(360, 180, 'pairs ranked right:', 11, INK, 'start', 'bold')
    s.text(360, 198, '0.9 beats all 3', 11, INK, 'start')
    s.text(360, 216, '0.7 beats 0.3, 0.2', 11, INK, 'start')
    s.text(360, 234, '0.4 beats 0.3, 0.2', 11, INK, 'start')
    s.text(360, 252, '7 of 9 = 0.778', 12, PIX, 'start', 'bold')
    s.text(235, 352, 'Each step: a positive moves the curve up, a negative moves it right.', 10, GREY)
    s.save('em-ex9-roc-auc.svg', OUT)


# ---------- Evaluation Metrics 3: regression ----------

def reg(actual, pred):
    n = len(actual)
    e = [a - p for a, p in zip(actual, pred)]
    mae = sum(abs(v) for v in e) / n
    mse = sum(v * v for v in e) / n
    m = sum(actual) / n
    r2 = 1 - sum(v * v for v in e) / sum((a - m) ** 2 for a in actual)
    mape = sum(abs(v / a) for v, a in zip(e, actual)) / n * 100
    return e, mae, mse, math.sqrt(mse), r2, mape


def em3():
    A, P = [3, 5, 8, 10], [4, 5, 6, 11]
    e, mae, mse, rmse, r2, mape = reg(A, P)
    assert e == [-1, 0, 2, -1] and mae == 1 and mse == 1.5 and r(rmse, 3) == 1.225
    assert r(r2, 3) == 0.793 and r(mape, 1) == 17.1
    s = Svg(480, 300, 'Regression example 1: actual 3, 5, 8, 10 and predicted 4, 5, 6, 11. Errors −1, 0, 2, −1. MAE 1, MSE '
                      '1.5, RMSE 1.225, R² 0.793, MAPE 17.1%')
    p_ = Plot(s, 60, 20, 240, 200, (0.5, 4.5), (0, 12))
    p_.axes('item', 'value', xticks=(1, 2, 3, 4), yticks=(0, 4, 8, 12))
    for i, (a, pr) in enumerate(zip(A, P), start=1):
        s.line(p_.X(i), p_.Y(a), p_.X(i), p_.Y(pr), TRUE, 2)
        p_.dot(i, a, INK, 5)
        s.add(f'<rect x="{p_.X(i) - 5:.1f}" y="{p_.Y(pr) - 5:.1f}" width="10" height="10" fill="{PIX}"/>')
    for k, (lab, v) in enumerate((('MAE', '1'), ('MSE', '1.5'), ('RMSE', '1.225'), ('R²', '0.793'), ('MAPE', '17.1%'))):
        s.text(340, 50 + k * 30, f'{lab} = {v}', 13, INK, 'start', 'bold')
    s.text(240, 266, 'Dots: actual. Squares: predicted. Red lines: the errors −1, 0, 2, −1.', 11)
    s.text(240, 288, 'Every metric is built from those four errors.', 10, GREY)
    s.save('em-ex10-all-five.svg', OUT)

    e1, e2 = [2, 2, 2, 2], [0, 0, 0, 8]
    mae1, mae2 = sum(e1) / 4, sum(e2) / 4
    rm1, rm2 = math.sqrt(sum(v * v for v in e1) / 4), math.sqrt(sum(v * v for v in e2) / 4)
    assert (mae1, mae2, rm1, rm2) == (2, 2, 2, 4)
    s = Svg(480, 240, 'Regression example 2: model A misses by 2, 2, 2, 2 and model B by 0, 0, 0, 8. Both have MAE 2, but '
                      'RMSE is 2 for A and 4 for B')
    for k, (name, errs, rm) in enumerate((('Model A', e1, 2), ('Model B', e2, 4))):
        x0 = 40 + k * 230
        s.text(x0 + 100, 24, name, 12, INK, 'middle', 'bold')
        for j, v in enumerate(errs):
            h = v * 16
            s.rect(x0 + 20 + j * 45, 170 - h, 34, h, ORANGE if v >= 8 else PIX)
            s.text(x0 + 37 + j * 45, 166 - h, str(v), 10, INK, 'middle', 'bold')
        s.text(x0 + 100, 194, f'MAE = 2   RMSE = {rm}', 12, INK, 'middle', 'bold')
    s.text(240, 226, 'Same MAE. RMSE doubles for B because its one big miss is squared.', 11, INK, 'middle', 'bold')
    s.save('em-ex11-same-mae.svg', OUT)

    A, P = [2, 4, 6, 8], [5, 5, 5, 5]
    e, mae, mse, rmse, r2, mape = reg(A, P)
    assert r2 == 0 and mae == 2 and r(rmse, 3) == 2.236
    s = Svg(440, 310, 'Regression example 3: actual 2, 4, 6, 8 and a model that always predicts their mean, 5. The model\'s '
                      'squared misses equal the mean\'s, so R² = 1 − 20/20 = 0, even though MAE is 2')
    p_ = Plot(s, 60, 20, 300, 200, (0.5, 4.5), (0, 10))
    p_.axes('item', 'value', xticks=(1, 2, 3, 4), yticks=(0, 5, 10))
    s.line(p_.X(0.5), p_.Y(5), p_.X(4.5), p_.Y(5), ORANGE, 2.2)
    s.text(p_.X(4.4), p_.Y(5) - 6, 'always predicts 5', 11, ORANGE, 'end', 'bold')
    for i, a in enumerate(A, start=1):
        s.line(p_.X(i), p_.Y(a), p_.X(i), p_.Y(5), TRUE, 1.6, '3 3')
        p_.dot(i, a, INK, 5)
    s.text(220, 280, 'Model misses: 9 + 1 + 1 + 9 = 20. Mean\'s misses: also 20.', 11, INK, 'middle', 'bold')
    s.text(220, 300, 'R² = 1 − 20/20 = 0: it learned nothing beyond the average.', 11, GREY)
    s.save('em-ex12-mean-model.svg', OUT)

    A, P = [100, 2], [110, 4]
    e, mae, mse, rmse, r2, mape = reg(A, P)
    assert mae == 6 and r(mape, 6) == 55
    s = Svg(460, 240, 'Regression example 4, MAPE near zero: actual 100 predicted 110 is a 10% error; actual 2 predicted 4 is a '
                      '100% error, though it is only 2 off. MAPE is 55%, MAE is 6')
    for k, (a, pr, pct) in enumerate(((100, 110, 10), (2, 4, 100))):
        y0 = 40 + k * 60
        s.text(150, y0 + 16, f'actual {a}, predicted {pr}', 11, INK, 'end', 'bold')
        s.rect(160, y0, pct * 2, 22, ORANGE if pct == 100 else PIX)
        s.text(166 + pct * 2, y0 + 16, f'|{a} − {pr}| / {a} = {pct}%', 11, INK, 'start', 'bold')
    s.text(230, 180, 'MAPE = (10% + 100%) / 2 = 55%   ·   MAE = (10 + 2) / 2 = 6', 12, INK, 'middle', 'bold')
    s.text(230, 206, 'A 2-unit miss on a tiny value dominates MAPE.', 11)
    s.text(230, 226, 'When actual values can be near zero, use MAE or RMSE instead.', 10, GREY)
    s.save('em-ex13-mape.svg', OUT)


def quiz_checks():
    acc, prec, rec, f1 = metrics(90, 20, 10, 80)
    assert acc == 0.85 and r(prec, 6) == 0.818182 and rec == 0.9
    assert 196 / 200 == 0.98
    cm = ((5, 1, 0), (2, 7, 1), (0, 3, 5))
    assert r(cm[1][1] / sum(cm[i][1] for i in range(3)), 6) == 0.636364
    pos, neg = [0.8, 0.6], [0.7, 0.2]
    assert sum(a > b for a in pos for b in neg) / 4 == 0.75
    assert r(-math.log(0.25), 4) == 1.3863
    assert r(math.sqrt((0 + 0 + 0 + 16) / 4), 6) == 2
    assert r(reg([200, 4], [180, 6])[5], 6) == 30


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    em1()
    em2()
    em3()
    quiz_checks()
    print('Evaluation-metrics example pictures written to', OUT)

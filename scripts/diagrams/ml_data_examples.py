"""Draw the pictures for the worked examples in the working-with-data lessons
(machine-learning/03-working-with-data: missing data and cleaning, feature engineering
and scaling, train/validation/test splits).

    python3 scripts/diagrams/ml_data_examples.py      # run from the vault root

Each function computes its example's numbers, asserts what the lesson prints, then
draws. If an assert fails, the lesson is wrong: fix the lesson, not the picture.
Output: machine-learning/images/dc-*.svg, fe-*.svg and sp-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from machine_learning import ORANGE, OUT  # noqa: E402
from ml_more_examples import GREY, FAINT, PURPLE, r  # noqa: E402
from svgkit import INK, PIX, ACCENT, TRUE, Svg  # noqa: E402


def median(xs):
    s = sorted(xs)
    n, m = len(s), len(s) // 2
    return s[m] if n % 2 else (s[m - 1] + s[m]) / 2


def pstd(xs):
    m = sum(xs) / len(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / len(xs))


def number_line(s, x0, x1, y, lo, hi, ticks):
    X = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)
    s.line(x0, y, x1, y, INK, 1.2)
    for t in ticks:
        s.line(X(t), y - 4, X(t), y + 4, INK, 1)
        s.text(X(t), y + 18, f'{t:g}', 10, GREY)
    return X


def table(s, x0, y0, head, rows, w=70, h=24, missing='NaN'):
    for j, c in enumerate(head):
        s.text(x0 + j * w + w / 2, y0 + 16, c, 11, INK, 'middle', 'bold')
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            y = y0 + (i + 1) * h
            miss = v == missing
            s.rect(x0 + j * w, y, w - 2, h - 2, '#fee2e2' if miss else '#f8fafc', TRUE if miss else FAINT, 1)
            s.text(x0 + j * w + w / 2, y + 16, str(v), 11, TRUE if miss else INK, 'middle', 'bold' if miss else 'normal')


# ---------- Missing Data and Cleaning ----------

def cleaning():
    inc = [40, 45, 50, 55, 410]
    assert sum(inc) / 5 == 120 and median(inc) == 50
    assert sum(1 for v in inc if v < 120) == 4
    s = Svg(540, 200, 'Cleaning example 1: known incomes 40, 45, 50, 55 and 410 thousand. The mean is 120, higher than four '
                      'of the five; the median is 50, in the middle of the typical incomes')
    X = number_line(s, 40, 500, 90, 0, 450, (0, 100, 200, 300, 400))
    for v in inc:
        s.circle(X(v), 90, 6, PIX)
    s.text(X(47.5), 72, '40, 45, 50, 55', 10, INK, 'middle', 'bold')
    s.text(X(410), 72, '410', 10, INK, 'middle', 'bold')
    for v, col, lab, dy in ((120, TRUE, 'mean 120', 140), (50, ACCENT, 'median 50', 140)):
        s.line(X(v), 100, X(v), dy - 12, col, 1.6, '4 3')
        s.text(X(v) + (14 if v == 120 else -6), dy, lab, 11, col, 'start' if v == 120 else 'end', 'bold')
    s.text(270, 30, 'Which value should fill the missing income?', 12, INK, 'middle', 'bold')
    s.text(270, 180, 'One huge income drags the mean to 120; the median ignores it.', 11)
    s.save('dc-ex1-mean-median.svg', OUT)

    rows = [(1, 25, 'NaN'), (2, 'NaN', '0803…'), (3, 31, 'NaN'), (4, 40, 'NaN'), (5, 36, 'NaN'), (6, 29, '0812…')]
    any_missing = [row for row in rows if 'NaN' in row]
    kept_rows = [row for row in rows if 'NaN' not in row]
    kept_after_col = [row for row in rows if row[1] != 'NaN']
    assert len(any_missing) == 5 and len(kept_rows) == 1 and len(kept_after_col) == 5
    s = Svg(560, 250, 'Cleaning example 2: six rows. Age is missing in row 2; phone is missing in rows 1, 3, 4 and 5. dropna() '
                      'keeps only row 6. Dropping the phone column first, then dropna(), keeps 5 rows')
    table(s, 20, 20, ('row', 'age', 'phone'), rows)
    s.text(400, 60, 'df.dropna()', 12, INK, 'middle', 'bold')
    s.text(400, 80, 'rows with any NaN: 1, 2, 3, 4, 5', 11)
    s.text(400, 100, '→ keeps 1 row of 6', 12, TRUE, 'middle', 'bold')
    s.text(400, 140, 'df.drop(columns="phone").dropna()', 12, INK, 'middle', 'bold')
    s.text(400, 160, 'only row 2 is missing an age', 11)
    s.text(400, 180, '→ keeps 5 rows of 6', 12, ACCENT, 'middle', 'bold')
    s.text(280, 240, 'A mostly-empty column costs fewer rows if you drop the column, not the rows.', 11, GREY)
    s.save('dc-ex2-dropna.svg', OUT)

    train, test = [22, 28, 30, 40], [50, None, 60]
    tm = sum(train) / 4
    known = [v for v in test if v is not None]
    assert tm == 30 and sum(known) / len(known) == 55
    s = Svg(540, 210, 'Cleaning example 3: the training ages 22, 28, 30, 40 have mean 30, so the missing test age is filled '
                      'with 30. Using the test set\'s own mean, 55, would leak test information')
    s.text(140, 30, 'training set', 12, PIX, 'middle', 'bold')
    for i, v in enumerate(train):
        s.rect(40 + i * 50, 44, 44, 30, '#eff6ff', PIX, 1)
        s.text(62 + i * 50, 64, str(v), 12, INK, 'middle', 'bold')
    s.text(140, 100, 'mean = 120 / 4 = 30', 12, PIX, 'middle', 'bold')
    s.text(420, 30, 'test set', 12, ORANGE, 'middle', 'bold')
    for i, v in enumerate(test):
        s.rect(345 + i * 50, 44, 44, 30, '#fff7ed', ORANGE, 1)
        s.text(367 + i * 50, 64, '30' if v is None else str(v), 12, ACCENT if v is None else INK, 'middle', 'bold')
    s.line(200, 100, 385, 70, ACCENT, 1.6)
    s.text(300, 120, 'fill with 30', 11, ACCENT, 'middle', 'bold')
    s.text(270, 160, 'Not 55, the mean of the test ages 50 and 60: that would use the test set', 11, TRUE, 'middle', 'bold')
    s.text(270, 180, 'to prepare the test set.', 11, TRUE, 'middle', 'bold')
    s.text(270, 202, 'Statistics come from the training set, then get applied unchanged.', 10, GREY)
    s.save('dc-ex3-train-stats.svg', OUT)

    ages = [20, 22, 24, 26, 28, 30, 32, 200]
    q1, q3 = median(ages[:4]), median(ages[4:])
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    assert (q1, q3, iqr, lo, hi) == (23, 31, 8, 11, 43)
    assert [a for a in ages if a < lo or a > hi] == [200]
    s = Svg(560, 210, 'Cleaning example 4: ages 20, 22, 24, 26, 28, 30, 32, 200. Q1 = 23, Q3 = 31, IQR = 8. The fences are '
                      '23 − 12 = 11 and 31 + 12 = 43, so 200 is flagged as an outlier')
    X = number_line(s, 40, 520, 110, 0, 210, (0, 50, 100, 150, 200))
    s.rect(X(lo), 96, X(hi) - X(lo), 28, '#ecfdf5', ACCENT, 1)
    s.rect(X(q1), 100, X(q3) - X(q1), 20, '#d1fae5', ACCENT, 1)
    for a in ages:
        s.circle(X(a), 110, 4.5, TRUE if a > hi else PIX)
    for v, lab in ((lo, 'fence 11'), (hi, 'fence 43')):
        s.text(X(v), 88 if v == lo else 76, lab, 10, ACCENT, 'middle', 'bold')
    s.text(X(200), 90, '200: outlier', 11, TRUE, 'middle', 'bold')
    s.text(280, 30, 'Q1 = median of 20, 22, 24, 26 = 23 · Q3 = median of 28, 30, 32, 200 = 31', 11, INK, 'middle', 'bold')
    s.text(280, 50, 'IQR = 31 − 23 = 8 · 1.5 × IQR = 12', 11, INK, 'middle', 'bold')
    s.text(280, 170, 'Green band: from Q1 − 12 = 11 to Q3 + 12 = 43. Anything outside gets a closer look.', 11)
    s.text(280, 192, 'An age of 200 is an entry error: fix or remove it.', 11, TRUE, 'middle', 'bold')
    s.save('dc-ex4-iqr.svg', OUT)


# ---------- Feature Engineering and Scaling ----------

def scaling():
    ages = [20, 30, 60]
    mm = [(a - 20) / 40 for a in ages]
    assert mm == [0, 0.25, 1]
    s = Svg(520, 170, 'Scaling example 1, min-max: ages 20, 30 and 60 become 0, 0.25 and 1')
    X1 = number_line(s, 60, 480, 50, 0, 70, (0, 20, 40, 60))
    X2 = number_line(s, 60, 480, 130, 0, 1, (0, 0.25, 0.5, 0.75, 1))
    for a, v in zip(ages, mm):
        s.circle(X1(a), 50, 6, PIX)
        s.circle(X2(v), 130, 6, ORANGE)
        s.line(X1(a), 56, X2(v), 124, FAINT, 1, '3 3')
        s.text(X1(a), 36, f'{a}', 11, PIX, 'middle', 'bold')
        s.text(X2(v), 116, f'{v:g}', 11, ORANGE, 'middle', 'bold')
    s.text(34, 54, 'age', 10, GREY, 'end')
    s.text(34, 134, 'scaled', 10, GREY, 'end')
    s.text(260, 90, '(x − 20) / (60 − 20)', 11, INK, 'middle', 'bold')
    s.save('fe-ex1-minmax.svg', OUT)

    vals = [10, 20, 30]
    sd = pstd(vals)
    z = [(v - 20) / sd for v in vals]
    assert r(sd, 3) == 8.165 and [r(v, 3) for v in z] == [-1.225, 0, 1.225]
    s = Svg(520, 170, 'Scaling example 2, standardization: 10, 20 and 30 have mean 20 and standard deviation 8.165, and '
                      'become −1.225, 0 and 1.225')
    X1 = number_line(s, 60, 480, 50, 0, 40, (0, 10, 20, 30, 40))
    X2 = number_line(s, 60, 480, 130, -2, 2, (-2, -1, 0, 1, 2))
    for v, zz in zip(vals, z):
        s.circle(X1(v), 50, 6, PIX)
        s.circle(X2(zz), 130, 6, ORANGE)
        s.line(X1(v), 56, X2(zz), 124, FAINT, 1, '3 3')
        s.text(X2(zz), 116, f'{zz:.3f}'.replace('-', '−').replace('0.000', '0'), 11, ORANGE, 'middle', 'bold')
    s.text(260, 90, '(x − 20) / 8.165', 11, INK, 'middle', 'bold')
    s.text(34, 54, 'x', 10, GREY, 'end')
    s.text(34, 134, 'z', 10, GREY, 'end')
    s.save('fe-ex2-standardize.svg', OUT)

    inc = [20, 30, 40, 50, 1000]
    mm = [(v - 20) / 980 for v in inc]
    assert [r(v, 4) for v in mm] == [0, 0.0102, 0.0204, 0.0306, 1]
    clean = [(v - 20) / 30 for v in inc[:4]]
    assert [r(v, 3) for v in clean] == [0, 0.333, 0.667, 1]
    s = Svg(540, 210, 'Scaling example 3: incomes 20, 30, 40, 50 and 1000 min-max scale to 0, 0.0102, 0.0204, 0.0306 and 1, '
                      'so the four normal incomes are squashed together. Without the 1000 they spread to 0, 0.333, 0.667, 1')
    X = number_line(s, 40, 500, 70, 0, 1, (0, 0.25, 0.5, 0.75, 1))
    for v in mm:
        s.circle(X(v), 70, 6, TRUE if v == 1 else PIX)
    s.text(X(0.015), 50, '0 to 0.031: four incomes', 11, PIX, 'start', 'bold')
    s.text(X(1), 50, '1000 → 1', 11, TRUE, 'middle', 'bold')
    s.text(270, 24, 'With the outlier 1000', 12, INK, 'middle', 'bold')
    X = number_line(s, 40, 500, 150, 0, 1, (0, 0.25, 0.5, 0.75, 1))
    for v in clean:
        s.circle(X(v), 150, 6, ACCENT)
    s.text(270, 124, 'After fixing the outlier: 0, 0.333, 0.667, 1', 12, ACCENT, 'middle', 'bold')
    s.text(270, 200, 'Min-max uses the minimum and maximum, so one extreme value decides the whole scale.', 10, GREY)
    s.save('fe-ex3-minmax-outlier.svg', OUT)

    colours = ['red', 'blue', 'green', 'blue']
    cols = sorted(set(colours))
    onehot = [[int(c == k) for k in cols] for c in colours]
    assert cols == ['blue', 'green', 'red'] and onehot == [[0, 0, 1], [1, 0, 0], [0, 1, 0], [1, 0, 0]]
    assert all(sum(row) == 1 for row in onehot) and 3 + 50 == 53
    s = Svg(520, 200, 'Encoding example: the colour column red, blue, green, blue becomes three 0/1 columns, blue, green and '
                      'red, with exactly one 1 in each row')
    table(s, 30, 20, ('colour',), [(c,) for c in colours], w=80)
    s.text(150, 80, '→', 22, INK, 'middle', 'bold')
    table(s, 190, 20, ['colour_' + c for c in cols], onehot, w=90)
    s.text(260, 165, 'One column per category, one 1 per row. No false order between colours.', 11, INK, 'middle', 'bold')
    s.text(260, 186, 'A column with 50 cities would become 50 columns.', 10, GREY)
    s.save('fe-ex4-one-hot.svg', OUT)


# ---------- Train / Validation / Test Splits ----------

def splits():
    def tts(n, test_size):
        n_test = math.ceil(test_size * n)
        return n - n_test, n_test

    tr, tmp = tts(1000, 0.3)
    va, te = tts(tmp, 0.5)
    assert (tr, tmp, va, te) == (700, 300, 150, 150)
    tr2, tmp2 = tts(1001, 0.3)
    va2, te2 = tts(tmp2, 0.5)
    assert (tr2, tmp2, va2, te2) == (700, 301, 150, 151)
    s = Svg(560, 230, 'Split example: 1,000 rows split with test_size 0.3 then 0.5 give 700 training, 150 validation and 150 '
                      'test rows. 1,001 rows give 700, 150 and 151, because scikit-learn rounds the test part up')
    for k, (n, a, b, c) in enumerate(((1000, tr, va, te), (1001, tr2, va2, te2))):
        y0 = 40 + k * 90
        s.text(30, y0 - 8, f'{n:,} rows', 12, INK, 'start', 'bold')
        x = 30
        for v, col, lab in ((a, PIX, 'train'), (b, ORANGE, 'val'), (c, PURPLE, 'test')):
            w = v / n * 500
            s.rect(x, y0, w - 2, 34, col)
            s.text(x + w / 2, y0 + 22, f'{lab} {v}', 11, 'white', 'middle', 'bold')
            x += w
        note = ('0.3 × 1000 = 300 → 700 | 300; 0.5 × 300 = 150 → 150 | 150' if k == 0 else
                '0.3 × 1001 = 300.3 → 301 → 700 | 301; 0.5 × 301 = 150.5 → 151 → 150 | 151')
        s.text(280, y0 + 54, note, 10, GREY)
    s.text(280, 222, 'The test part of each call is rounded up; the rest goes to the first part.', 11, INK, 'middle', 'bold')
    s.save('sp-ex1-sizes.svg', OUT)

    months = [(y, m) for y in (2023, 2024) for m in range(1, 13)]
    train = [p for p in months if p < (2024, 1)]
    val = [p for p in months if (2024, 1) <= p < (2024, 6)]
    test = [p for p in months if p >= (2024, 6)]
    assert (len(train), len(val), len(test)) == (12, 5, 7)
    s = Svg(560, 190, 'Split example, time series: monthly rows from January 2023 to December 2024. Before 2024-01-01: 12 '
                      'training months. January to May 2024: 5 validation months. June 2024 onward: 7 test months')
    for i, p in enumerate(months):
        col = PIX if p in train else ORANGE if p in val else PURPLE
        s.rect(30 + i * 21, 60, 19, 34, col)
        if p[1] in (1, 6):
            s.text(30 + i * 21 + 9, 112, f'{p[1]}/{str(p[0])[2:]}', 9, GREY)
    s.text(30 + 6 * 21, 50, 'train: 12 months', 11, PIX, 'middle', 'bold')
    s.text(30 + 14.5 * 21, 50, 'val: 5', 11, ORANGE, 'middle', 'bold')
    s.text(30 + 20.5 * 21, 50, 'test: 7', 11, PURPLE, 'middle', 'bold')
    s.text(280, 24, 'time →', 11, GREY)
    s.text(280, 145, 'Every validation month comes after every training month, and every test month after both.', 11,
           INK, 'middle', 'bold')
    s.text(280, 168, 'No shuffling: the model is always tested on its future.', 10, GREY)
    s.save('sp-ex2-chronological.svg', OUT)

    tr_ages, te_ages = [20, 30, 40, 50], [60, 35]
    lo, hi = min(tr_ages), max(tr_ages)
    right = [(a - lo) / (hi - lo) for a in te_ages]
    leaky_hi = max(tr_ages + te_ages)
    leaky50 = (50 - lo) / (leaky_hi - lo)
    assert [r(v, 3) for v in right] == [1.333, 0.5] and leaky50 == 0.75
    s = Svg(560, 220, 'Split example, scaling: fit min-max on the training ages 20 to 50. The test age 60 becomes 1.333 and 35 '
                      'becomes 0.5. Fitting on all the data instead would use 60 as the maximum, so the training age 50 '
                      'would become 0.75: the test set changed the training data')
    X = number_line(s, 40, 520, 70, 0, 1.5, (0, 0.5, 1, 1.5))
    for a in tr_ages:
        s.circle(X((a - lo) / 30), 70, 6, PIX)
    for a, v in zip(te_ages, right):
        s.circle(X(v), 70, 7, 'white', ORANGE)
        s.circle(X(v), 70, 3, ORANGE)
        s.text(X(v), 50, f'test {a} → {v:.3f}'.rstrip('0'), 10, ORANGE, 'middle', 'bold')
    s.text(280, 24, 'Right: fit on training ages 20, 30, 40, 50 (min 20, max 50)', 12, ACCENT, 'middle', 'bold')
    s.text(280, 120, 'A test value above 1 is fine: it is simply bigger than any training age.', 11)
    s.text(280, 160, 'Wrong: fit on all six ages (max 60)', 12, TRUE, 'middle', 'bold')
    s.text(280, 182, 'training age 50 → (50 − 20) / (60 − 20) = 0.75 instead of 1.', 11, TRUE, 'middle')
    s.text(280, 206, 'Blue: training ages. Rings: test ages.', 10, GREY)
    s.save('sp-ex3-train-only-scaler.svg', OUT)


def quiz_checks():
    known = [10, 12, 14, 100]
    assert median(known) == 13 and sum(known) / 4 == 34
    assert len({1} | {1, 2, 4}) == 3 and 5 - 3 == 2
    v = [2, 4, 6, 8, 10, 12, 14, 40]
    q1, q3 = median(v[:4]), median(v[4:])
    assert (q1, q3, q3 + 1.5 * (q3 - q1)) == (5, 13, 25)
    assert (20 - 0) / (1000 - 0) == 0.02 and 2 + 4 == 6
    n_test = math.ceil(0.3 * 2000)
    assert (2000 - n_test, n_test // 2, n_test - n_test // 2) == (1400, 300, 300)
    assert (40 - 10) / (30 - 10) == 1.5
    assert len([(y, m) for y in (2022, 2023, 2024) for m in range(1, 13) if (y, m) < (2024, 1)]) == 24


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    cleaning()
    scaling()
    splits()
    quiz_checks()
    print('Working-with-data example pictures written to', OUT)

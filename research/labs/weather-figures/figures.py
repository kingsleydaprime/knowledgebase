"""Draw the weather paper's two figures.   python3 figures.py data.csv"""
import csv
import os
import sys

import matplotlib
matplotlib.use('Agg')            # draw to files, no window
import matplotlib.pyplot as plt

RAIN_CHANCE = 50   # the app "said rain" at this % or more (from plan.md)
RAIN_MM = 1.0      # "it rained" at this many mm or more (from plan.md)

rows = [r for r in csv.DictReader(open(sys.argv[1])) if all(r[c].strip() for c in
        ('date', 'app', 'rain_chance', 'forecast_high', 'rain_mm', 'actual_high'))]
apps = sorted({r['app'] for r in rows})
rained = {r['date']: float(r['rain_mm']) >= RAIN_MM for r in rows}
said = {(r['app'], r['date']): float(r['rain_chance']) >= RAIN_CHANCE for r in rows}
error = {(r['app'], r['date']): abs(float(r['forecast_high']) - float(r['actual_high'])) for r in rows}

# The same days as analyse.py: every app has a reading, and yesterday's rain is known.
dates = sorted(rained)
days = [d for prev, d in zip(dates, dates[1:]) if all((a, d) in said for a in apps)]
yesterday = dict(zip(dates[1:], dates))

hit = {f'app {a}': 100 * sum(said[a, d] == rained[d] for d in days) / len(days) for a in apps}
always = 100 * sum(rained[d] for d in days) / len(days)
like_today = 100 * sum(rained[yesterday[d]] == rained[d] for d in days) / len(days)
best_guess = max(always, like_today)

os.makedirs('figures', exist_ok=True)
plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False})

# Figure 1: rain hit rate, each app against the best simple guess. The axis starts at 0.
fig, ax = plt.subplots(figsize=(5, 3.2))
names = list(hit)
bars = ax.bar(names, [hit[n] for n in names], color='#2563eb')
ax.bar_label(bars, labels=[f'{hit[n]:.0f}%' for n in names], label_type='center', color='white')   # inside the bar
ax.axhline(best_guess, color='#f59e0b', linestyle='--', linewidth=1.5)
ax.set_xlim(-0.5, len(names) - 0.5)
ax.text(len(names) - 0.45, best_guess, f'best simple\nguess, {best_guess:.0f}%', va='center', color='#b45309')   # beside the chart
ax.set_ylim(0, 100)
ax.set_ylabel(f'days rain called right (%, n = {len(days)})')
fig.tight_layout()
fig.savefig('figures/fig1-hit-rate.svg')
fig.savefig('figures/fig1-hit-rate.pdf')

# Figure 2: the daily-high error, one dot per day, with each app's average marked.
fig, ax = plt.subplots(figsize=(5, 3.2))
for i, a in enumerate(apps):
    errs = sorted(error[a, d] for d in days)
    # Days with the same error sit side by side, so no dot hides another.
    x = [i + (k - errs.index(e) - (errs.count(e) - 1) / 2) * 0.035 for k, e in enumerate(errs)]
    ax.scatter(x, errs, s=8, color='#9ca3af', clip_on=False)
    avg = sum(errs) / len(errs)
    ax.plot([i - 0.25, i + 0.25], [avg, avg], color='#2563eb', linewidth=2.5)
    ax.text(i + 0.3, avg, f'{avg:.1f} °C', va='center', color='#2563eb')
ax.set_xticks(range(len(apps)), [f'app {a}' for a in apps])
ax.set_ylim(0, None)
ax.set_ylabel('error in forecast high (°C)')
fig.tight_layout()
fig.savefig('figures/fig2-temp-error.svg')
fig.savefig('figures/fig2-temp-error.pdf')

print(f'{len(days)} days. Hit rates: ' + ', '.join(f'{n} {hit[n]:.0f}%' for n in names) +
      f'. Best simple guess {best_guess:.0f}%.')
print('Saved figures/fig1-hit-rate.svg and .pdf, figures/fig2-temp-error.svg and .pdf')

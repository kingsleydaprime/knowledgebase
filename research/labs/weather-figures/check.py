"""Run figures.py on the sample data and check it saves both figures and prints the lesson's numbers."""
import os
import subprocess
import sys

out = subprocess.run([sys.executable, 'figures.py', '../weather-analysis/sample-data.csv'],
                     capture_output=True, text=True, check=True).stdout
print(out)
for line in ['28 days', 'app A 64%', 'app B 79%', 'app C 54%', 'Best simple guess 61%']:
    assert line in out, f'missing from output: {line}'
for f in ['fig1-hit-rate.svg', 'fig1-hit-rate.pdf', 'fig2-temp-error.svg', 'fig2-temp-error.pdf']:
    assert os.path.getsize(os.path.join('figures', f)) > 1000, f
print('weather-figures: both figures saved, numbers match the lesson')

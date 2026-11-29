"""Make two years of Mama Put's daily jollof sales and save them to data/mama_put_sales.csv.

Run it from the project folder:  python make_data.py
It uses only Python's standard library, and the same seed always gives the same file.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)                      # same "random" numbers every run, so everyone gets the same data
RAINY_MONTHS = {4, 5, 6, 7, 9, 10}   # Lagos rainy season, roughly

rows = []
start = date(2024, 1, 1)
for i in range(731):                 # 2024 (a leap year, 366 days) + 2025 (365 days)
    day = start + timedelta(days=i)
    weekend = 1 if day.weekday() >= 5 else 0          # Saturday or Sunday
    chance_of_rain = 0.45 if day.month in RAINY_MONTHS else 0.08
    rained = 1 if random.random() < chance_of_rain else 0
    temp_c = round(random.gauss(27 if rained else 31, 1.5), 1)
    payday_week = 1 if day.day >= 25 else 0           # salaries land at the end of the month

    # The hidden rule the models will try to discover:
    plates = (60 + 25 * weekend - 15 * rained + 20 * payday_week
              + 0.02 * i                               # the business slowly grows
              + random.gauss(0, 6))                    # every day has some luck in it
    rows.append({
        "date": day.isoformat(),
        "weekday": day.strftime("%A"),
        "weekend": weekend,
        "rained": rained,
        "temp_c": temp_c,
        "payday_week": payday_week,
        "plates_sold": max(0, round(plates)),
    })

Path("data").mkdir(exist_ok=True)
with open("data/mama_put_sales.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"Wrote {len(rows)} days to data/mama_put_sales.csv")

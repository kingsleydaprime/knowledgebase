"""A first look at Mama Put's sales: pandas for the table, NumPy for the sums, Matplotlib for the chart."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv("data/mama_put_sales.csv", parse_dates=["date"])

print(df.shape)                                        # (rows, columns)
print(df["plates_sold"].mean().round(1))               # an average day
print(df.groupby("rained")["plates_sold"].mean().round(1))

plates = df["plates_sold"].to_numpy()                  # the column as a NumPy array
print("money made:", (plates * 1500).sum(), "naira")   # every day at once, no loop

Path("plots").mkdir(exist_ok=True)
weekly = df["plates_sold"].rolling(7).mean()           # average of each 7 days, to smooth the bumps
plt.figure(figsize=(10, 4))
plt.plot(df["date"], df["plates_sold"], ".", alpha=0.3, label="each day")
plt.plot(df["date"], weekly, label="7-day average")
plt.xlabel("date")
plt.ylabel("plates sold")
plt.legend()
plt.tight_layout()
plt.savefig("plots/plates_over_time.png")
print("Saved plots/plates_over_time.png")

"""Charts of Mama Put's sales with matplotlib's Figure and Axes, saved to plots/."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv("data/mama_put_sales.csv", parse_dates=["date"])
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
by_day = df.groupby("weekday")["plates_sold"].mean().reindex(order)
Path("plots").mkdir(exist_ok=True)

fig, ax = plt.subplots(figsize=(8, 4))               # one Figure holding one Axes
ax.bar([d[:3] for d in order], by_day)
ax.set_title("Weekends sell about 25 more plates")
ax.set_ylabel("average plates sold")
fig.savefig("plots/weekday_bars.png", dpi=150)

fig, axes = plt.subplots(1, 3, figsize=(15, 4))      # one Figure, three Axes side by side
axes[0].plot(df["date"], df["plates_sold"].rolling(7).mean())
axes[0].set_title("7-day average over two years")
axes[0].tick_params(axis="x", rotation=45)   # tilt the dates, or they overlap
axes[1].hist(df["plates_sold"], bins=range(30, 150, 10))
axes[1].set_title("How many days sold each amount")
dry, wet = df[df["rained"] == 0], df[df["rained"] == 1]
axes[2].scatter(dry["temp_c"], dry["plates_sold"], s=8, alpha=0.5, label="dry")
axes[2].scatter(wet["temp_c"], wet["plates_sold"], s=8, alpha=0.5, label="rained")
axes[2].set_xlabel("temperature (°C)")
axes[2].legend()
fig.tight_layout()
fig.savefig("plots/three_views.png", dpi=150)
print("Saved plots/weekday_bars.png and plots/three_views.png")

"""The EDA loop with seaborn: one variable, groups, a relationship and the correlations, in four charts."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

df = pd.read_csv("data/mama_put_sales.csv")
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
Path("plots").mkdir(exist_ok=True)

fig, axes = plt.subplots(2, 2, figsize=(12, 9))
sns.histplot(data=df, x="plates_sold", hue="rained", binwidth=10, ax=axes[0, 0])
sns.boxplot(data=df, x="weekday", y="plates_sold", order=order, ax=axes[0, 1])
sns.scatterplot(data=df, x="temp_c", y="plates_sold", hue="rained", ax=axes[1, 0])
corr = df[["weekend", "rained", "temp_c", "payday_week", "plates_sold"]].corr()
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=axes[1, 1])
axes[0, 1].tick_params(axis="x", rotation=45)
fig.tight_layout()
fig.savefig("plots/eda.png", dpi=150)

print(corr["plates_sold"].round(2).sort_values())
print("Saved plots/eda.png")

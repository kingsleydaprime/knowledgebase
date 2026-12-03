"""New columns and groupby on Mama Put's table: takings, months, busy levels, and averages by group."""
import pandas as pd

df = pd.read_csv("data/mama_put_sales.csv", parse_dates=["date"])

df["naira"] = df["plates_sold"] * 1500                       # a new column, vectorised
df["month"] = df["date"].dt.month                            # the month number, taken from the date
df["level"] = pd.cut(df["plates_sold"], bins=[0, 59, 89, 200], labels=["quiet", "normal", "busy"])
print(df[["date", "plates_sold", "naira", "month", "level"]].head(3))
print(df["level"].value_counts())

print(df.groupby("rained")["plates_sold"].mean().round(1))
print(df.groupby("weekday")["plates_sold"].mean().round(1))  # careful: the days come out A to Z

order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
print(df.groupby("weekday")["plates_sold"].mean().reindex(order).round(1))

by_month = df.groupby("month").agg(plates=("plates_sold", "mean"), rainy_days=("rained", "sum"))
print(by_month.round(1))
print("missing values:", df.isna().sum().sum())

"""Joining, sorting and speed: Mama Put's price rise, her best days, and why looping over rows is slow."""
import time

import pandas as pd

df = pd.read_csv("data/mama_put_sales.csv", parse_dates=["date"])
df["year"] = df["date"].dt.year

prices = pd.DataFrame({"year": [2024, 2025], "price": [1500, 1800]})   # she raised her price in 2025
df = df.merge(prices, on="year", how="left")
df["naira"] = df["plates_sold"] * df["price"]
print(df.groupby("year")[["plates_sold", "naira"]].sum())
print("two years:", df["naira"].sum(), "naira")

best = df.sort_values(["plates_sold", "date"], ascending=[False, True]).head(5)
print(best[["date", "weekday", "rained", "payday_week", "plates_sold"]])

by_date = df.set_index("date")
print("Christmas Day 2024:", by_date.loc["2024-12-25", "plates_sold"], "plates")

start = time.perf_counter()
total = 0
for _, row in df.iterrows():                         # one row at a time: slow
    total += row["plates_sold"] * row["price"]
loop_s = time.perf_counter() - start
start = time.perf_counter()
total2 = (df["plates_sold"] * df["price"]).sum()     # the whole column at once
vec_s = time.perf_counter() - start
print(f"iterrows {loop_s * 1000:.0f} ms, vectorised {vec_s * 1000:.2f} ms, same answer: {total == total2}")

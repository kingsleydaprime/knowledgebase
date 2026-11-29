"""Train Mama Put's first model: how many plates of jollof will she sell?"""
import pandas as pd
from sklearn.linear_model import LinearRegression

df = pd.read_csv("data/mama_put_sales.csv")

X = df[["weekend", "rained", "payday_week"]]   # the inputs: one row per day, one column per feature
y = df["plates_sold"]                          # the answers: what she really sold that day

model = LinearRegression()                     # 1. make an empty model
model.fit(X, y)                                # 2. learn from the past days

print("starting number:", round(model.intercept_, 1))
for name, number in zip(X.columns, model.coef_):
    print(f"{name:>12}: {number:+.1f} plates")

tomorrow = pd.DataFrame({"weekend": [1], "rained": [1], "payday_week": [0]})   # a rainy Saturday
print("rainy Saturday:", round(model.predict(tomorrow)[0]), "plates")           # 3. ask about a new day

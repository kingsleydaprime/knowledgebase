"""Try three models on the same data, and see which one is the fewest plates off on days it has never seen."""
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.tree import DecisionTreeRegressor

df = pd.read_csv("data/mama_put_sales.csv")
X = df[["weekend", "rained", "payday_week"]]
y = df["plates_sold"]

# Learn from 2024, test on 2025: days the models have never seen.
train = df["date"] < "2025-01-01"
X_train, X_test = X[train], X[~train]
y_train, y_test = y[train], y[~train]

models = {
    "always the average": DummyRegressor(),           # ignores the inputs: the score to beat
    "linear regression": LinearRegression(),
    "decision tree": DecisionTreeRegressor(max_depth=3),
}
for name, model in models.items():
    model.fit(X_train, y_train)                       # the same two lines for every model
    predictions = model.predict(X_test)
    off_by = mean_absolute_error(y_test, predictions)
    print(f"{name:>18}: {off_by:.1f} plates off on an average day")

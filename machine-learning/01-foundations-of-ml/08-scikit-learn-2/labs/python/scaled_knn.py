"""Add temperature, and see why KNN needs the features scaled first."""
import pandas as pd
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error

df = pd.read_csv("data/mama_put_sales.csv")
X = df[["weekend", "rained", "payday_week", "temp_c"]]
y = df["plates_sold"]
train = df["date"] < "2025-01-01"
X_train, X_test, y_train, y_test = X[train], X[~train], y[train], y[~train]

raw = KNeighborsRegressor(n_neighbors=10)
scaled = make_pipeline(StandardScaler(), KNeighborsRegressor(n_neighbors=10))

for name, model in {"KNN, raw": raw, "KNN, scaled": scaled}.items():
    model.fit(X_train, y_train)
    off_by = mean_absolute_error(y_test, model.predict(X_test))
    print(f"{name:>12}: {off_by:.1f} plates off on an average day")

scaler = scaled.named_steps["standardscaler"]
print("temp_c mean the scaler learned:", round(scaler.mean_[3], 1))

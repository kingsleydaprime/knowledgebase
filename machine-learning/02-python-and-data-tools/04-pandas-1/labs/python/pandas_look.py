"""A proper look at Mama Put's table with pandas: Series, DataFrames, and picking rows and columns."""
import pandas as pd

df = pd.read_csv("data/mama_put_sales.csv")

print(df.shape)
print(df.dtypes)
print(df["plates_sold"].describe().round(1))

plates = df["plates_sold"]                      # one column: a Series
print(type(plates).__name__, "of", len(plates), "values")

print(df.loc[5, "plates_sold"])                 # by label: the row labelled 5, the column named plates_sold
print(df.iloc[5, 6])                            # by position: row number 5, column number 6
print(df.loc[0:2, ["date", "plates_sold"]])     # rows labelled 0 to 2 (2 included), two columns

rainy_weekends = df.loc[(df["rained"] == 1) & (df["weekend"] == 1)]
print(len(rainy_weekends), "rainy weekend days, averaging", rainy_weekends["plates_sold"].mean().round(1))
print(df.loc[df["plates_sold"] >= 125, ["date", "weekday", "plates_sold"]])

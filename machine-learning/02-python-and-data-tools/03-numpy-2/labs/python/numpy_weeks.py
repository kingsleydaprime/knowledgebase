"""Mama Put's two years as 104 weeks of 7 days: masks, axes, broadcasting and views."""
import numpy as np

cols = np.loadtxt("data/mama_put_sales.csv", delimiter=",", skiprows=1, usecols=(3, 6), dtype=int)
rained, plates = cols[:, 0], cols[:, 1]       # column 3 of the file is rained, column 6 is plates_sold

print("rainy days:", rained.sum(),
      "| rainy average:", plates[rained == 1].mean().round(1),
      "| dry average:", plates[rained == 0].mean().round(1))

weeks = plates[:728].reshape(104, 7)          # 104 whole weeks, each Monday to Sunday
print("weeks shape:", weeks.shape)
print(weeks[:3])
print("Monday to Sunday averages:", weeks.mean(axis=0).round(1).tolist())
totals = weeks.sum(axis=1)                    # one total per week
print("busiest week:", totals.argmax(), "with", totals.max(), "plates")

usual = weeks.mean(axis=0)                    # shape (7,): the usual Monday, Tuesday, ...
extra = weeks - usual                         # (104, 7) minus (7,): broadcasting
print("week 0 against a usual week:", extra[0].round(1).tolist())

z = (plates - plates.mean()) / plates.std()   # every day as "how many spreads from the average"
print("first three days scaled:", z[:3].round(2).tolist(), "| spread after:", z.std().round(2))

first = weeks[0]                              # a view: the same memory as weeks, not a copy
first[0] = 0
print("after changing the view, weeks[0, 0] is", weeks[0, 0])

"""Mama Put's first week, with nothing but plain Python: lists, slices, comprehensions, zip and f-strings."""
days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
week = [61, 51, 63, 52, 53, 93, 86]          # plates sold, 1 to 7 January 2024

print("first day:", week[0], "| last day:", week[-1])
print("weekend:", week[5:7])

naira = [p * 1500 for p in week]             # every day's takings, in one line
busy = [p for p in week if p >= 70]          # keep only the busy days
print("takings:", naira)
print("busy days:", busy)

by_day = {d: p for d, p in zip(days, week)}  # a dictionary: day name -> plates
print("Saturday sold", by_day["Sat"])

lowest, highest = min(week), max(week)
print(f"total {sum(week)}, average {sum(week) / len(week):.1f}, from {lowest} to {highest}")

for i, (d, p) in enumerate(zip(days, week)):
    pots = p // 12 + (1 if p % 12 else 0)    # a pot holds 12 plates; a part-full pot still needs cooking
    print(f"{i}  {d}  {p:>3} plates  {pots} pots")

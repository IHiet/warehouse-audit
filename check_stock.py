import pandas as pd

stock = pd.DataFrame({
    "actual_qty": [9, 12, 15, 7],
    "expected_qty": [12, 12, 12, 12]
})
stock["difference"] = stock["actual_qty"] - stock["expected_qty"]
print(stock)
shortages = stock[stock["difference"] < 0]
print(shortages)
print("Строк с недостачей:",len(shortages))
print("Всего недостаёт единиц:",-shortages["difference"].sum())
surpluses = stock[stock["difference"] > 0]
print("Строк с излишком:",len(surpluses))

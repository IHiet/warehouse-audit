import pandas as pd

products = pd.DataFrame({
    "product_id": [101, 102, 103, 104],
    "product_name": ["Ноутбук", "Монитор", "Стол", "Мышь"],
    "category": ["Электроника", "Электроника", "Мебель", "Электроника"]
})

stock = pd.DataFrame({
    "product_id": [101, 102, 103, 105],
    "quantity": [15, 8, 5, 12]
})

left_report = pd.merge(
    products,
    stock,
    on="product_id",
    how="left"
)
print(left_report)

audit_report = pd.merge(
    products,
    stock,
    on="product_id",
    how="outer",
    indicator=True
)
print(audit_report)

uniqe_report = audit_report[audit_report["_merge"] != "both"]
print(uniqe_report)

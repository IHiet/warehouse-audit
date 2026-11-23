import pandas as pd

products = {
    "product_id": [101, 102, 103, 104, 105, 106],
    "category": [
        "Электроника",
        "Мебель",
        "Электроника",
        "Мебель",
        "Канцтовары",
        "Электроника"
    ],
    "quantity": [10, 5, 15, 8, 20, 7]
}

df = pd.DataFrame(products)

category_report = df.groupby("category").agg(
    products_count=("product_id", "count"),
    total_quantity=("quantity", "sum"),
    avg_quantity=("quantity", "mean")
).reset_index()
print(category_report)

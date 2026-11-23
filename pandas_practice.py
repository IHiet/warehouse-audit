import pandas as pd

products = {
    "product_id": [101, 102, 103, 104, 105],
    "product_name": ["Ноутбук", "Монитор", "Клавиатура", "Мышь", "Принтер"],
    "quantity": [15, 3, 8, 0, 12]
}

df = pd.DataFrame(products)
print(df)

low_stock = df[df["quantity"] < 5]
print(low_stock)
print(df.shape)

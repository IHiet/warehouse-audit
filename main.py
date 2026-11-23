from loaders import load_products_csv
stock, errors = load_products_csv("data/products_test.csv")
stock_quantities = {}
for product_id, product_data in stock.items():
	stock_quantities[product_id] = product_data["quantity"]
from validators import generate_stock_report
report = generate_stock_report(stock_quantities, 11)
print("Товаров с отрицательным остатком:", report["negative_count"])
print("Товаров с низким остатком:", report["low_count"])
print("ID товаров с низким остатком:", report["low_stock"])


"""print("Ошибки загрузки:")
for error in errors:
	print(error) 
print("Всего ошибок:", len(errors))
print("Загруженные товары:")
for product_id, product_data in stock.items():
	print(product_data["product_name"], product_data["quantity"])"""

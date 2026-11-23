import csv
def load_products_csv(file_path):	
	stock = {}
	errors = []
	try:
		with open(file_path, "r", encoding="utf-8", newline="") as file:
			reader = csv.DictReader(file)

			required_columns = {"product_id", "product_name", "quantity"}
			actual_columns = set(reader.fieldnames or [])
			missing_columns = required_columns - actual_columns
			if missing_columns:
				errors.append(f"Отсутствуют столбцы: {missing_columns}")
				return stock, errors
			for row in reader:
				product_id = row["product_id"]
				product_name = row["product_name"].strip()
				quantity = row["quantity"]

				try:
					product_id = int(product_id)	
				except ValueError:
					errors.append(f"Некорректный ID товара: {product_id}")
					continue
				if not product_name:
					errors.append(f"Пустое название товара: {product_id}")
					continue
				try:
					quantity = int(quantity)	
				except ValueError:
					errors.append(f"Ошибка количества: {product_name}")
					continue
				if quantity < 0:
					errors.append(f"Отрицательный остаток: {product_name}")
					continue
				if product_id in stock:
					errors.append(f"Дубликат товара: {product_id}")
					continue
				stock[product_id] = {
					"product_name": product_name,
    					"quantity": quantity
				}
	except FileNotFoundError:
		errors.append(f"Файл не найден: {file_path}")
	return stock, errors
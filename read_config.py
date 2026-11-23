import json

try:
	with open("data/warehouse_config.json", "r", encoding="utf-8") as file:
		data = json.load(file)
except FileNotFoundError:
	print("Ошибка: файл конфигурации не найден")
except json.JSONDecodeError:
	print("Ошибка: некорректный формат JSON")
else:
	if "min_quantity" not in data:
		print("Ошибка: отсутствует параметр min_quantity")
	elif type(data["min_quantity"]) is not int:
		print("Ошибка: минимальный остаток должен быть целым числом")
	elif data["min_quantity"] < 0:
		print("Ошибка: минимальный остаток не может быть отрицательным")
	else:
		print("Минимальный остаток корректен:", data["min_quantity"])

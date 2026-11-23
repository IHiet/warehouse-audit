def find_negative_stock(stock):
	negative_stock = []
	for product_id, quantity in stock.items():
		if quantity < 0:
			negative_stock.append(product_id)
	return negative_stock


def find_low_stock(stock, min_quantity=5):
	low_stock = []
	for product_id, quantity in stock.items():
		if 0 <= quantity < min_quantity:
			low_stock.append(product_id)
	return low_stock


def generate_stock_report(stock, min_quantity=5):
	negative_stock_list = find_negative_stock(stock)
	low_stock_list = find_low_stock(stock, min_quantity)
	return {
    "negative_stock": negative_stock_list,
    "low_stock": low_stock_list,
    "negative_count": len(negative_stock_list),
    "low_count": len(low_stock_list)
	}
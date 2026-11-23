from validators import find_low_stock


def test_low_stock_default():
    stock = {
        101: 10,
        102: 3,
        103: 0
    }

    result = find_low_stock(stock)

    assert result == [102, 103]


def test_low_stock_empty():
    stock = {}

    result = find_low_stock(stock)

    assert result == []
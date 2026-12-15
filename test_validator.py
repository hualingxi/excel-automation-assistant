
import pandas as pd

from src.validator import validate_orders


def test_valid_data():

    df = pd.DataFrame({
        "订单号": ["1001", "1002"],
        "商品": ["键盘", "鼠标"],
        "数量": [2, 3],
        "单价": [99, 59],
        "订单金额": [198, 177]
    })

    errors, warnings = validate_orders(df)

    assert len(errors) == 0

    print("正常数据测试通过！")


def test_empty_data():

    df = pd.DataFrame()

    errors, warnings = validate_orders(df)

    assert len(errors) > 0

    print("空数据测试通过！")


def test_missing_columns():

    df = pd.DataFrame({
        "订单号": ["1001"],
        "商品": ["键盘"]
    })

    errors, warnings = validate_orders(df)

    assert len(errors) > 0

    print("缺失字段测试通过！")


def test_invalid_numbers():

    df = pd.DataFrame({
        "订单号": ["1001", "1002"],
        "商品": ["键盘", "鼠标"],
        "数量": [2, "错误数据"],
        "单价": [99, 59],
        "订单金额": [198, 177]
    })

    errors, warnings = validate_orders(df)

    assert len(warnings) > 0
    assert len(errors) == 0

    print("异常数字测试通过！")


def test_duplicate_data():

    df = pd.DataFrame({
        "订单号": ["1001", "1001"],
        "商品": ["键盘", "键盘"],
        "数量": [2, 2],
        "单价": [99, 99],
        "订单金额": [198, 198]
    })

    errors, warnings = validate_orders(df)

    assert len(warnings) > 0

    print("重复数据测试通过！")


def test_empty_amount():

    df = pd.DataFrame({
        "订单号": ["1001", "1002"],
        "商品": ["键盘", "鼠标"],
        "数量": [2, 3],
        "单价": [99, 59],
        "订单金额": [198, None]
    })

    errors, warnings = validate_orders(df)

    assert len(warnings) > 0
    assert len(errors) == 0

    print("空订单金额测试通过！")


if __name__ == "__main__":

    test_valid_data()
    test_empty_data()
    test_missing_columns()
    test_invalid_numbers()
    test_duplicate_data()
    test_empty_amount()

    print("\\n所有数据校验测试通过！")

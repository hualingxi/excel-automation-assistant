
import pandas as pd

from src.analytics import analyze_sales


def test_analyze_sales():

    data = {
        "订单号": ["1001", "1002", "1003", "1004"],
        "商品": ["键盘", "鼠标", "键盘", "耳机"],
        "数量": [2, 3, 1, 2],
        "单价": [99, 59, 99, 159],
        "订单金额": [198, 177, 99, 318]
    }

    df = pd.DataFrame(data)

    report, product_stats = analyze_sales(df)

    # 检查总销售额
    assert report["总销售额"] == 792

    # 检查总销量
    assert report["商品总销量"] == 8

    # 检查订单数量
    assert report["订单数量"] == 4

    # 检查最高销售额商品
    assert report["销售额最高商品"] == "耳机"

    # 检查商品销售额
    assert product_stats.iloc[0]["销售额"] == 318

    print("销售分析模块测试全部通过！")


if __name__ == "__main__":
    test_analyze_sales()

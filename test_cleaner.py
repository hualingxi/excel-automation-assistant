
import pandas as pd

from src.cleaner import clean_orders


def test_clean_orders():

    data = {
        "订单号": ["1001", "1001", "1002", "1003"],
        "商品": ["键盘", "键盘", "鼠标", "显示器"],
        "数量": [2, 2, None, -1],
        "单价": [99, 99, 59, 899]
    }

    df = pd.DataFrame(data)

    cleaned_df, report = clean_orders(df)

    # 检查重复记录是否删除
    assert report["删除重复记录"] == 1

    # 检查缺失数据是否删除
    assert report["删除缺失数据"] == 1

    # 检查异常数量是否删除
    assert report["删除异常数量"] == 1

    # 最终只剩下一条有效记录
    assert len(cleaned_df) == 1

    # 检查订单金额
    assert cleaned_df.iloc[0]["订单金额"] == 198

    print("所有测试通过！")


if __name__ == "__main__":
    test_clean_orders()

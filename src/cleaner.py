
import pandas as pd


def clean_orders(df):
    """
    电商订单数据清洗函数

    参数：
        df：从 Excel 读取的 DataFrame

    返回：
        cleaned_df：清洗后的数据
        report：清洗结果统计
    """

    # 1. 复制数据，避免修改原始数据
    df = df.copy()

    # 2. 记录原始数据行数
    original_count = len(df)

    # 3. 清理字符串前后的空格
    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].str.strip()

    # 4. 删除完全重复的记录
    before = len(df)
    df = df.drop_duplicates()
    duplicate_count = before - len(df)

    # 5. 将数量和单价转换为数字
    df["数量"] = pd.to_numeric(df["数量"], errors="coerce")
    df["单价"] = pd.to_numeric(df["单价"], errors="coerce")

    # 6. 删除关键字段为空的数据
    required_columns = ["订单号", "商品", "数量", "单价"]

    before = len(df)
    df = df.dropna(subset=required_columns)
    missing_count = before - len(df)

    # 7. 删除数量小于等于0的异常订单
    before = len(df)
    df = df[df["数量"] > 0]
    invalid_quantity_count = before - len(df)

    # 8. 删除单价小于等于0的异常订单
    before = len(df)
    df = df[df["单价"] > 0]
    invalid_price_count = before - len(df)

    # 9. 计算订单金额
    df["订单金额"] = df["数量"] * df["单价"]

    # 10. 重置行索引
    cleaned_df = df.reset_index(drop=True)

    # 11. 生成清洗报告
    report = {
        "原始数据行数": original_count,
        "删除重复记录": duplicate_count,
        "删除缺失数据": missing_count,
        "删除异常数量": invalid_quantity_count,
        "删除异常单价": invalid_price_count,
        "最终数据行数": len(cleaned_df)
    }

    return cleaned_df, report

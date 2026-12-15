
import pandas as pd


def validate_orders(df):
    """
    检查订单数据是否符合基本要求。

    返回：
        errors：阻断性错误（空文件、缺少必要字段），必须修改后才能继续
        warnings：可清洗的问题（重复、空值、无效数量/金额），清洗时会自动处理
    """

    errors = []
    warnings = []

    # 1. 检查是否为空
    if df is None or df.empty:
        errors.append("Excel 文件没有数据，请检查文件内容。")
        return errors, warnings

    # 2. 检查必要字段
    required_columns = [
        "订单号",
        "商品",
        "数量",
        "单价"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        errors.append(
            "缺少必要字段：" + "、".join(missing_columns)
        )

        # 字段不完整时，后续无法进行完整分析
        return errors, warnings

    # 3. 检查订单号
    if df["订单号"].isna().any():
        warnings.append("存在订单号为空的记录。")

    # 4. 检查商品名称
    if df["商品"].isna().any():
        warnings.append("存在商品名称为空的记录。")

    # 5. 检查数量是否为有效数字
    quantity = pd.to_numeric(
        df["数量"],
        errors="coerce"
    )

    invalid_quantity = (
        quantity.isna() |
        (quantity <= 0)
    )

    if invalid_quantity.any():
        warnings.append(
            f"存在 {invalid_quantity.sum()} 条数量无效的记录，清洗时将自动删除。"
        )

    # 6. 检查订单金额（如果表中带有这一列）
    if "订单金额" in df.columns:
        amount = pd.to_numeric(
            df["订单金额"],
            errors="coerce"
        )

        invalid_amount = (
            amount.isna() |
            (amount < 0)
        )

        if invalid_amount.any():
            warnings.append(
                f"存在 {invalid_amount.sum()} 条订单金额无效的记录，清洗时将按数量×单价重新计算。"
            )

    # 7. 检查重复记录
    duplicate_count = df.duplicated().sum()

    if duplicate_count > 0:
        warnings.append(
            f"发现 {duplicate_count} 条完全重复的记录。"
        )

    return errors, warnings

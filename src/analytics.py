
import pandas as pd


def analyze_sales(df):
    """
    销售数据分析函数

    参数：
        df：已经清洗过的订单数据

    返回：
        sales_report：销售统计结果
        product_stats：商品销售统计表
    """

    # 1. 计算总销售额
    total_sales = df["订单金额"].sum()

    # 2. 计算商品总销量
    total_quantity = df["数量"].sum()

    # 3. 统计订单数量
    total_orders = df["订单号"].nunique()

    # 4. 按商品统计销售额和销量
    product_stats = (
        df.groupby("商品")
        .agg(
            销售额=("订单金额", "sum"),
            销量=("数量", "sum")
        )
        .reset_index()
    )

    # 5. 按销售额从高到低排序
    product_stats = product_stats.sort_values(
        by="销售额",
        ascending=False
    ).reset_index(drop=True)

    # 6. 找出销售额最高的商品
    if len(product_stats) > 0:
        best_product = product_stats.iloc[0]["商品"]
        best_sales = product_stats.iloc[0]["销售额"]
    else:
        best_product = "暂无数据"
        best_sales = 0

    # 7. 计算平均订单金额
    average_order = (
        total_sales / total_orders
        if total_orders > 0 else 0
    )

    # 8. 整理分析报告
    sales_report = {
        "总销售额": round(total_sales, 2),
        "商品总销量": total_quantity,
        "订单数量": total_orders,
        "平均订单金额": round(average_order, 2),
        "销售额最高商品": best_product,
        "最高商品销售额": round(best_sales, 2)
    }

    return sales_report, product_stats


from pathlib import Path
import pandas as pd

from src.cleaner import clean_orders


# 获取项目根目录
BASE_DIR = Path(__file__).resolve().parent

# 设置文件路径
INPUT_FILE = BASE_DIR / "data" / "raw" / "orders.xlsx"
OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "cleaned_orders.xlsx"


def main():

    print("========== Excel 智能自动化助手 ==========")

    # 检查原始文件是否存在
    if not INPUT_FILE.exists():
        print(f"错误：找不到文件 {INPUT_FILE}")
        return

    # 创建输出目录
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 读取 Excel
    print("\n正在读取 Excel 文件...")
    df = pd.read_excel(INPUT_FILE)

    print(f"成功读取 {len(df)} 条数据")

    # 检查必要字段
    required_columns = ["订单号", "商品", "数量", "单价"]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        print("错误：Excel 缺少必要字段：")
        print(missing_columns)
        return

    # 执行清洗
    print("\n正在清洗数据...")
    cleaned_df, report = clean_orders(df)

    # 保存 Excel
    cleaned_df.to_excel(OUTPUT_FILE, index=False)

    # 输出清洗报告
    print("\n========== 清洗报告 ==========")

    for key, value in report.items():
        print(f"{key}：{value}")

    print("\n清洗完成！")
    print(f"文件保存位置：{OUTPUT_FILE}")


if __name__ == "__main__":
    main()


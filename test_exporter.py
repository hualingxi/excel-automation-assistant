
import pandas as pd

from docx import Document

from src.exporter import (
    create_word_report,
    create_pdf_report
)


def test_exporter():

    cleaning_report = {
        "原始数据行数": 5,
        "删除重复记录": 1,
        "最终数据行数": 4
    }

    sales_report = {
        "总销售额": 1000,
        "商品总销量": 10,
        "订单数量": 4,
        "平均订单金额": 250,
        "销售额最高商品": "键盘",
        "最高商品销售额": 500
    }

    product_stats = pd.DataFrame({
        "商品": ["键盘", "鼠标"],
        "销售额": [500, 500],
        "销量": [5, 5]
    })

    ai_report = """
一、经营概况

本次销售额为1000元。

二、经营建议

建议关注商品销售情况。
"""

    # 测试 Word
    word_data = create_word_report(
        cleaning_report,
        sales_report,
        product_stats,
        ai_report
    )

    assert word_data[:2] == b"PK"

    # 尝试重新读取 Word 文件
    import io

    doc = Document(io.BytesIO(word_data))

    assert len(doc.paragraphs) > 0

    # 测试 PDF
    pdf_data = create_pdf_report(
        cleaning_report,
        sales_report,
        product_stats,
        ai_report
    )

    assert pdf_data.startswith(b"%PDF")

    print("Word 和 PDF 导出测试全部通过！")


if __name__ == "__main__":
    test_exporter()


from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from docx import Document
from docx.shared import Pt, Cm, RGBColor

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def create_word_report(
    cleaning_report,
    sales_report,
    product_stats,
    ai_report
):
    """生成 Word 经营分析报告"""

    doc = Document()

    # 设置页面边距
    section = doc.sections[0]
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2)
    section.right_margin = Cm(2)

    # 标题
    title = doc.add_heading(
        "电商经营数据分析报告",
        level=0
    )
    title.alignment = 1

    doc.add_paragraph(
        f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )

    # 一、经营概况
    doc.add_heading("一、经营概况", level=1)

    metrics = [
        ("总销售额", f"¥{sales_report['总销售额']:,.2f}"),
        ("商品总销量", str(sales_report["商品总销量"])),
        ("订单数量", str(sales_report["订单数量"])),
        ("平均订单金额", f"¥{sales_report['平均订单金额']:,.2f}"),
        ("销售额最高商品", str(sales_report["销售额最高商品"]))
    ]

    table = doc.add_table(rows=1, cols=2)
    table.style = "Table Grid"

    table.rows[0].cells[0].text = "统计指标"
    table.rows[0].cells[1].text = "统计结果"

    for name, value in metrics:
        cells = table.add_row().cells
        cells[0].text = name
        cells[1].text = value

    # 二、数据清洗报告
    doc.add_heading("二、数据清洗报告", level=1)

    for key, value in cleaning_report.items():
        doc.add_paragraph(f"{key}：{value}")

    # 三、商品销售排行榜
    doc.add_heading("三、商品销售排行榜", level=1)

    product_table = doc.add_table(rows=1, cols=3)
    product_table.style = "Table Grid"

    headers = ["商品", "销售额", "销量"]

    for i, header in enumerate(headers):
        product_table.rows[0].cells[i].text = header

    for _, row in product_stats.iterrows():
        cells = product_table.add_row().cells
        cells[0].text = str(row["商品"])
        cells[1].text = f"¥{row['销售额']:,.2f}"
        cells[2].text = str(row["销量"])

    # 四、AI 经营分析
    doc.add_heading("四、AI 经营分析", level=1)

    for line in str(ai_report).splitlines():
        if line.strip():
            doc.add_paragraph(
                line.replace("**", "").replace("###", "")
            )

    # 统一设置中文字体
    for paragraph in doc.paragraphs:
        for run in paragraph.runs:
            run.font.name = "Microsoft YaHei"
            run.font.size = Pt(10.5)

    # 保存到内存
    output = BytesIO()
    doc.save(output)

    return output.getvalue()


def create_pdf_report(
    cleaning_report,
    sales_report,
    product_stats,
    ai_report
):
    """生成 PDF 经营分析报告"""

    # 使用 ReportLab 内置的简体中文 CID 字体
    pdfmetrics.registerFont(
        UnicodeCIDFont("STSong-Light")
    )

    output = BytesIO()

    pdf = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ChineseTitle",
        parent=styles["Title"],
        fontName="STSong-Light",
        fontSize=20,
        leading=28,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#1F2937")
    )

    heading_style = ParagraphStyle(
        "ChineseHeading",
        parent=styles["Heading2"],
        fontName="STSong-Light",
        fontSize=14,
        leading=20,
        textColor=colors.HexColor("#2563EB")
    )

    normal_style = ParagraphStyle(
        "ChineseNormal",
        parent=styles["Normal"],
        fontName="STSong-Light",
        fontSize=10,
        leading=17
    )

    story = []

    # 标题
    story.append(
        Paragraph("电商经营数据分析报告", title_style)
    )

    story.append(Spacer(1, 12))

    story.append(
        Paragraph(
            f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            normal_style
        )
    )

    story.append(Spacer(1, 18))

    # 一、经营概况
    story.append(
        Paragraph("一、经营概况", heading_style)
    )

    metrics = [
        ["统计指标", "统计结果"],
        ["总销售额", f"¥{sales_report['总销售额']:,.2f}"],
        ["商品总销量", str(sales_report["商品总销量"])],
        ["订单数量", str(sales_report["订单数量"])],
        ["平均订单金额", f"¥{sales_report['平均订单金额']:,.2f}"],
        ["销售额最高商品", str(sales_report["销售额最高商品"])]
    ]

    table = Table(metrics, colWidths=[180, 280])

    table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "STSong-Light"),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DBEAFE")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))

    story.append(table)
    story.append(Spacer(1, 18))

    # 二、清洗报告
    story.append(
        Paragraph("二、数据清洗报告", heading_style)
    )

    for key, value in cleaning_report.items():
        story.append(
            Paragraph(
                f"{escape(str(key))}：{escape(str(value))}",
                normal_style
            )
        )

    story.append(Spacer(1, 18))

    # 三、商品排行榜
    story.append(
        Paragraph("三、商品销售排行榜", heading_style)
    )

    product_data = [["商品", "销售额", "销量"]]

    for _, row in product_stats.iterrows():
        product_data.append([
            str(row["商品"]),
            f"¥{row['销售额']:,.2f}",
            str(row["销量"])
        ])

    product_table = Table(
        product_data,
        colWidths=[160, 160, 140]
    )

    product_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "STSong-Light"),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DBEAFE")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))

    story.append(product_table)
    story.append(Spacer(1, 18))

    # 四、AI 经营分析
    story.append(
        Paragraph("四、AI 经营分析", heading_style)
    )

    for line in str(ai_report).splitlines():
        line = line.strip()

        if line:
            safe_line = escape(
                line.replace("**", "").replace("###", "")
            )

            story.append(
                Paragraph(safe_line, normal_style)
            )

    # 生成 PDF
    pdf.build(story)

    return output.getvalue()

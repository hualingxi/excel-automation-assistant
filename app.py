from io import BytesIO
import hashlib

import altair as alt
import pandas as pd
import streamlit as st

from src.cleaner import clean_orders
from src.analytics import analyze_sales
from src.ai_report import generate_ai_report
from src.exporter import (
    create_word_report,
    create_pdf_report
)
st.title("Excel 智能自动化助手")
st.write("上传订单表，预览并清洗数据，再下载处理结果。")

uploaded = st.file_uploader("选择 Excel 文件", type=["xlsx"])

if uploaded is not None:
    # 用文件内容识别是否换了文件，避免显示上一次的结果
    file_bytes = uploaded.getvalue()
    file_id = hashlib.sha256(file_bytes).hexdigest()

    if st.session_state.get("file_id") != file_id:
        st.session_state["file_id"] = file_id
        st.session_state.pop("result", None)
        st.session_state.pop("ai_report", None)

    try:
        df = pd.read_excel(BytesIO(file_bytes), dtype={"订单号": str})
    except Exception as e:
        st.error(f"读取文件失败：{e}")
        st.stop()

    st.subheader("原始数据")
    st.dataframe(df)

    required = ["订单号", "商品", "数量", "单价"]
    missing = [col for col in required if col not in df.columns]

    if missing:
        st.error("缺少必要列：" + "、".join(missing))
        st.stop()

    if st.button("开始清洗"):
        try:
            cleaned, report = clean_orders(df)
            output = BytesIO()
            cleaned.to_excel(output, index=False, engine="openpyxl")
            st.session_state["result"] = {
                "cleaned": cleaned,
                "report": report,
                "excel": output.getvalue(),
            }
        except Exception as e:
            st.session_state.pop("result", None)
            st.error(f"清洗失败：{e}")

    result = st.session_state.get("result")

    if result is not None:

        cleaned_df = result["cleaned"]

        # =========================
        # 1. 数据清洗结果
        # =========================

        st.subheader("一、清洗后的数据")

        st.dataframe(
            cleaned_df,
            use_container_width=True
        )

        # =========================
        # 2. 清洗报告
        # =========================

        st.subheader("二、数据清洗报告")

        report = result["report"]

        cols = st.columns(3)

        for i, (key, value) in enumerate(report.items()):
            with cols[i % 3]:
                st.metric(key, value)

        # =========================
        # 3. 销售数据分析
        # =========================

        st.subheader("三、销售数据分析")

        if not cleaned_df.empty:

            sales_report, product_stats = analyze_sales(
                cleaned_df
            )

            # 核心指标
            col1, col2, col3 = st.columns(3)

            col1.metric(
                "总销售额",
                f"¥{sales_report['总销售额']:,.2f}"
            )

            col2.metric(
                "商品总销量",
                f"{sales_report['商品总销量']:,.0f}"
            )

            col3.metric(
                "订单数量",
                sales_report["订单数量"]
            )

            col4, col5 = st.columns(2)

            col4.metric(
                "平均订单金额",
                f"¥{sales_report['平均订单金额']:,.2f}"
            )

            col5.metric(
                "销售额最高商品",
                sales_report["销售额最高商品"]
            )

            # 商品销售排行榜
            st.subheader("商品销售额排行榜")

            chart = alt.Chart(product_stats).mark_bar().encode(
                x=alt.X(
                    "销售额:Q",
                    scale=alt.Scale(zero=True),
                    title="销售额（元）",
                ),
                y=alt.Y("商品:N", sort="-x", title=None),
                tooltip=[
                    alt.Tooltip("商品:N", title="商品"),
                    alt.Tooltip("销售额:Q", title="销售额", format=",.2f"),
                    alt.Tooltip("销量:Q", title="销量"),
                ],
            )
            st.altair_chart(chart, use_container_width=True)

            # 商品统计表
            st.subheader("商品详细统计")

            st.dataframe(
                product_stats,
                use_container_width=True
            )

            # =========================
            # 4. AI 自动生成经营分析报告
            # =========================

            st.subheader("四、AI 经营分析报告")

            if st.button("生成 AI 经营分析报告"):

                with st.spinner("AI 正在分析销售数据，请稍候..."):

                    try:
                        ai_report = generate_ai_report(
                            sales_report,
                            product_stats
                        )

                        st.session_state["ai_report"] = ai_report

                    except Exception as e:
                        st.error(f"AI 分析失败：{e}")

            # 显示报告
            if st.session_state.get("ai_report"):
                st.markdown(
                    st.session_state["ai_report"]
                )

        else:
            st.warning("清洗后没有有效数据，无法进行销售分析。")

        # =========================
        # 5. 下载清洗结果
        # =========================

        st.subheader("五、下载处理结果")

        st.download_button(
            "下载清洗后的 Excel",
            data=result["excel"],
            file_name="cleaned_orders.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        # =========================
        # Word 和 PDF 报告导出
        # =========================

        st.subheader("六、下载经营分析报告")

        ai_report = st.session_state.get("ai_report")

        if ai_report and not cleaned_df.empty:

            col1, col2 = st.columns(2)

            # 生成 Word
            with col1:
                word_data = create_word_report(
                    report,
                    sales_report,
                    product_stats,
                    ai_report
                )

                st.download_button(
                    label="下载 Word 报告",
                    data=word_data,
                    file_name="电商经营分析报告.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True
                )

            # 生成 PDF
            with col2:
                pdf_data = create_pdf_report(
                    report,
                    sales_report,
                    product_stats,
                    ai_report
                )

                st.download_button(
                    label="下载 PDF 报告",
                    data=pdf_data,
                    file_name="电商经营分析报告.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

        else:
            st.info("请先生成 AI 经营分析报告，再下载 Word 或 PDF。")


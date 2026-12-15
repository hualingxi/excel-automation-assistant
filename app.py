from io import BytesIO
import hashlib

import altair as alt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from src.validator import validate_orders
from src.cleaner import clean_orders
from src.analytics import analyze_sales
from src.ai_report import generate_ai_report
from src.exporter import (
    create_word_report,
    create_pdf_report
)

st.set_page_config(
    page_title="Excel 智能自动化助手",
    page_icon="📊",
    layout="wide"
)

# Streamlit 默认 <html lang="en">，浏览器会把它当英文页并自动翻译
# 这里在 iframe 里改写父页面的语言声明，并加上 notranslate 标记
components.html(
    """
    <script>
    (function () {
        const doc = window.parent.document;
        doc.documentElement.lang = "zh-CN";
        doc.documentElement.setAttribute("translate", "no");

        let meta = doc.querySelector('meta[name="google"]');
        if (!meta) {
            meta = doc.createElement("meta");
            meta.name = "google";
            meta.content = "notranslate";
            doc.head.appendChild(meta);
        }

        doc.body.classList.add("notranslate");
        doc.documentElement.classList.add("notranslate");
    })();
    </script>
    """,
    height=0,
)
st.title("📊 Excel 智能自动化助手")

st.caption(
    "一站式 Excel 数据清洗、销售分析、AI 经营报告生成工具"
)

st.info(
    "上传电商订单 Excel 文件，即可自动完成数据清洗、"
    "销售统计和 AI 经营分析。"
)

with st.sidebar:
    st.subheader("AI 设置")
    st.caption(
        "如果已经通过 .env 或 Streamlit Secrets 配置了 DEEPSEEK_API_KEY，"
        "这里可以留空；否则填入你自己的 DeepSeek API Key。"
    )
    user_api_key = st.text_input(
        "DeepSeek API Key",
        type="password",
        key="user_api_key",
        help="只保存在当前浏览器会话，刷新页面后需要重新填写。",
    )

uploaded_file = st.file_uploader(
    "请选择需要处理的 Excel 文件",
    type=["xlsx"],
    help="目前支持 .xlsx 格式的 Excel 文件"
)

if uploaded_file is not None:
    # 用文件内容识别是否换了文件，避免显示上一次的结果
    file_bytes = uploaded_file.getvalue()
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

    # 检查 Excel 数据
    errors, warnings = validate_orders(df)

    # 如果有错误，显示错误信息
    if errors:

        st.error("Excel 文件存在问题，请修改后重新上传。")

        for error in errors:
            st.write("❌", error)

        st.stop()

    # 如果有警告，提醒用户；这些数据问题会在清洗时自动处理，不阻止继续
    if warnings:

        st.warning("发现一些需要注意的数据，清洗时会自动处理：")

        for warning in warnings:
            st.write("⚠️", warning)

        st.info("可以继续，点击下方「开始清洗」。")
    else:
        st.success("数据格式检查通过，可以开始清洗！")

    st.subheader("原始数据")
    st.dataframe(df)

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

            if st.button(
                "✨ 生成 AI 经营分析报告",
                use_container_width=True
            ):

                with st.spinner("AI 正在分析销售数据，请稍候..."):

                    try:
                        ai_report = generate_ai_report(
                            sales_report,
                            product_stats,
                            api_key=user_api_key or None
                        )

                        if not str(ai_report).strip():
                            raise ValueError("AI 返回了空内容")

                        st.session_state["ai_report"] = ai_report

                    except Exception as e:
                        # AI 失败时清掉旧报告，避免旧内容误导用户
                        st.session_state.pop("ai_report", None)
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


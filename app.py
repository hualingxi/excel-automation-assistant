from io import BytesIO
import hashlib

import pandas as pd
import streamlit as st

from src.cleaner import clean_orders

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
        st.subheader("清洗后的数据")
        st.dataframe(result["cleaned"])

        st.subheader("清洗报告")
        st.write(result["report"])

        st.download_button(
            "下载清洗后的 Excel",
            data=result["excel"],
            file_name="cleaned_orders.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
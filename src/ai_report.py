
import os
import json

from dotenv import load_dotenv
from openai import OpenAI


# 读取 .env 文件
load_dotenv()


def _resolve_api_key(api_key=None):
    """按优先级获取 API Key：页面输入 > .env/环境变量 > Streamlit Secrets。"""
    if api_key and str(api_key).strip():
        return str(api_key).strip()

    env_key = os.getenv("DEEPSEEK_API_KEY")
    if env_key and env_key.strip():
        return env_key.strip()

    # 部署到 Streamlit Cloud 等平台时，Key 通常放在 Secrets 里
    try:
        import streamlit as st

        secret_key = st.secrets["DEEPSEEK_API_KEY"]
        if secret_key:
            return str(secret_key).strip()
    except Exception:
        pass

    raise ValueError(
        "没有找到 DEEPSEEK_API_KEY：请在 .env 或 Streamlit Secrets 中配置，"
        "或在页面左侧栏填入你的 API Key"
    )


def generate_ai_report(sales_report, product_stats, api_key=None):

    # 读取 API Key
    api_key = _resolve_api_key(api_key)

    # 创建 AI 客户端
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com",
        timeout=60.0
    )

    # 将商品统计表转换为普通字典
    products = product_stats.to_dict(orient="records")

    # 整理需要交给 AI 的数据
    business_data = {
        "销售概况": sales_report,
        "商品销售统计": products
    }

    # 构建提示词
    prompt = f"""
你是一名专业的电商经营数据分析师。

请根据以下真实销售统计数据，生成一份中文经营分析报告。

数据：
{json.dumps(business_data, ensure_ascii=False, default=str)}

请按照以下结构生成报告：

一、经营概况
总结本次数据的整体表现。

二、商品销售分析
分析销售额较高和较低的商品。

三、值得关注的问题
指出数据中能够直接观察到的问题。
没有足够证据时，不要编造原因。

四、经营建议
提出3条具体、可执行的建议。

五、数据局限性
说明仅凭当前数据无法判断的事情。

要求：
1. 所有数字必须来自提供的数据。
2. 不允许虚构客户、库存、利润或市场趋势。
3. 区分客观事实和推测。
4. 使用通俗易懂的中文。
5. 报告简洁、专业，适合小型电商老板阅读。
"""

    # 调用 DeepSeek API
    response = client.chat.completions.create(
        model="deepseek-flash",
        messages=[
            {
                "role": "system",
                "content": "你是一名严谨的电商数据分析师。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        stream=False
    )

    # 提取 AI 返回的报告
    report = response.choices[0].message.content

    if not report or not str(report).strip():
        raise ValueError("AI 没有返回任何内容，请稍后重试。")

    return report

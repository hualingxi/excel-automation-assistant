# Excel 智能自动化助手（excel-automation-assistant）

上传电商订单 Excel，在网页里完成数据校验、清洗、销售分析、图表展示和 AI 经营分析，
并导出清洗后的 Excel 以及 Word / PDF 报告。

## 功能

- 上传 `.xlsx` 订单表，自动校验字段和数据
- 数据清洗：去重、清理空白、数值转换、删除无效行、计算订单金额
- 销售分析：总销售额、商品总销量、订单数量、平均订单金额、商品销售额排行图
- AI 经营分析报告（调用 DeepSeek API）
- 导出：清洗后的 Excel、Word 报告、PDF 报告

## 目录结构

```
excel-automation-assistant/
│
├── app.py                  # Streamlit 网页入口
├── main.py                 # 命令行入口（只清洗，不依赖网页）
├── src/
│   ├── validator.py        # 数据校验（阻断性错误 / 可清洗警告）
│   ├── cleaner.py          # 清洗逻辑
│   ├── analytics.py        # 销售统计分析
│   ├── ai_report.py        # 调用 DeepSeek 生成经营分析报告
│   └── exporter.py         # 生成 Word / PDF 报告
├── data/
│   ├── raw/                # 示例原始数据
│   ├── processed/          # 清洗产物（不入库，.gitkeep 占位）
│   └── test_cases/         # 各种测试场景的 Excel 与说明
├── test_*.py               # 各模块测试脚本
├── requirements.txt
├── .env.example            # API Key 配置模板（可提交，不含真实 Key）
├── .gitignore
└── README.md
```

## 快速开始

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 配置 API Key（见下一节）
copy .env.example .env

# 启动网页
python -m streamlit run app.py
```

浏览器会自动打开 `http://localhost:8501`。只做命令行清洗的话运行 `python main.py`。

## 配置 API Key（AI 经营分析报告需要）

本仓库**不包含任何真实密钥**，`.env` 和 `.streamlit/secrets.toml` 都已加入 `.gitignore`。
以下三种方式任选其一：

### 方式一：本地 `.env` 文件（推荐给本地运行的用户）

复制模板并填入自己的 Key：

```powershell
copy .env.example .env
```

打开 `.env`，把等号后面替换成你的 Key（`sk-` 开头）：

```
DEEPSEEK_API_KEY=sk-你的key
```

Key 申请地址：https://platform.deepseek.com/api_keys 。改完重启 Streamlit。

### 方式二：部署平台的 Secrets（Streamlit Community Cloud 等）

在 Streamlit Cloud 的 App → Settings → Secrets 里填：

```toml
DEEPSEEK_API_KEY = "sk-你的key"
```

本地等价写法是创建 `.streamlit/secrets.toml`（同样不提交）。

### 方式三：页面左侧栏临时输入（每个用户自带 Key）

打开页面后，在左侧栏「DeepSeek API Key」输入自己的 Key 即可。
Key 只保存在当前浏览器会话里，刷新页面后需要重新填写，不会写入文件或提交到仓库。

> 程序读取 Key 的优先级：页面左侧栏输入 > `.env` / 环境变量 > Streamlit Secrets。

## 数据要求

必需列：`订单号`、`商品`、`数量`、`单价`；可选列：`客户`、`下单日期`、`订单金额`。

| 列名 | 含义 | 示例 |
| --- | --- | --- |
| 订单号 | 订单编号 | A1001 |
| 商品 | 商品名称 | 无线鼠标 |
| 数量 | 购买数量 | 2 |
| 单价 | 商品单价 | 89.00 |

## 校验与清洗规则

- **阻断性错误**（必须修改后重传）：空文件、缺少必要字段
- **可清洗的问题**（只提示警告，仍可继续清洗）：重复记录、订单号/商品为空、
  数量无效（非数字或 ≤ 0）、订单金额无效（会按 数量 × 单价 重新计算）

清洗报告会给出原始行数、删除重复、删除缺失、删除异常数量、删除异常单价和最终行数。

## 测试

`data/test_cases/` 里有各场景的测试 Excel 和 `README.md` 说明，可直接上传到网页验证。
代码测试脚本（安装依赖后可直接运行）：

```powershell
python test_validator.py
```

## 安全提醒

- 不要把 `.env`、`.streamlit/secrets.toml` 提交到仓库
- 不要把真实业务数据提交到公开仓库，示例数据仅用于演示
- 页面左侧栏输入的 Key 只保存在当前会话中

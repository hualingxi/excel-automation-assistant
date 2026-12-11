# Excel 自动化助手（excel-automation-assistant）

一个最小可用的 Excel 订单清洗示例：读取 `data/raw/orders.xlsx`，
去重、规范化日期与金额、剔除无效记录，把结果写到 `data/processed/`。

## 目录结构

```
excel-automation-assistant/
│
├── data/
│   ├── raw/
│   │   └── orders.xlsx        # 原始订单（含脏数据，用于演示）
│   └── processed/             # 清洗后的输出
│       └── .gitkeep           # 占位文件，让 Git 记录空目录
│
├── src/
│   └── cleaner.py             # 清洗逻辑
│
├── main.py                    # 入口
├── requirements.txt
├── .gitignore
└── README.md
```

## 快速开始

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

运行后终端会打印清洗报告，并在 `data/processed/` 生成 `orders_clean.xlsx`
和 `orders_clean.csv`。

## 清洗规则

1. **列名归一化**：`Order ID` / `Unit Price` → `order_id` / `unit_price`。
2. **去重**：完全重复的行只保留一条。
3. **数值清洗**：去掉数量、单价里的千分位逗号和 `¥`、空格，转成数字。
4. **日期统一**：`2026-01-05`、`2026/01/07` 统一解析为 `datetime`，非法日期丢弃。
5. **剔除异常记录**：数量 ≤ 0、关键字段缺失的行。
6. **派生字段**：新增 `amount`（数量 × 单价），按日期排序。

## 数据约定

`data/raw/orders.xlsx` 需要的列：

| 列名 | 含义 | 示例 |
| --- | --- | --- |
| Order ID | 订单号 | A1001 |
| Customer | 客户 | 张三 |
| Order Date | 下单日期 | 2026-01-05 |
| Product | 商品 | 无线鼠标 |
| Quantity | 数量 | 2 |
| Unit Price | 单价 | 89.00 |

> 注意：仓库里的 `orders.xlsx` 只是示例数据。真实业务数据请勿提交到公开仓库，
> 需要时把 `data/raw/*.xlsx` 加进 `.gitignore`。

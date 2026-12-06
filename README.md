# ETF Dual Momentum Core

一个只做信号计算的 12 只 ETF 双动量轮动核心。输入价格面板与最新报价，输出候选排名和 Top 1 目标。研究、教育与回测用途。

A pure signal core for a 12-ETF dual-momentum rotation strategy. It turns a price panel and current quotes into ranked candidates and a Top 1 target. For research, education and backtesting.

## 声明

> **本策略疑似严重过拟合。**
>
> 原作者：Momo动量买地球。

## 特性

- 20 日加权斜率 V1 打分
- 26 日加权斜率过滤
- 涨跌停剔除
- Top 1 目标选择
- 纯函数实现，无网络请求
- 仅依赖 numpy 与 pandas

## 策略规则

- 标的池：12 只 ETF
- 第一动量：20 日加权斜率，要求 `0 < score < 3`，按分数降序排名
- 第二动量：26 日加权斜率，要求 `0 < score < 10`，作为准入过滤
- 涨跌停：`159915`、`588000` 按 20%，其余按 10%；触及涨跌停的标的从当日候选中剔除
- 目标：排名第一的标的
- 无合格标的时 `target = None`，表示空仓或现金

## 标的池

```text
518880  159509  588000  501225  513100  513310
159915  162719  159985  513030  513290  513520
```

## 打分公式

对最近 N 个有效价格计算加权斜率：

```text
y = log(price)
x = 0 .. n-1
w = linspace(1, 2, n)
slope, intercept = polyfit(x, y, 1, w=w)
y_pred = slope * x + intercept
r2 = 1 - sum(w * (y - y_pred)^2) / sum(w * (y - mean(y))^2)
score = (exp(slope * 250) - 1) * r2
score = truncate(score, 4)
```

V1 细节：`polyfit` 的权重在最小二乘中等效为 `w²`，而 R² 使用未平方的 `w` 和普通均值。这个细节会影响极端行情下的分数符号，代码按 V1 行为保留。

## 安装

```bash
pip install -r requirements.txt
```

也可以安装为本地包：

```bash
pip install -e .
```

## 快速开始

```bash
python examples/run_signal.py
```

示例数据是合成的，仅用于说明输入格式。

## 数据格式

`panel` 是一个日期 × 代码的价格矩阵：

```python
import pandas as pd

panel = pd.read_csv('examples/sample_panel.csv', index_col='date', parse_dates=True)
```

`quotes` 是最新价格与前收盘价：

```python
quotes = {
    '513100': {'price': 1.23, 'prev_close': 1.22},
    '518880': {'price': 3.01, 'prev_close': 3.00},
}
```

## 函数说明

| 函数 | 说明 |
| --- | --- |
| `weighted_slope_v1(prices)` | 计算 V1 加权斜率分数 |
| `truncate_score(score, digits=4)` | 按平台口径截断分数 |
| `score_matrix(prices, period)` | 计算整张价格矩阵的滚动分数 |
| `score_series(series, period)` | 计算单列最近 N 个有效价格的分数 |
| `score_panel(panel, today=None)` | 计算标的池在指定日期的双动量分数 |
| `limit_hit(code, price, prev_close)` | 判断是否触及涨跌停 |
| `eligible(scores, quotes)` | 过滤并返回合格候选排名 |
| `select_target(panel, quotes, today=None)` | 返回分数、排名和 Top 1 目标 |

## 返回结构

```python
from strategy_core import select_target

result = select_target(panel, quotes, '2026-10-30')
```

```text
{
  'scores': {'513100': {'score20': 1.2345, 'score26': 2.3456}, ...},
  'ranked': [('513100', 1.2345, 2.3456), ...],
  'target': '513100'
}
```

## 项目结构

```text
.
├── strategy_core/
│   ├── __init__.py
│   ├── config.py
│   ├── momentum.py
│   └── signals.py
├── examples/
│   ├── run_signal.py
│   └── sample_panel.csv
├── LICENSE
├── README.md
├── pyproject.toml
└── requirements.txt
```

## 说明

本仓库只包含信号计算，所有代码都是本地纯函数。

## 免责声明

本项目仅用于研究和教育，不构成投资建议。

- 本策略疑似存在严重过拟合，历史回测结果可能无法复现。任何策略都存在风险，历史表现不代表未来收益。作者不对使用本代码造成的任何损失负责。

## License

MIT

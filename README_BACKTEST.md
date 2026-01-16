# 股票量化回测系统

极简的股票量化回测Web应用，基于移动平均线交叉策略。

## 技术栈

- **前端**: Vue 3 + Element Plus + Chart.js
- **后端**: Python Flask + Pandas + NumPy
- **策略**: 移动平均线交叉 (5日 vs 20日)

## 项目结构

```
Simple-AI-chat-web-app/
├── backend/
│   └── app.py                 # Flask 后端应用
├── frontend/
│   └── src/
│       └── views/
│           └── HomeView.vue   # Vue 前端页面
├── requirements.txt            # Python 依赖
└── README_BACKTEST.md         # 项目说明
```

## 安装步骤

### 1. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

依赖包：
- Flask 3.0.0
- flask-cors 4.0.0
- pandas 2.1.4
- numpy 1.26.2

### 2. 安装前端依赖

```bash
cd frontend
npm install
```

主要依赖：
- Vue 3
- Element Plus
- Axios
- Chart.js

安装命令：
```bash
npm install vue@latest element-plus axios chart.js
```

## 运行方法

### 启动后端服务

```bash
cd backend
python app.py
```

服务将在 `http://localhost:5000` 启动

### 启动前端服务

```bash
cd frontend
npm run dev
```

## CSV 数据格式

上传的CSV文件需包含以下列：

| 列名 | 说明 |
|------|------|
| 日期 | 交易日期 (格式: YYYY-MM-DD) |
| 开盘价 | 开盘价格 |
| 最高价 | 最高价格 |
| 最低价 | 最低价格 |
| 收盘价 | 收盘价格 |
| 成交量 | 成交数量 |

示例数据：
```csv
日期,开盘价,最高价,最低价,收盘价,成交量
2024-01-01,10.5,11.0,10.2,10.8,1000000
2024-01-02,10.8,11.2,10.7,11.0,1200000
...
```

## 功能说明

### 策略逻辑

- **买入信号**: 当5日均线 > 20日均线时买入
- **卖出信号**: 当5日均线 < 20日均线时卖出
- **初始资金**: 100,000 元

### 回测指标

- **总收益率**: (最终资金 - 初始资金) / 初始资金 × 100%
- **夏普比率**: 年化后的风险调整收益，数值越高越好
- **最大回撤**: 从峰值到谷底的最大跌幅

## 界面特点

- 简洁美观的渐变背景
- 响应式布局，支持移动端
- 主色 #4a6cf7（蓝色），辅色 #2ecc71（绿色）
- 拖拽上传 CSV 文件
- Chart.js 交互式图表展示
- 关键指标卡片展示

## API 接口

### POST /api/backtest

执行回测

**请求**: multipart/form-data
- file: CSV 文件

**响应**: JSON
```json
{
  "success": true,
  "data": {
    "dates": ["2024-01-01", ...],
    "capital_curve": [100000, ...],
    "initial_capital": 100000,
    "final_capital": 120000,
    "total_return": 20.0,
    "sharpe_ratio": 1.5,
    "max_drawdown": -5.2
  }
}
```

## 注意事项

1. 确保 CSV 文件编码为 UTF-8 或 GBK
2. 数据至少需要 20 条（用于计算20日均线）
3. 后端需先启动才能进行回测
4. 如遇跨域问题，检查 flask-cors 是否正确配置

## 开发者

- 基于移动平均线交叉策略
- 不依赖外部量化库（如 backtrader）
- 代码详细注释，易于理解和扩展

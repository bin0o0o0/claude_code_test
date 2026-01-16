# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **stock quantitative backtesting system** (股票量化回测系统) - a minimal web application for backtesting stock trading strategies using a moving average crossover approach.

- **Backend**: Flask (Python) with Pandas/NumPy for data processing
- **Frontend**: Vue 3 + Element Plus + Chart.js for visualization
- **Strategy**: Moving average crossover (5-day vs 20-day)

## Architecture

### Backend (`backend/app.py`)

The Flask application serves two main functions:

1. **`/api/backtest` (POST)**: Accepts CSV file upload, executes backtest, returns results
   - Parses CSV with columns: 日期, 开盘价, 最高价, 最低价, 收盘价, 成交量
   - Handles UTF-8 and GBK encoding
   - Requires minimum 20 data points for 20-day MA calculation

2. **`calculate_backtest()`**: Core strategy logic
   - Computes 5-day and 20-day moving averages
   - Generates buy/sell signals based on MA crossovers
   - Simulates trading with 100,000 initial capital
   - Calculates metrics: total return, Sharpe ratio, max drawdown

Key backtest implementation details:
- Buy signal: 5-day MA > 20-day MA
- Sell signal: 5-day MA < 20-day MA
- Trades only when signal changes (not every day)
- Uses `pandas.DataFrame` for all calculations (no external backtesting libraries)

### Frontend (`frontend/`)

Vue 3 application built with Vite:

- **`src/main.js`**: Entry point, registers Element Plus and router
- **`src/App.vue`**: Root component with router-view
- **`src/router/index.js`**: Simple router with single route to HomeView
- **`src/views/HomeView.vue`**: Main interface with:
  - CSV file upload (drag-and-drop with Element Plus)
  - Strategy selector (dropdown)
  - Metrics cards (total return, Sharpe ratio, max drawdown)
  - Chart.js line chart for capital curve
  - Axios HTTP client for backend communication

Frontend API calls to: `http://localhost:5000/api/backtest`

## Common Commands

### Backend (Python)

```bash
# Install dependencies
pip install -r requirements.txt

# Run backend server (runs on http://localhost:5000)
cd backend
python app.py
```

### Frontend (Vue 3)

```bash
# Install dependencies
cd frontend
npm install

# Start dev server (runs on http://localhost:5173)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Test Data

Use [test_stock_data.csv](test_stock_data.csv) for testing - contains 60 trading days of simulated stock data.

## CSV Data Format

Required columns (Chinese column names):
- 日期 - Trading date (YYYY-MM-DD)
- 开盘价 - Open price
- 最高价 - High price
- 最低价 - Low price
- 收盘价 - Close price
- 成交量 - Volume

Example:
```csv
日期,开盘价,最高价,最低价,收盘价,成交量
2024-01-01,100.5,102.3,99.8,101.5,1500000
```

## Important Notes

1. **Backend must be running before frontend can perform backtests**
2. CORS is enabled via `flask-cors` for cross-origin requests
3. The backend accepts both UTF-8 and GBK encoded CSV files
4. No external backtesting libraries are used - all logic is implemented with pure pandas
5. Frontend uses dynamic import for Chart.js to optimize bundle size

## API Response Format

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
    "max_drawdown": -5.2,
    "ma5": [...],
    "ma20": [...],
    "close_prices": [...]
  }
}
```

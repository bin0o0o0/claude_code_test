"""
股票量化回测系统 - Flask 后端应用
功能：处理CSV文件上传，执行移动平均线交叉策略回测，返回回测结果
"""

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import pandas as pd
import numpy as np
import io

app = Flask(__name__)
# 启用跨域支持，允许前端调用
CORS(app)


def calculate_backtest(df, short_window=5, long_window=20):
    """
    执行移动平均线交叉策略回测

    参数:
        df: DataFrame, 包含股票数据（日期,开盘价,最高价,最低价,收盘价,成交量）
        short_window: int, 短期均线周期（默认5日）
        long_window: int, 长期均线周期（默认20日）

    返回:
        dict: 包含回测结果和指标的字典
    """
    # 确保数据按日期排序
    df = df.sort_values('日期')

    # 计算移动平均线
    df[f'MA{short_window}'] = df['收盘价'].rolling(window=short_window).mean()
    df[f'MA{long_window}'] = df['收盘价'].rolling(window=long_window).mean()

    # 生成交易信号
    # 1: 买入信号, -1: 卖出信号, 0: 持有
    df['信号'] = 0

    # 当短期均线上穿长期均线时，产生买入信号
    df.loc[df[f'MA{short_window}'] > df[f'MA{long_window}'], '信号'] = 1
    # 当短期均线下穿长期均线时，产生卖出信号
    df.loc[df[f'MA{short_window}'] < df[f'MA{long_window}'], '信号'] = -1

    # 计算持仓变化（信号变化时才交易）
    df['持仓变化'] = df['信号'].diff()

    # 初始化资金和持仓
    初始资金 = 100000
    持仓 = 0
    资金 = 初始资金
    资金曲线 = []

    # 逐日模拟交易
    for index, row in df.iterrows():
        当前价格 = row['收盘价']

        # 买入
        if row['持仓变化'] == 1:
            可买数量 = int(资金 / 当前价格)
            if 可买数量 > 0:
                持仓 = 可买数量
                资金 -= 可买数量 * 当前价格

        # 卖出
        elif row['持仓变化'] == -1 or (row['持仓变化'] == 0 and 持仓 > 0 and row['信号'] == -1):
            if 持仓 > 0:
                资金 += 持仓 * 当前价格
                持仓 = 0

        # 计算当日总资产（现金 + 持仓市值）
        总资产 = 资金 + 持仓 * 当前价格
        资金曲线.append(总资产)

    # 如果最后还有持仓，按最后一天价格卖出
    if 持仓 > 0:
        资金 += 持仓 * df.iloc[-1]['收盘价']

    # 计算回测指标
    资金曲线 = np.array(资金曲线)
    收益率序列 = np.diff(资金曲线) / 资金曲线[:-1]

    # 总收益率
    总收益率 = (资金曲线[-1] - 初始资金) / 初始资金 * 100

    # 夏普比率（年化）
    # 假设无风险利率为0，年化交易日为252天
    if len(收益率序列) > 0 and np.std(收益率序列) > 0:
        日收益率均值 = np.mean(收益率序列)
        夏普比率 = (日收益率均值 / np.std(收益率序列)) * np.sqrt(252)
    else:
        夏普比率 = 0

    # 最大回撤
    资金曲线_series = pd.Series(资金曲线)
    累计最大值 = 资金曲线_series.expanding().max()
    回撤 = (资金曲线_series - 累计最大值) / 累计最大值
    最大回撤 = 回撤.min() * 100

    # 准备返回数据
    result = {
        'dates': df['日期'].dt.strftime('%Y-%m-%d').tolist(),
        'capital_curve': 资金曲线.tolist(),
        'initial_capital': 初始资金,
        'final_capital': 资金曲线[-1],
        'total_return': round(总收益率, 2),
        'sharpe_ratio': round(夏普比率, 2),
        'max_drawdown': round(最大回撤, 2),
        'ma5': df[f'MA{short_window}'].fillna('').tolist(),
        'ma20': df[f'MA{long_window}'].fillna('').tolist(),
        'close_prices': df['收盘价'].tolist()
    }

    return result


@app.route('/api/backtest', methods=['POST'])
def backtest():
    """
    回测API接口
    接收CSV文件，执行回测，返回结果
    """
    try:
        # 检查是否有文件上传
        if 'file' not in request.files:
            return jsonify({'error': '请上传CSV文件'}), 400

        file = request.files['file']

        # 检查文件名
        if file.filename == '':
            return jsonify({'error': '文件名为空'}), 400

        if not file.filename.endswith('.csv'):
            return jsonify({'error': '请上传CSV格式文件'}), 400

        # 读取CSV文件
        try:
            # 尝试不同的编码读取文件
            try:
                df = pd.read_csv(io.StringIO(file.read().decode('utf-8')))
            except UnicodeDecodeError:
                file.seek(0)
                df = pd.read_csv(io.StringIO(file.read().decode('gbk')))

            # 检查必要的列
            required_columns = ['日期', '开盘价', '最高价', '最低价', '收盘价', '成交量']
            for col in required_columns:
                if col not in df.columns:
                    return jsonify({'error': f'CSV文件缺少必要的列: {col}'}), 400

            # 转换日期格式
            df['日期'] = pd.to_datetime(df['日期'])

            # 确保数值列是数字类型
            numeric_columns = ['开盘价', '最高价', '最低价', '收盘价', '成交量']
            for col in numeric_columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

            # 删除空值
            df = df.dropna()

            # 检查数据量是否足够
            if len(df) < 20:
                return jsonify({'error': '数据量不足，至少需要20条数据'}), 400

            # 执行回测
            result = calculate_backtest(df)

            return jsonify({
                'success': True,
                'data': result
            })

        except Exception as e:
            return jsonify({'error': f'文件解析失败: {str(e)}'}), 400

    except Exception as e:
        return jsonify({'error': f'回测失败: {str(e)}'}), 500


@app.route('/health', methods=['GET'])
def health():
    """健康检查接口"""
    return jsonify({'status': 'ok'})


if __name__ == '__main__':
    print("=" * 50)
    print("股票量化回测系统启动")
    print("服务地址: http://localhost:5000")
    print("=" * 50)
    # 启动Flask应用
    app.run(host='0.0.0.0', port=5000, debug=True)

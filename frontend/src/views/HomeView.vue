<template>
  <div class="backtest-container">
    <!-- 头部标题 -->
    <div class="header">
      <h1>股票量化回测系统</h1>
      <p class="subtitle">移动平均线交叉策略</p>
    </div>

    <!-- 主要内容区 -->
    <el-card class="main-card" shadow="hover">
      <!-- 上传区域 -->
      <div class="upload-section">
        <el-upload
          class="upload-demo"
          drag
          :auto-upload="false"
          :on-change="handleFileChange"
          :show-file-list="true"
          accept=".csv"
          :limit="1"
        >
          <el-icon class="el-icon--upload"><upload-filled /></el-icon>
          <div class="el-upload__text">
            将CSV文件拖到此处，或<em>点击上传</em>
          </div>
          <template #tip>
            <div class="el-upload__tip">
              CSV格式: 日期,开盘价,最高价,最低价,收盘价,成交量
            </div>
          </template>
        </el-upload>

        <!-- 策略选择 -->
        <div class="strategy-section">
          <el-text class="strategy-label">选择策略:</el-text>
          <el-select v-model="selectedStrategy" placeholder="请选择策略" class="strategy-select">
            <el-option label="移动平均线交叉 (5日 vs 20日)" value="ma_cross" />
          </el-select>
        </div>

        <!-- 回测按钮 -->
        <el-button
          type="primary"
          size="large"
          class="backtest-button"
          :loading="loading"
          :disabled="!selectedFile"
          @click="runBacktest"
        >
          {{ loading ? '回测中...' : '开始回测' }}
        </el-button>
      </div>

      <!-- 结果展示区 -->
      <div v-if="backtestResult" class="result-section">
        <!-- 关键指标卡片 -->
        <div class="metrics-cards">
          <el-card class="metric-card" shadow="hover">
            <div class="metric-content">
              <el-text class="metric-label">总收益率</el-text>
              <el-text
                :class="['metric-value', backtestResult.total_return >= 0 ? 'positive' : 'negative']"
              >
                {{ backtestResult.total_return }}%
              </el-text>
            </div>
          </el-card>

          <el-card class="metric-card" shadow="hover">
            <div class="metric-content">
              <el-text class="metric-label">夏普比率</el-text>
              <el-text class="metric-value">
                {{ backtestResult.sharpe_ratio }}
              </el-text>
            </div>
          </el-card>

          <el-card class="metric-card" shadow="hover">
            <div class="metric-content">
              <el-text class="metric-label">最大回撤</el-text>
              <el-text class="metric-value negative">
                {{ backtestResult.max_drawdown }}%
              </el-text>
            </div>
          </el-card>
        </div>

        <!-- 收益曲线图表 -->
        <div class="chart-section">
          <h3>资金曲线</h3>
          <canvas ref="chartCanvas"></canvas>
        </div>

        <!-- 资金信息 -->
        <div class="capital-info">
          <el-descriptions :column="2" border>
            <el-descriptions-item label="初始资金">
              ¥{{ backtestResult.initial_capital.toLocaleString() }}
            </el-descriptions-item>
            <el-descriptions-item label="最终资金">
              ¥{{ backtestResult.final_capital.toLocaleString() }}
            </el-descriptions-item>
          </el-descriptions>
        </div>
      </div>

      <!-- 错误提示 -->
      <el-alert
        v-if="errorMessage"
        type="error"
        :title="errorMessage"
        :closable="false"
        class="error-alert"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { UploadFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

// 响应式数据
const selectedFile = ref(null)
const selectedStrategy = ref('ma_cross')
const loading = ref(false)
const backtestResult = ref(null)
const errorMessage = ref('')
const chartCanvas = ref(null)
let chartInstance = null

/**
 * 处理文件选择
 */
const handleFileChange = (file) => {
  selectedFile.value = file.raw
  errorMessage.value = ''
  ElMessage.success('文件选择成功')
}

/**
 * 执行回测
 */
const runBacktest = async () => {
  if (!selectedFile.value) {
    ElMessage.error('请先上传CSV文件')
    return
  }

  loading.value = true
  errorMessage.value = ''
  backtestResult.value = null

  try {
    // 创建FormData对象
    const formData = new FormData()
    formData.append('file', selectedFile.value)

    // 调用后端API
    const response = await axios.post('http://localhost:5000/api/backtest', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })

    if (response.data.success) {
      backtestResult.value = response.data.data

      // 等待DOM更新后渲染图表
      await nextTick()
      renderChart()

      ElMessage.success('回测完成！')
    } else {
      errorMessage.value = response.data.error || '回测失败'
      ElMessage.error(errorMessage.value)
    }
  } catch (error) {
    console.error('回测错误:', error)
    errorMessage.value = error.response?.data?.error || '网络错误，请检查后端服务是否启动'
    ElMessage.error(errorMessage.value)
  } finally {
    loading.value = false
  }
}

/**
 * 渲染Chart.js图表
 */
const renderChart = () => {
  if (!chartCanvas.value || !backtestResult.value) return

  // 销毁旧图表
  if (chartInstance) {
    chartInstance.destroy()
  }

  // 动态导入Chart.js
  import('chart.js/auto').then((Chart) => {
    const ctx = chartCanvas.value.getContext('2d')

    chartInstance = new Chart.default(ctx, {
      type: 'line',
      data: {
        labels: backtestResult.value.dates,
        datasets: [
          {
            label: '资金曲线',
            data: backtestResult.value.capital_curve,
            borderColor: '#4a6cf7',
            backgroundColor: 'rgba(74, 108, 247, 0.1)',
            borderWidth: 2,
            fill: true,
            tension: 0.4,
            pointRadius: 0,
            pointHoverRadius: 5
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        aspectRatio: 2.5,
        plugins: {
          legend: {
            display: true,
            position: 'top',
            labels: {
              font: {
                size: 14
              }
            }
          },
          tooltip: {
            mode: 'index',
            intersect: false,
            callbacks: {
              label: function(context) {
                return '资金: ¥' + context.parsed.y.toLocaleString()
              }
            }
          }
        },
        scales: {
          x: {
            display: true,
            title: {
              display: true,
              text: '日期'
            },
            ticks: {
              maxTicksLimit: 10
            }
          },
          y: {
            display: true,
            title: {
              display: true,
              text: '资金 (¥)'
            },
            ticks: {
              callback: function(value) {
                return '¥' + value.toLocaleString()
              }
            }
          }
        },
        interaction: {
          mode: 'nearest',
          axis: 'x',
          intersect: false
        }
      }
    })
  })
}

onMounted(() => {
  // 组件挂载时的初始化操作
  console.log('股票量化回测系统已启动')
})
</script>

<style scoped>
.backtest-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  padding: 40px 20px;
}

.header {
  text-align: center;
  margin-bottom: 40px;
}

.header h1 {
  font-size: 48px;
  color: #2c3e50;
  margin-bottom: 10px;
  font-weight: 600;
}

.subtitle {
  font-size: 18px;
  color: #7f8c8d;
  margin: 0;
}

.main-card {
  max-width: 1200px;
  margin: 0 auto;
  border-radius: 16px;
}

.upload-section {
  padding: 20px;
}

.upload-demo {
  margin-bottom: 30px;
}

:deep(.el-upload-dragger) {
  padding: 60px 20px;
  border-radius: 12px;
  border: 2px dashed #4a6cf7;
  background: #fafbfc;
  transition: all 0.3s;
}

:deep(.el-upload-dragger:hover) {
  border-color: #2ecc71;
  background: #f0f9f4;
}

.el-icon--upload {
  font-size: 80px;
  color: #4a6cf7;
  margin-bottom: 20px;
}

.el-upload__text {
  font-size: 16px;
  color: #606266;
}

.el-upload__text em {
  color: #4a6cf7;
  font-style: normal;
}

.el-upload__tip {
  margin-top: 15px;
  font-size: 14px;
  color: #909399;
}

.strategy-section {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 30px;
  gap: 15px;
}

.strategy-label {
  font-size: 16px;
  font-weight: 500;
  color: #606266;
}

.strategy-select {
  width: 350px;
}

.backtest-button {
  width: 100%;
  height: 50px;
  font-size: 18px;
  font-weight: 600;
  border-radius: 10px;
  background: linear-gradient(135deg, #4a6cf7 0%, #3a5bd9 100%);
  border: none;
  transition: all 0.3s;
}

.backtest-button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(74, 108, 247, 0.4);
}

.backtest-button:disabled {
  background: #c0c4cc;
}

.result-section {
  margin-top: 40px;
  padding-top: 40px;
  border-top: 2px solid #e4e7ed;
}

.metrics-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 40px;
}

.metric-card {
  border-radius: 12px;
  border: 1px solid #e4e7ed;
  transition: all 0.3s;
}

.metric-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
}

.metric-content {
  text-align: center;
  padding: 20px;
}

.metric-label {
  display: block;
  font-size: 14px;
  color: #909399;
  margin-bottom: 10px;
}

.metric-value {
  display: block;
  font-size: 32px;
  font-weight: 700;
  color: #2c3e50;
}

.metric-value.positive {
  color: #2ecc71;
}

.metric-value.negative {
  color: #e74c3c;
}

.chart-section {
  background: #ffffff;
  padding: 30px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  margin-bottom: 30px;
}

.chart-section h3 {
  font-size: 20px;
  color: #2c3e50;
  margin: 0 0 20px 0;
  font-weight: 600;
}

.capital-info {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 12px;
}

:deep(.el-descriptions__label) {
  font-weight: 600;
}

.error-alert {
  margin-top: 20px;
  border-radius: 8px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header h1 {
    font-size: 32px;
  }

  .metrics-cards {
    grid-template-columns: 1fr;
  }

  .strategy-select {
    width: 100%;
  }

  .strategy-section {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>

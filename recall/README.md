# AI交易机器人

一个基于技术分析的智能交易机器人，支持多种交易策略和实时监控。

## 功能特点

- 🧠 **AI智能决策**: 集成DeepSeek AI，提供智能市场分析和交易建议
- 🤖 **多种交易策略**: 支持RSI+MACD、移动平均线交叉、布林带等传统策略
- 📊 **智能分析**: AI Agent分析市场数据，提供置信度和风险评估
- 📈 **实时监控**: Web界面实时显示交易状态、AI分析和性能统计
- ⚙️ **灵活配置**: 可自定义交易对、风险比例、技术指标参数
- 🔒 **安全可靠**: 支持API密钥加密存储，模拟交易模式
- 📱 **响应式设计**: 支持桌面和移动设备访问

## 安装说明

1. **克隆项目**
```bash
git clone <repository-url>
cd recall
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **配置API密钥**
   - 在币安官网申请API密钥
   - 在DeepSeek平台申请AI API密钥（可选）
   - 启动应用后在Web界面配置

4. **启动应用**
```bash
python app.py
```

5. **访问Web界面**
   - 打开浏览器访问: http://localhost:5000

## 使用说明

### 1. 配置设置
- **API Key**: 币安API密钥
- **API Secret**: 币安API密钥密码
- **交易对**: 选择要交易的币种对
- **交易策略**: 选择技术分析策略
- **风险比例**: 设置每次交易的风险比例(1-10%)
- **启用AI**: 开启AI智能决策功能
- **DeepSeek API Key**: DeepSeek AI API密钥（启用AI时必需）

### 2. AI智能决策

#### AI Agent功能
- **市场分析**: AI分析当前市场趋势和技术指标
- **智能决策**: 基于多维度数据给出买入/卖出/持有建议
- **置信度评估**: 提供决策的置信度评分(0-1)
- **风险评估**: 智能评估交易风险等级(1-5级)
- **仓位建议**: 根据市场情况建议仓位大小(0-100%)

#### 传统交易策略

##### RSI + MACD策略
- 买入信号: RSI < 30 且 MACD金叉
- 卖出信号: RSI > 70 且 MACD死叉

##### 移动平均线交叉策略
- 买入信号: 20日均线上穿50日均线
- 卖出信号: 20日均线下穿50日均线

##### 布林带策略
- 买入信号: 价格触及下轨
- 卖出信号: 价格触及上轨

### 3. 监控面板
- **总交易次数**: 累计交易次数
- **成功交易**: 盈利交易次数
- **胜率**: 成功交易比例
- **总盈亏**: 累计盈亏金额
- **AI分析**: 实时显示AI决策和置信度
- **关键信号**: 显示AI识别的关键市场信号

## 文件结构

```
recall/
├── app.py              # Flask Web应用
├── trading_bot.py      # 交易机器人核心逻辑
├── api_client.py       # 币安API客户端
├── deepseek_client.py  # DeepSeek AI客户端
├── test_ai_agent.py    # AI功能测试脚本
├── requirements.txt    # Python依赖
├── README.md          # 项目说明
├── templates/         # HTML模板
│   └── index.html
└── static/           # 静态资源
    ├── css/
    │   └── style.css
    └── js/
        └── app.js
```

## 注意事项

⚠️ **风险提示**:
- 本软件仅供学习和研究使用
- 数字货币交易存在高风险，可能导致资金损失
- 建议先在测试网络或小额资金上测试
- 使用前请充分了解相关风险

## 技术栈

- **后端**: Python, Flask
- **前端**: HTML5, CSS3, JavaScript, Bootstrap 5
- **AI集成**: DeepSeek API
- **技术分析**: NumPy (纯Python实现)
- **API**: Binance API, DeepSeek API

## 许可证

MIT License

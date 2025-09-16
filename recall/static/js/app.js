class TradingBotApp {
    constructor() {
        this.isRunning = false;
        this.statusInterval = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadConfig();
        this.startStatusUpdates();
    }

    bindEvents() {
        // 启动按钮
        document.getElementById('startBtn').addEventListener('click', () => {
            this.startBot();
        });

        // 停止按钮
        document.getElementById('stopBtn').addEventListener('click', () => {
            this.stopBot();
        });

        // 清空日志按钮
        document.getElementById('clearLogsBtn').addEventListener('click', () => {
            this.clearLogs();
        });

        // AI开关
        document.getElementById('useAI').addEventListener('change', (e) => {
            const aiConfig = document.getElementById('aiConfig');
            aiConfig.style.display = e.target.checked ? 'block' : 'none';
        });

        // 测试DeepSeek连接
        document.getElementById('testDeepSeek').addEventListener('click', () => {
            this.testDeepSeek();
        });
    }

    async loadConfig() {
        try {
            const response = await fetch('/api/config');
            const config = await response.json();
            
            if (config.api_key) document.getElementById('apiKey').value = config.api_key;
            if (config.api_secret) document.getElementById('apiSecret').value = config.api_secret;
            if (config.symbol) document.getElementById('symbol').value = config.symbol;
            if (config.strategy) document.getElementById('strategy').value = config.strategy;
            if (config.risk_per_trade) document.getElementById('riskPerTrade').value = config.risk_per_trade * 100;
            if (config.use_ai) {
                document.getElementById('useAI').checked = config.use_ai;
                document.getElementById('aiConfig').style.display = 'block';
            }
            if (config.deepseek_api_key) document.getElementById('deepseekApiKey').value = config.deepseek_api_key;
        } catch (error) {
            console.error('加载配置失败:', error);
        }
    }

    async saveConfig() {
        const config = {
            api_key: document.getElementById('apiKey').value,
            api_secret: document.getElementById('apiSecret').value,
            symbol: document.getElementById('symbol').value,
            strategy: document.getElementById('strategy').value,
            risk_per_trade: parseFloat(document.getElementById('riskPerTrade').value) / 100,
            use_ai: document.getElementById('useAI').checked,
            deepseek_api_key: document.getElementById('deepseekApiKey').value
        };

        try {
            await fetch('/api/config', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(config)
            });
        } catch (error) {
            console.error('保存配置失败:', error);
        }
    }

    async startBot() {
        const apiKey = document.getElementById('apiKey').value;
        const apiSecret = document.getElementById('apiSecret').value;

        if (!apiKey || !apiSecret) {
            alert('请输入API密钥');
            return;
        }

        try {
            await this.saveConfig();
            
            const response = await fetch('/api/start', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    api_key: apiKey,
                    api_secret: apiSecret,
                    symbol: document.getElementById('symbol').value,
                    strategy: document.getElementById('strategy').value,
                    risk_per_trade: parseFloat(document.getElementById('riskPerTrade').value) / 100
                })
            });

            const result = await response.json();

            if (response.ok) {
                this.isRunning = true;
                this.updateUI();
                this.addLog('机器人启动成功', 'info');
            } else {
                this.addLog(`启动失败: ${result.error}`, 'error');
            }
        } catch (error) {
            this.addLog(`启动错误: ${error.message}`, 'error');
        }
    }

    async stopBot() {
        try {
            const response = await fetch('/api/stop', {
                method: 'POST'
            });

            const result = await response.json();

            if (response.ok) {
                this.isRunning = false;
                this.updateUI();
                this.addLog('机器人已停止', 'info');
            } else {
                this.addLog(`停止失败: ${result.error}`, 'error');
            }
        } catch (error) {
            this.addLog(`停止错误: ${error.message}`, 'error');
        }
    }

    async updateStatus() {
        try {
            const response = await fetch('/api/status');
            const status = await response.json();

            if (status.running !== this.isRunning) {
                this.isRunning = status.running;
                this.updateUI();
            }

            // 更新性能数据
            if (status.performance) {
                document.getElementById('totalTrades').textContent = status.performance.total_trades || 0;
                document.getElementById('successfulTrades').textContent = status.performance.successful_trades || 0;
                document.getElementById('winRate').textContent = (status.performance.win_rate || 0).toFixed(1) + '%';
                document.getElementById('totalPnl').textContent = '$' + (status.performance.total_pnl || 0).toFixed(2);
            }

            // 更新日志
            if (status.logs && status.logs.length > 0) {
                this.updateLogs(status.logs);
            }

        } catch (error) {
            console.error('更新状态失败:', error);
        }
    }

    updateUI() {
        const startBtn = document.getElementById('startBtn');
        const stopBtn = document.getElementById('stopBtn');
        const statusDot = document.getElementById('statusDot');
        const statusText = document.getElementById('statusText');

        if (this.isRunning) {
            startBtn.disabled = true;
            stopBtn.disabled = false;
            statusDot.classList.add('running');
            statusText.textContent = '运行中';
        } else {
            startBtn.disabled = false;
            stopBtn.disabled = true;
            statusDot.classList.remove('running');
            statusText.textContent = '已停止';
        }
    }

    updateLogs(logs) {
        const container = document.getElementById('logsContainer');
        container.innerHTML = '';

        logs.forEach(log => {
            const logEntry = document.createElement('div');
            logEntry.className = `log-entry ${log.level.toLowerCase()}`;
            
            logEntry.innerHTML = `
                <span class="log-time">${log.timestamp}</span>
                <span class="log-message">${log.message}</span>
            `;
            
            container.appendChild(logEntry);
        });

        // 滚动到底部
        container.scrollTop = container.scrollHeight;
    }

    addLog(message, level = 'info') {
        const container = document.getElementById('logsContainer');
        const timestamp = new Date().toLocaleString();
        
        const logEntry = document.createElement('div');
        logEntry.className = `log-entry ${level}`;
        
        logEntry.innerHTML = `
            <span class="log-time">${timestamp}</span>
            <span class="log-message">${message}</span>
        `;
        
        container.appendChild(logEntry);
        container.scrollTop = container.scrollHeight;
    }

    clearLogs() {
        document.getElementById('logsContainer').innerHTML = '';
    }

    async testDeepSeek() {
        const apiKey = document.getElementById('deepseekApiKey').value;
        if (!apiKey) {
            this.showAlert('请输入DeepSeek API密钥', 'warning');
            return;
        }

        const testBtn = document.getElementById('testDeepSeek');
        const originalText = testBtn.innerHTML;
        testBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 测试中...';
        testBtn.disabled = true;

        try {
            const response = await fetch('/api/test-deepseek', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ api_key: apiKey })
            });

            const result = await response.json();

            if (response.ok) {
                this.showAlert('DeepSeek API连接成功！', 'success');
            } else {
                this.showAlert(`连接失败: ${result.error}`, 'danger');
            }
        } catch (error) {
            this.showAlert(`测试失败: ${error.message}`, 'danger');
        } finally {
            testBtn.innerHTML = originalText;
            testBtn.disabled = false;
        }
    }

    startStatusUpdates() {
        this.statusInterval = setInterval(() => {
            this.updateStatus();
        }, 2000); // 每2秒更新一次
    }

    stopStatusUpdates() {
        if (this.statusInterval) {
            clearInterval(this.statusInterval);
            this.statusInterval = null;
        }
    }
}

// 页面加载完成后初始化应用
document.addEventListener('DOMContentLoaded', () => {
    new TradingBotApp();
});

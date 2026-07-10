class HomePage {
    constructor() {
        this.logs = {};
        this.currentLogGroup = null;
        this.allCollapsed = false;
        this.activeLogTab = 'all';
        this.init();
    }

    init() {
        this.setupTabNavigation();
        this.setupScrollAnimations();
        this.setupQuickDemoInteractions();
        this.setupLogControls();
    }

    setupTabNavigation() {
        const tabBtns = document.querySelectorAll('.tab-nav-btn');
        const tabPanels = document.querySelectorAll('.tab-panel');

        tabBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                const tabId = btn.getAttribute('data-tab');

                tabBtns.forEach(b => b.classList.remove('active'));
                btn.classList.add('active');

                tabPanels.forEach(panel => {
                    panel.classList.remove('active');
                    if (panel.id === tabId) {
                        panel.classList.add('active');
                    }
                });
            });
        });
    }

    setupScrollAnimations() {
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                }
            });
        }, observerOptions);

        document.querySelectorAll('.flow-node, .arch-module, .scenario-card, .demo-card, .script-item').forEach(el => {
            el.style.opacity = '0';
            el.style.transform = 'translateY(20px)';
            el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
            observer.observe(el);
        });
    }

    setupQuickDemoInteractions() {
        const generateBtn = document.getElementById('demo-generate-btn');
        if (generateBtn) {
            generateBtn.addEventListener('click', () => {
                this.startNewLogGroup('AI脚本生成', '🤖');
                this.handleAIGenerate();
            });
        }

        const scriptExecuteBtns = document.querySelectorAll('.script-item .demo-btn-action:first-child');
        scriptExecuteBtns.forEach((btn, index) => {
            btn.addEventListener('click', () => {
                const scriptNames = ['登录功能测试', '订单创建流程', '支付功能测试'];
                const icons = ['✅', '📦', '💳'];
                this.startNewLogGroup(scriptNames[index], icons[index]);
                this.handleScriptExecute(index);
            });
        });

        const healingBtn = document.getElementById('start-healing-btn');
        if (healingBtn) {
            healingBtn.addEventListener('click', () => this.handleStartHealing());
        }

        const manualBtn = document.getElementById('manual-check-btn');
        if (manualBtn) {
            manualBtn.addEventListener('click', () => this.handleManualCheck());
        }
    }

    setupLogControls() {
        const clearBtn = document.getElementById('clear-logs-btn');
        if (clearBtn) {
            clearBtn.addEventListener('click', () => this.clearLogs());
        }

        const toggleBtn = document.getElementById('toggle-all-groups-btn');
        if (toggleBtn) {
            toggleBtn.addEventListener('click', () => this.toggleAllGroups());
        }
    }

    handleAIGenerate() {
        const btn = document.getElementById('demo-generate-btn');
        const logContainer = document.querySelector('.execution-log');
        
        if (!btn || !logContainer) return;

        btn.disabled = true;
        btn.textContent = '⏳ 正在生成脚本...';

        this.addLog('info', '开始AI脚本生成...');

        setTimeout(() => {
            this.addLog('info', '分析测试案例结构...');
        }, 500);

        setTimeout(() => {
            this.addLog('success', '测试步骤识别完成');
        }, 1200);

        setTimeout(() => {
            this.addLog('info', '生成自动化测试脚本...');
        }, 1800);

        setTimeout(() => {
            this.addLog('success', '✅ 脚本生成成功！脚本已关联案例');
            btn.disabled = false;
            btn.textContent = '✨ AI生成脚本';

            const warning = document.querySelector('.demo-warning');
            if (warning) {
                warning.innerHTML = '<span>✅</span><span>已关联脚本</span>';
                warning.style.background = 'rgba(16, 185, 129, 0.1)';
                warning.style.borderColor = '#10b981';
                warning.style.color = '#34d399';
            }
        }, 2500);
    }

    handleScriptExecute(index) {
        const logContainer = document.getElementById('execution-log');
        const failureActions = document.getElementById('failure-actions');
        if (!logContainer) return;

        if (failureActions) {
            failureActions.style.display = 'none';
        }

        const scriptNames = ['登录功能测试', '订单创建流程', '支付功能测试'];
        
        this.addLog('info', `开始执行: ${scriptNames[index]}`);
        
        setTimeout(() => {
            this.addLog('info', '初始化测试环境...');
        }, 400);

        setTimeout(() => {
            this.addLog('info', '正在执行测试步骤...');
        }, 800);

        setTimeout(() => {
            if (index === 0) {
                this.addLog('success', '✅ 测试执行成功！所有步骤通过');
            } else if (index === 1) {
                this.addLog('fail', '❌ 测试失败: 元素定位失败 (NoSuchElementException)');
                this.addLog('info', '💡 请选择后续处理方式');
                if (failureActions) {
                    failureActions.style.display = 'block';
                }
            } else {
                this.addLog('info', '📋 脚本执行中...');
            }
        }, 1200);
    }

    handleStartHealing() {
        const healingBtn = document.getElementById('start-healing-btn');
        const manualBtn = document.getElementById('manual-check-btn');
        const failureActions = document.getElementById('failure-actions');

        if (healingBtn) {
            healingBtn.disabled = true;
            healingBtn.textContent = '🔧 自愈中...';
        }
        if (manualBtn) {
            manualBtn.disabled = true;
        }

        this.addLog('info', '🤖 启动AI自愈机制...');
        this.addLog('info', '🔍 分析失败原因...');
        
        setTimeout(() => {
            this.addLog('info', '📊 检测到元素定位器失效');
        }, 600);

        setTimeout(() => {
            this.addLog('info', '🔧 重新定位页面元素...');
        }, 1400);

        setTimeout(() => {
            this.addLog('info', '✏️ 更新测试脚本...');
        }, 2200);

        setTimeout(() => {
            this.addLog('success', '✅ AI自愈完成！脚本已自动修复');
            this.addLog('info', '🔄 重新执行测试...');
            
            setTimeout(() => {
                this.addLog('success', '✅ 测试执行成功！所有步骤通过');
                if (failureActions) {
                    failureActions.style.display = 'none';
                }
                if (healingBtn) {
                    healingBtn.disabled = false;
                    healingBtn.textContent = '🔧 启动AI自愈';
                }
                if (manualBtn) {
                    manualBtn.disabled = false;
                }
            }, 1500);
        }, 3000);
    }

    handleManualCheck() {
        this.addLog('info', '🔍 进入手动排查模式');
        this.addLog('info', '💡 建议排查步骤:');
        this.addLog('info', '   1. 检查页面元素是否存在');
        this.addLog('info', '   2. 验证元素定位器是否正确');
        this.addLog('info', '   3. 检查页面加载状态');
        this.addLog('info', '   4. 确认元素属性未发生变化');
        
        const failureActions = document.getElementById('failure-actions');
        if (failureActions) {
            setTimeout(() => {
                failureActions.style.display = 'none';
            }, 500);
        }
    }

    startNewLogGroup(groupName, icon) {
        const groupId = 'group_' + Date.now();
        this.currentLogGroup = groupId;
        
        this.logs[groupId] = {
            id: groupId,
            name: groupName,
            icon: icon,
            startTime: new Date(),
            items: []
        };

        this.addLogTab(groupId, groupName);
        this.renderLogs();
    }

    addLogTab(groupId, groupName) {
        const logTabs = document.getElementById('log-tabs');
        if (!logTabs) return;

        const existingTab = logTabs.querySelector(`[data-log-group="${groupId}"]`);
        if (existingTab) return;

        const tabBtn = document.createElement('button');
        tabBtn.className = 'log-tab-btn';
        tabBtn.setAttribute('data-log-group', groupId);
        tabBtn.textContent = groupName;
        tabBtn.addEventListener('click', () => this.switchLogTab(groupId));
        
        logTabs.appendChild(tabBtn);
    }

    switchLogTab(groupId) {
        this.activeLogTab = groupId;
        
        const logTabs = document.getElementById('log-tabs');
        if (logTabs) {
            logTabs.querySelectorAll('.log-tab-btn').forEach(btn => {
                btn.classList.remove('active');
                if (btn.getAttribute('data-log-group') === groupId) {
                    btn.classList.add('active');
                }
            });
        }
        
        this.renderLogs();
        
        const failureActions = document.getElementById('failure-actions');
        if (failureActions) {
            if (groupId === 'all') {
                failureActions.style.display = 'none';
            } else {
                const group = this.logs[groupId];
                if (group && group.name === '订单创建流程') {
                    const hasFailLog = group.items.some(item => item.type === 'fail');
                    if (hasFailLog) {
                        failureActions.style.display = 'block';
                    } else {
                        failureActions.style.display = 'none';
                    }
                } else {
                    failureActions.style.display = 'none';
                }
            }
        }
    }

    addLog(type, message) {
        if (!this.currentLogGroup) {
            this.startNewLogGroup('默认日志', '📝');
        }

        const time = new Date().toLocaleTimeString('zh-CN', { 
            hour: '2-digit', 
            minute: '2-digit', 
            second: '2-digit' 
        });

        this.logs[this.currentLogGroup].items.push({
            type: type,
            message: message,
            time: time
        });

        this.renderLogs();
    }

    renderLogs() {
        const logContainer = document.getElementById('execution-log');
        if (!logContainer) return;

        const groupsToRender = this.activeLogTab === 'all' 
            ? Object.values(this.logs) 
            : [this.logs[this.activeLogTab]].filter(Boolean);

        if (groupsToRender.length === 0) {
            logContainer.innerHTML = '<div class="log-item-empty">暂无执行日志</div>';
            return;
        }

        let html = '';
        groupsToRender.forEach(group => {
            const groupTime = group.startTime.toLocaleTimeString('zh-CN', { 
                hour: '2-digit', 
                minute: '2-digit' 
            });
            
            html += `
                <div class="log-group" data-group-id="${group.id}">
                    <div class="log-group-header" onclick="homePage.toggleGroup('${group.id}')">
                        <div class="log-group-title">
                            <span class="log-group-icon">${group.icon}</span>
                            <span class="log-group-name">${group.name}</span>
                        </div>
                        <div style="display: flex; align-items: center; gap: 12px;">
                            <span class="log-group-time">${groupTime}</span>
                            <span class="log-group-toggle">▼</span>
                        </div>
                    </div>
                    <div class="log-group-content">
                        ${group.items.map(item => this.renderLogItem(item)).join('')}
                    </div>
                </div>
            `;
        });

        logContainer.innerHTML = html;
        
        requestAnimationFrame(() => {
            logContainer.scrollTop = logContainer.scrollHeight;
        });
    }

    renderLogItem(item) {
        const colorMap = {
            success: '#34d399',
            fail: '#f87171',
            info: '#94a3b8'
        };
        
        return `
            <div class="log-item log-item-${item.type}" style="
                padding: 8px 16px;
                font-size: 12px;
                border-bottom: 1px solid #334155;
                color: ${colorMap[item.type] || '#94a3b8'};
            ">
                <span style="color: #64748b; margin-right: 8px; font-family: 'Courier New', monospace;">[${item.time}]</span>
                ${item.message}
            </div>
        `;
    }

    toggleGroup(groupId) {
        const groupEl = document.querySelector(`[data-group-id="${groupId}"]`);
        if (groupEl) {
            groupEl.classList.toggle('collapsed');
        }
    }

    toggleAllGroups() {
        this.allCollapsed = !this.allCollapsed;
        const groups = document.querySelectorAll('.log-group');
        groups.forEach(group => {
            if (this.allCollapsed) {
                group.classList.add('collapsed');
            } else {
                group.classList.remove('collapsed');
            }
        });
    }

    clearLogs() {
        this.logs = {};
        this.currentLogGroup = null;
        this.activeLogTab = 'all';

        const logTabs = document.getElementById('log-tabs');
        if (logTabs) {
            logTabs.innerHTML = '<button class="log-tab-btn active" data-log-group="all">全部</button>';
        }

        const logContainer = document.getElementById('execution-log');
        if (logContainer) {
            logContainer.innerHTML = '<div class="log-item-empty">暂无执行日志</div>';
        }
    }
}

let homePage;
document.addEventListener('DOMContentLoaded', () => {
    homePage = new HomePage();
});
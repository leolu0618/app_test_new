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
            this.addLog('info', '初始化测试环境
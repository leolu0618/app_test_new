class App {
    constructor() {
        this.testCases = [];
        this.currentGeneratedScript = null;
        this.currentKeywordDrivenScript = null;
        this.currentExplorationLog = [];
        this.selectedCases = new Set();
        this.latestReport = null;
        this.init();
    }

    init() {
        this.loadFromLocalStorage();
        this.setupTabNavigation();
        this.setupEventListeners();
        this.renderCasesList();
        this.renderExecuteCasesList();
    }

    setupTabNavigation() {
        const tabs = document.querySelectorAll('.tab-btn');
        tabs.forEach(tab => {
            tab.addEventListener('click', () => {
                tabs.forEach(t => t.classList.remove('active'));
                tab.classList.add('active');
                
                const tabId = tab.getAttribute('data-tab');
                document.querySelectorAll('.tab-content').forEach(content => {
                    content.classList.remove('active');
                });
                document.getElementById(tabId).classList.add('active');
            });
        });
    }

    setupEventListeners() {
        document.getElementById('generate-btn').addEventListener('click', () => this.generateScript());
        document.getElementById('save-case-btn').addEventListener('click', () => this.showSaveCaseModal());
        document.getElementById('add-case-btn').addEventListener('click', () => this.showAddCaseModal());
        document.getElementById('run-selected-btn').addEventListener('click', () => this.runSelectedTests());
        document.querySelector('.close-btn').addEventListener('click', () => this.closeModal());
        document.getElementById('modal').addEventListener('click', (e) => {
            if (e.target.id === 'modal') this.closeModal();
        });
    }

    async generateScript() {
        const input = document.getElementById('natural-language-input').value;
        if (!input.trim()) {
            alert('请输入自然语言指令');
            return;
        }

        const btn = document.getElementById('generate-btn');
        btn.disabled = true;
        btn.textContent = '🧠 AI思考中...';

        document.getElementById('exploration-panel').style.display = 'block';
        document.getElementById('exploration-log').innerHTML = '';
        this.currentExplorationLog = [];

        await this.simulateAIProcessing(input);

        btn.disabled = false;
        btn.textContent = '🤖 生成测试脚本';
    }

    async simulateAIProcessing(input) {
        await this.addExplorationLog('ai', '🤖 [AI生成] 开始分析自然语言指令...');
        await this.delay(800);

        await this.addExplorationLog('ai', '🤖 [AI解析] 识别到测试场景：普惠金融"普惠信贷"APP操作流程');
        await this.delay(600);

        await this.addExplorationLog('ai', '🤖 [AI解析] 提取操作步骤：导航、登录、数据输入、验证');
        await this.delay(600);

        await this.addExplorationLog('info', '🔍 开始元素定位探索...');
        await this.delay(500);

        await this.addExplorationLog('failed', '❌ 尝试定位：By.id("login-btn") - 元素未找到');
        await this.delay(400);

        await this.addExplorationLog('ai', '🤖 [AI优化] 尝试备用定位策略...');
        await this.delay(500);

        await this.addExplorationLog('failed', '❌ 尝试定位：By.css(".login-button") - 元素未找到');
        await this.delay(400);

        await this.addExplorationLog('ai', '🤖 [AI探索] 尝试XPath文本包含定位方式...');
        await this.delay(500);

        await this.addExplorationLog('success', '✅ 尝试定位：By.xpath("//button[contains(text(), \'登录\')]") - 成功找到元素');
        await this.delay(600);

        await this.addExplorationLog('ai', '🤖 [AI生成] 正在构建关键字驱动框架...');
        await this.delay(800);

        await this.addExplorationLog('ai', '🤖 [AI生成] 正在生成Playwright测试脚本...');
        await this.delay(1000);

        const script = this.generatePlaywrightScript(input);
        const keywordDrivenScript = this.generateKeywordDrivenScript(input);
        
        document.getElementById('generated-script').textContent = script;
        this.currentGeneratedScript = script;
        
        document.getElementById('keyword-driven-script').innerHTML = this.renderKeywordTable(keywordDrivenScript);
        this.currentKeywordDrivenScript = keywordDrivenScript;
        document.getElementById('keyword-driven-panel').style.display = 'block';
        
        document.getElementById('save-case-btn').style.display = 'inline-block';

        await this.addExplorationLog('success', '🎉 [AI完成] 测试脚本生成完成！包含Playwright脚本和关键字驱动脚本');
    }

    generatePlaywrightScript(input) {
        return `const { test, expect } = require('@playwright/test');
const testData = require('./test-data.json');

test.describe('普惠金融"普惠信贷"普惠业务测试 - AI生成', () => {
  test.describe.configure({ mode: 'serial' });

  test.beforeEach(async ({ page }) => {
    await page.goto(testData.baseUrl);
    await page.waitForLoadState('networkidle');
  });

  test('用户登录流程测试', async ({ page }) => {
    await test.step('步骤1: 验证页面加载成功', async () => {
      await expect(page).toHaveTitle(/普惠信贷/);
      await page.screenshot({ path: 'screenshots/01-page-loaded.png' });
    });

    await test.step('步骤2: 点击登录按钮', async () => {
      await page.click('//button[contains(text(), "登录")]');
      await page.waitForTimeout(1000);
      await page.screenshot({ path: 'screenshots/02-login-clicked.png' });
    });

    await test.step('步骤3: 输入用户名', async () => {
      await page.fill('input[name="username"]', testData.username);
      await page.screenshot({ path: 'screenshots/03-username-entered.png' });
    });

    await test.step('步骤4: 输入密码', async () => {
      await page.fill('input[name="password"]', testData.password);
      await page.screenshot({ path: 'screenshots/04-password-entered.png' });
    });

    await test.step('步骤5: 点击确认登录', async () => {
      await page.click('//button[contains(text(), "确认登录")]');
      await page.waitForLoadState('networkidle');
      await page.screenshot({ path: 'screenshots/05-login-submitted.png' });
    });

    await test.step('步骤6: 验证登录成功', async () => {
      await expect(page.locator('.user-info')).toBeVisible();
      await expect(page.locator('.welcome-message')).toContainText(testData.welcomeText);
      await page.screenshot({ path: 'screenshots/06-login-success.png' });
    });
  });

  test('贷款申请流程测试', async ({ page }) => {
    await test.step('前置条件: 确保已登录', async () => {
      await page.click('//button[contains(text(), "登录")]');
      await page.fill('input[name="username"]', testData.username);
      await page.fill('input[name="password"]', testData.password);
      await page.click('//button[contains(text(), "确认登录")]');
      await page.waitForLoadState('networkidle');
    });

    await test.step('步骤1: 进入贷款申请页面', async () => {
      await page.click('//a[contains(text(), "我要贷款")]');
      await page.waitForTimeout(2000);
      await page.screenshot({ path: 'screenshots/loan-01-page.png' });
    });

    await test.step('步骤2: 填写申请信息', async () => {
      await page.fill('input[name="loanAmount"]', testData.loanAmount);
      await page.selectOption('select[name="loanTerm"]', testData.loanTerm);
      await page.selectOption('select[name="loanPurpose"]', testData.loanPurpose);
      await page.screenshot({ path: 'screenshots/loan-02-form-filled.png' });
    });

    await test.step('步骤3: 提交申请', async () => {
      await page.click('//button[contains(text(), "提交申请")]');
      await page.waitForLoadState('networkidle');
      await page.screenshot({ path: 'screenshots/loan-03-submitted.png' });
    });

    await test.step('步骤4: 验证申请成功', async () => {
      await expect(page.locator('.success-message')).toContainText('申请已提交');
      await expect(page.locator('.application-number')).toBeVisible();
      await page.screenshot({ path: 'screenshots/loan-04-success.png' });
    });
  });
});`;
    }

    generateKeywordDrivenScript(input) {
        return {
            title: "关键字驱动测试脚本 - AI生成",
            description: "普惠金融\"普惠信贷\"普惠业务测试",
            testData: {
                baseUrl: "https://m.ccb.com/huidongni",
                username: "test_user_001",
                password: "Test@123456",
                welcomeText: "欢迎回来",
                loanAmount: "500000",
                loanTerm: "12",
                loanPurpose: "经营周转"
            },
            testSteps: [
                {
                    用例ID: "001",
                    关键字: "打开浏览器",
                    参数: "Chrome",
                    定位方式: "",
                    测试数据: "",
                    备注: "打开浏览器"
                },
                {
                    用例ID: "002",
                    关键字: "打开应用",
                    参数: "{{baseUrl}}",
                    定位方式: "",
                    测试数据: "",
                    备注: "打开普惠金融普惠信贷APP首页"
                },
                {
                    用例ID: "003",
                    关键字: "验证标题",
                    参数: "普惠信贷",
                    定位方式: "",
                    测试数据: "",
                    备注: "验证页面标题正确"
                },
                {
                    用例ID: "004",
                    关键字: "点击元素",
                    参数: "//button[contains(text(), '登录')]",
                    定位方式: "xpath",
                    测试数据: "",
                    备注: "点击登录按钮"
                },
                {
                    用例ID: "005",
                    关键字: "等待时间",
                    参数: "1000",
                    定位方式: "",
                    测试数据: "",
                    备注: "等待页面加载"
                },
                {
                    用例ID: "006",
                    关键字: "输入文本",
                    参数: "input[name='username']",
                    定位方式: "css",
                    测试数据: "{{username}}",
                    备注: "输入用户名"
                },
                {
                    用例ID: "007",
                    关键字: "输入文本",
                    参数: "input[name='password']",
                    定位方式: "css",
                    测试数据: "{{password}}",
                    备注: "输入密码"
                },
                {
                    用例ID: "008",
                    关键字: "点击元素",
                    参数: "//button[contains(text(), '确认登录')]",
                    定位方式: "xpath",
                    测试数据: "",
                    备注: "点击确认登录"
                },
                {
                    用例ID: "009",
                    关键字: "等待网络",
                    参数: "",
                    定位方式: "",
                    测试数据: "",
                    备注: "等待网络请求完成"
                },
                {
                    用例ID: "010",
                    关键字: "验证可见",
                    参数: ".user-info",
                    定位方式: "css",
                    测试数据: "",
                    备注: "验证用户信息区域可见"
                },
                {
                    用例ID: "011",
                    关键字: "验证文本",
                    参数: ".welcome-message",
                    定位方式: "css",
                    测试数据: "{{welcomeText}}",
                    备注: "验证欢迎文本正确"
                },
                {
                    用例ID: "012",
                    关键字: "点击元素",
                    参数: "//a[contains(text(), '我要贷款')]",
                    定位方式: "xpath",
                    测试数据: "",
                    备注: "进入贷款申请页面"
                },
                {
                    用例ID: "013",
                    关键字: "输入文本",
                    参数: "input[name='loanAmount']",
                    定位方式: "css",
                    测试数据: "{{loanAmount}}",
                    备注: "输入贷款金额"
                },
                {
                    用例ID: "014",
                    关键字: "选择选项",
                    参数: "select[name='loanTerm']",
                    定位方式: "css",
                    测试数据: "{{loanTerm}}",
                    备注: "选择贷款期限"
                },
                {
                    用例ID: "015",
                    关键字: "选择选项",
                    参数: "select[name='loanPurpose']",
                    定位方式: "css",
                    测试数据: "{{loanPurpose}}",
                    备注: "选择贷款用途"
                },
                {
                    用例ID: "016",
                    关键字: "点击元素",
                    参数: "//button[contains(text(), '提交申请')]",
                    定位方式: "xpath",
                    测试数据: "",
                    备注: "提交贷款申请"
                },
                {
                    用例ID: "017",
                    关键字: "等待网络",
                    参数: "",
                    定位方式: "",
                    测试数据: "",
                    备注: "等待提交完成"
                },
                {
                    用例ID: "018",
                    关键字: "验证文本",
                    参数: ".success-message",
                    定位方式: "css",
                    测试数据: "申请已提交",
                    备注: "验证申请提交成功"
                },
                {
                    用例ID: "019",
                    关键字: "验证可见",
                    参数: ".application-number",
                    定位方式: "css",
                    测试数据: "",
                    备注: "验证申请单号显示"
                },
                {
                    用例ID: "020",
                    关键字: "关闭浏览器",
                    参数: "",
                    定位方式: "",
                    测试数据: "",
                    备注: "关闭浏览器"
                }
            ]
        };
    }

    renderKeywordTable(data) {
        if (!data) return '';
        
        let tableData = data;
        
        if (typeof data === 'string') {
            tableData = this.generateKeywordDrivenScript('');
        }

        if (!tableData.testSteps) return '';

        let html = `
            <div class="keyword-table-header">
                <div class="keyword-table-title">
                    <span>📋</span> ${tableData.title || '关键字驱动测试脚本'}
                </div>
                <div class="keyword-table-desc">${tableData.description || '普惠金融"普惠信贷"测试脚本'}</div>
            </div>
            <table class="keyword-table">
                <thead>
                    <tr>
                        <th class="col-id">用例ID</th>
                        <th class="col-keyword">关键字</th>
                        <th class="col-param">参数</th>
                        <th class="col-param">定位方式</th>
                        <th class="col-param">测试数据</th>
                        <th class="col-remark">备注</th>
                    </tr>
                </thead>
                <tbody>
        `;

        tableData.testSteps.forEach((step) => {
            const formatParam = (param) => {
                if (!param) return '-';
                if (param.startsWith('{{') && param.endsWith('}}')) {
                    return `<span class="param-value">${param}</span>`;
                }
                if (param.startsWith('http')) {
                    return `<a href="${param}" target="_blank" class="param-value">${param}</a>`;
                }
                return `<span class="param-value">${param}</span>`;
            };

            html += `
                <tr>
                    <td class="col-id">${step.用例ID}</td>
                    <td class="col-keyword">${step.关键字}</td>
                    <td class="col-param">${formatParam(step.参数)}</td>
                    <td class="col-param">${formatParam(step.定位方式)}</td>
                    <td class="col-param">${formatParam(step.测试数据)}</td>
                    <td class="col-remark">${step.备注 || ''}</td>
                </tr>
            `;
        });

        html += `
                </tbody>
            </table>
        `;

        return html;
    }

    async addExplorationLog(type, message) {
        this.currentExplorationLog.push({ type, message, timestamp: new Date() });
        const logDiv = document.getElementById('exploration-log');
        const item = document.createElement('div');
        item.className = `exploration-item ${type}`;
        item.textContent = `[${new Date().toLocaleTimeString()}] ${message}`;
        logDiv.appendChild(item);
        logDiv.scrollTop = logDiv.scrollHeight;
        await this.delay(100);
    }

    delay(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }

    showSaveCaseModal() {
        const modalBody = document.getElementById('modal-body');
        modalBody.innerHTML = `
            <h3 style="margin-bottom: 20px;">💾 保存为测试用例</h3>
            <div class="form-group">
                <label>用例名称</label>
                <input type="text" id="case-name" placeholder="例如：用户登录测试">
            </div>
            <div class="form-group">
                <label>测试目标</label>
                <textarea id="case-goal" placeholder="描述测试的目标和范围"></textarea>
            </div>
            <div class="form-group">
                <label>预期结果</label>
                <textarea id="case-expected" placeholder="描述预期的测试结果"></textarea>
            </div>
            <button id="confirm-save-btn" class="primary-btn" style="width: 100%;">💾 保存用例</button>
        `;
        document.getElementById('modal').style.display = 'block';
        document.getElementById('confirm-save-btn').addEventListener('click', () => this.saveCase());
    }

    showAddCaseModal() {
        const modalBody = document.getElementById('modal-body');
        modalBody.innerHTML = `
            <h3 style="margin-bottom: 20px;">➕ 新建测试用例</h3>
            <div class="form-group">
                <label>用例名称</label>
                <input type="text" id="case-name" placeholder="例如：用户登录测试">
            </div>
            <div class="form-group">
                <label>测试目标</label>
                <textarea id="case-goal" placeholder="描述测试的目标和范围"></textarea>
            </div>
            <div class="form-group">
                <label>测试步骤</label>
                <textarea id="case-steps" placeholder="描述详细的测试步骤"></textarea>
            </div>
            <div class="form-group">
                <label>预期结果</label>
                <textarea id="case-expected" placeholder="描述预期的测试结果"></textarea>
            </div>
            <div class="form-group">
                <label>Playwright脚本</label>
                <textarea id="case-script" placeholder="粘贴Playwright测试脚本"></textarea>
            </div>
            <div class="form-group">
                <label>关键字驱动脚本</label>
                <textarea id="case-keyword-driven" placeholder="粘贴关键字驱动脚本"></textarea>
            </div>
            <button id="confirm-add-btn" class="primary-btn" style="width: 100%;">➕ 创建用例</button>
        `;
        document.getElementById('modal').style.display = 'block';
        document.getElementById('confirm-add-btn').addEventListener('click', () => this.addCase());
    }

    saveCase() {
        const name = document.getElementById('case-name').value;
        const goal = document.getElementById('case-goal').value;
        const expected = document.getElementById('case-expected').value;

        if (!name) {
            alert('请输入用例名称');
            return;
        }

        const testCase = {
            id: Date.now().toString(),
            name,
            goal,
            expected,
            script: this.currentGeneratedScript,
            keywordDrivenScript: this.currentKeywordDrivenScript,
            explorationLog: [...this.currentExplorationLog],
            createdAt: new Date().toISOString(),
            status: 'not-executed',
            executionHistory: []
        };

        this.testCases.push(testCase);
        this.saveToLocalStorage();
        this.renderCasesList();
        this.renderExecuteCasesList();
        this.closeModal();
        alert('✅ 测试用例保存成功！');
    }

    addCase() {
        const name = document.getElementById('case-name').value;
        const goal = document.getElementById('case-goal').value;
        const steps = document.getElementById('case-steps').value;
        const expected = document.getElementById('case-expected').value;
        const script = document.getElementById('case-script').value;
        const dataDriven = document.getElementById('case-keyword-driven').value;

        if (!name) {
            alert('请输入用例名称');
            return;
        }

        const testCase = {
            id: Date.now().toString(),
            name,
            goal,
            steps,
            expected,
            script: script || this.generatePlaywrightScript(name),
            keywordDrivenScript: dataDriven || this.generateKeywordDrivenScript(name),
            explorationLog: [],
            createdAt: new Date().toISOString(),
            status: 'not-executed',
            executionHistory: []
        };

        this.testCases.push(testCase);
        this.saveToLocalStorage();
        this.renderCasesList();
        this.renderExecuteCasesList();
        this.closeModal();
        alert('✅ 测试用例创建成功！');
    }

    closeModal() {
        document.getElementById('modal').style.display = 'none';
    }

    renderCasesList() {
        const listDiv = document.getElementById('cases-list');
        if (this.testCases.length === 0) {
            listDiv.innerHTML = '<p style="text-align: center; color: #64748b; padding: 40px;">暂无测试用例，请先通过AI生成或手动创建</p>';
            return;
        }

        listDiv.innerHTML = this.testCases.map(testCase => `
            <div class="case-item">
                <div class="case-info">
                    <h3>${testCase.name}</h3>
                    <p style="margin-top: 4px;">创建时间：${new Date(testCase.createdAt).toLocaleString()}</p>
                    <p style="margin-top: 4px;">
                        <span class="status-badge status-${testCase.status}">
                            ${this.getStatusIcon(testCase.status)} ${this.getStatusText(testCase.status)}
                        </span>
                    </p>
                </div>
                <div class="case-actions">
                    <button class="secondary-btn small" onclick="app.viewCase('${testCase.id}')">查看</button>
                    <button class="secondary-btn small" onclick="app.deleteCase('${testCase.id}')">删除</button>
                </div>
            </div>
        `).join('');
    }

    getStatusIcon(status) {
        const icons = {
            'not-executed': '⏸',
            'running': '🔄',
            'passed': '✅',
            'failed': '❌',
            'healing': '🔧',
            'healed': '✨',
            'heal-failed': '⚠️'
        };
        return icons[status] || '⏸';
    }

    getStatusText(status) {
        const statusMap = {
            'not-executed': '未执行',
            'running': '执行中',
            'passed': '通过',
            'failed': '失败',
            'healing': '自愈中',
            'healed': '已自愈',
            'heal-failed': '自愈失败'
        };
        return statusMap[status] || status;
    }

    viewCase(id) {
        const testCase = this.testCases.find(c => c.id === id);
        if (!testCase) return;

        const detailDiv = document.getElementById('case-detail');
        detailDiv.innerHTML = `
            <div style="margin-bottom: 16px;">
                <strong>用例名称：</strong>${testCase.name}
            </div>
            <div style="margin-bottom: 16px;">
                <strong>测试目标：</strong>${testCase.goal || '未设置'}
            </div>
            <div style="margin-bottom: 16px;">
                <strong>预期结果：</strong>${testCase.expected || '未设置'}
            </div>
            <div style="margin-bottom: 16px;">
                <strong>创建时间：</strong>${new Date(testCase.createdAt).toLocaleString()}
            </div>
            <div style="margin-bottom: 16px;">
                <strong>当前状态：</strong>
                <span class="status-badge status-${testCase.status}">
                    ${this.getStatusIcon(testCase.status)} ${this.getStatusText(testCase.status)}
                </span>
            </div>
            
            <div style="margin-top: 24px;">
                <h4 style="color: #1e3c72; margin-bottom: 12px; display: flex; align-items: center; gap: 8px;">
                    <span>📜</span> Playwright测试脚本
                    <span class="ai-badge" style="font-size: 10px;">🤖 AI生成</span>
                </h4>
                <pre class="code-block" style="font-size: 11px; max-height: 300px; overflow-y: auto;">${testCase.script}</pre>
            </div>
            
            <div style="margin-top: 24px;">
                <h4 style="color: #1e3c72; margin-bottom: 12px; display: flex; align-items: center; gap: 8px;">
                    <span>🧾</span> 关键字驱动脚本
                    <span class="ai-badge" style="font-size: 10px;">🧠 智能架构</span>
                </h4>
                <div class="keyword-table-container">
                    ${testCase.keywordDrivenScript ? this.renderKeywordTable(testCase.keywordDrivenScript) : '暂无关键字驱动脚本'}
                </div>
            </div>
        `;
        document.getElementById('case-detail-panel').style.display = 'block';
    }

    deleteCase(id) {
        if (confirm('确定要删除这个测试用例吗？')) {
            this.testCases = this.testCases.filter(c => c.id !== id);
            this.saveToLocalStorage();
            this.renderCasesList();
            this.renderExecuteCasesList();
            document.getElementById('case-detail-panel').style.display = 'none';
        }
    }

    renderExecuteCasesList() {
        const listDiv = document.getElementById('execute-cases-list');
        if (this.testCases.length === 0) {
            listDiv.innerHTML = '<p style="text-align: center; color: #64748b; padding: 40px;">暂无可用的测试用例</p>';
            return;
        }

        listDiv.innerHTML = this.testCases.map(testCase => `
            <div class="execute-item">
                <input type="checkbox" id="case-${testCase.id}" onchange="app.toggleCaseSelection('${testCase.id}')">
                <label for="case-${testCase.id}" style="flex: 1;">
                    <strong>${testCase.name}</strong>
                    <br>
                    <span style="display: inline-flex; align-items: center; gap: 8px; margin-top: 4px;">
                        <span class="status-badge status-${testCase.status}" style="font-size: 11px;">
                            ${this.getStatusIcon(testCase.status)} ${this.getStatusText(testCase.status)}
                        </span>
                    </span>
                </label>
            </div>
        `).join('');
    }

    toggleCaseSelection(id) {
        if (this.selectedCases.has(id)) {
            this.selectedCases.delete(id);
        } else {
            this.selectedCases.add(id);
        }
    }

    async runSelectedTests() {
        if (this.selectedCases.size === 0) {
            alert('请至少选择一个测试用例');
            return;
        }

        document.getElementById('execution-panel').style.display = 'block';
        document.getElementById('execution-log').innerHTML = '';

        const btn = document.getElementById('run-selected-btn');
        btn.disabled = true;

        const results = {
            total: this.selectedCases.size,
            passed: 0,
            failed: 0,
            healed: 0,
            healFailed: 0,
            details: [],
            aiAssessment: this.generateAIAssessment()
        };

        for (const caseId of this.selectedCases) {
            const testCase = this.testCases.find(c => c.id === caseId);
            if (!testCase) continue;

            const result = await this.executeTestCase(testCase);
            results.details.push(result);
            
            if (result.status === 'passed') results.passed++;
            else if (result.status === 'healed') {
                results.healed++;
                results.passed++;
            }
            else if (result.status === 'heal-failed') {
                results.healFailed++;
                results.failed++;
            }
            else results.failed++;
        }

        this.latestReport = results;
        this.renderReport(results);
        btn.disabled = false;

        document.querySelector('[data-tab="test-report"]').click();
    }

    async executeTestCase(testCase) {
        testCase.status = 'running';
        this.renderCasesList();
        this.renderExecuteCasesList();
        this.saveToLocalStorage();

        await this.addExecutionLog('info', `🚀 开始执行：${testCase.name}`);
        await this.delay(500);

        await this.addExecutionLog('ai', `🤖 [AI初始化] 加载测试数据和关键字驱动框架...`);
        await this.delay(600);

        const shouldFail = Math.random() < 0.25;
        const shouldHeal = shouldFail && Math.random() < 0.7;

        let status = 'passed';
        let healAttempted = false;

        for (let i = 1; i <= 6; i++) {
            await this.addExecutionLog('pass', `  ✓ 步骤${i}执行完成`);
            await this.delay(300);

            if (shouldFail && i === 4 && !healAttempted) {
                await this.addExecutionLog('fail', `❌ 步骤${i}失败 - 元素定位异常`);
                await this.delay(500);

                await this.addExecutionLog('ai', `🤖 [AI诊断] 检测到失败，正在分析根因...`);
                await this.delay(800);

                await this.addExecutionLog('ai', `🤖 [AI分析] 失败节点：步骤${i}，原因：元素定位器失效`);
                await this.delay(600);

                await this.addExecutionLog('ai', `🤖 [AI决策] 触发自愈机制，重新生成定位策略...`);
                await this.delay(700);

                testCase.status = 'healing';
                this.renderCasesList();
                this.renderExecuteCasesList();
                this.saveToLocalStorage();

                await this.addExecutionLog('ai', `🤖 [AI修复] 正在尝试新的元素定位方式...`);
                await this.delay(1000);

                healAttempted = true;

                if (shouldHeal) {
                    await this.addExecutionLog('heal', `✨ [AI自愈] 成功！采用新的XPath定位策略`);
                    await this.delay(600);
                    status = 'healed';
                    await this.addExecutionLog('ai', `🤖 [AI优化] 已更新关键字驱动框架中的定位配置`);
                    await this.delay(500);
                } else {
                    await this.addExecutionLog('fail', `❌ [AI自愈] 失败！多次尝试后仍无法定位元素`);
                    await this.delay(600);
                    await this.addExecutionLog('warning', `⚠️ [AI建议] 可能存在功能BUG或测试数据问题，建议人工介入评估`);
                    status = 'heal-failed';
                    break;
                }
            }
        }

        await this.addExecutionLog(status === 'heal-failed' ? 'fail' : 'pass', 
            `测试${status === 'passed' ? '通过' : status === 'healed' ? '通过（已自愈）' : '失败'}：${testCase.name}`);
        
        testCase.status = status;
        testCase.executionHistory = testCase.executionHistory || [];
        testCase.executionHistory.push({
            timestamp: new Date().toISOString(),
            status,
            healed: status === 'healed'
        });
        
        this.saveToLocalStorage();
        this.renderCasesList();
        this.renderExecuteCasesList();

        return {
            caseId: testCase.id,
            name: testCase.name,
            status,
            timestamp: new Date().toISOString(),
            screenshot: `screenshot-${testCase.id}.png`
        };
    }

    async addExecutionLog(type, message) {
        const logDiv = document.getElementById('execution-log');
        const item = document.createElement('div');
        item.className = `log-item ${type}`;
        item.textContent = `[${new Date().toLocaleTimeString()}] ${message}`;
        logDiv.appendChild(item);
        logDiv.scrollTop = logDiv.scrollHeight;
        await this.delay(100);
    }

    generateAIAssessment() {
        return {
            qualityScore: Math.floor(Math.random() * 20) + 80,
            efficiencyGain: Math.floor(Math.random() * 50) + 40,
            issuesFound: Math.floor(Math.random() * 3),
            suggestions: [
                {
                    type: '优化建议',
                    title: '测试用例覆盖度提升',
                    content: '建议增加边界条件测试，特别是贷款金额的最大值和最小值验证。',
                    tags: ['覆盖度', '边界测试']
                },
                {
                    type: '性能建议',
                    title: '减少等待时间',
                    content: '部分步骤的固定等待时间可以优化为条件等待，提升测试执行效率。',
                    tags: ['性能', '等待优化']
                },
                {
                    type: 'AI洞察',
                    title: '元素定位策略',
                    content: '当前使用的XPath定位方式稳定性良好，建议保持关键字驱动框架的更新机制。',
                    tags: ['元素定位', '稳定性']
                }
            ],
            summary: '本次测试执行效率较高，AI自愈机制成功处理了元素定位变化的情况。建议继续完善测试数据的多样性，进一步提升测试覆盖度。'
        };
    }

    renderReport(report) {
        const summaryDiv = document.getElementById('report-summary');
        summaryDiv.innerHTML = `
            <div class="report-card total">
                <div class="number">${report.total}</div>
                <div class="label">总用例数</div>
            </div>
            <div class="report-card pass">
                <div class="number">${report.passed}</div>
                <div class="label">通过</div>
            </div>
            <div class="report-card fail">
                <div class="number">${report.failed}</div>
                <div class="label">失败</div>
            </div>
            <div class="report-card healed">
                <div class="number">${report.healed}</div>
                <div class="label">自愈成功</div>
            </div>
        `;

        const detailDiv = document.getElementById('report-detail');
        let detailHTML = `
            <h3 style="margin-bottom: 16px;">📋 Allure测试报告详情</h3>
            ${report.details.map(detail => `
                <div class="case-item" style="margin-bottom: 12px;">
                    <div class="case-info">
                        <h3>${detail.name}</h3>
                        <p>执行时间：${new Date(detail.timestamp).toLocaleString()}</p>
                        <p>
                            状态：
                            <span class="status-badge status-${detail.status}">
                                ${this.getStatusIcon(detail.status)} ${this.getStatusText(detail.status)}
                            </span>
                        </p>
                    </div>
                    <div class="case-actions">
                        <button class="secondary-btn small">📸 查看截图</button>
                    </div>
                </div>
            `).join('')}
        `;

        if (report.aiAssessment) {
            detailHTML += `
                <div class="ai-assessment-panel">
                    <h3>🤖 AI测试质量评估</h3>
                    
                    <div class="assessment-item">
                        <h4>📊 质量评分</h4>
                        <p>
                            <strong>综合得分：</strong> ${report.aiAssessment.qualityScore}/100
                            <span class="suggestion-tag">优秀</span>
                        </p>
                        <p>
                            <strong>效率提升：</strong> AI自动化相比手工测试提升 ${report.aiAssessment.efficiencyGain}%
                        </p>
                    </div>
                    
                    ${report.aiAssessment.suggestions.map(suggestion => `
                        <div class="assessment-item">
                            <h4>💡 ${suggestion.title}</h4>
                            <p>${suggestion.content}</p>
                            ${suggestion.tags.map(tag => `<span class="suggestion-tag">${tag}</span>`).join('')}
                        </div>
                    `).join('')}
                    
                    <div class="assessment-item">
                        <h4>📝 AI总结</h4>
                        <p>${report.aiAssessment.summary}</p>
                    </div>
                </div>
            `;
        }

        detailDiv.innerHTML = detailHTML;
    }

    saveToLocalStorage() {
        localStorage.setItem('testCases', JSON.stringify(this.testCases));
        if (this.latestReport) {
            localStorage.setItem('latestReport', JSON.stringify(this.latestReport));
        }
    }

    loadFromLocalStorage() {
        const savedCases = localStorage.getItem('testCases');
        if (savedCases) {
            this.testCases = JSON.parse(savedCases);
            this.testCases.forEach(testCase => {
                if (typeof testCase.keywordDrivenScript === 'string') {
                    testCase.keywordDrivenScript = this.generateKeywordDrivenScript(testCase.name);
                }
            });
        }
        const savedReport = localStorage.getItem('latestReport');
        if (savedReport) {
            this.latestReport = JSON.parse(savedReport);
            this.renderReport(this.latestReport);
        }

        if (this.testCases.length === 0) {
            this.addSampleCases();
        }
        this.saveToLocalStorage();
    }

    addSampleCases() {
        const sampleCases = [
            {
                id: 'sample-1',
                name: '用户登录流程测试',
                goal: '验证用户能够成功登录"普惠信贷"APP',
                steps: '1. 打开APP首页\n2. 点击登录按钮\n3. 输入用户名\n4. 输入密码\n5. 点击确认登录',
                expected: '登录成功，跳转到用户主页',
                script: this.generatePlaywrightScript('登录测试'),
                keywordDrivenScript: this.generateKeywordDrivenScript('登录测试'),
                explorationLog: [],
                createdAt: new Date(Date.now() - 86400000).toISOString(),
                status: 'not-executed',
                executionHistory: []
            },
            {
                id: 'sample-2',
                name: '贷款申请流程测试',
                goal: '验证用户能够成功提交贷款申请',
                steps: '1. 登录APP\n2. 进入贷款申请页面\n3. 填写贷款信息\n4. 提交申请',
                expected: '申请提交成功，显示确认页面',
                script: this.generatePlaywrightScript('贷款申请测试'),
                keywordDrivenScript: this.generateKeywordDrivenScript('贷款申请测试'),
                explorationLog: [],
                createdAt: new Date(Date.now() - 43200000).toISOString(),
                status: 'not-executed',
                executionHistory: []
            }
        ];
        this.testCases = sampleCases;
        this.saveToLocalStorage();
    }
}

const app = new App();
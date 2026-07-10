# -*- coding: utf-8 -*-
import time
import textwrap
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_openai_tools_agent, AgentExecutor

from app.appium_tools import tools_list, app
from app.main_database import MainDatabase
import os


# ================= 脚本自动同步 =================
def sync_scripts_to_db():
    db = MainDatabase()

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    files = [
        os.path.join(BASE_DIR, "app_auto_framework.py"),
        os.path.join(BASE_DIR, "appium_tools.py"),
        os.path.join(BASE_DIR, "app_agent.py"),
        os.path.join(BASE_DIR, "main_database.py"),
    ]

    for file_path in files:
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as file:
                content = file.read()
            file_name = os.path.basename(file_path)
            result = db.save_python_file(file_name, content)
            print(f"[Script Sync] {file_name} -> {result}")

        # 这里定义当前要测谁，Framework 会自动去匹配里面的配置


APP_PACKAGE = "com.ss.android.article.news"
APP_ACTIVITY = "com.ss.android.article.news.activity.MainActivity"

llm = ChatOpenAI(
    api_key="sk-fb32c011907b4e8fb6369d339303642e",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    model="qwen-turbo",
    temperature=0
)

# ?? Prompt 变得非常干净、通用 ??
# 不再包含 c03, bhh 这种硬编码 ID
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            f"""
你是一个 Android App 自动化测试专家。

当前 App 配置：
- appPackage: {APP_PACKAGE}
- appActivity: {APP_ACTIVITY}

【核心策略】
1. **优先使用文本查找**：操作按钮、菜单时，优先使用 `find_by_text` 获取 XPath，然后使用 `click`。
   - `find_by_text` 已经内置了智能查找功能：即使文本本身不可点，它也会自动找到包含该文本的可点击父容器（Ancestors）。
   - 因此，**不需要**你自己去猜测或构造复杂的 ancestor XPath，直接调用工具即可。

2. **操作流程**：
   - 每次点击前，确保先获取元素 XPath。
   - 如果 `find_by_text` 返回 NOT_FOUND，再尝试查看页面源码或使用其他定位方式。

3. **等待时机**：
   - **重要**：在执行以下操作后，必须等待页面变化：
     * 点击登录按钮后
     * 点击提交/确认按钮后
     * 点击导航/跳转按钮后
     * 退出登录等弹窗操作后
   - 如果找不到下一个元素，首先考虑是否需要等待页面加载
   - 使用 `sleep_seconds` 工具进行必要的等待

4. **异常处理**：
   - 如果点击失败，尝试等待几秒后重试。
   - 如果遇到弹窗遮挡，优先寻找 "关闭"、"Cancel"、"X" 等关键词。
   - 对于需要二次确认的操作（如退出登录），务必先找到确认按钮再继续

5. **结束规则**：
   - 当用户指令包含 **"结束测试"**、**"任务完成"** 或 **"退出"** 等含义时：
   - 第一步：必须调用 `terminate_app` 关闭应用。
   - 第二步：**必须调用 `finish_task` 工具来宣告任务结束。**
   - **严禁**在关闭 App 后继续调用 `back` (返回键)，否则会视为任务失败。

   - 请一步步执行，确保最后一步是 `finish_task`。
"""
        ),
        ("user", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ]
)

agent = create_openai_tools_agent(llm, tools=tools_list, prompt=prompt)

executor = AgentExecutor(
    agent=agent,
    tools=tools_list,
    verbose=True,
    max_iterations=50,
    handle_parsing_errors=True
)

def generate_script_from_recording(case_name, recording_log, priority='中', creator='AI_agent'):
    """
    生成【实战级】测试脚本：直接引用现有的框架，实现真机运行
    """
    # 确保脚本名称和测试函数名符合pytest规范（仅包含字母/数字/下划线，以test_开头）
    safe_case_name = case_name.replace('-', '_').replace(' ', '_').replace('@', '_').replace('#', '_')
    script_name = f"{safe_case_name}_Production_Script"

    # 获取初始化参数
    init_op = next((op for op in recording_log if op['op_type'] == "init"), None)
    pkg = init_op['params']['package'] if init_op else "com.ss.android.article.news"
    act = init_op['params']['activity'] if init_op else "com.ss.android.article.news.activity.MainActivity"

    # 1. 头部：修复pytest用例格式（关键改动）
    header = textwrap.dedent(f'''\
# -*- coding: utf-8 -*-
import time
import traceback
import pytest
import allure
from app.app_auto_framework import AppAutoFramework

@pytest.fixture(scope="function")
def app_driver():
    app = AppAutoFramework()
    app.init("{act}", "{pkg}")
    time.sleep(5)
    yield app
    app.quit()

@allure.feature("APP自动化测试")
@allure.story("{safe_case_name}")
def test_auto_case(app_driver):

    app = app_driver
    print("?? [Static Run] 开始执行固化脚本...")
''')

    # 2. 步骤部分：从录制日志还原（原有逻辑不变，仅确保每个步骤有换行）
    steps_code = ""
    for op in recording_log:
        p = op['params']
        if op['op_type'] == "click":
            steps_code += f'    app.smart_click("{p.get("task_key", "")}", "{p.get("hint", "")}")\n'
            steps_code += f'    time.sleep(1)\n'  # 增加短暂等待，避免操作过快
        elif op['op_type'] == "input":
            steps_code += f'    app.input_text("{p.get("task_key", "")}", "{p.get("hint", "")}", "{p.get("value", "")}")\n'
            steps_code += f'    time.sleep(1)\n'
        elif op['op_type'] == "swipe":
            steps_code += f'    app.swipe_up()\n'
            steps_code += f'    time.sleep(1.5)\n'
        elif op['op_type'] == "assert_text":
            steps_code += f'    assert app.is_text_present("{p.get("task_key", "")}", "{p.get("text", "")}")\n'

    # 3. 尾部：确保函数完整结束
    footer = f'''
    print("? [Static Run] 任务全部完成！")
'''
    return script_name, header + steps_code + footer

def execute(query: str, case_id=None, case_name=None, log_callback=None):
    """
    【录制模式专用】
    职责：启动 AI 录制 -> 获取操作日志 -> 生成 Pytest 脚本模板 -> 存入数据库
    注意：此方法不再直接运行脚本，也不生成 Allure 报告。
    """
    db = MainDatabase()

    # 1. 确定案例名称和 ID
    # 如果 Web 端没传 case_name，则根据 query 生成一个
    if not case_name:
        case_name = f"Case_{abs(hash(query)) % 10000}"
    
    # 打印日志到前端控制台（如果有回调）
    if log_callback: 
        log_callback(f">>> 🚀 启动 AI Agent 录制模式...")
        log_callback(f">>> 目标: {query}")

    try:
        # 2. 启动 AI Agent 探索录制
        app.start_recording()  # 开启真机操作监听
        app.init(APP_ACTIVITY, APP_PACKAGE)

        if log_callback: log_callback(">>> 🤖 AI 正在操作真机进行录制，请稍候...")
        
        # AI 根据指令（query）自动操作 App
        result = executor.invoke({"input": query})

        # 3. 录制完成，提取日志并固化为 Python 脚本
        app.stop_recording()
        raw_log = app.get_recording_log()

        s_content = ""
        if raw_log:
            if log_callback: log_callback(">>> ✅ 录制完成，正在生成固化脚本...")
            
            # 调用脚本生成函数（记得确保该函数返回的是带 Allure 截图逻辑的模板）
            s_name, s_content = generate_script_from_recording(case_name, raw_log)

            # 4. 保存到本地文件（供开发者调试查看）
            debug_file = "last_recorded_script.py"
            with open(debug_file, "w", encoding="utf-8") as f:
                f.write(s_content)
            print(f">>> 💾 调试脚本已保存至: {os.path.abspath(debug_file)}")

            # 5. 同步到数据库
            # 使用 save_scripts_db 确保脚本与 case_id 绑定，这样详情页才能找到它
            try:
                # 如果有 case_id，说明是从已有案例触发的录制；如果没有，可能是新创建
                db.save_scripts_db(
                    script_name=s_name,
                    script_content=s_content,
                    case_id=case_id,
                    case_name=case_name,
                    priority='中', # 默认值
                    creator='AI_Agent'
                )
                if log_callback: log_callback(">>> 📁 脚本已成功存入数据库，录制任务结束。")
            except Exception as db_err:
                print(f">>> ❌ 数据库保存失败: {db_err}")
                if log_callback: log_callback(f">>> ⚠️ 警告：脚本生成成功但存库失败: {db_err}")

        return {
            "script_content": s_content, 
            "result": result,
            "status": "success"
        }

    except Exception as e:
        error_msg = f">>> ❌ 录制执行失败: {e}"
        if log_callback: log_callback(error_msg)
        return {
            "script_content": "", 
            "result": {"error": error_msg},
            "status": "failed"
        }

if __name__ == "__main__":
    query = """
    1. 启动应用后，【断言】检查界面是否显示 "未登录" (对应断言1)
    2. 如果有弹窗(跳过/关闭)，关掉它
    3. 点击 "未登录"
    4. 点击 "红色登录按钮"
    5. 点击 "密码登录"
    6. 在 "手机号输入框" 输入 "18219355833"
       > 【断言】验证 "手机号输入框" 内容是否包含 "18219355833" (对应断言2)
    7. 在 "密码输入框" 输入 "LUfa@2026"
       > 【断言】验证 "密码输入框" 是否为加密显示 (对应断言3)
    8. 点击 "确认登录"
       > 【断言】检查屏幕是否出现 "系统设置" 或 "退出登录" 字样，证明登录成功 (对应断言4)
       > 【断言】(隐含) 此时应位于个人中心页面 (对应断言5)
    9. 找到并点击 "系统设置"，一直滑到底部，确认找到后再点击
       > 【断言】检查屏幕是否出现 "退出登录" 按钮，证明已跳转至设置页 (对应断言6)
    10. 找到并点击 "退出登录"，一直滑到底部，确认找到后再点击
    11. 点击 "确认退出"
    12. 退出 App，测试结束
    """
    execute(query)
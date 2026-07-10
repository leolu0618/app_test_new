# -*- coding: utf-8 -*-
import time
import textwrap
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_openai_tools_agent, AgentExecutor

from app.appium_tools import tools_list, app
from app.main_database import MainDatabase
import os
from docx import Document
from docx.shared import Inches
from datetime import datetime
import os

def generate_word(logs):

    doc = Document()
    doc.add_heading("APP自动化测试步骤", level=1)

    for i, step in enumerate(logs):

        doc.add_paragraph(f"步骤 {i+1}: {step['op_type']}")

        screenshot = step.get("screenshot")

        if screenshot and os.path.exists(screenshot):
            doc.add_picture(screenshot, width=Inches(4))

    # 生成时间戳
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # 文件名
    file_name = f"test_case_{timestamp}.docx"

    # 保存
    doc.save(file_name)

    print(f"Word文档已生成: {os.path.abspath(file_name)}")

    return file_name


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

def generate_script_from_recording(case_name, recording_log, priority='medium', creator='unknown'):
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

# def execute(query: str, log_callback=None):
#     db = MainDatabase()
#     # 1. 根据 query 生成一个唯一的 Case 名称（或者由 Web 端传入）
#     # 这里简单处理，实际可以根据业务逻辑命名
#     case_name = f"Case_{abs(hash(query)) % 10000}"

#     # 2. 检查数据库是否已有针对此 Case 的【生成脚本】
#     existing_script = None
#     scripts = db.get_all_scripts()
#     # s_content = ""
#     for s in scripts:
#         if s['script_name'].startswith(case_name):
#             existing_script = s['script_content']
#             break

#     if existing_script:
#         if log_callback: log_callback(">>> ?? 发现本地固化脚本，直接启动真机执行...")
#         # 直接运行脚本内容
#         try:
#             # 将脚本字符串动态执行
#             exec_namespace = {}
#             exec(existing_script, exec_namespace)
#             if "run_test" in exec_namespace:
#                 exec_namespace["run_test"]()
#             return "Static Execution Success"
#         except Exception as e:
#             if log_callback: log_callback(f">>> ?? 固化脚本执行失败: {e}，正在切回 AI 模式...")

#     # 3. 如果没有脚本或执行失败，则启动 AI Agent
#     if log_callback: log_callback(">>> ?? 启动 AI Agent 探索模式...")

#     try:
#         app.start_recording()  # 开启真机录制
#         app.init(APP_ACTIVITY, APP_PACKAGE)

#         # 这一步 AI 会调用 appium_tools 里的工具，间接调用 framework 的 smart_click
#         result = executor.invoke({"input": query})

#         # 4. 执行完成后，立即固化成果
#         app.stop_recording()
#         raw_log = app.get_recording_log()
#         if raw_log:
#             # 调用之前写的脚本生成函数
#             s_name, s_content = generate_script_from_recording(case_name, raw_log)
#             db.save_python_file(s_name, s_content)
#             if log_callback: log_callback(f">>> ? 脚本已自动固化: {s_name}")
#             case_id = f"Case_{abs(hash(query)) % 10000}"
#             s_name, s_content = generate_script_from_recording(case_id, raw_log)

#             # --- 【新增：保存到本地文件供测试】 ---
#             file_path = "last_generated_test.py"
#             with open(file_path, "w", encoding="utf-8") as f:
#                 f.write(s_content)
#             print(f">>> ?? 脚本已保存至本地文件: {os.path.abspath(file_path)}")

#             # 同时尝试保存到数据库
#             try:
#                 db = MainDatabase()
#                 db.save_python_file(s_name, s_content)
#                 print(">>> ? 数据库同步成功")
#             except Exception as e:
#                 print(f">>> ? 数据库保存失败: {e}")

#         return {"script_content": s_content, "result": result}
#     except Exception as e:
#         error_msg = f">>> ? 执行失败: {e}"
#         if log_callback: log_callback(error_msg)
#         return {"script_content": "", "result": {"error": error_msg}}

def execute(query: str, log_callback=None, record_only=False):

    db = MainDatabase()

    case_name = f"Case_{abs(hash(query)) % 10000}"

    # 1 查询数据库是否已有脚本
    existing_script = None
    scripts = db.get_all_scripts()

    for s in scripts:
        if s['script_name'].startswith(case_name):
            existing_script = s['script_content']
            break

    if existing_script:

        if log_callback:
            log_callback(">>> 🚀 发现本地固化脚本")

        return {
            "script_content": existing_script,
            "result": "Static Execution Success"
        }

    # 2 AI探索执行
    if log_callback:
        log_callback(">>> 🤖 启动 AI Agent 探索模式...")

    try:

        app.start_recording()

        app.init(APP_ACTIVITY, APP_PACKAGE)

        result = executor.invoke({"input": query})

        # 停止录制
        app.stop_recording()

        raw_log = app.get_recording_log()

        # 生成Word报告
        generate_word(raw_log)

        if raw_log:

            # 生成脚本
            s_name, s_content = generate_script_from_recording(case_name, raw_log)

            # 保存数据库
            db.save_python_file(s_name, s_content)

            if log_callback:
                log_callback(f">>> ✅ 脚本已自动固化: {s_name}")

            # 保存本地文件
            file_path = "last_generated_test.py"

            with open(file_path, "w", encoding="utf-8") as f:
                f.write(s_content)

            print(f">>> 💾 脚本已保存至本地文件: {os.path.abspath(file_path)}")

        else:
            s_content = ""

        # ⭐ 如果只是录制
        if record_only:
            return {
                "script_content": s_content,
                "result": "record_only_finished"
            }

        return {
            "script_content": s_content,
            "result": result
        }

    except Exception as e:

        error_msg = f">>> ❌ 执行失败: {e}"

        if log_callback:
            log_callback(error_msg)

        return {
            "script_content": "",
            "result": {"error": error_msg}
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
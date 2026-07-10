# -*- coding: utf-8 -*-
import time
from langchain_core.tools import tool
from app.app_auto_framework import AppAutoFramework

# 实例化全局对象
app = AppAutoFramework()

@tool
def smart_click(task: str) -> str:
    """
    【智能点击】点击界面上的按钮或元素。
    参数 task: 业务名词，如 "点击登录"、"确认"、"系统设置"。
    """
    hint = task.replace("点击", "").replace("进入", "").replace("选择", "").strip()
    if not hint: hint = task
    success = app.smart_click(task, hint)
    return "OK" if success else f"FAILED: 找不到元素 [{task}]"

@tool
def smart_input(field: str, value: str) -> str:
    """
    【智能输入】在输入框中填入文本。
    参数 field: 输入框名称，如 "手机号"、"密码"。
    参数 value: 内容。
    """
    success = app.input_text(field, value)
    time.sleep(1)
    return "OK" if success else f"FAILED: 找不到输入框 [{field}]"

@tool
def swipe_to_bottom(max_swipes: int = 2) -> str:
    """【向上滑动】查找底部内容，循环滑动直到找到目标或达到最大次数。"""
    for i in range(max_swipes):
        app.swipe_up()
        time.sleep(1.5)
    return "SWIPE_DONE"

@tool
def back() -> str:
    """【返回】模拟物理返回键。"""
    app.back()
    return "BACK_OK"

@tool
def terminate_app(pkg: str) -> str:
    """【关闭应用】强制关闭 App。参数 pkg: 包名。"""
    app.terminate_app(pkg)
    return "APP_TERMINATED"

# === ?? 增强版断言工具 ===
@tool
def assert_ui_state(check_type: str, target: str, value: str = "") -> str:
    """
    【断言工具】验证测试结果。
    参数:
    - check_type: "text_exists"(查文字), "input_match"(查输入框), "password_masked"(查密码)
    - target: 目标文字或输入框名称
    """
    print(f">>> [Assert] 正在验证: {check_type} -> {target}")

    if check_type == "text_exists":
        # 1. 先找一次
        if app.is_text_present(target):
            return f"ASSERT_PASS: 页面包含文字 '{target}'"

        # 2. 没找到？滑一下再找 (自动滚动查找)
        print("    ?? 当前屏未找到，尝试滑动查找...")
        app.swipe_up()
        time.sleep(1.5)

        if app.is_text_present(target):
            return f"ASSERT_PASS: 滑动后找到文字 '{target}'"
        else:
            return f"ASSERT_FAIL: 页面未找到文字 '{target}'"

    elif check_type == "input_match":
        if app.verify_input_content(target, value, is_password=False):
            return "ASSERT_PASS: 输入框内容正确"
        else:
            return "ASSERT_FAIL: 输入框内容不匹配"

    elif check_type == "password_masked":
        if app.verify_input_content(target, value, is_password=True):
            return "ASSERT_PASS: 密码已加密显示"
        else:
            return "ASSERT_FAIL: 密码框未加密"

    return "UNKNOWN_CHECK_TYPE"

@tool
def finish_task() -> str:
    """【任务完成】当测试流程全部结束时调用此工具。"""
    return "ALL_DONE"

@tool
def get_page_source() -> str:
    """获取源码调试用。"""
    return "SOURCE_PRINTED"

@tool
def switch_mode(mode: str) -> str:
    """切换 Native/WebView。"""
    app.switch_context('WEBVIEW' if mode.lower() == 'h5' else 'NATIVE')
    return f"SWITCHED_TO_{mode}"

@tool
def sleep_seconds(seconds: int) -> str:
    """强制等待。"""
    time.sleep(seconds)
    return "SLEEP_DONE"

tools_list = [smart_click, smart_input, swipe_to_bottom, back, terminate_app, finish_task, assert_ui_state, get_page_source, switch_mode, sleep_seconds]
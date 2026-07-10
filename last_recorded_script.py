# -*- coding: utf-8 -*-
import time
import traceback
import pytest
import allure
from app.app_auto_framework import AppAutoFramework

@pytest.fixture(scope="function")
def app_driver():
    app = AppAutoFramework()
    app.init("com.ss.android.article.news.activity.MainActivity", "com.ss.android.article.news")
    time.sleep(5)
    yield app
    app.quit()

@allure.feature("APP自动化测试")
@allure.story("auto_test_20260318")
def test_auto_case(app_driver):

    app = app_driver
    print("?? [Static Run] 开始执行固化脚本...")
    app.smart_click("断言1: 检查界面是否显示 "未登录"", "断言1: 检查界面是否显示 "未登录"")
    time.sleep(1)
    app.smart_click("点击 未登录", "未登录")
    time.sleep(1)
    app.smart_click("点击 的红色登录按钮", "的红色登录按钮")
    time.sleep(1)
    app.smart_click("点击 密码登录", "密码登录")
    time.sleep(1)
    app.input_text("手机号输入框", "手机号输入框", "18219355833")
    time.sleep(1)
    app.input_text("密码输入框", "密码输入框", "LUfa@2026")
    time.sleep(1)
    app.smart_click("点击 确认登录", "确认登录")
    time.sleep(1)
    app.smart_click("点击 系统设置", "系统设置")
    time.sleep(1)
    app.smart_click("点击 退出登录", "退出登录")
    time.sleep(1)
    app.smart_click("点击 确认退出", "确认退出")
    time.sleep(1)

    print("? [Static Run] 任务全部完成！")

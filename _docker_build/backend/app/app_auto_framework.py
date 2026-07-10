# -*- coding: utf-8 -*-
import time
import xml.etree.ElementTree as ET
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from app.main_database import MainDatabase

# ===== 新增：导入allure（必须）=====
import allure
from datetime import datetime
import os

APP_CONFIG_REPOSITORY = {
    "com.ss.android.article.news": {
        "红色登录按钮": "c03", "登录按钮": "c03", "登录": "c03", "未登录": "未登录",
        "密码登录": "密码登录",
        "手机号输入框": "bhh", "手机号": "bhh", "账号": "bhh",
        "密码输入框": "bhp", "密码": "bhp",
        "确认登录": "qa", "箭头": "qa",
        "系统设置": "系统设置", "退出登录": "退出登录", "确认退出": "确认退出",
        "关闭": "跳过", "跳过": "跳过"
    }
}

class AppAutoFramework:
    def __init__(self):
        self.driver = None
        # 新增：截图保存目录（与Allure报告关联）
        self.screenshot_dir = "screenshots"
        os.makedirs(self.screenshot_dir, exist_ok=True)
        self.db = MainDatabase()
        self.element_mapping = {}
        self.recording_log = []

    def init(self, app_activity, app_package):
        if app_package in APP_CONFIG_REPOSITORY:
            self.element_mapping = APP_CONFIG_REPOSITORY[app_package]
            print(f">>> [Framework] ? 已加载 [ {app_package} ] 配置")
        else:
            self.element_mapping = {}

        if self.driver:
            try:
                self.driver.quit()
            except:
                pass

        caps = {
            "platformName": "Android",
            "appium:automationName": "uiautomator2",
            "appium:deviceName": "emulator-5554",
            "appium:noReset": True,
            "appium:forceAppLaunch": True,
            "appium:newCommandTimeout": 3600,
            "appium:appPackage": app_package,
            "appium:appActivity": app_activity,
            "appium:ensureWebviewsHavePages": True,
            "appium:nativeWebScreenshot": True
        }
        try:
            self.driver = webdriver.Remote("http://localhost:4723/wd/hub",
                                           options=UiAutomator2Options().load_capabilities(caps))
            self.driver.implicitly_wait(3)
            # 【必须添加这一行】告诉系统我们启动了什么App
            self.recording_log.append({
                "op_type": "init",
                "params": {"activity": app_activity, "package": app_package}
            })
            print(f"[初始化] 启动App: {app_package}/{app_activity}")
            time.sleep(5)
            return True
        except Exception as e:
            print(f"Driver Init Failed: {e} ")
            raise e

    # ===== 新增：核心截图方法（添加到Allure报告）=====
    def attach_screenshot_to_allure(self, step_name="操作截图"):
        """截图并添加到Allure报告，兼容成功/失败场景"""
        try:
            if not self.driver:
                return  # 未初始化driver时跳过
            
            # 生成唯一截图文件名（避免重复）
            screenshot_name = f"{step_name}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}.png"
            screenshot_path = os.path.join(self.screenshot_dir, screenshot_name)
            
            # 保存截图（Appium/Selenium原生方法）
            self.driver.save_screenshot(screenshot_path)
            
            # 将截图附加到Allure报告（关键：allure.attach.file）
            allure.attach.file(
                screenshot_path,
                name=step_name,
                attachment_type=allure.attachment_type.PNG
            )
            print(f"? 截图已附加到Allure报告：{step_name} -> {screenshot_path}")
        except Exception as e:
            # 截图失败不中断测试，仅记录日志
            print(f"?? 截图失败：{str(e)}")
            allure.attach(f"截图失败：{str(e)}", name="截图异常", attachment_type=allure.attachment_type.TEXT)

    def start_recording(self):
        """开始录制：清空之前的日志"""
        print(">>> [Framework] 开启操作录制...")
        self.recording_log = []

    def stop_recording(self):
        """停止录制：可以在这里做一些收尾工作"""
        print(">>> [Framework] 停止操作录制，准备生成脚本...")

    def get_recording_log(self):
        """获取当前录制的所有操作"""
        return self.recording_log

    def quit(self):
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
        self.driver = None

    # ================= 智能点击 (含死循环熔断) =================
    def smart_click(self, task_description: str, hint: str, timeout=10):
        print(f">>> [SmartClick] {task_description}  (线索: {hint} )")

        if not self._is_driver_alive():
            print("    ?? 严重错误: App 已崩溃或 Driver 断开！")
            return False

        keywords = self.normalize_keyword(hint)

        # 1. 缓存逻辑
        cached_xpath = self.db.get_xpath_by_key(task_description)
        if cached_xpath:
            element = self.get_element(cached_xpath, timeout=3)
            if element:
                if self._verify_element_matches_keywords(element, keywords):
                    print(f"    ? 缓存验证通过: {cached_xpath} ")
                    try:
                        element.click()
                        time.sleep(1)
                        # ===== 新增：点击后截图 =====
                        self.attach_screenshot_to_allure(f"点击_{hint}")

                        ### RECORDING START ###
                        if hasattr(self, 'recording_log'):
                            self.recording_log.append({
                                "op_type": "click",
                                "params": {"task_key": task_description, "hint": hint}
                            })
                            print(f"[操作记录] 命中缓存并录制: {task_description}")
                        ### RECORDING END ###

                        time.sleep(2)
                        return True
                    except:
                        print("    ?? 缓存点击失败")
                else:
                    print(f"    ??? 缓存已失效")
            else:
                print("    ?? 缓存元素未找到")

        # 2. 扫描重试逻辑
        start = time.time()
        for i in range(3):
            if not self._is_driver_alive(): return False

            for kw in keywords:
                xpath = self.find_best_xpath(kw)
                if xpath and self.click(xpath):
                    if xpath != cached_xpath:
                        print(f"    ?? 更新缓存: {task_description} ")
                        self.db.save_xpath(task_description, xpath)

                    ### RECORDING START ###
                    if hasattr(self, 'recording_log'):
                        self.recording_log.append({
                            "op_type": "click",
                            "params": {"task_key": task_description, "hint": hint}
                        })
                        print(f"[操作记录] 扫描成功并录制: {task_description}")
                    ### RECORDING END ###

                    print(f"    √ 点击成功: {kw} ")
                    print("    ? 等待生效 (2s)...")
                    time.sleep(2)
                    return True

            if time.time() - start > timeout: break

            if i == 0:
                print("    ... 等待页面加载 (1s) ...")
                time.sleep(1)
            elif i == 1:
                print(f"    ... 未找到，尝试滑动 ...")
                self.swipe_up()
                time.sleep(2)

        print(f"    ? 点击失败: {hint} ")
        # ===== 新增：失败也截图 =====
        self.attach_screenshot_to_allure(f"点击_{hint}_失败")
        print(self.driver.page_source)
        return False

    def input_text(self, *args, timeout=10):
        """
        兼容两种调用方式：
        1️⃣ input_text(keyword, value)
        2️⃣ input_text(task_key, hint, value)
        """

        if not self._is_driver_alive():
            return False

        # ===== 参数自动识别 =====
        if len(args) == 2:
            keyword = args[0]
            text_value = args[1]
        elif len(args) == 3:
            task_key = args[0]
            keyword = args[1]
            text_value = args[2]
        else:
            print("❌ input_text 参数数量错误")
            return False

        print(f">>> [Input] 查找: {keyword} ...")

        keywords = self.normalize_keyword(keyword)

        for i in range(3):
            xpath = None
            for kw in keywords:
                xpath = self.find_best_xpath(kw)
                if xpath:
                    break

            if xpath:
                try:
                    el = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((AppiumBy.XPATH, xpath))
                    )

                    el.click()
                    el.clear()
                    el.send_keys(text_value)

                    time.sleep(1)
                    # ===== 新增：输入后截图 =====
                    self.attach_screenshot_to_allure(f"输入_{keyword}")

                    print(f"√ 输入成功: {text_value}")

                    # ===== 记录 =====
                    if hasattr(self, 'recording_log'):
                        self.recording_log.append({
                            "op_type": "input",
                            "params": {
                                "task_key": keyword,
                                "hint": keyword,
                                "value": text_value
                            }
                        })
                        print(f"[操作记录] 已记录输入：{keyword} -> {text_value}")

                    try:
                        self.driver.hide_keyboard()
                    except:
                        pass

                    return True

                except Exception as e:
                    # ===== 新增：失败也截图 =====
                    self.attach_screenshot_to_allure(f"输入_{hint}_失败")
                    print(f"?? 操作失败: {e}")

            if i < 2:
                time.sleep(1.5)

        print(f"❌ 未找到输入框: {keyword}")
        return False

    # ================= 柔和滑动 (防闪退优化) =================
    # def swipe_up(self, duration=1500):  # 增加 duration，变慢一点
    #     if not self._is_driver_alive(): return False
    #     try:
    #         size = self.driver.get_window_size()
    #         w, h = size['width'], size['height']
    #
    #         # 优化坐标：不要滑太满，防止触发系统栏
    #         # 从 70% 处滑到 30% 处 (比之前的 75->25 更保守)
    #         start_y = h * 0.7
    #         end_y = h * 0.3
    #         center_x = w * 0.5
    #
    #         self.driver.swipe(center_x, start_y, center_x, end_y, duration)
    #         print("    ?? 滑动 (Soft Swipe)")
    #         return True
    #     except:
    #         return False

    def swipe_up(self, duration=800):  # 增加 duration，变慢一点
        if not self._is_driver_alive(): return False
        try:
            size = self.driver.get_window_size()
            w, h = size['width'], size['height']

            # 优化坐标：不要滑太满，防止触发系统栏
            # 从 70% 处滑到 30% 处 (比之前的 75->25 更保守)
            start_y = h * 0.85
            end_y = h * 0.2
            center_x = w * 0.5

            self.driver.swipe(center_x, start_y, center_x, end_y, duration)
            time.sleep(1.5)
            # ===== 新增：滑动后截图 =====
            self.attach_screenshot_to_allure("向上滑动")
            print("    ?? 滑动 (Soft Swipe)")
            return True
        except:
            # ===== 新增：失败也截图 =====
            self.attach_screenshot_to_allure("向上滑动_失败")
            print(f"滑动失败：{e}")
            return False

    # ================= 存活检测 (新增) =================
    def _is_driver_alive(self):
        """检查 App 和 Driver 是否还活着"""
        if not self.driver: return False
        try:
            # 检查会话是否仍然有效
            self.driver.current_context
            # 获取当前 Activity，如果报错说明 App 挂了或者 Driver 断了
            current = self.driver.current_activity
            if not current: return False
            return True
        except:
            return False

    # ================= 基础方法 =================
    def normalize_keyword(self, raw_keyword: str) -> list:
        if not raw_keyword: return []
        kw = raw_keyword.lower()
        keywords = []
        for map_key, map_value in self.element_mapping.items():
            if map_key in kw: keywords.append(map_value)
            if kw in map_key: keywords.append(map_value)
        keywords.append(raw_keyword)
        if "登录" in kw: keywords.extend(["登录", "login", "btn_login"])
        if any(x in kw for x in ["关闭", "跳过", "cancel"]): keywords.extend(["close", "iv_close", "cancel"])
        return list(dict.fromkeys(keywords))

    def _verify_element_matches_keywords(self, element, keywords):
        try:
            txt = element.text or ""
            desc = element.get_attribute("content-desc") or ""
            res_id = element.get_attribute("resource-id") or ""
            for kw in keywords:
                kw_str = str(kw)
                if (kw_str in txt) or (kw_str in desc) or (kw_str in res_id): return True
            return False
        except:
            return False

    def click(self, xpath, timeout=5):
        try:
            WebDriverWait(self.driver, timeout).until(EC.element_to_be_clickable((AppiumBy.XPATH, xpath))).click()
            return True
        except:
            return False

    def get_element(self, xpath, timeout=1):
        try:
            return WebDriverWait(self.driver, timeout).until(EC.presence_of_element_located((AppiumBy.XPATH, xpath)))
        except:
            return None

    def check_element_exists(self, xpath, timeout=1):
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((AppiumBy.XPATH, xpath)));
            return True
        except:
            return False

    def back(self):
        try:
            self.driver.back()
        except:
            pass

    def terminate_app(self, pkg):
        try:
            self.driver.terminate_app(pkg)
        except:
            pass

    def dump_page_source(self):
        try:
            return self.driver.page_source
        except:
            return ""

    def switch_context(self, target: str):
        if not self.driver: return False
        try:
            if target == 'NATIVE':
                self.driver.switch_to.context('NATIVE_APP')
            elif target == 'WEBVIEW':
                for ctx in self.driver.contexts:
                    if 'WEBVIEW' in ctx: self.driver.switch_to.context(ctx); return True
            return True
        except:
            return False

    def find_best_xpath(self, keyword):
        if not self.driver: return None
        try:
            source = self.driver.page_source
        except:
            return None
        xpath = self._find_clickable_by_text(keyword, source)
        if xpath: return xpath
        return self._find_by_id_keyword(keyword, source)

    def _find_clickable_by_text(self, text, source):
        try:
            root = ET.fromstring(source.encode("utf-8"))
            parent_map = {c: p for p in root.iter() for c in p}
            for node in root.iter():
                t = node.attrib.get("text", "")
                d = node.attrib.get("content-desc", "")
                if text in t or text in d:
                    cls = node.attrib.get("class")
                    attr = f"contains(@text, '{text}')" if text in t else f"contains(@content-desc, '{text}')"
                    if node.attrib.get("clickable") == "true": return f"//{cls}[{attr}]"
                    curr = node
                    while curr in parent_map:
                        parent = parent_map[curr]
                        if parent.attrib.get("clickable") == "true":
                            return f"//{cls}[{attr}]/ancestor::{parent.attrib.get('class')}[@clickable='true'][1]"
                        curr = parent
        except:
            pass
        return None

    def _find_by_id_keyword(self, keyword, source):
        try:
            root = ET.fromstring(source.encode("utf-8"))
            for node in root.iter():
                res_id = node.attrib.get("resource-id", "")
                if res_id and keyword.lower() in res_id.lower():
                    return f"//*[@resource-id='{res_id}']"
        except:
            pass
        return None

    # ================= ?? 新增：断言辅助方法 =================
    def is_text_present(self, text):
        """
        检查当前屏幕是否存在指定文字
        """
        if not self.driver: return False
        try:
            # 使用 UiSelector 查找文本，速度快且准确
            element = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().textContains("{text}")')
            return True
        except:
            # 兜底：尝试从 PageSource 中找
            return text in self.dump_page_source()

    def verify_input_content(self, keyword, expected_value, is_password=False):
        """
        验证输入框的内容属性
        :param keyword: 输入框关键词
        :param expected_value: 期望输入的内容
        :param is_password: 是否检查它是密码字段 (password="true")
        """
        if not self.driver: return False
        xpath = self.find_best_xpath(self.normalize_keyword(keyword)[0])  # 获取最佳XPath

        if not xpath:
            print(f"    ? 断言失败: 找不到元素 {keyword}")
            return False

        try:
            element = WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((AppiumBy.XPATH, xpath)))

            # 1. 验证密码属性
            if is_password:
                is_pwd_attr = element.get_attribute("password")
                if is_pwd_attr != 'true':
                    print(f"    ? 断言失败: {keyword} 不是密码遮罩字段")
                    return False
                print(f"    ? 断言通过: {keyword} 已加密显示")
                # 密码框通常读取不到 text，或者 text 也是掩码，这里只要确认是 password 字段即可视为通过
                return True

            # 2. 验证文本内容
            real_text = element.text
            # 某些输入框的 text 包含提示词，这里做宽松匹配
            if expected_value in real_text:
                print(f"    ? 断言通过: {keyword} 内容匹配 ({real_text})")
                return True
            else:
                print(f"    ? 断言失败: 期望 '{expected_value}'，实际 '{real_text}'")
                return False
        except Exception as e:
            print(f"    ? 断言异常: {e}")
            return False
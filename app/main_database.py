# -*- coding: utf-8 -*-
import sqlite3
from contextlib import contextmanager
from datetime import datetime

MAIN_DB_FILE = "main.db"


class MainDatabase:
    def __init__(self, db_file=MAIN_DB_FILE):
        self.db_file = db_file
        self.init_db()

    # ================= 时间统一处理 =================
    @staticmethod
    def now():
        """返回本地时间字符串"""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # ================= 初始化数据库 =================
    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # ===== cases_msg 表（仅包含你指定的字段：id,name,query_content,created_at,updated_at）=====
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cases_msg (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    case_id TEXT,
                    creator TEXT,
                    priority TEXT,
                    precondition TEXT,
                    expect_result TEXT,
                    name TEXT NOT NULL,
                    query_content TEXT,
                    created_at TEXT DEFAULT (datetime('now','localtime')),
                    updated_at TEXT DEFAULT (datetime('now','localtime'))
                )
            """)

            # scripts 表（原有）
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS scripts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    case_id TEXT,
                    case_name TEXT,
                    creator TEXT,
                    priority TEXT,
                    script_name TEXT UNIQUE NOT NULL,
                    script_content TEXT NOT NULL,
                    created_at TEXT DEFAULT (datetime('now','localtime')),
                    updated_at TEXT DEFAULT (datetime('now','localtime'))
                )
            """)

            # xpath 缓存（原有）
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS xpath_cache (
                    task_key TEXT PRIMARY KEY,
                    xpath TEXT NOT NULL,
                    created_at TEXT DEFAULT (datetime('now','localtime')),
                    updated_at TEXT DEFAULT (datetime('now','localtime'))
                )
            """)

            # 执行日志（原有）
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS execution_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    case_id TEXT,
                    case_name TEXT,
                    report_id TEXT,
                    query_content TEXT,
                    execution_result TEXT,
                    allure_path TEXT,
                    status TEXT DEFAULT 'pending',
                    execution_time REAL DEFAULT 0.0,
                    created_at TEXT DEFAULT (datetime('now','localtime'))
                )
            """)

    # ================= 数据库连接 =================
    @contextmanager
    def get_connection(self):
        conn = sqlite3.connect(self.db_file)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_case_msg_by_id(self, case_id):
        """
        根据ID获取单个cases_msg数据
        :param case_id: 案例ID
        :return: 案例字典（None表示不存在）
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, name, query_content, created_at, updated_at 
                FROM cases_msg WHERE id = ?
            """, (case_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def save_case_msg(self, case_id, name, query_content='', priority='中', creator="AI_Agent"):
        """
        保存 cases_msg 数据（新增）

        :param name: 案例名称（必填）
        :param query_content: 案例查询内容（可选）s
        :param case_id: 业务案例ID（可选）
        :param priority: 优先级（默认 中）
        :param creator: 创建人（可选）
        :return: 新增案例的ID
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # case_id = "Auto_test_" + datetime.now().strftime("%Y%m%d%H%M%S")
            cursor.execute("""
                INSERT INTO cases_msg 
                (case_id, name, query_content, priority, creator, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                case_id,
                name,
                query_content,
                priority,
                creator,
                self.now(),
                self.now()
            ))

            return cursor.lastrowid

    # ================= 原有方法（保留不变）=================
    def save_python_file(self, script_name, script_content):
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute(
                "SELECT script_content FROM scripts WHERE script_name = ?",
                (script_name,)
            )
            row = cursor.fetchone()

            if row:
                if row["script_content"] != script_content:
                    cursor.execute("""
                        UPDATE scripts
                        SET script_content = ?,
                            updated_at = ?
                        WHERE script_name = ?
                    """, (script_content, self.now(), script_name))
                    return "updated"
                return "unchanged"
            else:
                cursor.execute("""
                    INSERT INTO scripts
                    (script_name, script_content, created_at, updated_at)
                    VALUES (?, ?, ?, ?)
                """, (script_name, script_content, self.now(), self.now()))
                return "added"

    def save_xpath(self, task_key, xpath):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO xpath_cache
                (task_key, xpath, updated_at)
                VALUES (?, ?, ?)
            """, (task_key, xpath, self.now()))

    def get_xpath_by_key(self, task_key):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT xpath FROM xpath_cache WHERE task_key = ?",
                (task_key,)
            )
            row = cursor.fetchone()
            return row["xpath"] if row else None

    def save_execution_log(self, case_id, report_id, query_content, execution_result, status, allure_path, case_name, execution_time=0.0):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO execution_logs
                (case_id, report_id, query_content, execution_result, status, allure_path, case_name,execution_time, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                case_id,
                report_id,
                query_content,
                execution_result,
                status,
                allure_path,
                case_name,
                execution_time,
                self.now()
            ))

    def get_case_by_name_and_query(self, name, query_content):
        """
        根据名称和查询内容查询案例是否存在
        :param name: 案例名称
        :param query_content: 案例查询内容
        :return: 案例ID（存在）或None（不存在）
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id FROM cases_msg
                WHERE name = ? AND query_content = ?
            """, (name, query_content))
            return cursor.fetchone()

    def get_all_scripts(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, case_id, script_name, script_content, created_at, updated_at
                FROM scripts
                ORDER BY id DESC
            """)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_all_logs(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, case_id, report_id, query_content, execution_result,
                       status, execution_time, allure_path, created_at
                FROM execution_logs
                ORDER BY created_at DESC
            """)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_scripts_paginated(self, limit, offset):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, case_id, script_name, script_content, created_at, updated_at
                FROM scripts
                ORDER BY id DESC
                LIMIT ? OFFSET ?
            """, (limit, offset))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_scripts_count(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) as total FROM scripts")
            return cursor.fetchone()["total"]

    def save_full_case(self, name, query_content='', case_id=None, priority='中', creator=None, precondition='', expect_result=''):
        """
        保存完整的案例信息（包含前置条件、预期结果）
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # 1. 插入基础信息
            cursor.execute("""
                INSERT INTO cases_msg 
                (case_id, name, query_content, priority, creator, precondition, expect_result, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                case_id,
                name,
                query_content,
                priority,
                creator,
                precondition,
                expect_result,
                self.now(),
                self.now()
            ))
            case_id = cursor.lastrowid
            return case_id

    # ========== 新增：save_script方法（适配web_app.py调用） ==========
    def save_scripts_db(self, script_name, script_content, case_id=None, case_name=None, priority='中', creator=None):
        """
        保存脚本（包含关联案例信息）
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # 检查脚本是否已存在
            cursor.execute("SELECT id FROM scripts WHERE script_name = ?", (script_name,))
            existing = cursor.fetchone()
            
            if existing:
                # 更新脚本
                cursor.execute("""
                    UPDATE scripts 
                    SET script_content = ?, case_id = ?, case_name = ?, 
                        priority = ?, creator = ?, updated_at = ?
                    WHERE script_name = ?
                """, (script_content, case_id, case_name, priority, creator, self.now(), script_name))
                return existing[0]
            else:
                # 新增脚本
                cursor.execute("""
                    INSERT INTO scripts 
                    (script_name, script_content, case_id, case_name, priority, creator, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (script_name, script_content, case_id, case_name, priority, creator, self.now(), self.now()))
                return cursor.lastrowid

    # ========== 新增：补充delete相关方法（web_app.py调用） ==========
    def delete_case_by_id(self, case_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM cases_msg WHERE id = ?", (case_id,))

    def delete_script_by_id(self, script_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM scripts WHERE id = ?", (script_id,))

    def delete_log_by_id(self, log_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM execution_logs WHERE id = ?", (log_id,))

    def delete_xpath_by_key(self, task_key):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM xpath_cache WHERE task_key = ?", (task_key,))

    # ========== 修复：get_all_cases_msg字段映射错误 ==========
    def get_all_cases_msg(self, page=1, limit=10, search=''):
        offset = (page - 1) * limit

        with self.get_connection() as conn:
            cursor = conn.cursor()

            if search:
                cursor.execute("""
                    SELECT id, case_id, name, query_content, priority, creator, precondition, expect_result, created_at, updated_at
                    FROM cases_msg
                    WHERE name LIKE ?
                    ORDER BY created_at DESC
                    LIMIT ? OFFSET ?
                """, (f"%{search}%", limit, offset))
            else:
                cursor.execute("""
                    SELECT id, case_id, name, query_content, priority, creator, precondition, expect_result, created_at, updated_at
                    FROM cases_msg
                    ORDER BY created_at DESC
                    LIMIT ? OFFSET ?
                """, (limit, offset))

            rows = cursor.fetchall()

            # 查询总数
            if search:
                cursor.execute("SELECT COUNT(*) FROM cases_msg WHERE name LIKE ?", (f"%{search}%",))
            else:
                cursor.execute("SELECT COUNT(*) FROM cases_msg")

            total = cursor.fetchone()[0]

            # 转换为字典（修复字段映射错误）
            items = []
            for row in rows:
                items.append({
                    "id": row["id"],
                    "case_id": row["case_id"],
                    "name": row["name"],
                    "query_content": row["query_content"],
                    "priority": row["priority"],
                    "creator": row["creator"],
                    "precondition": row["precondition"],
                    "expect_result": row["expect_result"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"],
                })

            return {
                "items": items,
                "total": total
            }

    def update_execution_status(self, report_id, status, allure_path="", result=""):
            """
            更新执行日志状态，这是前端详情页轮询的关键
            """
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
        """
                    UPDATE execution_logs 
                    SET status = ?, allure_path = ?, execution_result = ?, created_at = ?
                    WHERE report_id = ?
                """
        , (status, allure_path, result, self.now(), report_id))

    def get_script_by_case_id(self, case_id):
        """
        获取指定案例关联的最新脚本内容
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT script_content, script_name FROM scripts 
                WHERE case_id = ? ORDER BY created_at DESC LIMIT 1
            """, (str(case_id),))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_case_detail_with_associations(self, case_id):
        """
        适配前端详情页：一次性查出案例、最新脚本、最新报告以及历史记录
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # 获取基本信息
            cursor.execute("SELECT * FROM cases_msg WHERE id = ?", (case_id,))
            case = cursor.fetchone()
            if not case: return None
            
            res = dict(case)
            # 字段名适配前端：caseInfo.expectedResult -> expect_result
            res['expectedResult'] = res.get('expect_result')
            res['createdAt'] = res.get('created_at')

            # 获取最新脚本
            cursor.execute("SELECT id as scriptId, status, script_name FROM scripts WHERE case_id = ? ORDER BY created_at DESC LIMIT 1", (str(case_id),))
            res['currentScript'] = dict(cursor.fetchone()) if cursor.rowcount > 0 else None

            # 获取最新报告 (status 必须是 running/completed/failed)
            cursor.execute("SELECT id, status, report_id, created_at as executedAt FROM execution_logs WHERE case_id = ? ORDER BY created_at DESC LIMIT 1", (str(case_id),))
            row = cursor.fetchone()
            res['currentReport'] = dict(row) if row else None
            
            return res
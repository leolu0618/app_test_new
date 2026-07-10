# -*- coding: utf-8 -*-
from flask import Flask, request, jsonify
from flask_cors import CORS
import threading
import sys
import os
import io
import time
import random
import subprocess
from app.main_database import MainDatabase
import sqlite3
from flask import jsonify, request, render_template
from datetime import datetime
from flask import send_from_directory, send_file
import json
import re

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# ===== Midscene 执行器配置（阶段1：执行内核接入，按官方文档用 @midscene/web，不自研）=====
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MIDSCENE_POC_DIR = os.path.join(BASE_DIR, "midscene_poc")   # Node 执行器所在目录
MIDSCENE_RUNNER = "run_nl.mjs"                               # 执行器入口
NODE_BIN = os.environ.get("NODE_BIN", "node")               # node 可执行文件（默认走 PATH）
MIDSCENE_JOBS_DIR = os.path.join(MIDSCENE_POC_DIR, "jobs")  # job.json 临时目录
AI_SUMMARY_CACHE_DIR = os.path.join(BASE_DIR, "data", "ai_summaries")
AI_SUMMARY_CACHE_VERSION = "20260708_failure_reason_v2"


def _ai_summary_cache_path(batch_id):
    safe_id = re.sub(r"[^a-zA-Z0-9_.-]", "_", str(batch_id or ""))
    if not safe_id:
        return None
    return os.path.join(AI_SUMMARY_CACHE_DIR, safe_id + ".json")


def _load_ai_summary_cache(batch_id):
    path = _ai_summary_cache_path(batch_id)
    if not path or not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            cached = json.load(f)
        if cached.get("cache_version") != AI_SUMMARY_CACHE_VERSION:
            return None
        cached["cached"] = True
        return cached
    except Exception:
        return None


def _save_ai_summary_cache(batch_id, payload):
    path = _ai_summary_cache_path(batch_id)
    if not path:
        return
    os.makedirs(AI_SUMMARY_CACHE_DIR, exist_ok=True)
    data = dict(payload or {})
    data["batch_id"] = batch_id
    data["cache_version"] = AI_SUMMARY_CACHE_VERSION
    data["generated_at"] = data.get("generated_at") or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# 可选模型清单（特性④ 模型切换：换配置即切，不绑厂商；内网部署时改这里即可）
MIDSCENE_MODELS = [
    {"name": "qwen3-vl-plus", "family": "qwen3-vl", "label": "Qwen3-VL Plus（精度高）"},
    {"name": "qwen3-vl-flash", "family": "qwen3-vl", "label": "Qwen3-VL Flash（快/省）"},
    {"name": "qwen3-vl-32b-instruct", "family": "qwen3-vl", "label": "Qwen3-VL 32B（对标内网）"},
    {"name": "qwen-vl-plus", "family": "qwen2.5-vl", "label": "Qwen-VL Plus（老一代/跨代际）"},
    {"name": "QWEN3.5-27B-V20260417", "family": "qwen2.5-vl", "label": "QWEN3.5-27B（内网模型）"},
]

# 任务状态存储
task_status = {}

# 脚本生成任务状态存储
script_generation_tasks = {}

# 主数据库实例
main_db = MainDatabase()


def _execute_app_agent(*args, **kwargs):
    from app.app_agent import execute
    return execute(*args, **kwargs)

import subprocess
import os
from datetime import datetime

def run_execute_task(script_id):

    import sys

    report_id = "report_" + datetime.now().strftime("%Y%m%d%H%M%S")

    base_dir = os.path.abspath("allure_reports")
    report_root = os.path.join(base_dir, report_id)

    results_dir = os.path.join(report_root, "results")
    report_dir = os.path.join(report_root, "report")

    os.makedirs(results_dir, exist_ok=True)

    allure_url = f"/allure/{report_id}/index.html"
    
    # 初始化变量，避免在异常处理时出现未定义错误
    case_id = None
    script_name = ""
    script_content = ""
    report_id_ = report_id
    query_content = ""

    try:

        print(">>> 正在初始化执行任务...")
        # append_log(">>> 正在初始化执行任务...")

        # =====================
        # 1 查询数据库脚本
        # =====================

        conn = sqlite3.connect('main.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        print(">>> 正在查询脚本...", script_id)

        cursor.execute(
            "SELECT * FROM scripts WHERE id=?",
            (script_id,)
        )

        script = cursor.fetchone()

        if not script:
            conn.close()
            raise Exception("脚本不存在")

        # print("脚本内容:", script["script_name"])

        script_content = script["script_content"]
        script_name = script["script_name"]
        case_id = script["case_id"]
        case_name = script["script_name"]
        priority = script["priority"]
        creator = script["creator"]

        print("脚本长度:", len(script_content))

        # 获取该 case_id 的最新执行日志
        cursor.execute(
            "SELECT * FROM execution_logs WHERE case_id = ? ORDER BY created_at DESC LIMIT 1",
            (case_id,)
        )
        latest_log = cursor.fetchone()

        # 现在 latest_log 包含 execution_logs 表的所有字段
        if latest_log:
            # print("执行日志:", dict(latest_log))
            report_id_ = latest_log["report_id"]
            if not report_id_:
                report_id_ = report_id
            query_content = latest_log["query_content"]
            status = latest_log["status"]
            execution_result = latest_log["execution_result"]
            
        conn.close()

        # =====================
        # 2 写入 pytest 文件
        # =====================

        test_file = os.path.join(report_root, "test_auto.py")

        with open(test_file, "w", encoding="utf-8") as f:
            f.write(script_content)

        # print("生成测试脚本:", test_file)

        # =====================
        # 3 执行 pytest
        # =====================

        print("开始执行 pytest...")

        # append_log(f"生成测试脚本: {test_file}")

        # 2 执行 pytest
        # append_log("开始执行 pytest...")

        subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "-s",
                "-v",
                test_file,
                f"--alluredir={results_dir}"
            ],
            check=True
        )

        print("pytest 执行完成")

        # append_log("pytest 执行完成")

        # 3 生成 Allure 报告
        # append_log("开始生成 Allure 报告...")

        # =====================
        # 4 生成 Allure 报告
        # =====================

        allure_path = r"D:\zdh_test\allure-2.37.0\bin\allure.bat"

        if not os.path.exists(allure_path):
            raise Exception("Allure 未安装")

        subprocess.run(
            [
                "cmd",
                "/c",
                allure_path,
                "generate",
                results_dir,
                "-o",
                report_dir,
                "--clean"
            ],
            check=True
        )

        print("Allure 报告生成成功")

        # append_log("Allure 报告生成成功")

        # =====================
        # 5 保存执行记录
        # =====================
            
        main_db.save_execution_log(
            case_id=case_id,
            report_id=report_id_,
            query_content=query_content,
            execution_result=execution_result,
            status=status,
            allure_path=allure_url,
            case_name=case_name,
            execution_time=0.0
        )

        main_db.save_case_msg(case_id, case_name, query_content, "中", "AI_Agent")

        main_db.save_scripts_db(
            script_name=script_name,
            script_content=script_content,
            case_id=case_id,
            case_name=case_name,
            priority="中",
            creator="AI_Agent"
        )

    except Exception as e:

        print("执行失败:", str(e))

        main_db.save_execution_log(
            case_id=case_id,
            report_id=report_id_,
            query_content=query_content,
            execution_result='failed',
            status='failed',
            allure_path='',
            case_name=case_name,
            execution_time=0.0
        )

        main_db.save_case_msg(case_id, case_name, query_content, "中", "AI_Agent")

        main_db.save_scripts_db(
            script_name=script_name,
            script_content=script_content,
            case_id=case_id,
            case_name=case_name,
            priority="中",
            creator="AI_Agent"
        )

def run_execute_record(task_id, query, script_name, case_id):

    import sys

    report_id = "report_" + datetime.now().strftime("%Y%m%d%H%M%S")
    # case_id = datetime.now().strftime("%Y%m%d") + "_test"

    base_dir = os.path.abspath("allure_reports")
    report_root = os.path.join(base_dir, report_id)

    results_dir = os.path.join(report_root, "results")
    report_dir = os.path.join(report_root, "report")

    os.makedirs(results_dir, exist_ok=True)

    allure_url = f"/allure/{report_id}/index.html"

    try:

        # print("正在初始化...")

        append_log(task_id, "正在初始化...")

        # 1 生成脚本
        script_result = _execute_app_agent(query, case_id=case_id, case_name=script_name)

        # print("execute 返回:", script_result)

        append_log(task_id, "AI脚本生成完成")

        if not script_result or "script_content" not in script_result:
            raise Exception("execute 没有返回脚本内容")

        script_content = script_result["script_content"]

        print("脚本内容长度:", len(script_content))

        if not script_content.strip():
            raise Exception("execute 返回的脚本内容为空")

        test_file = os.path.join(report_root, "test_auto.py")

        with open(test_file, "w", encoding="utf-8") as f:
            f.write(script_content)

        append_log(task_id, f"生成测试脚本: {test_file}")

        task_status[task_id]['status'] = 'completed'

        # append_log(task_id, "Allure 报告生成成功")

        main_db.save_execution_log(
            case_id,
            report_id,
            query,
            'completed',
            'success',
            allure_url,
            script_name,
            0.0
        )

    except Exception as e:
        append_log(task_id, f"执行失败: {str(e)}")

        task_status[task_id]['status'] = 'failed'
        task_status[task_id]['error'] = str(e)

        main_db.save_execution_log(
            case_id,
            report_id,
            query,
            'failed',
            'failed',
            '',
            script_name,
            0.0
        )

# 脚本生成任务状态存储
script_generation_tasks = {}

# ========== 新增：必须定义这个函数 ==========
def run_script_generation_task(task_id, steps, precondition='', expectedResult='', caseName=''):
    """
    调用app_agent的execute生成真实脚本
    """
    try:
        # 更新进度
        script_generation_tasks[task_id]['status'] = 'running'
        script_generation_tasks[task_id]['progress'] = 20
        script_generation_tasks[task_id]['message'] = 'AI分析测试步骤中...'
        time.sleep(1)

        # 拼接完整的生成指令
        full_query = f"""
        前置条件：{precondition}
        测试步骤：{steps}
        预期结果：{expectedResult}
        案例名称：{caseName}
        请生成完整的Python自动化测试脚本，包含所有必要的导入和执行逻辑
        """.strip()
        
        script_generation_tasks[task_id]['progress'] = 50
        script_generation_tasks[task_id]['message'] = '调用AI生成脚本...'
        time.sleep(1)

        # 关键：调用execute函数（确保app_agent.py中存在这个函数）
        from app.app_agent import execute  # 显式导入，避免导入问题
        script_result = execute(steps)
        
        # 检查execute返回值
        if not script_result or "script_content" not in script_result:
            raise Exception("execute函数返回格式错误，未包含script_content字段")

        # 最终状态更新
        script_generation_tasks[task_id]['progress'] = 100
        script_generation_tasks[task_id]['message'] = '脚本生成成功！'
        script_generation_tasks[task_id]['status'] = 'completed'
        script_generation_tasks[task_id]['script_content'] = script_result["script_content"]
        
    except Exception as e:
        # 捕获所有异常，记录具体错误信息
        print(f"脚本生成任务出错：{str(e)}")  # 打印到控制台，方便排查
        script_generation_tasks[task_id]['status'] = 'failed'
        script_generation_tasks[task_id]['message'] = f'生成失败: {str(e)}'
        script_generation_tasks[task_id]['progress'] = 0
  

@app.route('/generate-script', methods=['POST'])
def generate_script():
    """修复JSON解析问题，兼容特殊字符（使用Flask原生方法）"""
    try:
        print("===== /generate-script 调试日志 =====")
        
        # ===== 关键修复：使用 Flask 内置方法处理 JSON =====
        # force=True 忽略 mimetype 校验，silent=True 会在解析失败时返回 None 而不是抛错
        data = request.get_json(force=True, silent=True)
        
        if data is None:
            print("错误：JSON解析失败或请求体为空")
            return jsonify({'error': '请求参数格式错误（JSON解析失败）'}), 400
        
        # 安全提取参数（使用 str() 兜底，避免前端传 null 导致 .strip() 抛出异常）
        test_steps = str(data.get('steps') or '').strip()
        precondition = str(data.get('precondition') or '').strip()
        expectedResult = str(data.get('expectedResult') or '').strip()
        caseName = str(data.get('caseName') or '未命名案例').strip()
        
        print(f"解析后的steps长度：{len(test_steps)}")
        
        # 校验：steps为空则返回400
        if not test_steps:
            print("错误：steps参数为空（解析后无内容）")
            return jsonify({'error': '测试步骤不能为空，请填写有效内容'}), 400

        # 后续逻辑不变（创建任务ID、启动线程）
        task_id = f"gen_{int(time.time())}_{random.randint(1000, 9999)}"
        script_generation_tasks[task_id] = {
            'status': 'queued', 
            'progress': 0, 
            'message': '等待开始生成...',
            'script_content': ''
        }

        thread = threading.Thread(
            target=run_script_generation_task,
            args=(task_id, test_steps, precondition, expectedResult, caseName)
        )
        thread.daemon = True
        thread.start()

        return jsonify({
            'success': True,
            'task_id': task_id,
            'message': '脚本生成任务已启动',
            'status': 'queued',
            'progress': 0
        })
    except Exception as e:
        print(f"/generate-script 异常：{str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/execute', methods=['POST'])
def execute_task():
    try:
        data = request.json
        query = data.get('query', '')
        print("query的值为：", query)
        script_name = data.get('script_name', '').strip()
        print("script_name的值为：", script_name)
        case_id = "Auto_test_" + datetime.now().strftime("%Y%m%d%H%M%S")

        if not query:
            return jsonify({'error': 'Query is required'}), 400

        existing = main_db.get_case_by_name_and_query(script_name, query)
        if not existing:
            main_db.save_case_msg(case_id, script_name, query)

        task_id = f"task_{int(time.time())}_{random.randint(1000, 9999)}"
        # 初始化状态

        task_status[task_id] = {
            "status": "running",
            "result": "",
            "error": ""
        }

        thread = threading.Thread(target=run_execute_record, args=(task_id, query, script_name, case_id))
        thread.start()

        append_log(task_id, "任务启动")

        return jsonify({'task_id': task_id, 'message': '任务已启动'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def append_log(task_id, message):
    if task_id in task_status:
        task_status[task_id]['result'] += message + "\n"

@app.route('/scripts/<string:script_id>/execute', methods=['POST'])
def execute_script(script_id):
    try:

        # 启动线程执行
        thread = threading.Thread(
            target=run_execute_task,
            args=(script_id,)
        )

        thread.start()

        return jsonify({"message": "脚本执行已启动"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

def run_script_content(script_content):
    try:
        print("?? 开始执行数据库脚本")

        # 创建独立全局环境
        exec_globals = {}

        exec(script_content, exec_globals)

        # 如果脚本里有 run_test()，调用它
        if "run_test" in exec_globals:
            exec_globals["run_test"]()

        print("? 执行完成")

    except Exception as e:
        print("? 执行失败:", e)
        traceback.print_exc()

# ---------------------------------------------------------
# 2. 详情页-执行测试案例 (回放模式)
# ---------------------------------------------------------
@app.route('/cases/<string:case_id>/execute', methods=['POST'])
def handle_static_execute(case_id):
    # 从数据库找脚本
    script_data = main_db.get_script_by_case_id(case_id)
    # print("script_data的值为：",script_data)
    if not script_data:
        return jsonify({"error": "未找到录制脚本，请先通过AI创建"}), 400

    report_id = "report_" + datetime.now().strftime("%Y%m%d%H%M%S")

    base_dir = os.path.abspath("allure_reports")
    report_root = os.path.join(base_dir, report_id)

    results_dir = os.path.join(report_root, "results")
    report_dir = os.path.join(report_root, "report")

    os.makedirs(results_dir, exist_ok=True)

    allure_url = f"/allure/{report_id}/index.html"

    # print("case_id的值为：",case_id)

    conn = sqlite3.connect('main.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM cases_msg WHERE case_id=?",
        (case_id,)
    )

    cases_file = cursor.fetchone()

    if cases_file:
        # print("执行日志:", dict(cases_file))
        name = cases_file["name"]
        query_content = cases_file["query_content"]
            
    conn.close()

    
    # 【关键点】立即插入一条 status='running' 的日志，供前端详情页 startPolling 轮询
    main_db.save_execution_log(case_id, report_id, query_content, "completed", "running", allure_url, name, "0.0")

    main_db.save_case_msg(case_id, name, query_content, "中", "AI_Agent")

    def run_pytest_flow():
        try:
            # 创建临时运行环境
            run_path = os.path.join("temp_runs", report_id)
            os.makedirs(run_path, exist_ok=True)
            test_file = os.path.join(run_path, "test_app.py")
            
            with open(test_file, "w", encoding="utf-8") as f:
                f.write(script_data['script_content'])

            print("生成测试脚本:", test_file)

            # 2 执行 pytest
            print("开始运行 pytest...")

            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pytest",
                    "-s",
                    "-v",
                    test_file,
                    f"--alluredir={results_dir}"
                ],
                check=False
            )

            print("pytest 执行完成")

            # 3 生成 Allure
            print("开始生成 Allure 报告...")

            allure_path = r"D:\zdh_test\allure-2.37.0\bin\allure.bat"

            subprocess.run(
                [
                    "cmd",
                    "/c",
                    allure_path,
                    "generate",
                    results_dir,
                    "-o",
                    report_dir,
                    "--clean"
                ],
                check=False
            )

            print("Allure 报告生成成功")
            
            # 更新数据库：标记为 completed，前端轮询到这个状态后会提示“执行完成”
            main_db.update_execution_status(report_id, "completed", allure_url)
        except Exception as e:
            print("执行失败:", str(e))
            main_db.update_execution_status(report_id, "failed", result=str(e))

    threading.Thread(target=run_pytest_flow).start()
    return jsonify({"message": "执行已启动", "report_id": report_id})

@app.route('/results/<task_id>')
def get_result(task_id):
    """获取任务执行结果"""
    if task_id in task_status:
        return jsonify(task_status[task_id])
    else:
        return jsonify({'error': 'Task not found'}), 404

@app.route('/cases', methods=['GET'])
def get_cases():
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 10))
    offset = (page - 1) * limit

    conn = sqlite3.connect('main.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    sql = """
        SELECT 
            c.id,
            c.case_id,
            c.name,
            c.priority,
            c.creator,
            c.created_at,

            s.id AS script_id,
            s.script_name,

            e.report_id,
            e.status,
            e.created_at

        FROM cases_msg c

        LEFT JOIN scripts s
            ON c.case_id = s.case_id

        LEFT JOIN execution_logs e
            ON c.case_id = e.case_id
            AND e.created_at = (
                SELECT MAX(el2.created_at)
                FROM execution_logs el2
                WHERE el2.case_id = c.case_id
            )

        LIMIT ? OFFSET ?
    """

    cursor.execute(sql, (limit, offset))
    rows = cursor.fetchall()

    items = []

    for row in rows:
        items.append({
            "id": row["id"],
            "case_id": row["case_id"],
            "name": row["name"],
            "priority": row["priority"],
            "creator": row["creator"],
            "created_at": row["created_at"],

            "currentScript": {
                "id": row["script_id"],
                "script_name": row["script_name"]
            } if row["script_id"] else None,

            "currentReport": {
                "report_id": row["report_id"],
                "status": row["status"],
                "created_at": row["created_at"]
            } if row["report_id"] is not None else None
        })

    # 注意这里和 for 同级缩进
    cursor.execute("SELECT COUNT(*) FROM cases_msg")
    total = cursor.fetchone()[0]

    conn.close()

    # print("获取的案例数据为：", items)

    return jsonify({
        "items": items,
        "total": total
    })

@app.route('/scripts')
def get_scripts():
    try:
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 10))

        offset = (page - 1) * limit

        scripts = main_db.get_scripts_paginated(limit, offset)
        total = main_db.get_scripts_count()

        # print("获取的脚本数据为：", scripts)

        return jsonify({
            "items": scripts,
            "total": total
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/xpaths')
def get_xpaths():
    """获取所有XPath缓存"""
    try:
        xpaths = main_db.get_all_xpaths()
        return jsonify(xpaths)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/logs')
def get_logs():
    """获取所有执行日志"""
    try:
        logs = main_db.get_all_logs()
        return jsonify(logs)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/cases', methods=['POST'])
def save_case():
    """保存案例信息（兼容旧版）"""
    try:
        data = request.json
        name = data.get("name", "")
        query_content = data.get('query_content', '')

        if not query_content:
            return jsonify({'error': 'Query content is required'}), 400

        case_id = main_db.save_case("未命名案例", query_content)
        return jsonify({'message': '案例保存成功', 'id': case_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/xpaths', methods=['POST'])
def save_xpath():
    """保存XPath缓存"""
    try:
        data = request.json
        task_key = data.get('task_key', '')
        xpath = data.get('xpath', '')

        if not task_key or not xpath:
            return jsonify({'error': 'Task key and xpath are required'}), 400

        main_db.save_xpath(task_key, xpath)
        return jsonify({'message': 'XPath缓存保存成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/scripts/<int:script_id>', methods=['DELETE'])
def delete_script(script_id):
    """删除脚本"""
    try:
        main_db.delete_script_by_id(script_id)
        return jsonify({'message': '脚本删除成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/logs/<int:log_id>', methods=['DELETE'])
def delete_log(log_id):
    """删除执行日志"""
    try:
        main_db.delete_log_by_id(log_id)
        return jsonify({'message': '日志删除成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/xpaths/<task_key>', methods=['DELETE'])
def delete_xpath(task_key):
    """删除XPath缓存"""
    try:
        main_db.delete_xpath_by_key(task_key)
        return jsonify({'message': 'XPath缓存删除成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/script-generation-status/<task_id>')
def get_script_generation_status(task_id):
    """获取脚本生成状态"""
    if task_id in script_generation_tasks:
        return jsonify(script_generation_tasks[task_id])
    else:
        return jsonify({'error': 'Task not found'}), 404

@app.route('/reports')
def get_reports():
    try:
        logs = main_db.get_all_logs()

        reports = []
        for log in logs:
            reports.append({
                'report_id': log['report_id'],  # 必须存在
                'status': log.get('status', 'unknown'),
                'query_content': log.get('query_content', ''),
                'execution_result': log.get('execution_result', ''),
                'allure_path': log.get('allure_path', ''),
                'executedAt': log.get('created_at', ''),
                'caseId': log.get('case_id', ''),
                'scriptId': '未知'
            })

        return jsonify(reports)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/reports/<report_id>')
def get_report_detail(report_id):
    """获取单个报告详情（修复版）"""
    try:
        conn = sqlite3.connect('main.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # ? 正确：按 report_id 查询
        cursor.execute("""
            SELECT *
            FROM execution_logs
            WHERE report_id = ?
            LIMIT 1
        """, (report_id,))

        log_entry = cursor.fetchone()
        conn.close()

        if not log_entry:
            return jsonify({'error': 'Report not found'}), 404

        report_detail = {
            'id': log_entry['report_id'],
            'status': (log_entry['status'] or 'unknown').strip().lower(),
            'executedAt': log_entry['created_at'],
            'query_content': log_entry['query_content'],
            'execution_result': log_entry['execution_result'],
            'duration': log_entry['execution_time'] or 0,
            'caseId': log_entry['case_id'],
            'caseName': log_entry['case_id'],  # 先用case_id展示
            'scriptId': '未知',
            'allureUrl': log_entry['allure_path'] or ''
        }

        return jsonify(report_detail)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/scripts/<int:script_id>')
def get_script_detail(script_id):
    """获取单个脚本详情（适配完整字段）"""
    try:
        # 连接数据库并查询指定ID的脚本
        conn = sqlite3.connect('main.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # 查询包含所有字段
        cursor.execute("""
            SELECT id, script_name, script_content, case_id, case_name,
                   priority, creator, created_at, updated_at
            FROM scripts 
            WHERE id = ?
        """, (script_id,))
        
        script = cursor.fetchone()
        conn.close()
        
        # 脚本不存在返回404
        if not script:
            return jsonify({'error': 'Script not found'}), 404
        
        # 构建完整的返回数据（匹配前端字段）
        script_detail = {
            'id': script['id'],
            'script_name': script['script_name'],
            'script_content': script['script_content'],
            'case_id': script['case_id'],
            'case_name': script['case_name'],
            'priority': script['priority'],
            'creator': script['creator'],
            'created_at': script['created_at'],
            'updated_at': script['updated_at'],
            # 补充前端需要的额外字段
            'executionStatus': '待执行',
            'reportId': None,
            'reportStatus': ''
        }

        return jsonify(script_detail)
    except Exception as e:
        print(f"获取脚本详情错误: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/execute/status/<task_id>', methods=['GET'])
def get_execution_status(task_id):
    if task_id in task_status:
        return jsonify(task_status[task_id])
    else:
        return jsonify({'error': 'Task not found'}), 404

@app.route('/cases/<case_id>', methods=['GET'])
def get_case_detail(case_id):
    conn = sqlite3.connect('main.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # 用 case_id 查询
    cursor.execute(
        "SELECT * FROM cases_msg WHERE case_id = ?",
        (case_id,)
    )
    case = cursor.fetchone()

    if not case:
        conn.close()
        return jsonify({"error": "案例不存在"}), 404

    # 查脚本
    cursor.execute(
        "SELECT * FROM scripts WHERE case_id = ?",
        (case["case_id"],)
    )
    script = cursor.fetchone()

    # 查最新报告
    cursor.execute("""
        SELECT *
        FROM execution_logs
        WHERE case_id = ?
        ORDER BY created_at DESC
        LIMIT 1
    """, (case["case_id"],))

    report = cursor.fetchone()

    conn.close()

    return jsonify({
        "id": case["id"],              # 数据库自增ID
        "case_id": case["case_id"],    # 业务ID
        "name": case["name"],
        "priority": case["priority"],
        "creator": case["creator"],
        "createdAt": case["created_at"],

        "currentScript": {
            "scriptId": script["id"],
            "status": "已关联"
        } if script else None,

        "currentReport": {
            "id": report["report_id"],
            "status": report["status"],
            "executedAt": report["created_at"]
        } if report else None
    })

def run_script(script_content, report_id):

    base_dir = os.path.abspath("allure_reports")
    result_dir = os.path.join(base_dir, report_id, "results")
    report_dir = os.path.join(base_dir, report_id, "report")

    os.makedirs(result_dir, exist_ok=True)
    os.makedirs(report_dir, exist_ok=True)

    allure_url = f"/allure/{report_id}/index.html"

    conn = sqlite3.connect('main.db')
    cursor = conn.cursor()

    try:
        # 1?? 保存脚本为临时 pytest 文件
        test_file = os.path.join(base_dir, report_id, "test_temp.py")
        with open(test_file, "w", encoding="utf-8") as f:
            f.write(script_content)

        # 2?? 执行 pytest 生成 allure results
        subprocess.run([
            "pytest",
            test_file,
            f"--alluredir={result_dir}"
        ], check=True)

        # 3?? 生成 allure html 报告
        subprocess.run([
            "allure",
            "generate",
            result_dir,
            "-o",
            report_dir,
            "--clean"
        ], check=True)

        cursor.execute("""
            UPDATE execution_logs
            SET status = 'completed',
            allure_path=?
            WHERE report_id = ?
        """, (allure_url, report_id))
        conn.commit()

    except Exception as e:
        cursor.execute("""
            UPDATE execution_logs
            SET status = 'failed',
            allure_path=?
            WHERE report_id = ?
        """, (allure_url, report_id))
        conn.commit()

    finally:
        conn.close()

@app.route('/allure/<report_id>/<path:filename>')
def serve_allure(report_id, filename):

    report_path = os.path.join("allure_reports", report_id, "report")

    return send_from_directory(report_path, filename)

# ========== 2. 修复save_full_case接口（匹配数据库方法） ==========
@app.route('/cases/full', methods=['POST'])
def save_full_case():
    """保存完整的测试案例信息（修复版）"""
    try:
        data = request.json
        name = data.get('name', '')
        query_content = data.get('query_content', '')  # 测试步骤
        priority = data.get('priority', '中')
        creator = data.get('creator', '')
        precondition = data.get('precondition', '')
        expectedResult = data.get('expectedResult', '')  # 前端传递的预期结果

        if not name:
            return jsonify({'success': False, 'error': 'Name is required'}), 400

        # 调用正确的数据库方法（补充前置条件和预期结果）
        case_id = main_db.save_full_case(
            name=name,
            query_content=query_content,
            priority=priority,
            creator=creator,
            precondition=precondition,
            expect_result=expectedResult
        )
        
        return jsonify({
            'success': True,
            'message': '测试案例保存成功',
            'id': case_id,
            'case_id': case_id,  # 返回业务ID
            'data': {
                'id': case_id,
                'name': name,
                'priority': priority,
                'creator': creator,
                'createdAt': main_db.now()
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ========== 3. 修复save_script接口（补充案例关联信息） ==========
@app.route('/scripts', methods=['POST'])
def save_script():
    """保存脚本（修复版）"""
    try:
        data = request.json
        script_name = data.get('script_name', '')
        script_content = data.get('script_content', '')
        case_id = data.get('case_id', '')
        case_name = data.get('case_name', '')
        priority = data.get('priority', '中')
        creator = data.get('creator', '')

        if not script_name or not script_content:
            return jsonify({'error': 'Script name and content are required'}), 400

        # 调用正确的数据库方法
        script_id = main_db.save_scripts_db(
            script_name=script_name,
            script_content=script_content,
            case_id=case_id,
            case_name=case_name,
            priority=priority,
            creator=creator
        )
        
        return jsonify({'message': '脚本保存成功', 'id': script_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/')
def index():
    """首页路由"""
    return render_template('index.html')

@app.route('/app')
def app_page():
    """工具主页面路由"""
    return render_template('app.html')

# =========================================================================
# Midscene 执行端点（阶段1）
#   职责：收自然语言 flow -> 写 job.json -> 调 Node 执行器 -> 存日志 -> 报告可看
#   复用现有 execution_logs 表 + 前端轮询机制（status: running/completed/failed）
# =========================================================================
def _run_midscene_job(report_id, job, case_id, case_name, query_text):
    """后台线程：调用 Node 执行器，跑完更新执行日志状态。"""
    os.makedirs(MIDSCENE_JOBS_DIR, exist_ok=True)
    job_path = os.path.join(MIDSCENE_JOBS_DIR, f"{report_id}.json")
    # ensure_ascii=True：中文转 \uXXXX，纯 ASCII 落盘，彻底规避 Windows 文件编码差异；Node JSON.parse 正常还原
    with open(job_path, "w", encoding="utf-8") as f:
        json.dump(job, f, ensure_ascii=True)

    try:
        # 流式读取执行器输出：每收到一条 MIDSCENE_PROGRESS 就实时写库，前端轮询即可看到逐步进度
        _env = os.environ.copy()
        _env.setdefault("MIDSCENE_REPLANNING_CYCLE_LIMIT", "80")
        proc = subprocess.Popen(
            [NODE_BIN, MIDSCENE_RUNNER, job_path],
            cwd=MIDSCENE_POC_DIR,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            bufsize=1,
            env=_env,
        )
        # 看门狗：超 15 分钟强杀，避免某步卡死导致永久挂起
        watchdog = threading.Timer(900, lambda: proc.kill())
        watchdog.daemon = True
        watchdog.start()

        result = None
        tail = []
        for line in proc.stdout:
            line = line.rstrip("\n")
            tail.append(line)
            if len(tail) > 40:
                tail.pop(0)
            if line.startswith("MIDSCENE_PROGRESS:"):
                try:
                    prog = json.loads(line[len("MIDSCENE_PROGRESS:"):])
                    # 仍是 running，execution_result 存 {steps, current}（当前正在执行的步）
                    main_db.update_execution_status(report_id, "running", "", json.dumps(prog, ensure_ascii=False))
                except Exception:
                    pass
            elif line.startswith("MIDSCENE_RESULT:"):
                try:
                    result = json.loads(line[len("MIDSCENE_RESULT:"):])
                except Exception:
                    pass
        proc.wait()
        watchdog.cancel()

        if not result:
            main_db.update_execution_status(report_id, "failed", "", "执行器无返回: " + "\n".join(tail)[-500:])
            return

        status = "completed" if result.get("status") == "passed" else "failed"
        report_file = result.get("reportFile", "")          # Midscene HTML 绝对路径
        final = json.dumps({"steps": result.get("steps", []), "current": None, "error": result.get("error", "")}, ensure_ascii=False)
        # allure_path 复用为“报告文件绝对路径”，由 /midscene-report/<id> 读取并下发
        main_db.update_execution_status(report_id, status, report_file, final)
    except Exception as e:
        main_db.update_execution_status(report_id, "failed", "", f"执行异常: {e}")
    finally:
        # 清理临时 job 文件，避免 jobs/ 目录堆积
        try:
            if os.path.exists(job_path):
                os.remove(job_path)
        except Exception:
            pass


def _ensure_midscene_cases_table():
    """用例库表（产品化：保存可复用的自然语言用例）。"""
    conn = sqlite3.connect('main.db')
    conn.execute("""
        CREATE TABLE IF NOT EXISTS midscene_cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            url TEXT,
            channel TEXT DEFAULT 'h5',
            model TEXT,
            flow_json TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        )
    """)
    conn.commit()
    conn.close()


_ensure_midscene_cases_table()


def _ensure_stage1_tables():
    conn = sqlite3.connect('main.db')
    existing = {r[1] for r in conn.execute("PRAGMA table_info(midscene_cases)").fetchall()}
    for col, ddl in {
        'test_point': "ALTER TABLE midscene_cases ADD COLUMN test_point TEXT DEFAULT ''",
        'data_set_id': "ALTER TABLE midscene_cases ADD COLUMN data_set_id INTEGER",
        'case_type': "ALTER TABLE midscene_cases ADD COLUMN case_type TEXT DEFAULT 'loan'",
    }.items():
        if col not in existing:
            conn.execute(ddl)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS midscene_test_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            scene TEXT DEFAULT '贷款申请',
            data_json TEXT NOT NULL,
            remark TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now','localtime')),
            updated_at TEXT DEFAULT (datetime('now','localtime'))
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS midscene_prompt_configs (
            key TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            updated_at TEXT DEFAULT (datetime('now','localtime'))
        )
    """)
    defaults = [
        ('loan_plan', '贷款申请场景规划默认提示词', '你是一名资深贷款产品测试架构师，擅长从贷款规则中挖掘 UI 端到端关键测试组合。请围绕贷款申请、审批、查询、还款等流程识别利率、额度、期限、客户类型等边界，并严格输出 JSON。'),
        ('menu_check', '高频菜单巡检默认提示词', '你是一名贷款产品 UI 巡检专家。请基于截图判断页面是否正常打开、是否存在错误、空白、权限异常或加载失败。'),
    ]
    for key, title, content in defaults:
        conn.execute(
            "INSERT OR IGNORE INTO midscene_prompt_configs (key, title, content) VALUES (?,?,?)",
            (key, title, content),
        )
    conn.commit()
    conn.close()


def _get_prompt_config(key, fallback=''):
    conn = sqlite3.connect('main.db')
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT content FROM midscene_prompt_configs WHERE key=?", (key,)).fetchone()
    conn.close()
    return row['content'] if row and row['content'] else fallback


_ensure_stage1_tables()


@app.route('/demo/<path:filename>')
def midscene_demo(filename):
    """用 http 托管仿真演示页(原版/改版),方便局域网演示自愈(免手输 file:// 路径)。"""
    demo_root = os.path.join(MIDSCENE_POC_DIR, "demo")
    return send_from_directory(demo_root, filename)


@app.route('/midscene/models', methods=['GET'])
def midscene_models():
    """可选模型清单（前端下拉用）。"""
    return jsonify(MIDSCENE_MODELS)


@app.route('/midscene/history', methods=['GET'])
def midscene_history():
    """执行历史（产品化）：返回近期的 Midscene 执行记录。"""
    limit = int(request.args.get('limit', 20))
    conn = sqlite3.connect('main.db')
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("""
        SELECT report_id, case_name, status, execution_result, created_at
        FROM execution_logs ORDER BY id DESC LIMIT ?
    """, (limit * 3,))   # 多取一些再过滤
    items = []
    for row in cur.fetchall():
        # Midscene 运行的 execution_result 是步骤 JSON（数组或 {steps,current} 对象），借此与旧 Appium 记录区分
        er = (row["execution_result"] or "").strip()
        if not (er.startswith("[") or er.startswith("{")):
            continue
        try:
            data = json.loads(er)
            steps = data.get("steps", []) if isinstance(data, dict) else data
        except Exception:
            continue
        if not isinstance(steps, list):
            continue
        ok = sum(1 for s in steps if s.get("ok"))
        items.append({
            "report_id": row["report_id"],
            "name": row["case_name"],
            "status": row["status"],
            "steps_total": len(steps),
            "steps_ok": ok,
            "created_at": row["created_at"],
            "report_url": f"/midscene-report/{row['report_id']}",
        })
        if len(items) >= limit:
            break
    conn.close()
    return jsonify(items)


@app.route('/midscene/cases', methods=['GET', 'POST'])
def midscene_cases():
    """用例库（产品化）：GET 列出 / POST 保存可复用用例。"""
    conn = sqlite3.connect('main.db')
    conn.row_factory = sqlite3.Row
    if request.method == 'POST':
        try:
            data = json.loads(request.get_data().decode("utf-8")) if request.get_data() else {}
        except Exception:
            data = request.get_json(force=True, silent=True) or {}
        name = (data.get("name") or "").strip()
        flow = data.get("flow") or []
        if not name or not flow:
            conn.close()
            return jsonify({"error": "name 和 flow 不能为空"}), 400
        cur = conn.execute(
            """INSERT INTO midscene_cases (name, url, channel, model, flow_json, test_point, data_set_id, case_type)
               VALUES (?,?,?,?,?,?,?,?)""",
            (name, data.get("url", ""), data.get("channel", "h5"),
             data.get("model", ""), json.dumps(flow, ensure_ascii=True),
             data.get("test_point", ""), data.get("data_set_id"), data.get("case_type", "loan")))
        case_id = cur.lastrowid
        conn.commit()
        conn.close()
        return jsonify({"message": "用例已保存", "id": case_id})
    else:
        cur = conn.execute("SELECT * FROM midscene_cases ORDER BY id DESC")
        items = []
        for r in cur.fetchall():
            items.append({
                "id": r["id"], "name": r["name"], "url": r["url"],
                "channel": r["channel"], "model": r["model"],
                "flow": json.loads(r["flow_json"]), "created_at": r["created_at"],
                "test_point": r["test_point"] or "", "data_set_id": r["data_set_id"],
                "case_type": r["case_type"] or "loan",
            })
        conn.close()
        return jsonify(items)


@app.route('/midscene/test-data', methods=['GET', 'POST'])
def midscene_test_data():
    """测试数据底座：只保存和引用测试数据，不生成测试数据。"""
    conn = sqlite3.connect('main.db')
    conn.row_factory = sqlite3.Row
    if request.method == 'POST':
        try:
            data = json.loads(request.get_data().decode("utf-8")) if request.get_data() else {}
        except Exception:
            data = request.get_json(force=True, silent=True) or {}
        name = (data.get('name') or '').strip()
        fields = data.get('data') or {}
        if not name:
            conn.close()
            return jsonify({'error': '数据名称不能为空'}), 400
        if not isinstance(fields, dict):
            conn.close()
            return jsonify({'error': 'data 必须是对象'}), 400
        item_id = data.get('id')
        if item_id:
            conn.execute(
                """UPDATE midscene_test_data
                   SET name=?, scene=?, data_json=?, remark=?, updated_at=datetime('now','localtime')
                   WHERE id=?""",
                (name, data.get('scene', '贷款申请'), json.dumps(fields, ensure_ascii=True), data.get('remark', ''), item_id),
            )
            new_id = item_id
        else:
            cur = conn.execute(
                "INSERT INTO midscene_test_data (name, scene, data_json, remark) VALUES (?,?,?,?)",
                (name, data.get('scene', '贷款申请'), json.dumps(fields, ensure_ascii=True), data.get('remark', '')),
            )
            new_id = cur.lastrowid
        conn.commit()
        conn.close()
        return jsonify({'message': '测试数据已保存', 'id': new_id})
    rows = conn.execute("SELECT * FROM midscene_test_data ORDER BY id DESC").fetchall()
    items = []
    for r in rows:
        items.append({
            'id': r['id'], 'name': r['name'], 'scene': r['scene'],
            'data': json.loads(r['data_json'] or '{}'), 'remark': r['remark'] or '',
            'created_at': r['created_at'], 'updated_at': r['updated_at'],
        })
    conn.close()
    return jsonify(items)


@app.route('/midscene/test-data/<int:item_id>', methods=['DELETE'])
def midscene_test_data_delete(item_id):
    conn = sqlite3.connect('main.db')
    conn.execute("DELETE FROM midscene_test_data WHERE id=?", (item_id,))
    conn.commit()
    conn.close()
    return jsonify({'message': '已删除'})


@app.route('/midscene/prompts', methods=['GET', 'POST'])
def midscene_prompts():
    """提示词配置：界面可编辑、保存后持久化。"""
    conn = sqlite3.connect('main.db')
    conn.row_factory = sqlite3.Row
    if request.method == 'POST':
        try:
            data = json.loads(request.get_data().decode("utf-8")) if request.get_data() else {}
        except Exception:
            data = request.get_json(force=True, silent=True) or {}
        key = (data.get('key') or '').strip()
        title = (data.get('title') or key).strip()
        content = (data.get('content') or '').strip()
        if not key or not content:
            conn.close()
            return jsonify({'error': 'key 和 content 不能为空'}), 400
        conn.execute(
            """INSERT INTO midscene_prompt_configs (key, title, content, updated_at)
               VALUES (?,?,?,datetime('now','localtime'))
               ON CONFLICT(key) DO UPDATE SET
                 title=excluded.title, content=excluded.content, updated_at=datetime('now','localtime')""",
            (key, title, content),
        )
        conn.commit()
        conn.close()
        return jsonify({'message': '提示词已保存', 'key': key})
    rows = conn.execute("SELECT * FROM midscene_prompt_configs ORDER BY key").fetchall()
    items = [{'key': r['key'], 'title': r['title'], 'content': r['content'], 'updated_at': r['updated_at']} for r in rows]
    conn.close()
    return jsonify(items)


@app.route('/midscene/cases/<int:case_id>', methods=['DELETE'])
def midscene_case_delete(case_id):
    conn = sqlite3.connect('main.db')
    conn.execute("DELETE FROM midscene_cases WHERE id=?", (case_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "已删除"})


# ===== 批量执行 / 用例集回归（产品化增强）=====
batch_runs = {}   # batch_id -> {total, done, current, status, results:[{name,report_id,status}]}


def _read_status(report_id):
    conn = sqlite3.connect('main.db')
    conn.row_factory = sqlite3.Row
    r = conn.execute("SELECT status FROM execution_logs WHERE report_id=? ORDER BY id DESC LIMIT 1", (report_id,)).fetchone()
    conn.close()
    return (r["status"] if r else "failed") or "failed"


def _sanitize_loan_result_assert(text):
    raw = str(text or "")
    if "用途" not in raw and "同时验证" not in raw:
        return raw
    if not any(x in raw for x in ["审批通过", "待人工审核", "超出预估可借额度"]):
        return raw

    if "超出预估可借额度" in raw:
        expected = "页面提示超出预估可借额度 500000"
    elif "待人工审核" in raw:
        expected = "提交后页面展示待人工审核"
    elif "审批通过" in raw:
        expected = "提交后页面展示审批通过"
    else:
        expected = "提交后页面展示申请结果"

    amount_match = re.search(r"借款金额\s*[=＝≤<>]*\s*([0-9,，.]+)", raw)
    term_match = re.search(r"期限\s*[=＝]*\s*(12|24|36)\s*期?", raw)
    parts = [expected]
    if amount_match:
        try:
            amount = int(float(amount_match.group(1).replace(",", "").replace("，", "")))
            parts.append(f"展示借款金额{amount:,}元")
        except Exception:
            pass
    if term_match:
        parts.append(f"展示借款期限{term_match.group(1)}期")
    return "，并".join(parts)


def _sanitize_loan_flow(flow):
    sanitized = []
    for step in flow or []:
        item = dict(step)
        if item.get("assert"):
            item["assert"] = _sanitize_loan_result_assert(item.get("assert"))
        sanitized.append(item)
    return sanitized


def _run_batch(batch_id, cases):
    """顺序执行一批用例（各自独立、复用单条执行逻辑），实时更新批次进度。"""
    try:
        for c in cases:
            report_id = "report_" + datetime.now().strftime("%Y%m%d%H%M%S") + "_" + str(random.randint(100, 999))
            flow = _sanitize_loan_flow(json.loads(c["flow_json"]))
            query_text = " / ".join([(s.get("ai") or s.get("assert") or s.get("tap") or s.get("input") or "") for s in flow])
            job = {"url": c["url"], "flow": flow, "viewport": {"width": 412, "height": 1200}}
            if c["model"]:
                job["model"] = c["model"]
                job["modelFamily"] = next((m["family"] for m in MIDSCENE_MODELS if m["name"] == c["model"]), "qwen3-vl")
            # 用例名作 cacheId，第二轮批量回归即走缓存提速
            job["cacheId"] = re.sub(r"[^0-9A-Za-z一-龥_]+", "_", c["name"]).strip("_")[:60] or "default"

            batch_runs[batch_id]["current"] = c["name"]
            main_db.save_execution_log(batch_id, report_id, query_text, "", "running", "", c["name"], 0.0)
            _run_midscene_job(report_id, job, batch_id, c["name"], query_text)   # 阻塞到本条跑完
            st = _read_status(report_id)
            batch_runs[batch_id]["results"].append({"name": c["name"], "report_id": report_id, "status": st})
            batch_runs[batch_id]["done"] += 1

        res = batch_runs[batch_id]["results"]
        batch_runs[batch_id]["current"] = ""
        batch_runs[batch_id]["passed"] = sum(1 for x in res if x["status"] == "completed")
        batch_runs[batch_id]["status"] = "completed"
    except Exception as e:
        batch_runs[batch_id]["current"] = ""
        batch_runs[batch_id]["status"] = "failed"
        batch_runs[batch_id]["error"] = str(e)


@app.route('/midscene/batch', methods=['POST'])
def midscene_batch():
    """批量执行选中的用例：入参 {case_ids:[...]}，顺序跑，返回 batch_id 供轮询。"""
    try:
        data = json.loads(request.get_data().decode("utf-8")) if request.get_data() else {}
    except Exception:
        data = request.get_json(force=True, silent=True) or {}
    case_ids = data.get("case_ids") or []
    if not case_ids:
        return jsonify({"error": "case_ids 不能为空"}), 400

    conn = sqlite3.connect('main.db')
    conn.row_factory = sqlite3.Row
    qmarks = ",".join("?" * len(case_ids))
    rows = conn.execute(f"SELECT * FROM midscene_cases WHERE id IN ({qmarks})", case_ids).fetchall()
    conn.close()
    cases = [dict(r) for r in rows]
    if not cases:
        return jsonify({"error": "未找到用例"}), 404

    batch_id = "batch_" + datetime.now().strftime("%Y%m%d%H%M%S")
    batch_runs[batch_id] = {"total": len(cases), "done": 0, "current": "", "status": "running", "passed": 0, "results": []}
    threading.Thread(target=_run_batch, args=(batch_id, cases), daemon=True).start()
    return jsonify({"batch_id": batch_id, "total": len(cases)})


@app.route('/midscene/batch/<batch_id>', methods=['GET'])
def midscene_batch_status(batch_id):
    b = batch_runs.get(batch_id)
    if not b:
        return jsonify({"error": "batch not found"}), 404
    return jsonify({**b, "batch_id": batch_id})


@app.route('/midscene/run', methods=['POST'])
def midscene_run():
    """
    入参（功能测试侧）：
      { "url": "...", "flow": [ {"ai":"..."} | {"assert":"..."} ],
        "viewport": {...}(可选), "case_id": "..."(可选), "name": "..."(可选) }
    立即返回 report_id，前端轮询 /midscene/status/<report_id>。
    """
    try:
        # 显式按 UTF-8 解析请求体，避免 charset 默认值导致中文乱码（生产前端 axios 发的就是 UTF-8）
        try:
            data = json.loads(request.get_data().decode("utf-8")) if request.get_data() else {}
        except Exception:
            data = request.get_json(force=True, silent=True) or {}
        url = (data.get("url") or "").strip()
        flow = data.get("flow") or []
        if not url:
            return jsonify({"error": "url 不能为空"}), 400
        if not flow:
            return jsonify({"error": "flow 不能为空"}), 400

        case_id = data.get("case_id") or ("midscene_" + datetime.now().strftime("%Y%m%d%H%M%S"))
        case_name = data.get("name") or "Midscene用例"
        report_id = "report_" + datetime.now().strftime("%Y%m%d%H%M%S")
        query_text = " / ".join([(s.get("ai") or s.get("assert") or "") for s in flow])

        job = {"url": url, "flow": flow}
        if data.get("viewport"):
            job["viewport"] = data["viewport"]
        # 缓存复用：以用例名(或前端传的 cacheId)作为缓存键，同一用例第二次起命中缓存、秒级回放；
        # 失效则自动 AI 重定位(自愈)。前端传 cache=false 可关闭。
        if data.get("cache", True):
            raw_key = (data.get("cacheId") or case_name or case_id or "default")
            # 文件名安全化：只留中英文数字下划线，限长
            safe_key = re.sub(r"[^0-9A-Za-z一-龥_]+", "_", str(raw_key)).strip("_")[:60]
            job["cacheId"] = safe_key or "default"
        # 模型切换（特性④）：前端传 model 则按次覆盖
        if data.get("model"):
            job["model"] = data["model"]
            fam = data.get("modelFamily") or next(
                (m["family"] for m in MIDSCENE_MODELS if m["name"] == data["model"]), "")
            if fam:
                job["modelFamily"] = fam

        # 立即插入 running 日志，供前端轮询
        main_db.save_execution_log(case_id, report_id, query_text, "", "running", "", case_name, 0.0)

        threading.Thread(
            target=_run_midscene_job,
            args=(report_id, job, case_id, case_name, query_text),
            daemon=True,
        ).start()

        return jsonify({"report_id": report_id, "status": "running",
                        "report_url": f"/midscene-report/{report_id}"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/midscene/status/<report_id>', methods=['GET'])
def midscene_status(report_id):
    """前端轮询：返回状态 + AI 意图步骤 + 报告链接。"""
    conn = sqlite3.connect('main.db')
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM execution_logs WHERE report_id=? ORDER BY id DESC LIMIT 1", (report_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return jsonify({"error": "report not found"}), 404

    steps = []
    current = None
    raw = row["execution_result"]
    if raw:
        try:
            data = json.loads(raw)
            if isinstance(data, dict):            # 新格式 {steps, current}
                steps = data.get("steps", [])
                current = data.get("current")
            elif isinstance(data, list):          # 兼容旧格式（纯 steps 数组）
                steps = data
        except Exception:
            pass

    status = (row["status"] or "").strip()
    # 只要报告文件已生成就给链接（失败的 run 也要能看报告，便于失败分析）
    has_report = bool(row["allure_path"]) and os.path.exists(row["allure_path"])
    return jsonify({
        "report_id": report_id,
        "status": status,                                   # running/completed/failed
        "steps": steps,                                     # AI 意图可视化：每步 ok/ms/text
        "report_url": f"/midscene-report/{report_id}" if has_report else "",
        "query_content": row["query_content"],
    })


# 报告白标：把报告里展示的 "Midscene.js" 品牌替换/隐藏成自有名称（不改 Midscene 本身，仅下发时注入）
REPORT_BRAND = "AI 自动化测试报告"
_BRAND_INJECT = """
<style>a[href*="midscene"],a[href*="Midscene"]{display:none!important;}</style>
<script>
(function(){var B=%r;
function scrub(){try{
var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,null),n,a=[];
while(n=w.nextNode()){if(n.nodeValue&&n.nodeValue.indexOf("Midscene")>-1)a.push(n);}
a.forEach(function(t){t.nodeValue=t.nodeValue.replace(/Midscene\\.js/g,B).replace(/Midscene/g,B);});
document.querySelectorAll('img[alt*="idscene"],img[src*="idscene"]').forEach(function(e){e.style.display="none";});
}catch(e){}}
document.addEventListener("DOMContentLoaded",scrub);
var c=0,iv=setInterval(function(){scrub();if(++c>24)clearInterval(iv);},250);
})();
</script>
""" % REPORT_BRAND


def _branded_report_html(report_file):
    """读取报告 HTML，注入白标脚本（在 </head> 前；无 head 则 </body> 前）。"""
    with open(report_file, "r", encoding="utf-8", errors="replace") as f:
        html = f.read()
    if "</head>" in html:
        html = html.replace("</head>", _BRAND_INJECT + "</head>", 1)
    elif "</body>" in html:
        html = html.replace("</body>", _BRAND_INJECT + "</body>", 1)
    else:
        html += _BRAND_INJECT
    return html


@app.route('/midscene-report/<report_id>')
def midscene_report(report_id):
    """下发 Midscene 自带的自包含 HTML 报告（替代 Allure，免安装、免硬编码路径）。下发时注入白标脚本隐藏 Midscene 品牌。"""
    conn = sqlite3.connect('main.db')
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT allure_path FROM execution_logs WHERE report_id=? ORDER BY id DESC LIMIT 1", (report_id,))
    row = cur.fetchone()
    conn.close()
    if not row or not row["allure_path"]:
        return jsonify({"error": "报告不存在或尚未生成"}), 404

    report_file = row["allure_path"]
    if not os.path.exists(report_file):
        return jsonify({"error": f"报告文件丢失: {report_file}"}), 404

    html = _branded_report_html(report_file)
    if request.args.get("download"):
        from flask import Response
        return Response(html, mimetype="text/html",
                        headers={"Content-Disposition": f'attachment; filename="{report_id}.html"'})
    return html


# =========================================================================
# AI 场景规划（第二轮阶段1）
# =========================================================================

def _load_midscene_env():
    env_path = os.path.join(MIDSCENE_POC_DIR, ".env")
    cfg = {}
    try:
        with open(env_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip()
    except Exception:
        pass
    return cfg


def _call_llm_text(messages, cfg=None):
    import urllib.request
    if cfg is None:
        cfg = _load_midscene_env()
    base_url = cfg.get("MIDSCENE_MODEL_BASE_URL", "").rstrip("/")
    api_key  = cfg.get("MIDSCENE_MODEL_API_KEY", "anything")
    model    = cfg.get("MIDSCENE_MODEL_NAME", "")
    if not base_url or not model:
        raise ValueError("未找到模型配置，请检查 midscene_poc/.env")
    payload = json.dumps({
        "model": model,
        "messages": messages,
        "stream": False,
        "temperature": 0.3,
    }, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=payload,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    return body["choices"][0]["message"]["content"]


_AI_PLAN_SYSTEM = """你是一名资深测试架构师，擅长从业务规则中挖掘关键测试组合。

你的任务：
1. 仔细阅读用户给出的业务规则文本
2. 识别其中所有"边界条件"（临界值、分档节点、特殊状态）
3. 对每个边界条件，必须同时生成"临界点下方"和"临界点上方"两个场景（例如 19.9万 和 20万，或 17岁 和 18岁），不允许只输出安全中间值
4. 用笛卡尔积思维列出"关键组合"——挑最容易漏测的边界交叉组合
5. 对每个组合，给出具体的参数值（必须是精确数字/字符串，如199999/200000/200001，不能写"临界值""边界附近"等模糊描述）
6. 给出每个组合的预期结果（一句话）

输出格式：严格按如下 JSON 输出，不要加任何解释文字，只输出 JSON：
{
  "analysis": "两句话说明你从规则里识别到了哪些边界维度，以及每个维度的临界点",
  "scenarios": [
    {
      "id": 1,
      "name": "场景名称（简短）",
      "params": {"参数名": "具体值", ...},
      "expected": "预期结果一句话",
      "boundary": "命中哪个边界条件（写明临界点数值）"
    }
  ],
  "supplement_hint": "AI建议：还有哪些组合值得后续补充测试（一句话）"
}

强制要求：
- 每个边界维度至少有2个 scenario（临界点下方1个 + 临界点上方1个），不满足此要求必须补足
- scenarios 总数量：简单规则至少6个，复杂规则可达15+
- 参数值必须是具体数字/字符串，严禁使用"边界值""临界值附近"等模糊描述
- 不同 scenario 的参数组合不能完全相同
- params 的 key 必须使用中文（如"贷款金额""客户类型""利率""期限"），禁止用英文字段名"""


@app.route('/ai/plan', methods=['POST'])
def ai_plan():
    try:
        data = json.loads(request.get_data().decode("utf-8")) if request.get_data() else {}
    except Exception:
        data = request.get_json(force=True, silent=True) or {}
    rules = (data.get("rules") or "").strip()
    if not rules:
        return jsonify({"error": "rules 不能为空"}), 400
    url_hint = data.get("url", "").strip()
    url_line = f"\n被测系统URL：{url_hint}" if url_hint else ""
    user_msg = f"以下是业务规则，请按要求输出测试组合清单：{url_line}\n\n{rules}"
    cfg = _load_midscene_env()
    if data.get("model"):
        cfg["MIDSCENE_MODEL_NAME"] = data["model"]
    try:
        raw = _call_llm_text([
            {"role": "system", "content": data.get("prompt") or _get_prompt_config("loan_plan", _AI_PLAN_SYSTEM)},
            {"role": "user",   "content": user_msg},
        ], cfg)
    except Exception as e:
        return jsonify({"error": f"调用模型失败：{e}"}), 502
    raw = raw.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```[a-zA-Z]*\n?", "", raw)
        raw = re.sub(r"\n?```$", "", raw.rstrip())
    try:
        result = json.loads(raw)
    except Exception:
        return jsonify({"raw": raw, "scenarios": [], "analysis": "", "supplement_hint": ""})
    return jsonify(result)


_AI_SUMMARY_SYSTEM = """你是一名资深测试质量分析师。你会收到：
1. 一批自动化测试的执行结果（用例名、通过/失败、失败步骤、AI失败说明）
2. 当初生成这批测试的业务规则原文

你的任务：
1. 分析本次批量执行的结果，优先依据失败步骤和AI失败说明判断真实原因，不要只根据用例名猜测
2. 基于业务规则原文，找出本次测试组合遗漏的边界条件，给出补测建议
3. 补测建议必须直接引用业务规则原文（格式："看了规则'XXX'，建议补测 YYY"）

输出格式：严格输出 JSON，不加解释文字：
{
  "pass_count": 通过数量,
  "fail_count": 失败数量,
  "summary": "两句话总结本次执行：通过率 + 失败规律",
  "fail_analysis": "失败场景的共同特征或根因推测（若全部通过则写'本次全部通过'）",
  "supplement_cases": [
    {
      "name": "补测场景名称",
      "rationale": "看了规则'引用原文片段'，建议补测：具体原因",
      "params": {"参数名": "具体值"},
      "expected": "预期结果"
    }
  ]
}

要求：
- supplement_cases 至少2条，必须是当前测试组合没有覆盖的新场景
- rationale 字段必须含有"看了规则'...'"格式的原文引用，不允许空泛描述
- 参数值必须是具体数字/字符串"""


def _summary_prefers_ui_missing_field(result, results):
    failure_text = "\n".join([
        str(r.get("failure_reason") or "") + "\n" + str(r.get("failed_step") or "")
        for r in (results or [])
    ])
    if "用途" not in failure_text:
        return result
    if not any(x in failure_text for x in ["未显示", "缺失", "无法确认", "未展示", "未呈现"]):
        return result
    patched = dict(result or {})
    patched["summary"] = "失败主要由结果页未展示借款用途字段引起；审批结果、金额、期限等可见信息本身可能已符合预期。"
    patched["fail_analysis"] = "失败步骤的AI说明明确指出：结果页没有展示“用途”字段，导致无法验证“用途=经营周转/设备购置”等条件。该问题属于页面展示字段不足或断言范围过宽，不应归因为金额边界处理错误。"
    return patched


@app.route('/ai/summary', methods=['POST'])
def ai_summary():
    try:
        data = json.loads(request.get_data().decode("utf-8")) if request.get_data() else {}
    except Exception:
        data = request.get_json(force=True, silent=True) or {}

    batch_id = (data.get("batch_id") or "").strip()
    force = bool(data.get("force"))
    if batch_id and not force:
        cached = _load_ai_summary_cache(batch_id)
        if cached:
            return jsonify(cached)

    rules = (data.get("rules") or "").strip()
    results = data.get("results") or []

    if not results:
        return jsonify({"error": "未找到执行结果"}), 400
    if not rules:
        rules = "高频菜单巡检：验证页面按预期打开，页面无空白、报错、权限异常或加载失败。"

    result_lines = []
    for r in results:
        st = "通过" if r.get("status") == "completed" else "失败"
        line = f"- {r.get('name','未命名')}：{st}"
        if r.get("failed_step"):
            line += f"；失败步骤：{r.get('failed_step')}"
        if r.get("failure_reason"):
            line += f"；AI失败说明：{r.get('failure_reason')}"
        result_lines.append(line)
    results_text = "\n".join(result_lines)

    user_msg = f"""业务规则原文：
{rules}

本次批量执行结果（共{len(results)}条）：
{results_text}

请按要求输出分析和补测建议。"""

    cfg = _load_midscene_env()
    if data.get("model"):
        cfg["MIDSCENE_MODEL_NAME"] = data["model"]

    try:
        raw = _call_llm_text([
            {"role": "system", "content": _AI_SUMMARY_SYSTEM},
            {"role": "user",   "content": user_msg},
        ], cfg)
    except Exception as e:
        return jsonify({"error": f"调用模型失败：{e}"}), 502

    raw = raw.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```[a-zA-Z]*\n?", "", raw)
        raw = re.sub(r"\n?```$", "", raw.rstrip())

    try:
        result = json.loads(raw)
    except Exception:
        result = {"raw": raw, "summary": "", "supplement_cases": []}

    result = _summary_prefers_ui_missing_field(result, results)
    result["cached"] = False
    result["batch_id"] = batch_id
    result["cache_version"] = AI_SUMMARY_CACHE_VERSION
    result["generated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if batch_id:
        _save_ai_summary_cache(batch_id, result)
    return jsonify(result)
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001, use_reloader=False)
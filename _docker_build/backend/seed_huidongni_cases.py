# -*- coding: utf-8 -*-
"""
一键把「惠懂你多场景」演示用例导入用例库（幂等：已存在同名用例则跳过）。
用法：先确保后端在跑(localhost:5001)，再执行：
    python seed_huidongni_cases.py
用例定义在 midscene_poc/seed_cases/惠懂你多场景.json，改那个文件即可调整用例。
"""
import json
import os
import urllib.request

BASE = "http://127.0.0.1:5001"
HERE = os.path.dirname(os.path.abspath(__file__))
SEED = os.path.join(HERE, "midscene_poc", "seed_cases", "惠懂你多场景.json")


def get_json(url):
    with urllib.request.urlopen(url, timeout=8) as r:
        return json.loads(r.read().decode("utf-8"))


def post_json(url, data):
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=8) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    cases = json.load(open(SEED, encoding="utf-8"))
    try:
        existing = {c["name"] for c in get_json(BASE + "/midscene/cases")}
    except Exception as e:
        print(f"无法连接后端 {BASE}，请先启动服务(.\\start_all.ps1)。错误: {e}")
        return

    added, skipped = 0, 0
    for c in cases:
        if c["name"] in existing:
            print(f"跳过(已存在): {c['name']}")
            skipped += 1
            continue
        post_json(BASE + "/midscene/cases", c)
        print(f"已导入: {c['name']}")
        added += 1
    print(f"\n完成：新增 {added}，跳过 {skipped}。打开用例库即可勾选批量执行。")


if __name__ == "__main__":
    main()

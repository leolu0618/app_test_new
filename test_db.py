
import sqlite3

conn = sqlite3.connect('main.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=== 查询 execution_logs 表 ===")
cursor.execute("SELECT * FROM execution_logs")
logs = cursor.fetchall()
print(f"共有 {len(logs)} 条执行日志:")
for log in logs:
    print(dict(log))

print("\n=== 查询 cases_msg 表 ===")
cursor.execute("SELECT * FROM cases_msg")
cases = cursor.fetchall()
print(f"共有 {len(cases)} 条案例:")
for case in cases:
    print(dict(case))

conn.close()

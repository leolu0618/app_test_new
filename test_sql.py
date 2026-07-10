
import sqlite3

conn = sqlite3.connect('main.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=== 测试 SQL 查询 ===")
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

    LIMIT 10 OFFSET 0
"""

cursor.execute(sql)
rows = cursor.fetchall()

print(f"查询到 {len(rows)} 条记录:")
for row in rows:
    print("\n--- 记录 ---")
    print(dict(row))
    print(f"report_id: {row['report_id']}")
    print(f"status: {row['status']}")
    print(f"created_at (e): {row['created_at']}")

conn.close()

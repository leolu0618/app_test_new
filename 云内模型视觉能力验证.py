# -*- coding: utf-8 -*-
"""
云内模型视觉能力验证 v3
关键修复(对照官方文档):
  - saver_type 改成 1 (base64 模式,不是去 saver 取)
  - 加 Host header: ai-scorpion.itech.ccb.com
  - image_url.url 传裸 base64 字符串(无 data:image 前缀)
  - 请求体仍用 utf-8 编码,避免 latin-1 报错

依赖: pip install Pillow requests
"""
import base64
import json
import random
import uuid
import requests
from PIL import Image, ImageDraw

# ====== 1. 生成测试图 ======
SECRET_NUM = str(random.randint(100000, 999999))
SECRET_WORD = "PASSED"
SECRET_AMOUNT = "88888"

IMG_PATH = "vlm_test.png"
img = Image.new("RGB", (800, 400), "white")
d = ImageDraw.Draw(img)
d.rectangle([(0, 0), (800, 60)], fill=(10, 91, 211))
d.text((30, 20), "VLM Visual Test", fill="white")
d.text((30, 100), f"CODE: {SECRET_NUM}", fill="black")
d.text((30, 180), f"STATUS: {SECRET_WORD}", fill=(0, 168, 112))
d.text((30, 260), f"AMOUNT: ${SECRET_AMOUNT}", fill=(212, 56, 13))
img.save(IMG_PATH)
print(f"OK 测试图已生成: {IMG_PATH}")
print(f"  期望模型读出: CODE={SECRET_NUM} / STATUS={SECRET_WORD} / AMOUNT={SECRET_AMOUNT}")

with open(IMG_PATH, "rb") as f:
    b64 = base64.b64encode(f.read()).decode()
print(f"  base64 长度: {len(b64)}")


# ====== 2. 调模型 ======
URL = "http://10.252.163.2:8021/ai-service/ainlpvlm/vlm/chat"
PROMPT = "Look at the image. Tell me: 1) the CODE number, 2) the STATUS word, 3) the AMOUNT. Answer in plain text."

data_cntnt = json.dumps({
    "userId": "12345678",
    "messages": [{
        "role": "user",
        "content": [
            {"type": "text", "text": PROMPT},
            # 关键: saver_type=1 + 传裸 base64 字符串
            {"type": "image_url", "image_url": {"url": b64, "saver_type": 1}}
        ]
    }],
    "stream": False,
    "model_config": {"model": "QWEN3.5-27B-V20260417"}
}, ensure_ascii=False)

payload = {
    "Fst_Attr_Rmrk": "1283082719219191808",
    "Data_cntnt": data_cntnt
}

headers = {
    "Content-Type": "application/json",
    # 注: 不能手动设 Host header —— 实际是按 IP 调用,设域名会导致网关拒连(Max retries exceeded)
    "Access_Key_Id": "1283082719219191808",
    "Tx-Code": "A4102VLM1",
    "Sec-Node-No": "400136",
    "Trace-Id": str(uuid.uuid4()),
    "Tx-Serial-No": str(uuid.uuid4()),
}

print("\n=== 调用模型(saver_type=1, base64 直传) ===")
try:
    r = requests.post(URL, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                      headers=headers, timeout=60)
    print(f"HTTP {r.status_code}")
    try:
        result = r.json()
    except Exception:
        print("响应不是JSON:", r.text[:500]); raise SystemExit

    body = result.get("C-Response-Body", {})
    raw = body.get("Data_Enqr_Rslt", "")
    try:
        parsed = json.loads(raw) if isinstance(raw, str) else raw
    except Exception:
        parsed = raw

    text = json.dumps(parsed, ensure_ascii=False) if not isinstance(parsed, str) else parsed
    print("\n模型返回:")
    print(text[:1500])

    hit_num  = SECRET_NUM in text
    hit_word = SECRET_WORD in text or SECRET_WORD.lower() in text.lower()
    hit_amt  = SECRET_AMOUNT in text

    print(f"\n  -> CODE   ({SECRET_NUM}): {'HIT' if hit_num else 'MISS'}")
    print(f"  -> STATUS ({SECRET_WORD}): {'HIT' if hit_word else 'MISS'}")
    print(f"  -> AMOUNT ({SECRET_AMOUNT}): {'HIT' if hit_amt else 'MISS'}")

    if hit_num and (hit_word or hit_amt):
        print("\n🎯 结论: 该模型真能看图! Midscene 可以走这条路适配。")
    elif "图片" in text or "image" in text.lower() and ("空" in text or "no" in text.lower() or "未" in text):
        print("\n⚠ 模型说看不到图,可能 base64 没传对(检查 saver_type/字段名)。")
    else:
        print("\n⚠ 模型回答了但没读出秘密——可能真是纯文本,或 base64 解析失败。把上面返回贴给我判断。")
except Exception as e:
    print(f"请求出错: {e}")

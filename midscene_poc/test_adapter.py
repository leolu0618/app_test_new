# -*- coding: utf-8 -*-
"""
测试 bank_vlm_adapter 适配层:用 OpenAI 风格调它,期望模型能看图(秘密命中)
前置: python bank_vlm_adapter.py 已起在 :5002
依赖: pip install Pillow requests
"""
import base64, json, random, requests
from PIL import Image, ImageDraw

ADAPTER = "http://127.0.0.1:5002/v1/chat/completions"

SECRET_NUM = str(random.randint(100000, 999999))
img = Image.new("RGB", (800, 400), "white")
d = ImageDraw.Draw(img)
d.rectangle([(0, 0), (800, 60)], fill=(10, 91, 211))
d.text((30, 20), "Adapter Test", fill="white")
d.text((30, 120), f"CODE: {SECRET_NUM}", fill="black")
d.text((30, 220), "STATUS: PASSED", fill=(0, 168, 112))
d.text((30, 320), "AMOUNT: $88888", fill=(212, 56, 13))
img.save("adapter_test.png")
with open("adapter_test.png", "rb") as f:
    b64 = base64.b64encode(f.read()).decode()
print(f"测试图已生成,期望读出 CODE={SECRET_NUM}")

# 标准 OpenAI 调用格式(Midscene 也是这么发的)
payload = {
    "model": "QWEN3.5-27B-V20260417",
    "messages": [{
        "role": "user",
        "content": [
            {"type": "text", "text": "Look at the image. Tell me the CODE number, STATUS word, and AMOUNT. Plain text."},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}}
        ]
    }],
}
r = requests.post(ADAPTER, json=payload, timeout=120)
print(f"HTTP {r.status_code}")
data = r.json()
print(json.dumps(data, ensure_ascii=False, indent=2)[:1200])
ans = data.get("choices", [{}])[0].get("message", {}).get("content", "")
print(f"\n模型回答: {ans[:300]}")
print(f"  CODE   ({SECRET_NUM}): {'HIT' if SECRET_NUM in ans else 'MISS'}")
print(f"  STATUS (PASSED): {'HIT' if 'PASSED' in ans or 'passed' in ans.lower() else 'MISS'}")
print(f"  AMOUNT (88888):  {'HIT' if '88888' in ans else 'MISS'}")

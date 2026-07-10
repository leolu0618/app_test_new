import urllib.request
import urllib.error
import json

# API_KEY   = "sk-user-Qsm0JRxSTAy1l7Veyc1ppCkfXsOYEQK35CQfXrd3C70"
# API_KEY   = "sk-fb32c011907b4e8fb6369d339303642e"
API_KEY   = "sk-9Gf7UVMOry1v5g16DZyN80SWBW1wi6lnaKpCXPaSvDRSTi8y"
# BASE_URL  = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
BASE_URL  = "https://az.gptplus5.com/v1"
# BASE_URL  = "https://api.qingyuntop.top/v1/chat/completions"
MODEL     = "qwen3-coder-480b-a35b-instruct"

# API_KEY   = "sk-2YeIS5ALfSOmgVWThVY8sLqdlY7to48W4JXgxQamky7vs6sr"
# BASE_URL  = "https://api.qingyuntop.top/v1/chat/completions"
# MODEL     = "qwen3-coder-480b-a35b-instruct"

payload = {
    "model": MODEL,
    "max_tokens": 64,
    "enable_thinking": False,
    "messages": [
        {"role": "user", "content": "你好，请回复「测试成功」三个字。"}
    ]
}

req = urllib.request.Request(
    BASE_URL,
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}",
    },
    method="POST",
)

print(f"模型：{MODEL}")
print(f"地址：{BASE_URL}")
print("-" * 50)

try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode("utf-8"))
        content = body["choices"][0]["message"]["content"]
        print(f"✅ 调用成功！\n模型回复：{content}")
except urllib.error.HTTPError as e:
    err_body = e.read().decode("utf-8")
    print(f"❌ HTTP 错误 {e.code}：{err_body}")
except urllib.error.URLError as e:
    print(f"❌ 网络错误：{e.reason}")
except Exception as e:
    print(f"❌ 异常：{e}")

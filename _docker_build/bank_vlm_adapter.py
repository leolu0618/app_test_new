# -*- coding: utf-8 -*-
"""
银行内网 VLM 接口 ↔ OpenAI 兼容协议  适配层
   Midscene → POST /v1/chat/completions → [本适配层] → 内网 VLM 接口
   解出 OpenAI 标准响应回给 Midscene

云内部署:
  pip install flask requests          # 云内 pypi 镜像
  python bank_vlm_adapter.py           # 默认监听 :5002
  环境变量(可选):
    BANK_VLM_URL = http://10.252.163.2:8021/ai-service/ainlpvlm/vlm/chat
    ADAPTER_PORT = 5002
  其他银行风格 headers(Access_Key_Id / Tx-Code / Sec-Node-No)走默认或环境变量

Midscene 端 .env:
  MIDSCENE_MODEL_BASE_URL = http://<本机IP>:5002/v1
  MIDSCENE_MODEL_API_KEY  = anything (本适配层不校验)
  MIDSCENE_MODEL_NAME     = QWEN3.5-27B-V20260417
  MIDSCENE_MODEL_FAMILY   = qwen2.5-vl
"""
import json
import os
import re
import time
import uuid
import requests
from flask import Flask, request, jsonify, Response

app = Flask(__name__)

# ============ 配置 ============
BANK_VLM_URL = os.environ.get("BANK_VLM_URL", "http://10.252.163.2:8021/ai-service/ainlpvlm/vlm/chat")
ADAPTER_PORT = int(os.environ.get("ADAPTER_PORT", "5002"))
BANK_FST_ATTR_RMRK = os.environ.get("BANK_FST_ATTR_RMRK", "1283082719219191808")
BANK_ACCESS_KEY_ID = os.environ.get("BANK_ACCESS_KEY_ID", "1283082719219191808")
BANK_TX_CODE = os.environ.get("BANK_TX_CODE", "A4102VLM1")
BANK_SEC_NODE_NO = os.environ.get("BANK_SEC_NODE_NO", "400136")
BANK_USER_ID = os.environ.get("BANK_USER_ID", "12345678")
DEFAULT_MODEL = os.environ.get("BANK_VLM_MODEL", "QWEN3.5-27B-V20260417")


def _extract_text_and_images(messages):
    """把 OpenAI 风格 messages 转成银行接口 content 数组(text / image_url 段)。"""
    out = []
    for m in messages:
        c = m.get("content")
        if isinstance(c, str):
            out.append({"type": "text", "text": c})
        elif isinstance(c, list):
            for item in c:
                t = item.get("type")
                if t == "text":
                    out.append({"type": "text", "text": item.get("text", "")})
                elif t == "image_url":
                    url = item.get("image_url", {})
                    if isinstance(url, dict):
                        url = url.get("url", "")
                    # OpenAI 通常给 "data:image/png;base64,xxx",银行接口要 裸 base64
                    if isinstance(url, str):
                        m_b64 = re.match(r"data:[^;]+;base64,(.+)", url)
                        if m_b64:
                            url = m_b64.group(1)
                    out.append({"type": "image_url", "image_url": {"url": url, "saver_type": 1}})
    return out


def _call_bank(model, content):
    """调银行接口,返回(纯文本答案, 完整响应 dict)"""
    data_cntnt = json.dumps({
        "userId": BANK_USER_ID,
        "messages": [{"role": "user", "content": content}],
        "stream": False,
        "model_config": {"model": model or DEFAULT_MODEL}
    }, ensure_ascii=False)
    payload = {"Fst_Attr_Rmrk": BANK_FST_ATTR_RMRK, "Data_cntnt": data_cntnt}
    headers = {
        "Content-Type": "application/json",
        "Access_Key_Id": BANK_ACCESS_KEY_ID,
        "Tx-Code": BANK_TX_CODE,
        "Sec-Node-No": BANK_SEC_NODE_NO,
        "Trace-Id": str(uuid.uuid4()),
        "Tx-Serial-No": str(uuid.uuid4()),
    }
    r = requests.post(BANK_VLM_URL,
                      data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                      headers=headers, timeout=120)
    r.raise_for_status()
    raw = r.json()
    body = (raw.get("C-Response-Body") or {})
    rslt_str = body.get("Data_Enqr_Rslt")
    inner = {}
    if isinstance(rslt_str, str):
        try:
            inner = json.loads(rslt_str)
        except Exception:
            inner = {"_raw": rslt_str}
    elif isinstance(rslt_str, dict):
        inner = rslt_str

    # 银行响应里多半有 choices / messages,尽量挖出"模型回答的纯文本"
    answer = ""
    try:
        ch = inner.get("choices") or []
        if ch:
            first = ch[0]
            msgs = first.get("messages") or first.get("message") or {}
            if isinstance(msgs, list):
                msgs = msgs[0] if msgs else {}
            content_field = msgs.get("content") if isinstance(msgs, dict) else None
            if isinstance(content_field, str):
                answer = content_field
            elif isinstance(content_field, list):
                # 兼容 [{type:text,text:...}]
                for x in content_field:
                    if isinstance(x, dict) and x.get("type") == "text":
                        answer = x.get("text", ""); break
    except Exception:
        pass
    if not answer:
        # 兜底:直接 stringify 内层,Midscene 看到也比空强
        answer = json.dumps(inner, ensure_ascii=False)
    return answer, inner


@app.route("/v1/chat/completions", methods=["POST"])
def chat_completions():
    """OpenAI 兼容:接收 Midscene 请求 → 转银行接口 → 回包 OpenAI 标准响应。"""
    try:
        try:
            body = json.loads(request.get_data().decode("utf-8"))
        except Exception:
            body = request.get_json(force=True, silent=True) or {}
        model = body.get("model") or DEFAULT_MODEL
        messages = body.get("messages") or []

        content = _extract_text_and_images(messages)
        answer, _inner = _call_bank(model, content)

        # 组装 OpenAI 兼容响应
        resp = {
            "id": "chatcmpl-" + uuid.uuid4().hex[:24],
            "object": "chat.completion",
            "created": int(time.time()),
            "model": model,
            "choices": [{
                "index": 0,
                "message": {"role": "assistant", "content": answer},
                "finish_reason": "stop",
            }],
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        }
        return Response(json.dumps(resp, ensure_ascii=False), mimetype="application/json")
    except requests.HTTPError as e:
        return jsonify({"error": {"message": f"upstream HTTP error: {e}",
                                  "type": "upstream_error"}}), 502
    except Exception as e:
        return jsonify({"error": {"message": str(e), "type": "adapter_error"}}), 500


@app.route("/v1/models", methods=["GET"])
def list_models():
    """OpenAI 兼容的模型列表;Midscene 不强依赖,但有的客户端会探测。"""
    return jsonify({"object": "list",
                    "data": [{"id": DEFAULT_MODEL, "object": "model",
                              "created": int(time.time()), "owned_by": "bank-internal"}]})


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"ok": True, "upstream": BANK_VLM_URL, "model": DEFAULT_MODEL})


if __name__ == "__main__":
    print(f"[adapter] OpenAI-compatible adapter for bank VLM")
    print(f"[adapter] listening on 0.0.0.0:{ADAPTER_PORT}")
    print(f"[adapter] upstream      = {BANK_VLM_URL}")
    print(f"[adapter] default model = {DEFAULT_MODEL}")
    app.run(host="0.0.0.0", port=ADAPTER_PORT, debug=False, threaded=True)

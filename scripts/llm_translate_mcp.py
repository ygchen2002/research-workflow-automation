#!/usr/bin/env python3
"""
简易翻译 MCP 服务器 — 支持 DeepSeek / MiMo API
用法：放入项目目录，配置 .mcp.json
"""
import json
import os
import sys
import urllib.request
from typing import Any

# ─── 配置 ────────────────────────────────────────────────
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1/chat/completions")
DEEPSEEK_MODEL = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")

MIMO_API_KEY = os.environ.get("MIMO_API_KEY", "")
MIMO_BASE_URL = os.environ.get("MIMO_BASE_URL", "https://api.mimo.com/v1/chat/completions")
MIMO_MODEL = os.environ.get("MIMO_MODEL", "mimo-v2-pro")


# ─── MCP 协议实现 ─────────────────────────────────────────
def mcp_response(req_id: int, result: Any) -> dict:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def mcp_error(req_id: int, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def call_llm(messages: list, provider: str = "deepseek") -> str:
    if provider == "mimo" and MIMO_API_KEY:
        url = MIMO_BASE_URL
        key = MIMO_API_KEY
        model = MIMO_MODEL
    else:
        url = DEEPSEEK_BASE_URL
        key = DEEPSEEK_API_KEY
        model = DEEPSEEK_MODEL

    if not key:
        return f"[错误] 未配置 {provider} API Key"

    payload = json.dumps({
        "model": model,
        "messages": messages,
        "temperature": 0.3,
        "max_tokens": 4096
    }).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key}"
        }
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            return result["choices"][0]["message"]["content"]
    except Exception as e:
        return f"[错误] API 调用失败: {e}"


# ─── 工具定义 ─────────────────────────────────────────────
TOOLS = [
    {
        "name": "translate",
        "description": "使用大模型翻译文本（支持中英互译及其他语言）",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "要翻译的文本"},
                "target_lang": {"type": "string", "description": "目标语言，如 English、中文、Japanese", "default": "English"},
                "provider": {"type": "string", "description": "API 提供商：deepseek 或 mimo", "default": "deepseek"}
            },
            "required": ["text"]
        }
    },
    {
        "name": "polish",
        "description": "润色/改写英文文本，使其更学术化、更流畅",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "要润色的英文文本"},
                "style": {"type": "string", "description": "润色风格：academic（学术）、formal（正式）、concise（简洁）", "default": "academic"},
                "provider": {"type": "string", "description": "API 提供商：deepseek 或 mimo", "default": "deepseek"}
            },
            "required": ["text"]
        }
    },
    {
        "name": "summarize",
        "description": "总结/概括文本内容",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "要总结的文本"},
                "max_words": {"type": "integer", "description": "最大字数", "default": 200},
                "provider": {"type": "string", "description": "API 提供商：deepseek 或 mimo", "default": "deepseek"}
            },
            "required": ["text"]
        }
    }
]


# ─── 请求处理 ─────────────────────────────────────────────
def handle_request(request: dict) -> dict:
    method = request.get("method", "")
    req_id = request.get("id", 0)
    params = request.get("params", {})

    if method == "initialize":
        return mcp_response(req_id, {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "llm-translate", "version": "1.0.0"}
        })

    elif method == "notifications/initialized":
        return None

    elif method == "tools/list":
        return mcp_response(req_id, {"tools": TOOLS})

    elif method == "tools/call":
        tool_name = params.get("name", "")
        args = params.get("arguments", {})

        if tool_name == "translate":
            text = args.get("text", "")
            target_lang = args.get("target_lang", "English")
            provider = args.get("provider", "deepseek")
            prompt = f"Translate the following text to {target_lang}. Output only the translation, no explanations:\n\n{text}"
            messages = [{"role": "user", "content": prompt}]
            result = call_llm(messages, provider)
            return mcp_response(req_id, {"content": [{"type": "text", "text": result}]})

        elif tool_name == "polish":
            text = args.get("text", "")
            style = args.get("style", "academic")
            provider = args.get("provider", "deepseek")
            prompt = f"Polish the following text in {style} style. Output only the polished text:\n\n{text}"
            messages = [{"role": "user", "content": prompt}]
            result = call_llm(messages, provider)
            return mcp_response(req_id, {"content": [{"type": "text", "text": result}]})

        elif tool_name == "summarize":
            text = args.get("text", "")
            max_words = args.get("max_words", 200)
            provider = args.get("provider", "deepseek")
            prompt = f"Summarize the following text in {max_words} words or less:\n\n{text}"
            messages = [{"role": "user", "content": prompt}]
            result = call_llm(messages, provider)
            return mcp_response(req_id, {"content": [{"type": "text", "text": result}]})

        else:
            return mcp_error(req_id, -32601, f"Unknown tool: {tool_name}")

    else:
        return mcp_error(req_id, -32601, f"Unknown method: {method}")


# ─── 主循环 ─────────────────────────────────────────────
def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
            response = handle_request(request)
            if response is not None:
                print(json.dumps(response), flush=True)
        except json.JSONDecodeError:
            pass


if __name__ == "__main__":
    main()

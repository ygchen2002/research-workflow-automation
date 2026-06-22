#!/usr/bin/env python3
"""
Google Scholar MCP 服务器 — 使用 scholarly 库
"""
import json
import sys
import io
from typing import Any

# 设置 UTF-8 编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8')

from scholarly import scholarly

# ─── MCP 协议实现 ─────────────────────────────────────────
def mcp_response(req_id: int, result: Any) -> dict:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}

def mcp_error(req_id: int, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}

# ─── Google Scholar 搜索 ──────────────────────────────────
def search_scholar(query: str, num_results: int = 5, sort_by: str = "relevance") -> dict:
    """使用 scholarly 搜索 Google Scholar"""
    try:
        search_query = scholarly.search_pubs(query)
        
        results = []
        for i, paper in enumerate(search_query):
            if i >= num_results:
                break
            
            bib = paper.get('bib', {})
            results.append({
                "title": bib.get('title', '无标题'),
                "author": ', '.join(bib.get('author', ['未知'])),
                "year": bib.get('pub_year', '未知'),
                "venue": bib.get('venue', '未知'),
                "abstract": bib.get('abstract', '')[:500],
                "citations": paper.get('num_citations', 0),
                "url": paper.get('pub_url', paper.get('eprint_url', '')),
                "doi": bib.get('doi', '')
            })
        
        return {
            "query": query,
            "total_results": len(results),
            "results": results
        }
        
    except Exception as e:
        return {"error": f"搜索失败: {str(e)}"}


# ─── 工具定义 ─────────────────────────────────────────────
TOOLS = [
    {
        "name": "search_scholar",
        "description": "搜索 Google Scholar 学术论文（使用 scholarly 库）",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "搜索关键词"},
                "num_results": {"type": "integer", "description": "返回结果数量（默认 5）", "default": 5},
                "sort_by": {"type": "string", "description": "排序：relevance 或 date", "default": "relevance"}
            },
            "required": ["query"]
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
            "serverInfo": {"name": "google-scholar", "version": "1.0.0"}
        })

    elif method == "notifications/initialized":
        return None

    elif method == "tools/list":
        return mcp_response(req_id, {"tools": TOOLS})

    elif method == "tools/call":
        tool_name = params.get("name", "")
        args = params.get("arguments", {})

        if tool_name == "search_scholar":
            query = args.get("query", "")
            num_results = args.get("num_results", 5)
            sort_by = args.get("sort_by", "relevance")
            result = search_scholar(query, num_results, sort_by)
            return mcp_response(req_id, {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}]})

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
                sys.stdout.write(json.dumps(response, ensure_ascii=False) + '\n')
                sys.stdout.flush()
        except json.JSONDecodeError:
            pass

if __name__ == "__main__":
    main()

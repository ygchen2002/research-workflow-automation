#!/usr/bin/env python3
"""
学术搜索 MCP 服务器 — OpenAlex API（免费，无需注册）
"""
import json
import os
import sys
import urllib.request
import urllib.parse
import io
from typing import Any

# 设置 UTF-8 编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8')

# ─── MCP 协议实现 ─────────────────────────────────────────
def mcp_response(req_id: int, result: Any) -> dict:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}

def mcp_error(req_id: int, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}

# ─── OpenAlex 搜索 ────────────────────────────────────────
def search_openalex(query: str, num_results: int = 5, sort_by: str = "relevance", year_from: int = None) -> dict:
    """使用 OpenAlex API 搜索学术论文（免费，无需注册）"""
    try:
        params = {
            "search": query,
            "per_page": str(num_results),
        }
        
        # 排序方式
        if sort_by == "citations":
            params["sort"] = "cited_by_count:desc"
        elif sort_by == "date":
            params["sort"] = "publication_date:desc"
        else:
            params["sort"] = "relevance_score:desc"
        
        # 年份过滤
        if year_from:
            params["filter"] = f"publication_year:{year_from}-"
        
        url = f"https://api.openalex.org/works?{urllib.parse.urlencode(params)}"
        
        headers = {
            "User-Agent": "ResearchWorkflow/1.0 (mailto:research@opencode.ai)",
            "Accept": "application/json"
        }
        
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        
        results = []
        for work in data.get("results", []):
            # 提取作者
            authors = [a["author"]["display_name"] for a in work.get("authorships", [])[:3]]
            if len(work.get("authorships", [])) > 3:
                authors.append("et al.")
            
            # 提取期刊
            source = work.get("primary_location", {}).get("source", {})
            journal = source.get("display_name", "") if source else ""
            
            # 获取 PDF 链接
            oa_url = work.get("open_access", {}).get("oa_url", "")
            
            results.append({
                "title": work.get("title", "无标题"),
                "authors": ", ".join(authors),
                "year": work.get("publication_year", ""),
                "journal": journal,
                "citations": work.get("cited_by_count", 0),
                "doi": work.get("doi", ""),
                "pdf_url": oa_url,
                "abstract": work.get("abstract_inverted_index", "")
            })
        
        return {
            "query": query,
            "total_count": data.get("meta", {}).get("count", 0),
            "returned": len(results),
            "results": results
        }
        
    except Exception as e:
        return {"error": f"搜索失败: {str(e)}"}


# ─── 工具定义 ─────────────────────────────────────────────
TOOLS = [
    {
        "name": "search_academic",
        "description": "搜索学术论文（OpenAlex API，2.5亿+论文，免费无需注册）",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "搜索关键词"},
                "num_results": {"type": "integer", "description": "返回结果数量（默认 5）", "default": 5},
                "sort_by": {"type": "string", "description": "排序：relevance/citations/date", "default": "relevance"},
                "year_from": {"type": "integer", "description": "起始年份（如 2020）"}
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
            "serverInfo": {"name": "academic-search", "version": "1.0.0"}
        })

    elif method == "notifications/initialized":
        return None

    elif method == "tools/list":
        return mcp_response(req_id, {"tools": TOOLS})

    elif method == "tools/call":
        tool_name = params.get("name", "")
        args = params.get("arguments", {})

        if tool_name == "search_academic":
            query = args.get("query", "")
            num_results = args.get("num_results", 5)
            sort_by = args.get("sort_by", "relevance")
            year_from = args.get("year_from")
            result = search_openalex(query, num_results, sort_by, year_from)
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

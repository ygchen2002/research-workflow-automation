# 🔬 科研自动化工作流

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg?logo=python&logoColor=white)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![OpenCode](https://img.shields.io/badge/OpenCode-AI_Coding-purple.svg)](https://opencode.ai)
[![Zotero](https://img.shields.io/badge/Zotero-Integration-orange.svg?logo=zotero&logoColor=white)](https://zotero.org)
[![MCP](https://img.shields.io/badge/MCP-Servers-brightgreen.svg)](https://modelcontextprotocol.io)

> 🚀 基于 AI 的全流程科研自动化解决方案 — 从文献搜索到论文撰写，一站式完成

[English](#english) | [中文](#中文)

---

## 中文

### 📋 目录

- [项目简介](#项目简介)
- [核心功能](#核心功能)
- [系统架构](#系统架构)
- [快速开始](#快速开始)
- [MCP 服务器配置](#mcp-服务器配置)
- [使用示例](#使用示例)
- [数据源说明](#数据源说明)
- [成本估算](#成本估算)
- [常见问题](#常见问题)
- [贡献指南](#贡献指南)
- [许可证](#许可证)

---

### 🎯 项目简介

**科研自动化工作流**是一个基于 AI 的全流程科研解决方案，整合了多种 MCP 服务器和学术工具，帮助研究人员高效完成从文献搜索到论文撰写的完整科研流程。

#### ✨ 特性

- 🔍 **多源文献搜索** — Google Scholar + OpenAlex + Zotero
- 🌐 **智能翻译** — DeepSeek / MiMo API，中英互译
- 📝 **论文写作** — 自动生成论文框架、文献综述、结论
- ✅ **校对润色** — 7 类错误自动检测与修正
- 📊 **模拟审稿** — 5 视角专业审稿意见
- 📚 **文献管理** — Zotero 集成，本地文献库管理

---

### 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                    科研自动化工作流                           │
├─────────────────────────────────────────────────────────────┤
│  数据源层                                                    │
│  ├── Google Scholar（scholarly 库）                          │
│  ├── OpenAlex（2.5 亿+ 论文，免费 API）                      │
│  ├── Zotero（本地文献库）                                    │
│  └── arXiv（预印本）                                         │
├─────────────────────────────────────────────────────────────┤
│  工具层（MCP 服务器）                                        │
│  ├── llm-translate（翻译/润色/总结）                         │
│  ├── zotero（文献管理）                                      │
│  ├── google-scholar（Google Scholar 搜索）                   │
│  └── pdf-reader（PDF 全文阅读）                              │
├─────────────────────────────────────────────────────────────┤
│  技能层（Skills）                                            │
│  ├── ARS（学术研究全流程）                                   │
│  ├── flonat-research（51 个研究技能）                        │
│  └── 通用技能（LaTeX/文档/数据分析）                         │
└─────────────────────────────────────────────────────────────┘
```

---

### 🚀 快速开始

#### 前置要求

- Python 3.9+
- Node.js 18+
- [OpenCode](https://opencode.ai) CLI
- Zotero 桌面版（可选）

#### 安装步骤

```bash
# 1. 克隆仓库
git clone https://github.com/ygchen2002/research-workflow-automation.git
cd research-workflow-automation

# 2. 安装 Python 依赖
pip install -r requirements.txt

# 3. 配置 API 密钥
# 复制 .mcp.json.example 为 .mcp.json 并填入你的 API 密钥

# 4. 验证安装
opencode mcp list
```

#### 配置 API 密钥

1. **MiMo API**（推荐）：访问 [小米 MiMo 开放平台](https://api.xiaomimimo.com) 注册
2. **DeepSeek API**（备选）：访问 [DeepSeek Platform](https://platform.deepseek.com) 注册

将 `.mcp.json.example` 复制为 `.mcp.json`，并填入你的 API 密钥：

```json
{
  "mcpServers": {
    "llm-translate": {
      "env": {
        "MIMO_API_KEY": "你的MiMo密钥",
        "DEEPSEEK_API_KEY": "你的DeepSeek密钥"
      }
    }
  }
}
```

---

### 🔧 MCP 服务器配置

#### 1. llm-translate（翻译服务）

```bash
# 测试翻译功能
echo '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"translate","arguments":{"text":"Hello world","target_lang":"Chinese"}}}' | python scripts/llm_translate_mcp.py
```

#### 2. zotero（文献管理）

需要安装 [Zotero MCP 插件](https://github.com/cookjohn/zotero-mcp)：

1. 下载最新的 `.xpi` 文件
2. Zotero → 工具 → 附加组件 → 安装
3. 重启 Zotero

#### 3. google-scholar（学术搜索）

```bash
# 安装 scholarly 库
pip install scholarly

# 测试搜索
echo '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search_scholar","arguments":{"query":"artificial intelligence","num_results":3}}}' | python scripts/google_scholar_mcp.py
```

---

### 📖 使用示例

#### 示例 1：搜索文献

```
搜索 Google Scholar 中关于 "AI in education" 的高引论文
```

#### 示例 2：翻译摘要

```
用 translate 把以下摘要翻译成中文：
"This systematic review examines AI applications in higher education."
```

#### 示例 3：生成文献综述

```
/ars-lit-review "Artificial intelligence applications in higher education"
```

#### 示例 4：论文校对

```
/proofread 检查我的论文语法、格式和学术规范
```

#### 示例 5：模拟审稿

```
/ars-reviewer 请审阅我的论文，给出改进建议
```

---

### 📸 截图

<!-- 在这里添加截图 -->

| 功能 | 截图 |
|------|------|
| 文献搜索 | ![搜索](screenshots/search.png) |
| 论文翻译 | ![翻译](screenshots/translate.png) |
| 模拟审稿 | ![审稿](screenshots/review.png) |

---

### 📚 数据源说明

| 数据源 | 覆盖范围 | 免费 | 特点 |
|--------|---------|------|------|
| **Google Scholar** | 3.89 亿+ | ✅ | 最全面的学术搜索 |
| **OpenAlex** | 2.5 亿+ | ✅ | 开放数据，稳定 API |
| **Zotero** | 本地库 | ✅ | 文献管理，PDF 阅读 |
| **arXiv** | 预印本 | ✅ | 最新研究，免费下载 |

---

### 💰 成本估算

| 服务 | 费用 | 说明 |
|------|------|------|
| MiMo API | ~$0.001/千次调用 | 翻译/总结 |
| DeepSeek API | ~$0.14/百万字符 | 备选翻译 |
| Google Scholar | 免费 | scholarly 库 |
| OpenAlex | 免费 | 无需注册 |
| Zotero | 免费 | 本地存储 |

**每月预算建议**：
- 轻度使用：< $1
- 中度使用：$1-5
- 重度使用：$5-10

---

### ❓ 常见问题

#### Q: Google Scholar 搜索失败怎么办？

A: scholarly 库会自动使用代理绕过反爬机制。如果失败，等待几分钟后重试。

#### Q: Zotero MCP 连接失败？

A: 确保：
1. Zotero 已打开
2. MCP 插件已安装并启用
3. 端口号为 23120

#### Q: 翻译 API 调用失败？

A: 检查 API Key 是否正确，网络连接是否正常。

---

### 🤝 贡献指南

欢迎贡献代码、报告问题或提出改进建议！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

---

### 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

---

## English

### 📋 Table of Contents

- [Introduction](#introduction)
- [Features](#features)
- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [MCP Server Configuration](#mcp-server-configuration)
- [Usage Examples](#usage-examples)
- [Data Sources](#data-sources)
- [Cost Estimation](#cost-estimation)
- [FAQ](#faq)
- [Contributing](#contributing)
- [License](#license)

---

### 🎯 Introduction

**Research Workflow Automation** is an AI-powered end-to-end research solution that integrates multiple MCP servers and academic tools to help researchers efficiently complete the entire research process from literature search to paper writing.

#### ✨ Features

- 🔍 **Multi-source Literature Search** — Google Scholar + OpenAlex + Zotero
- 🌐 **Smart Translation** — DeepSeek / MiMo API, bilingual translation
- 📝 **Paper Writing** — Auto-generate paper framework, literature review, conclusion
- ✅ **Proofreading** — 7-type error detection and correction
- 📊 **Peer Review Simulation** — 5-perspective professional review
- 📚 **Literature Management** — Zotero integration, local library management

---

### 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│              Research Workflow Automation                    │
├─────────────────────────────────────────────────────────────┤
│  Data Source Layer                                           │
│  ├── Google Scholar (scholarly library)                      │
│  ├── OpenAlex (250M+ papers, free API)                       │
│  ├── Zotero (local library)                                  │
│  └── arXiv (preprints)                                       │
├─────────────────────────────────────────────────────────────┤
│  Tool Layer (MCP Servers)                                    │
│  ├── llm-translate (translation/polish/summarize)            │
│  ├── zotero (literature management)                          │
│  ├── google-scholar (Google Scholar search)                  │
│  └── pdf-reader (PDF full-text reading)                      │
├─────────────────────────────────────────────────────────────┤
│  Skills Layer                                                │
│  ├── ARS (full academic research pipeline)                   │
│  ├── flonat-research (51 research skills)                    │
│  └── General skills (LaTeX/docs/data analysis)               │
└─────────────────────────────────────────────────────────────┘
```

---

### 🚀 Quick Start

#### Prerequisites

- Python 3.9+
- Node.js 18+
- [OpenCode](https://opencode.ai) CLI
- Zotero desktop (optional)

#### Installation

```bash
# 1. Clone the repository
git clone https://github.com/ygchen2002/research-workflow-automation.git
cd research-workflow-automation

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Configure API keys
# Copy .mcp.json.example to .mcp.json and fill in your API keys

# 4. Verify installation
opencode mcp list
```

---

### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

> **Made with ❤️ by [ygchen2002](https://github.com/ygchen2002)**

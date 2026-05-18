<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Dependencies-Zero-success.svg" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Formats-6-orange.svg" alt="6 Formats">
  <img src="https://img.shields.io/badge/Tests-104-brightgreen.svg" alt="104 Tests">
</p>

<h1 align="center">DocRAG-Local</h1>

<p align="center">
  <strong>轻量级本地文档 RAG 智能问答引擎</strong><br>
  零外部依赖 · TF-IDF + BM25 混合检索 · 交互式终端界面
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> |
  <a href="#繁體中文">繁體中文</a> |
  <a href="#english">English</a> |
  <a href="#日本語">日本語</a> |
  <a href="#한국어">한국어</a> |
  <a href="#español">Español</a>
</p>

---

<!-- language-anchor:简体中文 -->

# 简体中文

## 🎉 项目介绍

**DocRAG-Local** 是一款专为个人知识管理和小型团队设计的轻量级本地文档 RAG（Retrieval-Augmented Generation）智能问答引擎。它无需任何外部依赖，仅依赖 Python 标准库和内置的 sqlite3 模块即可运行，真正做到了「开箱即用」。

**解决的用户痛点**：

- 现有 RAG 方案动辄需要安装大量依赖（向量数据库、深度学习框架等），部署门槛高
- 本地文档检索工具往往功能单一，缺乏智能分块和混合检索能力
- 中英文混合场景下，分词和检索效果不佳
- 隐私敏感用户不希望将文档上传至云端服务

**自研差异化亮点**：

- **零外部依赖**：仅使用 Python 标准库 + 内置 sqlite3，无需 pip install 任何第三方包
- **TF-IDF + BM25 混合检索**：结合经典信息检索算法，在轻量级方案中实现优秀的召回质量
- **中英文混合智能处理**：自动检测文本语言，采用差异化的分词策略

---

## ✨ 核心特性

- **零外部依赖** —— 仅依赖 Python 标准库 + 内置 sqlite3，无需安装任何第三方包
- **TF-IDF + BM25 混合检索** —— 融合两种经典信息检索算法，**兼顾词频与文档相关性**
- **六种文档格式支持** —— 支持 Markdown、TXT、CSV、JSON、HTML、XML 格式解析
- **交互式 TUI 终端界面** —— 提供友好的命令行交互体验，支持实时问答
- **智能文档分块** —— 提供**段落分块、句子分块、固定长度分块**三种策略
- **中英文混合文本处理** —— 自动检测语言并采用差异化分词策略
- **SQLite 持久化存储** —— 索引数据持久化，无需重复构建
- **Python 3.8+ 兼容** —— 支持广泛的 Python 版本
- **MIT 开源协议** —— 自由使用、修改和分发

---

## 🚀 快速开始

### 环境要求

- Python 3.8 或更高版本
- Git（用于克隆仓库）

### 安装步骤

```bash
# 克隆仓库
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local

# 安装（开发模式）
pip install -e .
```

### 本地启动

```bash
# 摄入文档
docrag ingest ./docs

# 查询
docrag query "你的问题"

# 交互模式
docrag interactive
```

---

## 📖 详细使用指南

### CLI 命令行用法

DocRAG-Local 提供以下子命令：

| 子命令 | 缩写 | 说明 |
|--------|------|------|
| `ingest` | — | 摄入文档，构建索引 |
| `query` | — | 提交查询，获取答案 |
| `interactive` | `i` | 进入交互式 TUI 模式 |
| `stats` | — | 查看索引统计信息 |
| `clear` | — | 清除所有索引数据 |

**通用参数**：

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--db` | 指定数据库文件路径 | `docrag.db` |
| `--no-color` | 禁用彩色输出 | 关闭 |
| `--method` | 检索方法（`tfidf`/`bm25`/`hybrid`） | `hybrid` |
| `--top-k` | 返回最相关的 k 个结果 | `5` |

**使用示例**：

```bash
# 指定数据库和检索方法
docrag ingest ./my-docs --db my_index.db
docrag query "什么是机器学习？" --method bm25 --top-k 10

# 查看索引统计
docrag stats --db my_index.db

# 清除索引
docrag clear --db my_index.db
```

### TUI 交互模式

运行 `docrag interactive` 进入交互式终端界面，支持以下命令：

| 命令 | 说明 |
|------|------|
| `/ingest <路径>` | 摄入指定路径的文档 |
| `/query <问题>` | 提交查询 |
| `/stats` | 查看索引统计 |
| `/method <方法>` | 切换检索方法（tfidf/bm25/hybrid） |
| `/top <数量>` | 设置返回结果数量 |
| `/clear` | 清除索引 |
| `/help` | 显示帮助信息 |
| `/quit` | 退出交互模式 |

### Python API 用法

```python
from docrag_local import RAGEngine

# 初始化引擎
engine = RAGEngine(db_path="docrag.db")

# 摄入文档
engine.ingest("./docs")

# 查询
results = engine.query("你的问题", method="hybrid", top_k=5)

for result in results:
    print(f"[{result.score:.4f}] {result.text}")
    print(f"  来源: {result.source}\n")
```

### 进阶配置

```python
from docrag_local import RAGEngine, Chunker

# 自定义分块策略
chunker = Chunker(
    strategy="paragraph",  # 可选: "paragraph", "sentence", "fixed"
    chunk_size=500,        # 固定长度模式的块大小
    overlap=50             # 重叠字符数
)

engine = RAGEngine(db_path="docrag.db", chunker=chunker)
engine.ingest("./docs")
```

---

## 💡 设计思路与迭代规划

### 技术选型原因

| 技术决策 | 原因 |
|----------|------|
| 零外部依赖 | 降低部署门槛，适合离线环境和隐私敏感场景 |
| TF-IDF + BM25 | 经典且高效的信息检索算法，无需 GPU，适合轻量级场景 |
| SQLite | 内置于 Python，无需额外安装数据库服务，适合单机使用 |
| TUI 交互界面 | 终端原生体验，开发者友好，跨平台一致 |

### 架构设计

项目采用模块化架构，各组件职责清晰：

- **Parser**：负责多格式文档解析，将不同格式统一转换为纯文本
- **Chunker**：智能文档分块，支持多种分块策略
- **Indexer**：构建 TF-IDF + BM25 混合索引，持久化到 SQLite
- **Engine**：RAG 引擎核心，协调各模块完成检索流程
- **TUI**：终端交互界面，提供友好的用户操作体验
- **CLI**：命令行入口，支持脚本化调用

### 后续计划

- [ ] 支持更多文档格式（PDF、DOCX）
- [ ] 引入语义重排序（Semantic Re-ranking）
- [ ] 支持自定义停用词表
- [ ] 添加 Web UI 界面
- [ ] 支持增量索引更新
- [ ] 添加文档元数据管理

---

## 📦 打包与部署指南

### 通过 pip 安装

```bash
# 从 PyPI 安装（发布后）
pip install docrag-local

# 从源码安装（开发模式）
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local
pip install -e .
```

### 从源码直接运行

```bash
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local
python -m docrag_local.cli ingest ./docs
python -m docrag_local.cli query "你的问题"
python -m docrag_local.cli interactive
```

---

## 🤝 贡献指南

我们欢迎并感谢所有形式的贡献！请遵循以下规范：

### 提交 PR

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feature/your-feature`
3. 提交更改：`git commit -m "feat: 描述你的更改"`
4. 推送分支：`git push origin feature/your-feature`
5. 提交 Pull Request

**Commit 消息规范**（Conventional Commits）：

| 类型 | 说明 |
|------|------|
| `feat` | 新功能 |
| `fix` | 修复 Bug |
| `docs` | 文档更新 |
| `refactor` | 代码重构 |
| `test` | 测试相关 |
| `chore` | 构建/工具变更 |

### 反馈 Issue

- 使用清晰的标题描述问题
- 附上复现步骤和环境信息（Python 版本、操作系统等）
- 如有可能，提供最小化复现代码

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

```
MIT License

Copyright (c) 2024 DocRAG-Local Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<!-- language-anchor:繁體中文 -->

# 繁體中文

## 🎉 專案介紹

**DocRAG-Local** 是一款專為個人知識管理與小型團隊設計的輕量級本地文件 RAG（Retrieval-Augmented Generation）智慧問答引擎。它無需任何外部依賴，僅依賴 Python 標準函式庫與內建的 sqlite3 模組即可運行，真正做到了「開箱即用」。

**解決的使用者痛點**：

- 現有 RAG 方案動輒需要安裝大量依賴（向量資料庫、深度學習框架等），部署門檻高
- 本地文件檢索工具往往功能單一，缺乏智慧分塊與混合檢索能力
- 中英文混合場景下，分詞與檢索效果不佳
- 隱私敏感使用者不希望將文件上傳至雲端服務

**自研差異化亮點**：

- **零外部依賴**：僅使用 Python 標準函式庫 + 內建 sqlite3，無需 pip install 任何第三方套件
- **TF-IDF + BM25 混合檢索**：結合經典資訊檢索演算法，在輕量級方案中實現優秀的召回品質
- **中英文混合智慧處理**：自動偵測文字語言，採用差異化的分詞策略

---

## ✨ 核心特性

- **零外部依賴** —— 僅依賴 Python 標準函式庫 + 內建 sqlite3，無需安裝任何第三方套件
- **TF-IDF + BM25 混合檢索** —— 融合兩種經典資訊檢索演算法，**兼顧詞頻與文件相關性**
- **六種文件格式支援** —— 支援 Markdown、TXT、CSV、JSON、HTML、XML 格式解析
- **互動式 TUI 終端介面** —— 提供友善的命令列互動體驗，支援即時問答
- **智慧文件分塊** —— 提供**段落分塊、句子分塊、固定長度分塊**三種策略
- **中英文混合文字處理** —— 自動偵測語言並採用差異化分詞策略
- **SQLite 持久化儲存** —— 索引資料持久化，無需重複建構
- **Python 3.8+ 相容** —— 支援廣泛的 Python 版本
- **MIT 開源授權** —— 自由使用、修改與散布

---

## 🚀 快速開始

### 環境需求

- Python 3.8 或更高版本
- Git（用於複製儲存庫）

### 安裝步驟

```bash
# 複製儲存庫
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local

# 安裝（開發模式）
pip install -e .
```

### 本地啟動

```bash
# 攝入文件
docrag ingest ./docs

# 查詢
docrag query "你的問題"

# 互動模式
docrag interactive
```

---

## 📖 詳細使用指南

### CLI 命令列用法

DocRAG-Local 提供以下子命令：

| 子命令 | 縮寫 | 說明 |
|--------|------|------|
| `ingest` | — | 攝入文件，建構索引 |
| `query` | — | 提交查詢，取得答案 |
| `interactive` | `i` | 進入互動式 TUI 模式 |
| `stats` | — | 查看索引統計資訊 |
| `clear` | — | 清除所有索引資料 |

**通用參數**：

| 參數 | 說明 | 預設值 |
|------|------|--------|
| `--db` | 指定資料庫檔案路徑 | `docrag.db` |
| `--no-color` | 停用彩色輸出 | 關閉 |
| `--method` | 檢索方法（`tfidf`/`bm25`/`hybrid`） | `hybrid` |
| `--top-k` | 傳回最相關的 k 個結果 | `5` |

**使用範例**：

```bash
# 指定資料庫與檢索方法
docrag ingest ./my-docs --db my_index.db
docrag query "什麼是機器學習？" --method bm25 --top-k 10

# 查看索引統計
docrag stats --db my_index.db

# 清除索引
docrag clear --db my_index.db
```

### TUI 互動模式

執行 `docrag interactive` 進入互動式終端介面，支援以下命令：

| 命令 | 說明 |
|------|------|
| `/ingest <路徑>` | 攝入指定路徑的文件 |
| `/query <問題>` | 提交查詢 |
| `/stats` | 查看索引統計 |
| `/method <方法>` | 切換檢索方法（tfidf/bm25/hybrid） |
| `/top <數量>` | 設定傳回結果數量 |
| `/clear` | 清除索引 |
| `/help` | 顯示幫助資訊 |
| `/quit` | 退出互動模式 |

### Python API 用法

```python
from docrag_local import RAGEngine

# 初始化引擎
engine = RAGEngine(db_path="docrag.db")

# 攝入文件
engine.ingest("./docs")

# 查詢
results = engine.query("你的問題", method="hybrid", top_k=5)

for result in results:
    print(f"[{result.score:.4f}] {result.text}")
    print(f"  來源: {result.source}\n")
```

### 進階設定

```python
from docrag_local import RAGEngine, Chunker

# 自訂分塊策略
chunker = Chunker(
    strategy="paragraph",  # 可選: "paragraph", "sentence", "fixed"
    chunk_size=500,        # 固定長度模式的區塊大小
    overlap=50             # 重疊字元數
)

engine = RAGEngine(db_path="docrag.db", chunker=chunker)
engine.ingest("./docs")
```

---

## 💡 設計思路與迭代規劃

### 技術選型原因

| 技術決策 | 原因 |
|----------|------|
| 零外部依賴 | 降低部署門檻，適合離線環境與隱私敏感場景 |
| TF-IDF + BM25 | 經典且高效的資訊檢索演算法，無需 GPU，適合輕量級場景 |
| SQLite | 內建於 Python，無需額外安裝資料庫服務，適合單機使用 |
| TUI 互動介面 | 終端原生體驗，開發者友善，跨平台一致 |

### 架構設計

專案採用模組化架構，各元件職責清晰：

- **Parser**：負責多格式文件解析，將不同格式統一轉換為純文字
- **Chunker**：智慧文件分塊，支援多種分塊策略
- **Indexer**：建構 TF-IDF + BM25 混合索引，持久化至 SQLite
- **Engine**：RAG 引擎核心，協調各模組完成檢索流程
- **TUI**：終端互動介面，提供友善的使用者操作體驗
- **CLI**：命令列入口，支援腳本化呼叫

### 後續計畫

- [ ] 支援更多文件格式（PDF、DOCX）
- [ ] 引入語意重排序（Semantic Re-ranking）
- [ ] 支援自訂停用詞表
- [ ] 新增 Web UI 介面
- [ ] 支援增量索引更新
- [ ] 新增文件元資料管理

---

## 📦 打包與部署指南

### 透過 pip 安裝

```bash
# 從 PyPI 安裝（發佈後）
pip install docrag-local

# 從原始碼安裝（開發模式）
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local
pip install -e .
```

### 從原始碼直接執行

```bash
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local
python -m docrag_local.cli ingest ./docs
python -m docrag_local.cli query "你的問題"
python -m docrag_local.cli interactive
```

---

## 🤝 貢獻指南

我們歡迎並感謝所有形式的貢獻！請遵循以下規範：

### 提交 PR

1. Fork 本儲存庫
2. 建立特性分支：`git checkout -b feature/your-feature`
3. 提交變更：`git commit -m "feat: 描述你的變更"`
4. 推送分支：`git push origin feature/your-feature`
5. 提交 Pull Request

**Commit 訊息規範**（Conventional Commits）：

| 類型 | 說明 |
|------|------|
| `feat` | 新功能 |
| `fix` | 修復 Bug |
| `docs` | 文件更新 |
| `refactor` | 程式碼重構 |
| `test` | 測試相關 |
| `chore` | 建構/工具變更 |

### 回報 Issue

- 使用清晰的標題描述問題
- 附上重現步驟與環境資訊（Python 版本、作業系統等）
- 如有可能，提供最小化重現程式碼

---

## 📄 開源授權

本專案基於 [MIT License](LICENSE) 開源。

```
MIT License

Copyright (c) 2024 DocRAG-Local Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<!-- language-anchor:english -->

# English

## 🎉 Introduction

**DocRAG-Local** is a lightweight local document RAG (Retrieval-Augmented Generation) intelligent Q&A engine designed for personal knowledge management and small teams. It requires zero external dependencies — running entirely on Python's standard library and the built-in sqlite3 module — delivering a true out-of-the-box experience.

**Pain Points Addressed**:

- Existing RAG solutions often require installing numerous dependencies (vector databases, deep learning frameworks, etc.), resulting in high deployment barriers
- Local document retrieval tools tend to be feature-limited, lacking intelligent chunking and hybrid retrieval capabilities
- Chinese-English mixed-language scenarios suffer from poor tokenization and retrieval quality
- Privacy-conscious users prefer not to upload documents to cloud services

**Differentiating Highlights**:

- **Zero External Dependencies**: Uses only Python standard library + built-in sqlite3 — no third-party packages required
- **TF-IDF + BM25 Hybrid Retrieval**: Combines classic information retrieval algorithms for superior recall quality in a lightweight solution
- **Intelligent Chinese-English Mixed Text Processing**: Automatically detects text language and applies differentiated tokenization strategies

---

## ✨ Core Features

- **Zero External Dependencies** — Runs on Python standard library + built-in sqlite3 only, no third-party packages needed
- **TF-IDF + BM25 Hybrid Retrieval** — Fuses two classic IR algorithms, **balancing term frequency with document relevance**
- **Six Document Format Support** — Parses Markdown, TXT, CSV, JSON, HTML, and XML formats
- **Interactive TUI Interface** — Provides a friendly terminal-based interactive experience with real-time Q&A
- **Intelligent Document Chunking** — Offers **paragraph, sentence, and fixed-length** chunking strategies
- **Chinese-English Mixed Text Processing** — Auto-detects language and applies differentiated tokenization
- **SQLite Persistent Storage** — Index data is persisted, eliminating the need for repeated index builds
- **Python 3.8+ Compatible** — Supports a wide range of Python versions
- **MIT Open Source License** — Free to use, modify, and distribute

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Git (for cloning the repository)

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local

# Install in development mode
pip install -e .
```

### Getting Started

```bash
# Ingest documents
docrag ingest ./docs

# Query
docrag query "your question"

# Interactive mode
docrag interactive
```

---

## 📖 Detailed Usage Guide

### CLI Usage

DocRAG-Local provides the following subcommands:

| Subcommand | Alias | Description |
|------------|-------|-------------|
| `ingest` | — | Ingest documents and build the index |
| `query` | — | Submit a query and get answers |
| `interactive` | `i` | Enter interactive TUI mode |
| `stats` | — | View index statistics |
| `clear` | — | Clear all index data |

**Common Options**:

| Option | Description | Default |
|--------|-------------|---------|
| `--db` | Specify database file path | `docrag.db` |
| `--no-color` | Disable colored output | Off |
| `--method` | Retrieval method (`tfidf`/`bm25`/`hybrid`) | `hybrid` |
| `--top-k` | Return top-k most relevant results | `5` |

**Examples**:

```bash
# Specify database and retrieval method
docrag ingest ./my-docs --db my_index.db
docrag query "What is machine learning?" --method bm25 --top-k 10

# View index statistics
docrag stats --db my_index.db

# Clear index
docrag clear --db my_index.db
```

### TUI Interactive Mode

Run `docrag interactive` to enter the interactive terminal interface. The following commands are supported:

| Command | Description |
|---------|-------------|
| `/ingest <path>` | Ingest documents from the specified path |
| `/query <question>` | Submit a query |
| `/stats` | View index statistics |
| `/method <method>` | Switch retrieval method (tfidf/bm25/hybrid) |
| `/top <number>` | Set the number of results to return |
| `/clear` | Clear the index |
| `/help` | Display help information |
| `/quit` | Exit interactive mode |

### Python API Usage

```python
from docrag_local import RAGEngine

# Initialize the engine
engine = RAGEngine(db_path="docrag.db")

# Ingest documents
engine.ingest("./docs")

# Query
results = engine.query("your question", method="hybrid", top_k=5)

for result in results:
    print(f"[{result.score:.4f}] {result.text}")
    print(f"  Source: {result.source}\n")
```

### Advanced Configuration

```python
from docrag_local import RAGEngine, Chunker

# Custom chunking strategy
chunker = Chunker(
    strategy="paragraph",  # Options: "paragraph", "sentence", "fixed"
    chunk_size=500,        # Chunk size for fixed-length mode
    overlap=50             # Overlap character count
)

engine = RAGEngine(db_path="docrag.db", chunker=chunker)
engine.ingest("./docs")
```

---

## 💡 Design Philosophy & Roadmap

### Technical Decisions

| Decision | Rationale |
|----------|-----------|
| Zero external dependencies | Lowers deployment barrier; suitable for offline and privacy-sensitive environments |
| TF-IDF + BM25 | Classic and efficient IR algorithms; no GPU required; ideal for lightweight scenarios |
| SQLite | Built into Python; no separate database service needed; perfect for single-machine use |
| TUI interface | Native terminal experience; developer-friendly; consistent across platforms |

### Architecture

The project follows a modular architecture with clear separation of concerns:

- **Parser**: Handles multi-format document parsing, converting all formats to plain text
- **Chunker**: Intelligent document chunking with multiple strategies
- **Indexer**: Builds TF-IDF + BM25 hybrid index, persisted to SQLite
- **Engine**: Core RAG engine, orchestrating all modules for the retrieval pipeline
- **TUI**: Terminal interactive interface for a friendly user experience
- **CLI**: Command-line entry point supporting scripted invocation

### Roadmap

- [ ] Support additional document formats (PDF, DOCX)
- [ ] Introduce semantic re-ranking
- [ ] Support custom stop word lists
- [ ] Add Web UI interface
- [ ] Support incremental index updates
- [ ] Add document metadata management

---

## 📦 Packaging & Deployment

### Install via pip

```bash
# From PyPI (after release)
pip install docrag-local

# From source (development mode)
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local
pip install -e .
```

### Run from Source

```bash
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local
python -m docrag_local.cli ingest ./docs
python -m docrag_local.cli query "your question"
python -m docrag_local.cli interactive
```

---

## 🤝 Contributing

We welcome and appreciate all forms of contribution! Please follow these guidelines:

### Submitting a PR

1. Fork this repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "feat: describe your changes"`
4. Push the branch: `git push origin feature/your-feature`
5. Submit a Pull Request

**Commit Message Convention** (Conventional Commits):

| Type | Description |
|------|-------------|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation update |
| `refactor` | Code refactoring |
| `test` | Test-related |
| `chore` | Build/tooling changes |

### Reporting Issues

- Use a clear title to describe the problem
- Include reproduction steps and environment details (Python version, OS, etc.)
- Provide a minimal reproducible example when possible

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

```
MIT License

Copyright (c) 2024 DocRAG-Local Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<!-- language-anchor:日本語 -->

# 日本語

## 🎉 プロジェクト紹介

**DocRAG-Local** は、個人ナレッジ管理と小規模チーム向けに設計された、軽量なローカル文書 RAG（Retrieval-Augmented Generation）インテリジェント Q&A エンジンです。外部依存が一切不要で、Python 標準ライブラリと組み込みの sqlite3 モジュールのみで動作し、まさに「すぐに使える」を実現しています。

**解決する課題**：

- 既存の RAG ソリューションは多数の依存関係（ベクトルデータベース、深層学習フレームワークなど）のインストールが必要で、導入ハードルが高い
- ローカル文書検索ツールは機能が限定的で、インテリジェントなチャンキングやハイブリッド検索に欠けることが多い
- 中英混合のシナリオでは、トークナイゼーションと検索の品質が低下する
- プライバシーを重視するユーザーは文書をクラウドサービスにアップロードしたくない

**独自の強み**：

- **ゼロ外部依存**：Python 標準ライブラリ + 組み込み sqlite3 のみを使用。サードパーティパッケージのインストール不要
- **TF-IDF + BM25 ハイブリッド検索**：古典的な情報検索アルゴリズムを組み合わせ、軽量ソリューションで優れたリコール品質を実現
- **中英混合テキストのインテリジェント処理**：テキスト言語を自動検出し、異なるトークナイゼーション戦略を適用

---

## ✨ コア機能

- **ゼロ外部依存** —— Python 標準ライブラリ + 組み込み sqlite3 のみ。サードパーティパッケージ不要
- **TF-IDF + BM25 ハイブリッド検索** —— 2つの古典的 IR アルゴリズムを融合し、**語頻度と文書関連性の両方を考慮**
- **6種類の文書フォーマット対応** —— Markdown、TXT、CSV、JSON、HTML、XML 形式の解析をサポート
- **インタラクティブ TUI** —— フレンドリーなターミナルベースのインタラクティブ体験を提供
- **インテリジェント文書チャンキング** —— **段落チャンキング、文チャンキング、固定長チャンキング**の3つの戦略を提供
- **中英混合テキスト処理** —— 言語を自動検出し、最適なトークナイゼーションを適用
- **SQLite 永続化ストレージ** —— インデックスデータを永続化し、再構築の必要を排除
- **Python 3.8+ 対応** —— 幅広い Python バージョンをサポート
- **MIT オープンソースライセンス** —— 自由に使用、変更、配布可能

---

## 🚀 クイックスタート

### 動作環境

- Python 3.8 以上
- Git（リポジトリのクローン用）

### インストール手順

```bash
# リポジトリをクローン
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local

# インストール（開発モード）
pip install -e .
```

### 起動方法

```bash
# 文書を取り込む
docrag ingest ./docs

# クエリを実行
docrag query "質問内容"

# インタラクティブモード
docrag interactive
```

---

## 📖 詳細な使い方

### CLI の使い方

DocRAG-Local は以下のサブコマンドを提供します：

| サブコマンド | エイリアス | 説明 |
|-------------|-----------|------|
| `ingest` | — | 文書を取り込み、インデックスを構築 |
| `query` | — | クエリを送信し、回答を取得 |
| `interactive` | `i` | インタラクティブ TUI モードに入る |
| `stats` | — | インデックス統計を表示 |
| `clear` | — | すべてのインデックスデータを削除 |

**共通オプション**：

| オプション | 説明 | デフォルト |
|-----------|------|-----------|
| `--db` | データベースファイルパスを指定 | `docrag.db` |
| `--no-color` | カラー出力を無効化 | オフ |
| `--method` | 検索方法（`tfidf`/`bm25`/`hybrid`） | `hybrid` |
| `--top-k` | 上位 k 件の結果を返す | `5` |

**使用例**：

```bash
# データベースと検索方法を指定
docrag ingest ./my-docs --db my_index.db
docrag query "機械学習とは？" --method bm25 --top-k 10

# インデックス統計を表示
docrag stats --db my_index.db

# インデックスを削除
docrag clear --db my_index.db
```

### TUI インタラクティブモード

`docrag interactive` を実行してインタラクティブターミナルに入ります。以下のコマンドがサポートされています：

| コマンド | 説明 |
|---------|------|
| `/ingest <パス>` | 指定パスの文書を取り込む |
| `/query <質問>` | クエリを送信 |
| `/stats` | インデックス統計を表示 |
| `/method <方法>` | 検索方法を切り替え（tfidf/bm25/hybrid） |
| `/top <数>` | 返す結果数を設定 |
| `/clear` | インデックスを削除 |
| `/help` | ヘルプ情報を表示 |
| `/quit` | インタラクティブモードを終了 |

### Python API の使い方

```python
from docrag_local import RAGEngine

# エンジンの初期化
engine = RAGEngine(db_path="docrag.db")

# 文書の取り込み
engine.ingest("./docs")

# クエリの実行
results = engine.query("質問内容", method="hybrid", top_k=5)

for result in results:
    print(f"[{result.score:.4f}] {result.text}")
    print(f"  ソース: {result.source}\n")
```

### 高度な設定

```python
from docrag_local import RAGEngine, Chunker

# カスタムチャンキング戦略
chunker = Chunker(
    strategy="paragraph",  # オプション: "paragraph", "sentence", "fixed"
    chunk_size=500,        # 固定長モードのチャンクサイズ
    overlap=50             # オーバーラップ文字数
)

engine = RAGEngine(db_path="docrag.db", chunker=chunker)
engine.ingest("./docs")
```

---

## 💡 設計思想とロードマップ

### 技術選定の理由

| 技術的決定 | 理由 |
|-----------|------|
| ゼロ外部依存 | デプロイメントのハードルを低下。オフライン環境やプライバシー重視のシナリオに適している |
| TF-IDF + BM25 | 古典的で効率的な IR アルゴリズム。GPU 不要で軽量シナリオに最適 |
| SQLite | Python に組み込み済み。別途データベースサービス不要で、シングルマシン利用に最適 |
| TUI インターフェース | ネイティブターミナル体験。開発者フレンドリーで、プラットフォーム間で一貫 |

### アーキテクチャ

プロジェクトはモジュラー構造を採用し、各コンポーネントの責務を明確に分離しています：

- **Parser**：複数フォーマットの文書解析を担当。すべてのフォーマットをプレーンテキストに統一変換
- **Chunker**：インテリジェントな文書チャンキング。複数のチャンキング戦略をサポート
- **Indexer**：TF-IDF + BM25 ハイブリッドインデックスを構築し、SQLite に永続化
- **Engine**：RAG エンジンのコア。すべてのモジュールを調整して検索パイプラインを実行
- **TUI**：ターミナルインタラクティブインターフェース。フレンドリーなユーザー体験を提供
- **CLI**：コマンドラインエントリポイント。スクリプトからの呼び出しをサポート

### 今後の計画

- [ ] 追加の文書フォーマット対応（PDF、DOCX）
- [ ] セマンティックリランキングの導入
- [ ] カスタムストップワードリストのサポート
- [ ] Web UI インターフェースの追加
- [ ] インクリメンタルインデックス更新のサポート
- [ ] 文書メタデータ管理の追加

---

## 📦 パッケージングとデプロイ

### pip でインストール

```bash
# PyPI から（リリース後）
pip install docrag-local

# ソースから（開発モード）
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local
pip install -e .
```

### ソースから直接実行

```bash
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local
python -m docrag_local.cli ingest ./docs
python -m docrag_local.cli query "質問内容"
python -m docrag_local.cli interactive
```

---

## 🤝 コントリビューション

すべての形式のコントリビューションを歓迎し、感謝します！以下のガイドラインに従ってください。

### PR の提出

1. このリポジトリをフォーク
2. フィーチャーブランチを作成：`git checkout -b feature/your-feature`
3. 変更をコミット：`git commit -m "feat: 変更内容の説明"`
4. ブランチをプッシュ：`git push origin feature/your-feature`
5. Pull Request を提出

**コミットメッセージ規約**（Conventional Commits）：

| タイプ | 説明 |
|--------|------|
| `feat` | 新機能 |
| `fix` | バグ修正 |
| `docs` | ドキュメント更新 |
| `refactor` | コードリファクタリング |
| `test` | テスト関連 |
| `chore` | ビルド/ツールの変更 |

### Issue の報告

- 問題を明確なタイトルで説明
- 再現手順と環境情報（Python バージョン、OS など）を含める
- 可能であれば、最小限の再現コードを提供

---

## 📄 ライセンス

このプロジェクトは [MIT License](LICENSE) の下でオープンソースとして公開されています。

```
MIT License

Copyright (c) 2024 DocRAG-Local Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<!-- language-anchor:한국어 -->

# 한국어

## 🎉 프로젝트 소개

**DocRAG-Local** 은 개인 지식 관리와 소규모 팀을 위해 설계된 가벼운 로컬 문서 RAG(Retrieval-Augmented Generation) 지능형 Q&A 엔진입니다. 외부 의존성이 전혀 필요 없으며, Python 표준 라이브러리와 내장 sqlite3 모듈만으로 실행되어 진정한 '설치 즉시 사용' 경험을 제공합니다.

**해결하는 사용자 문제점**:

- 기존 RAG 솔루션은 수많은 의존성(벡터 데이터베이스, 딥러닝 프레임워크 등) 설치가 필요하여 배포 진입 장벽이 높음
- 로컬 문서 검색 도구는 기능이 제한적이며, 지능형 청킹과 하이브리드 검색 기능이 부족함
- 중영 혼합 시나리오에서 토큰화 및 검색 품질이 저하됨
- 개인정보 보호를 중시하는 사용자는 문서를 클라우드 서비스에 업로드하기 원하지 않음

**자체 개발 차별화 강점**:

- **제로 외부 의존성**: Python 표준 라이브러리 + 내장 sqlite3만 사용. 서드파티 패키지 설치 불필요
- **TF-IDF + BM25 하이브리드 검색**: 고전적인 정보 검색 알고리즘을 결합하여 가벼운 솔루션에서 우수한 리콜 품질 달성
- **중영 혼합 텍스트 지능형 처리**: 텍스트 언어를 자동 감지하고 차별화된 토큰화 전략 적용

---

## ✨ 핵심 기능

- **제로 외부 의존성** —— Python 표준 라이브러리 + 내장 sqlite3만 사용. 서드파티 패키지 불필요
- **TF-IDF + BM25 하이브리드 검색** —— 두 가지 고전 IR 알고리즘을 융합하여 **용어 빈도와 문서 관련성을 모두 고려**
- **6가지 문서 형식 지원** —— Markdown, TXT, CSV, JSON, HTML, XML 형식 파싱 지원
- **인터랙티브 TUI 인터페이스** —— 친근한 터미널 기반 인터랙티브 경험과 실시간 Q&A 제공
- **지능형 문서 청킹** —— **단락 청킹, 문장 청킹, 고정 길이 청킹** 세 가지 전략 제공
- **중영 혼합 텍스트 처리** —— 언어를 자동 감지하고 차별화된 토큰화 적용
- **SQLite 영구 저장소** —— 인덱스 데이터를 영구화하여 반복적인 인덱스 구축 불필요
- **Python 3.8+ 호환** —— 광범위한 Python 버전 지원
- **MIT 오픈소스 라이선스** —— 자유로운 사용, 수정, 배포 가능

---

## 🚀 빠른 시작

### 환경 요구사항

- Python 3.8 이상
- Git(저장소 클론용)

### 설치 단계

```bash
# 저장소 클론
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local

# 설치(개발 모드)
pip install -e .
```

### 로컬 실행

```bash
# 문서 수집
docrag ingest ./docs

# 질의
docrag query "질문 내용"

# 인터랙티브 모드
docrag interactive
```

---

## 📖 상세 사용 가이드

### CLI 사용법

DocRAG-Local은 다음 하위 명령어를 제공합니다:

| 하위 명령어 | 별칭 | 설명 |
|------------|------|------|
| `ingest` | — | 문서를 수집하고 인덱스 구축 |
| `query` | — | 질의를 제출하고 답변 획득 |
| `interactive` | `i` | 인터랙티브 TUI 모드 진입 |
| `stats` | — | 인덱스 통계 정보 조회 |
| `clear` | — | 모든 인덱스 데이터 삭제 |

**공통 옵션**:

| 옵션 | 설명 | 기본값 |
|------|------|--------|
| `--db` | 데이터베이스 파일 경로 지정 | `docrag.db` |
| `--no-color` | 컬러 출력 비활성화 | 끔 |
| `--method` | 검색 방법(`tfidf`/`bm25`/`hybrid`) | `hybrid` |
| `--top-k` | 상위 k개의 관련 결과 반환 | `5` |

**사용 예시**:

```bash
# 데이터베이스 및 검색 방법 지정
docrag ingest ./my-docs --db my_index.db
docrag query "머신러닝이란?" --method bm25 --top-k 10

# 인덱스 통계 조회
docrag stats --db my_index.db

# 인덱스 삭제
docrag clear --db my_index.db
```

### TUI 인터랙티브 모드

`docrag interactive`를 실행하여 인터랙티브 터미널에 진입합니다. 다음 명령어를 지원합니다:

| 명령어 | 설명 |
|--------|------|
| `/ingest <경로>` | 지정 경로의 문서 수집 |
| `/query <질문>` | 질의 제출 |
| `/stats` | 인덱스 통계 조회 |
| `/method <방법>` | 검색 방법 전환(tfidf/bm25/hybrid) |
| `/top <수>` | 반환 결과 수 설정 |
| `/clear` | 인덱스 삭제 |
| `/help` | 도움말 정보 표시 |
| `/quit` | 인터랙티브 모드 종료 |

### Python API 사용법

```python
from docrag_local import RAGEngine

# 엔진 초기화
engine = RAGEngine(db_path="docrag.db")

# 문서 수집
engine.ingest("./docs")

# 질의
results = engine.query("질문 내용", method="hybrid", top_k=5)

for result in results:
    print(f"[{result.score:.4f}] {result.text}")
    print(f"  출처: {result.source}\n")
```

### 고급 설정

```python
from docrag_local import RAGEngine, Chunker

# 사용자 정의 청킹 전략
chunker = Chunker(
    strategy="paragraph",  # 옵션: "paragraph", "sentence", "fixed"
    chunk_size=500,        # 고정 길이 모드의 청크 크기
    overlap=50             # 겹침 문자 수
)

engine = RAGEngine(db_path="docrag.db", chunker=chunker)
engine.ingest("./docs")
```

---

## 💡 설계 철학과 로드맵

### 기술 선택 이유

| 기술 결정 | 이유 |
|-----------|------|
| 제로 외부 의존성 | 배포 장벽 낮춤. 오프라인 환경 및 개인정보 보호 시나리오에 적합 |
| TF-IDF + BM25 | 고전적이고 효율적인 IR 알고리즘. GPU 불필요, 경량 시나리오에 최적 |
| SQLite | Python에 내장. 별도 데이터베이스 서비스 불필요, 단일 머신 사용에 최적 |
| TUI 인터페이스 | 네이티브 터미널 경험. 개발자 친화적, 플랫폼 간 일관성 |

### 아키텍처

프로젝트는 모듈식 아키텍처를 채택하며, 각 컴포넌트의 책임을 명확하게 분리합니다:

- **Parser**: 다중 형식 문서 파싱 담당. 모든 형식을 일반 텍스트로 통일 변환
- **Chunker**: 지능형 문서 청킹. 다양한 청킹 전략 지원
- **Indexer**: TF-IDF + BM25 하이브리드 인덱스 구축, SQLite에 영구화
- **Engine**: RAG 엔진 코어. 모든 모듈을 조정하여 검색 파이프라인 실행
- **TUI**: 터미널 인터랙티브 인터페이스. 친근한 사용자 경험 제공
- **CLI**: 명령줄 진입점. 스크립트 호출 지원

### 향후 계획

- [ ] 추가 문서 형식 지원(PDF, DOCX)
- [ ] 시맨틱 리랭킹 도입
- [ ] 사용자 정의 불용어 목록 지원
- [ ] Web UI 인터페이스 추가
- [ ] 증분 인덱스 업데이트 지원
- [ ] 문서 메타데이터 관리 추가

---

## 📦 패키징 및 배포 가이드

### pip로 설치

```bash
# PyPI에서(릴리스 후)
pip install docrag-local

# 소스에서(개발 모드)
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local
pip install -e .
```

### 소스에서 직접 실행

```bash
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local
python -m docrag_local.cli ingest ./docs
python -m docrag_local.cli query "질문 내용"
python -m docrag_local.cli interactive
```

---

## 🤝 기여 가이드

모든 형태의 기여를 환영하며 감사드립니다! 다음 가이드라인을 따라주세요.

### PR 제출

1. 이 저장소를 포크
2. 기능 브랜치 생성: `git checkout -b feature/your-feature`
3. 변경 사항 커밋: `git commit -m "feat: 변경 내용 설명"`
4. 브랜치 푸시: `git push origin feature/your-feature`
5. Pull Request 제출

**커밋 메시지 규칙**(Conventional Commits):

| 유형 | 설명 |
|------|------|
| `feat` | 새 기능 |
| `fix` | 버그 수정 |
| `docs` | 문서 업데이트 |
| `refactor` | 코드 리팩토링 |
| `test` | 테스트 관련 |
| `chore` | 빌드/도구 변경 |

### 이슈 보고

- 문제를 명확한 제목으로 설명
- 재현 단계와 환경 정보(Python 버전, OS 등) 포함
- 가능하면 최소 재현 코드 제공

---

## 📄 오픈소스 라이선스

이 프로젝트는 [MIT License](LICENSE)에 따라 오픈소스로 공개됩니다.

```
MIT License

Copyright (c) 2024 DocRAG-Local Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<!-- language-anchor:español -->

# Español

## 🎉 Introducción al Proyecto

**DocRAG-Local** es un motor ligero de preguntas y respuestas inteligentes RAG (Retrieval-Augmented Generation) para documentos locales, diseñado para la gestión del conocimiento personal y equipos pequeños. No requiere dependencias externas, ya que funciona únicamente con la biblioteca estándar de Python y el módulo sqlite3 integrado, ofreciendo una verdadera experiencia de «listo para usar».

**Problemas que resuelve**:

- Las soluciones RAG existentes requieren la instalación de numerosas dependencias (bases de datos vectoriales, frameworks de aprendizaje profundo, etc.), lo que eleva la barrera de despliegue
- Las herramientas de búsqueda de documentos locales suelen tener funcionalidades limitadas, careciendo de capacidades de fragmentación inteligente y búsqueda híbrida
- En escenarios con texto mixto chino-inglés, la calidad de la tokenización y la búsqueda se degrada
- Los usuarios preocupados por la privacidad prefieren no subir sus documentos a servicios en la nube

**Puntos diferenciadores**:

- **Cero dependencias externas**: Utiliza solo la biblioteca estándar de Python + sqlite3 integrado. No requiere instalar paquetes de terceros
- **Búsqueda híbrida TF-IDF + BM25**: Combina algoritmos clásicos de recuperación de información para lograr una calidad de recuperación superior en una solución ligera
- **Procesamiento inteligente de texto mixto chino-inglés**: Detecta automáticamente el idioma del texto y aplica estrategias de tokenización diferenciadas

---

## ✨ Características Principales

- **Cero dependencias externas** —— Funciona solo con la biblioteca estándar de Python + sqlite3 integrado, sin paquetes de terceros
- **Búsqueda híbrida TF-IDF + BM25** —— Fusiona dos algoritmos clásicos de RI, **equilibrando la frecuencia de términos con la relevancia documental**
- **Soporte para 6 formatos de documentos** —— Analiza formatos Markdown, TXT, CSV, JSON, HTML y XML
- **Interfaz TUI interactiva** —— Proporciona una experiencia interactiva amigable basada en terminal con Q&A en tiempo real
- **Fragmentación inteligente de documentos** —— Ofrece estrategias de **fragmentación por párrafo, por oración y de longitud fija**
- **Procesamiento de texto mixto chino-inglés** —— Detecta automáticamente el idioma y aplica la tokenización más adecuada
- **Almacenamiento persistente en SQLite** —— Los datos del índice se persisten, eliminando la necesidad de reconstrucción
- **Compatible con Python 3.8+** —— Soporta una amplia gama de versiones de Python
- **Licencia MIT de código abierto** —— Libre de usar, modificar y distribuir

---

## 🚀 Inicio Rápido

### Requisitos Previos

- Python 3.8 o superior
- Git (para clonar el repositorio)

### Pasos de Instalación

```bash
# Clonar el repositorio
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local

# Instalar en modo desarrollo
pip install -e .
``### Inicio Local

```bash
# Ingerir documentos
docrag ingest ./docs

# Consultar
docrag query "tu pregunta"

# Modo interactivo
docrag interactive
```

---

## 📖 Guía de Uso Detallada

### Uso de la CLI

DocRAG-Local proporciona los siguientes subcomandos:

| Subcomando | Alias | Descripción |
|------------|-------|-------------|
| `ingest` | — | Ingerir documentos y construir el índice |
| `query` | — | Enviar una consulta y obtener respuestas |
| `interactive` | `i` | Entrar en el modo TUI interactivo |
| `stats` | — | Ver estadísticas del índice |
| `clear` | — | Borrar todos los datos del índice |

**Opciones comunes**:

| Opción | Descripción | Valor por defecto |
|--------|-------------|-------------------|
| `--db` | Especificar la ruta del archivo de base de datos | `docrag.db` |
| `--no-color` | Desactivar la salida en color | Desactivado |
| `--method` | Método de búsqueda (`tfidf`/`bm25`/`hybrid`) | `hybrid` |
| `--top-k` | Devolver los k resultados más relevantes | `5` |

**Ejemplos de uso**:

```bash
# Especificar base de datos y método de búsqueda
docrag ingest ./my-docs --db my_index.db
docrag query "¿Qué es el aprendizaje automático?" --method bm25 --top-k 10

# Ver estadísticas del índice
docrag stats --db my_index.db

# Borrar índice
docrag clear --db my_index.db
```

### Modo TUI Interactivo

Ejecute `docrag interactive` para entrar en la interfaz de terminal interactiva. Se admiten los siguientes comandos:

| Comando | Descripción |
|---------|-------------|
| `/ingest <ruta>` | Ingerir documentos de la ruta especificada |
| `/query <pregunta>` | Enviar una consulta |
| `/stats` | Ver estadísticas del índice |
| `/method <método>` | Cambiar método de búsqueda (tfidf/bm25/hybrid) |
| `/top <número>` | Establecer el número de resultados a devolver |
| `/clear` | Borrar el índice |
| `/help` | Mostrar información de ayuda |
| `/quit` | Salir del modo interactivo |

### Uso de la API de Python

```python
from docrag_local import RAGEngine

# Inicializar el motor
engine = RAGEngine(db_path="docrag.db")

# Ingerir documentos
engine.ingest("./docs")

# Consultar
results = engine.query("tu pregunta", method="hybrid", top_k=5)

for result in results:
    print(f"[{result.score:.4f}] {result.text}")
    print(f"  Fuente: {result.source}\n")
```

### Configuración Avanzada

```python
from docrag_local import RAGEngine, Chunker

# Estrategia de fragmentación personalizada
chunker = Chunker(
    strategy="paragraph",  # Opciones: "paragraph", "sentence", "fixed"
    chunk_size=500,        # Tamaño del fragmento en modo de longitud fija
    overlap=50             # Número de caracteres de solapamiento
)

engine = RAGEngine(db_path="docrag.db", chunker=chunker)
engine.ingest("./docs")
```

---

## 💡 Filosofía de Diseño y Plan de Desarrollo

### Razones de las Decisiones Técnicas

| Decisión técnica | Razón |
|------------------|-------|
| Cero dependencias externas | Reduce la barrera de despliegue; adecuado para entornos sin conexión y escenarios sensibles a la privacidad |
| TF-IDF + BM25 | Algoritmos clásicos y eficientes de RI; no requieren GPU; ideales para escenarios ligeros |
| SQLite | Integrado en Python; no requiere un servicio de base de datos separado; perfecto para uso en una sola máquina |
| Interfaz TUI | Experiencia nativa de terminal; amigable para desarrolladores; consistente entre plataformas |

### Arquitectura

El proyecto sigue una arquitectura modular con clara separación de responsabilidades:

- **Parser**: Se encarga del análisis de documentos en múltiples formatos, convirtiéndolos todos a texto plano
- **Chunker**: Fragmentación inteligente de documentos con múltiples estrategias
- **Indexer**: Construye el índice híbrido TF-IDF + BM25, persistido en SQLite
- **Engine**: Motor central RAG, orquestando todos los módulos para el pipeline de búsqueda
- **TUI**: Interfaz interactiva de terminal para una experiencia de usuario amigable
- **CLI**: Punto de entrada de línea de comandos que admite invocación desde scripts

### Plan de Desarrollo

- [ ] Soporte para formatos de documentos adicionales (PDF, DOCX)
- [ ] Introducción de re-ranking semántico
- [ ] Soporte para listas personalizadas de palabras vacías
- [ ] Adición de interfaz Web UI
- [ ] Soporte para actualizaciones incrementales del índice
- [ ] Adición de gestión de metadatos de documentos

---

## 📦 Guía de Empaquetado y Despliegue

### Instalación vía pip

```bash
# Desde PyPI (tras el lanzamiento)
pip install docrag-local

# Desde el código fuente (modo desarrollo)
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local
pip install -e .
```

### Ejecución Directa desde el Código Fuente

```bash
git clone https://github.com/gitstq/DocRAG-Local.git
cd DocRAG-Local
python -m docrag_local.cli ingest ./docs
python -m docrag_local.cli query "tu pregunta"
python -m docrag_local.cli interactive
```

---

## 🤝 Guía de Contribución

¡Agradecemos y damos la bienvenida a todo tipo de contribuciones! Siga estas directrices:

### Envío de PR

1. Haga un fork de este repositorio
2. Cree una rama de funcionalidad: `git checkout -b feature/your-feature`
3. Confirme sus cambios: `git commit -m "feat: descripción de sus cambios"`
4. Suba la rama: `git push origin feature/your-feature`
5. Envíe un Pull Request

**Convención de mensajes de commit** (Conventional Commits):

| Tipo | Descripción |
|------|-------------|
| `feat` | Nueva funcionalidad |
| `fix` | Corrección de error |
| `docs` | Actualización de documentación |
| `refactor` | Refactorización de código |
| `test` | Relacionado con pruebas |
| `chore` | Cambios en construcción/herramientas |

### Reporte de Issues

- Use un título claro para describir el problema
- Incluya los pasos de reproducción y detalles del entorno (versión de Python, sistema operativo, etc.)
- Proporcione un ejemplo mínimo reproducible cuando sea posible

---

## 📄 Licencia de Código Abierto

Este proyecto se distribuye bajo la [Licencia MIT](LICENSE).

```
MIT License

Copyright (c) 2024 DocRAG-Local Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

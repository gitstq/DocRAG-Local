"""
DocRAG Local - 轻量级本地文档RAG智能问答引擎

零外部依赖，仅使用Python标准库+内置sqlite3。
支持Markdown、TXT、CSV、JSON、HTML、XML等多格式文档解析，
提供TF-IDF和BM25混合检索。
"""

__version__ = "1.0.0"

from .engine import RAGEngine
from .chunker import DocumentChunker
from .parser import DocumentParser
from .indexer import HybridIndexer

__all__ = [
    "__version__",
    "RAGEngine",
    "DocumentChunker",
    "DocumentParser",
    "HybridIndexer",
]

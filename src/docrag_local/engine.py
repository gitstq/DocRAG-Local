"""
RAG引擎核心模块 - 整合文档解析、分块和索引检索

提供文档摄入、查询问答、索引管理等核心功能。
零外部依赖，仅使用Python标准库。
"""

import os
import time
from typing import Dict, List, Optional

from .chunker import DocumentChunker
from .indexer import HybridIndexer
from .parser import DocumentParser


class RAGEngine:
    """
    RAG（检索增强生成）引擎

    整合文档解析、智能分块和混合索引检索，
    提供完整的文档问答功能。

    使用流程：
    1. 创建引擎实例
    2. 调用 ingest() 摄入文档
    3. 调用 query() 进行查询
    """

    def __init__(self, db_path: str = ".docrag/index.db") -> None:
        """
        初始化RAG引擎

        Args:
            db_path: SQLite数据库文件路径
        """
        self.db_path = db_path
        self.parser = DocumentParser()
        self.chunker = DocumentChunker()
        self.indexer = HybridIndexer(db_path=db_path)

    def ingest(
        self,
        filepath_or_dir: str,
        strategy: str = "paragraph",
        max_chunk_size: int = 500,
        overlap: int = 50,
    ) -> Dict:
        """
        摄入文档或目录

        解析文件内容，进行智能分块，构建检索索引。

        Args:
            filepath_or_dir: 文件路径或目录路径
            strategy: 分块策略 ("paragraph", "sentence", "fixed")
            max_chunk_size: 每个chunk的最大字符数
            overlap: 相邻chunk之间的重叠字符数

        Returns:
            摄入统计信息 {
                "files_processed": int,
                "total_chunks": int,
                "elapsed": float,
                "status": str
            }

        Raises:
            FileNotFoundError: 路径不存在
        """
        start_time = time.time()

        if not os.path.exists(filepath_or_dir):
            raise FileNotFoundError(f"路径不存在: {filepath_or_dir}")

        # 判断是文件还是目录
        if os.path.isdir(filepath_or_dir):
            parsed_files = self.parser.parse_directory(filepath_or_dir)
        elif os.path.isfile(filepath_or_dir):
            content = self.parser.parse_file(filepath_or_dir)
            _, ext = os.path.splitext(filepath_or_dir)
            parsed_files = [{
                "filepath": filepath_or_dir,
                "content": content,
                "extension": ext.lower(),
            }]
        else:
            raise FileNotFoundError(f"无效的路径: {filepath_or_dir}")

        if not parsed_files:
            return {
                "files_processed": 0,
                "total_chunks": 0,
                "elapsed": time.time() - start_time,
                "status": "no_files_found",
            }

        # 对每个文件进行分块
        all_chunks: List[Dict] = []
        for file_info in parsed_files:
            filepath = file_info["filepath"]
            content = file_info["content"]
            extension = file_info["extension"]

            chunks = self.chunker.chunk_text(
                content,
                strategy=strategy,
                max_chunk_size=max_chunk_size,
                overlap=overlap,
            )

            # 为每个chunk添加来源元数据
            for chunk in chunks:
                chunk["metadata"]["source_file"] = filepath
                chunk["metadata"]["file_type"] = extension
                all_chunks.append(chunk)

        # 构建索引
        if all_chunks:
            self.indexer.build_index(all_chunks)

        elapsed = time.time() - start_time

        return {
            "files_processed": len(parsed_files),
            "total_chunks": len(all_chunks),
            "elapsed": round(elapsed, 3),
            "status": "success",
        }

    def query(
        self,
        question: str,
        top_k: int = 5,
        method: str = "hybrid",
    ) -> Dict:
        """
        问答查询

        根据问题检索相关文档片段，拼接生成答案。

        Args:
            question: 用户问题
            top_k: 返回的最相关文档数量
            method: 检索方法 ("tfidf", "bm25", "hybrid")

        Returns:
            查询结果 {
                "question": str,
                "answer": str,
                "sources": list[dict],
                "method": str,
                "elapsed": float
            }
        """
        start_time = time.time()

        # 执行检索
        results = self.indexer.search(
            query=question,
            top_k=top_k,
            method=method,
        )

        elapsed = time.time() - start_time

        # 构建答案：拼接检索到的相关chunk，加上来源标注
        if not results:
            answer = "未找到相关内容。请尝试更换关键词或摄入更多文档。"
            sources = []
        else:
            answer_parts = []
            sources = []

            for i, result in enumerate(results, 1):
                source_file = result["metadata"].get("source_file", "未知来源")
                score = result["score"]

                # 构建答案段落
                answer_parts.append(
                    f"[来源{i}] (相关度: {score})\n"
                    f"来源文件: {source_file}\n"
                    f"{result['content']}"
                )

                # 构建来源信息
                sources.append({
                    "id": result["id"],
                    "content": result["content"][:200] + "..." if len(result["content"]) > 200 else result["content"],
                    "score": score,
                    "source_file": source_file,
                    "metadata": result["metadata"],
                })

            answer = "\n\n---\n\n".join(answer_parts)

        return {
            "question": question,
            "answer": answer,
            "sources": sources,
            "method": method,
            "elapsed": round(elapsed, 3),
        }

    def delete_collection(self) -> None:
        """
        清空索引

        删除所有已索引的文档数据。
        """
        self.indexer.delete_collection()

    def get_stats(self) -> Dict:
        """
        获取引擎统计信息

        Returns:
            统计信息字典
        """
        return self.indexer.get_stats()

    def close(self) -> None:
        """关闭引擎，释放资源"""
        self.indexer.close()

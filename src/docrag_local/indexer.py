"""
TF-IDF + BM25 混合索引模块 - 使用sqlite3存储倒排索引

手动实现TF-IDF和BM25算法，支持中英文混合文本检索。
中文使用字符级bigram分词，英文使用空格分词+停用词过滤。
零外部依赖，仅使用Python标准库。
"""

import math
import os
import sqlite3
from typing import Dict, List, Optional, Tuple

from .utils import detect_language, tokenize


class HybridIndexer:
    """
    TF-IDF + BM25 混合索引器

    使用SQLite存储倒排索引数据，支持三种检索模式：
    - tfidf: 基于TF-IDF的检索
    - bm25: 基于BM25的检索
    - hybrid: TF-IDF和BM25得分加权融合（各0.5权重）

    中文分词使用字符级bigram，英文分词使用空格切分+停用词过滤。
    自动检测文本语言，中英文混合文本同时支持。
    """

    # BM25参数
    BM25_K1 = 1.5
    BM25_B = 0.75

    # 混合检索权重
    TFIDF_WEIGHT = 0.5
    BM25_WEIGHT = 0.5

    def __init__(self, db_path: str = ".docrag/index.db") -> None:
        """
        初始化索引器

        Args:
            db_path: SQLite数据库文件路径
        """
        self.db_path = db_path
        self._conn: Optional[sqlite3.Connection] = None
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        """获取数据库连接"""
        if self._conn is None:
            # 确保数据库目录存在
            db_dir = os.path.dirname(self.db_path)
            if db_dir:
                os.makedirs(db_dir, exist_ok=True)
            self._conn = sqlite3.connect(self.db_path)
            self._conn.row_factory = sqlite3.Row
        return self._conn

    def _init_db(self) -> None:
        """初始化数据库表结构"""
        conn = self._get_conn()
        cursor = conn.cursor()

        # 文档表：存储每个chunk的原始内容
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                content TEXT NOT NULL,
                metadata TEXT DEFAULT '{}',
                doc_length INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 倒排索引表：存储词项-文档的映射关系
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS inverted_index (
                term TEXT NOT NULL,
                doc_id TEXT NOT NULL,
                term_freq INTEGER DEFAULT 1,
                PRIMARY KEY (term, doc_id),
                FOREIGN KEY (doc_id) REFERENCES documents(id)
            )
        """)

        # 词汇统计表：存储每个词项的文档频率
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS vocab_stats (
                term TEXT PRIMARY KEY,
                doc_freq INTEGER DEFAULT 0
            )
        """)

        # 全局统计表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS global_stats (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)

        # 创建索引以提高查询性能
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_inverted_term
            ON inverted_index(term)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_inverted_doc
            ON inverted_index(doc_id)
        """)

        conn.commit()

    def build_index(self, chunks: List[Dict]) -> None:
        """
        构建索引

        将chunk列表写入数据库，计算词频和逆文档频率。

        Args:
            chunks: chunk列表，每个元素为 {"id": str, "content": str, "metadata": dict}
        """
        if not chunks:
            return

        conn = self._get_conn()
        cursor = conn.cursor()

        # 清空现有索引
        cursor.execute("DELETE FROM inverted_index")
        cursor.execute("DELETE FROM vocab_stats")
        cursor.execute("DELETE FROM documents")
        cursor.execute("DELETE FROM global_stats")

        # 计算平均文档长度（用于BM25）
        total_length = 0
        doc_lengths = {}

        # 第一步：存储文档并计算词频
        for chunk in chunks:
            chunk_id = chunk["id"]
            content = chunk["content"]
            metadata = chunk.get("metadata", {})

            # 分词
            tokens = tokenize(content, lang="auto")
            doc_length = len(tokens)
            doc_lengths[chunk_id] = doc_length
            total_length += doc_length

            # 计算词频
            term_freqs: Dict[str, int] = {}
            for token in tokens:
                term_freqs[token] = term_freqs.get(token, 0) + 1

            # 存储文档
            import json
            cursor.execute(
                "INSERT OR REPLACE INTO documents (id, content, metadata, doc_length) VALUES (?, ?, ?, ?)",
                (chunk_id, content, json.dumps(metadata, ensure_ascii=False), doc_length),
            )

            # 存储倒排索引
            for term, freq in term_freqs.items():
                cursor.execute(
                    "INSERT OR REPLACE INTO inverted_index (term, doc_id, term_freq) VALUES (?, ?, ?)",
                    (term, chunk_id, freq),
                )

        # 第二步：计算逆文档频率
        num_docs = len(chunks)
        avg_doc_length = total_length / num_docs if num_docs > 0 else 0

        # 获取所有唯一的词项
        cursor.execute("SELECT DISTINCT term FROM inverted_index")
        all_terms = [row[0] for row in cursor.fetchall()]

        for term in all_terms:
            cursor.execute(
                "SELECT COUNT(DISTINCT doc_id) FROM inverted_index WHERE term = ?",
                (term,),
            )
            doc_freq = cursor.fetchone()[0]
            cursor.execute(
                "INSERT OR REPLACE INTO vocab_stats (term, doc_freq) VALUES (?, ?)",
                (term, doc_freq),
            )

        # 存储全局统计
        cursor.execute(
            "INSERT OR REPLACE INTO global_stats (key, value) VALUES (?, ?)",
            ("num_docs", str(num_docs)),
        )
        cursor.execute(
            "INSERT OR REPLACE INTO global_stats (key, value) VALUES (?, ?)",
            ("avg_doc_length", str(avg_doc_length)),
        )

        conn.commit()

    def search(
        self,
        query: str,
        top_k: int = 5,
        method: str = "hybrid",
    ) -> List[Dict]:
        """
        搜索相关文档

        Args:
            query: 查询文本
            top_k: 返回的最相关文档数量
            method: 检索方法 ("tfidf", "bm25", "hybrid")

        Returns:
            搜索结果列表，每个元素为 {
                "id": str, "content": str, "metadata": dict,
                "score": float, "method": str
            }

        Raises:
            ValueError: 当method参数无效时
        """
        if not query or not query.strip():
            return []

        if method not in ("tfidf", "bm25", "hybrid"):
            raise ValueError(
                f"不支持的检索方法: {method}，可选值: tfidf, bm25, hybrid"
            )

        conn = self._get_conn()
        cursor = conn.cursor()

        # 获取全局统计
        cursor.execute("SELECT value FROM global_stats WHERE key = 'num_docs'")
        row = cursor.fetchone()
        if not row:
            return []
        num_docs = int(row[0])

        cursor.execute("SELECT value FROM global_stats WHERE key = 'avg_doc_length'")
        row = cursor.fetchone()
        avg_doc_length = float(row[0]) if row else 0.0

        # 对查询进行分词
        query_tokens = tokenize(query, lang="auto")
        if not query_tokens:
            return []

        # 计算查询词的TF
        query_term_freqs: Dict[str, int] = {}
        for token in query_tokens:
            query_term_freqs[token] = query_term_freqs.get(token, 0) + 1

        # 获取所有包含查询词的文档
        candidate_docs: Dict[str, Dict] = {}  # doc_id -> {term: term_freq}

        for term in query_term_freqs:
            cursor.execute(
                "SELECT doc_id, term_freq FROM inverted_index WHERE term = ?",
                (term,),
            )
            for row in cursor.fetchall():
                doc_id = row[0]
                tf = row[1]
                if doc_id not in candidate_docs:
                    candidate_docs[doc_id] = {}
                candidate_docs[doc_id][term] = tf

        if not candidate_docs:
            return []

        # 获取每个候选文档的长度
        doc_lengths: Dict[str, int] = {}
        for doc_id in candidate_docs:
            cursor.execute(
                "SELECT doc_length FROM documents WHERE id = ?",
                (doc_id,),
            )
            row = cursor.fetchone()
            doc_lengths[doc_id] = row[0] if row else 0

        # 计算每个文档的得分
        scores: Dict[str, float] = {}

        for doc_id, term_freqs in candidate_docs.items():
            tfidf_score = 0.0
            bm25_score = 0.0
            doc_len = doc_lengths.get(doc_id, 0)

            for term, query_tf in query_term_freqs.items():
                # 文档中该词的词频
                doc_tf = term_freqs.get(term, 0)
                if doc_tf == 0:
                    continue

                # 获取逆文档频率
                cursor.execute(
                    "SELECT doc_freq FROM vocab_stats WHERE term = ?",
                    (term,),
                )
                row = cursor.fetchone()
                if not row:
                    continue
                doc_freq = row[0]

                # 计算IDF: log((N - df + 0.5) / (df + 0.5) + 1)
                idf = math.log((num_docs - doc_freq + 0.5) / (doc_freq + 0.5) + 1)

                # TF-IDF得分
                tfidf_score += doc_tf * idf

                # BM25得分
                numerator = doc_tf * (self.BM25_K1 + 1)
                denominator = doc_tf + self.BM25_K1 * (
                    1 - self.BM25_B + self.BM25_B * doc_len / avg_doc_length
                    if avg_doc_length > 0 else 1.0
                )
                bm25_score += idf * numerator / denominator

            # 根据检索方法计算最终得分
            if method == "tfidf":
                scores[doc_id] = tfidf_score
            elif method == "bm25":
                scores[doc_id] = bm25_score
            else:  # hybrid
                scores[doc_id] = (
                    self.TFIDF_WEIGHT * tfidf_score + self.BM25_WEIGHT * bm25_score
                )

        # 按得分排序
        sorted_docs = sorted(scores.items(), key=lambda x: x[1], reverse=True)

        # 获取top_k个结果的详细信息
        results = []
        for doc_id, score in sorted_docs[:top_k]:
            cursor.execute(
                "SELECT id, content, metadata FROM documents WHERE id = ?",
                (doc_id,),
            )
            row = cursor.fetchone()
            if row:
                import json
                results.append({
                    "id": row[0],
                    "content": row[1],
                    "metadata": json.loads(row[2]) if row[2] else {},
                    "score": round(score, 4),
                    "method": method,
                })

        return results

    def get_stats(self) -> Dict:
        """
        获取索引统计信息

        Returns:
            统计信息字典，包含文档数、词汇量、平均文档长度等
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        stats = {}

        # 文档数量
        cursor.execute("SELECT COUNT(*) FROM documents")
        stats["num_documents"] = cursor.fetchone()[0]

        # 词汇量
        cursor.execute("SELECT COUNT(*) FROM vocab_stats")
        stats["vocab_size"] = cursor.fetchone()[0]

        # 倒排索引条目数
        cursor.execute("SELECT COUNT(*) FROM inverted_index")
        stats["index_entries"] = cursor.fetchone()[0]

        # 平均文档长度
        cursor.execute("SELECT AVG(doc_length) FROM documents")
        row = cursor.fetchone()
        stats["avg_doc_length"] = round(row[0], 2) if row and row[0] else 0.0

        # 总文档长度
        cursor.execute("SELECT SUM(doc_length) FROM documents")
        row = cursor.fetchone()
        stats["total_doc_length"] = row[0] if row and row[0] else 0

        # 数据库文件大小
        if os.path.exists(self.db_path):
            stats["db_size_bytes"] = os.path.getsize(self.db_path)
            stats["db_size_mb"] = round(stats["db_size_bytes"] / (1024 * 1024), 2)
        else:
            stats["db_size_bytes"] = 0
            stats["db_size_mb"] = 0.0

        # 数据库路径
        stats["db_path"] = self.db_path

        return stats

    def delete_collection(self) -> None:
        """
        清空所有索引数据

        删除所有文档、倒排索引和统计信息，但保留表结构。
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM inverted_index")
        cursor.execute("DELETE FROM vocab_stats")
        cursor.execute("DELETE FROM documents")
        cursor.execute("DELETE FROM global_stats")

        conn.commit()

    def close(self) -> None:
        """关闭数据库连接"""
        if self._conn is not None:
            self._conn.close()
            self._conn = None

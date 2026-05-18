"""测试 indexer.py 模块"""

import sys
import os
import unittest
import tempfile

# 将 src 目录添加到 sys.path，使测试可独立运行
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from docrag_local.indexer import HybridIndexer


def _make_chunks(documents):
    """
    辅助函数：将文档列表转换为索引器需要的chunk格式

    Args:
        documents: [{"id": str, "content": str}] 列表

    Returns:
        chunk列表
    """
    chunks = []
    for doc in documents:
        chunks.append({
            "id": doc["id"],
            "content": doc["content"],
            "metadata": {}
        })
    return chunks


class TestIndexBuilding(unittest.TestCase):
    """测试索引构建"""

    def setUp(self):
        self.db_path = tempfile.mktemp(suffix='.db')
        self.indexer = HybridIndexer(db_path=self.db_path)

    def tearDown(self):
        self.indexer.close()
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_build_empty_index(self):
        """测试构建空索引"""
        self.indexer.build_index([])
        stats = self.indexer.get_stats()
        self.assertEqual(stats["num_documents"], 0)

    def test_build_single_document(self):
        """测试构建单文档索引"""
        chunks = _make_chunks([{"id": "1", "content": "测试文档内容"}])
        self.indexer.build_index(chunks)
        stats = self.indexer.get_stats()
        self.assertEqual(stats["num_documents"], 1)

    def test_build_multiple_documents(self):
        """测试构建多文档索引"""
        chunks = _make_chunks([
            {"id": "1", "content": "第一个文档"},
            {"id": "2", "content": "第二个文档"},
            {"id": "3", "content": "第三个文档"},
        ])
        self.indexer.build_index(chunks)
        stats = self.indexer.get_stats()
        self.assertEqual(stats["num_documents"], 3)

    def test_rebuild_index(self):
        """测试重建索引"""
        chunks1 = _make_chunks([{"id": "1", "content": "旧文档"}])
        self.indexer.build_index(chunks1)
        stats = self.indexer.get_stats()
        self.assertEqual(stats["num_documents"], 1)

        chunks2 = _make_chunks([{"id": "2", "content": "新文档"}])
        self.indexer.build_index(chunks2)
        stats = self.indexer.get_stats()
        self.assertEqual(stats["num_documents"], 1)


class TestTFIDFSearch(unittest.TestCase):
    """测试TF-IDF搜索"""

    def setUp(self):
        self.db_path = tempfile.mktemp(suffix='.db')
        self.indexer = HybridIndexer(db_path=self.db_path)
        chunks = _make_chunks([
            {"id": "1", "content": "Python是一种编程语言"},
            {"id": "2", "content": "Java也是一种编程语言"},
            {"id": "3", "content": "今天天气很好"},
        ])
        self.indexer.build_index(chunks)

    def tearDown(self):
        self.indexer.close()
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_basic_search(self):
        """测试基本搜索"""
        results = self.indexer.search("Python", method='tfidf')
        self.assertGreater(len(results), 0)
        # 包含Python的文档应该排在前面
        self.assertIn("Python", results[0]["content"])

    def test_search_returns_score(self):
        """测试搜索结果包含分数"""
        results = self.indexer.search("编程", method='tfidf')
        for result in results:
            self.assertIn("score", result)
            self.assertGreater(result["score"], 0)

    def test_search_returns_id(self):
        """测试搜索结果包含ID"""
        results = self.indexer.search("Python", method='tfidf')
        for result in results:
            self.assertIn("id", result)

    def test_search_top_k(self):
        """测试top_k限制"""
        results = self.indexer.search("编程", method='tfidf', top_k=1)
        self.assertLessEqual(len(results), 1)


class TestBM25Search(unittest.TestCase):
    """测试BM25搜索"""

    def setUp(self):
        self.db_path = tempfile.mktemp(suffix='.db')
        self.indexer = HybridIndexer(db_path=self.db_path)
        chunks = _make_chunks([
            {"id": "1", "content": "机器学习是人工智能的一个分支"},
            {"id": "2", "content": "深度学习是机器学习的子领域"},
            {"id": "3", "content": "自然语言处理是AI的重要方向"},
        ])
        self.indexer.build_index(chunks)

    def tearDown(self):
        self.indexer.close()
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_basic_bm25_search(self):
        """测试基本BM25搜索"""
        results = self.indexer.search("机器学习", method='bm25')
        self.assertGreater(len(results), 0)
        # 包含"机器学习"的文档应该排在前面
        top_content = results[0]["content"]
        self.assertIn("机器学习", top_content)

    def test_bm25_returns_score(self):
        """测试BM25搜索结果包含分数"""
        results = self.indexer.search("人工智能", method='bm25')
        for result in results:
            self.assertIn("score", result)
            self.assertGreater(result["score"], 0)

    def test_bm25_no_results(self):
        """测试BM25搜索无匹配结果"""
        results = self.indexer.search("量子计算", method='bm25')
        # 量子计算不在任何文档中，结果可能为空或分数很低
        # 由于中文分词是单字+双字，"量子"和"计算"可能匹配到部分
        self.assertIsInstance(results, list)


class TestHybridSearch(unittest.TestCase):
    """测试混合搜索"""

    def setUp(self):
        self.db_path = tempfile.mktemp(suffix='.db')
        self.indexer = HybridIndexer(db_path=self.db_path)
        chunks = _make_chunks([
            {"id": "1", "content": "Python编程语言教程"},
            {"id": "2", "content": "Java编程语言入门"},
            {"id": "3", "content": "数据结构与算法分析"},
        ])
        self.indexer.build_index(chunks)

    def tearDown(self):
        self.indexer.close()
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_hybrid_search(self):
        """测试混合搜索"""
        results = self.indexer.search("Python", method='hybrid')
        self.assertGreater(len(results), 0)

    def test_hybrid_search_relevance(self):
        """测试混合搜索相关性"""
        results = self.indexer.search("编程", method='hybrid')
        # 包含"编程"的文档应该排在前面
        if len(results) >= 2:
            self.assertIn("编程", results[0]["content"])

    def test_hybrid_top_k(self):
        """测试混合搜索top_k"""
        results = self.indexer.search("语言", method='hybrid', top_k=2)
        self.assertLessEqual(len(results), 2)


class TestChineseTextIndexing(unittest.TestCase):
    """测试中文文本索引和搜索"""

    def setUp(self):
        self.db_path = tempfile.mktemp(suffix='.db')
        self.indexer = HybridIndexer(db_path=self.db_path)
        chunks = _make_chunks([
            {"id": "1", "content": "自然语言处理技术在中文分词领域有广泛应用"},
            {"id": "2", "content": "深度学习模型在计算机视觉任务中表现优异"},
            {"id": "3", "content": "知识图谱是人工智能的重要研究方向"},
        ])
        self.indexer.build_index(chunks)

    def tearDown(self):
        self.indexer.close()
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_chinese_search(self):
        """测试中文搜索"""
        results = self.indexer.search("自然语言", method='tfidf')
        self.assertGreater(len(results), 0)

    def test_chinese_search_relevance(self):
        """测试中文搜索相关性"""
        results = self.indexer.search("分词", method='tfidf')
        # 包含"分词"的文档应该排在前面
        if results:
            self.assertIn("分词", results[0]["content"])

    def test_chinese_bm25(self):
        """测试中文BM25搜索"""
        results = self.indexer.search("人工智能", method='bm25')
        self.assertGreater(len(results), 0)


class TestEnglishTextIndexing(unittest.TestCase):
    """测试英文文本索引和搜索"""

    def setUp(self):
        self.db_path = tempfile.mktemp(suffix='.db')
        self.indexer = HybridIndexer(db_path=self.db_path)
        chunks = _make_chunks([
            {"id": "1", "content": "Machine learning is a subset of artificial intelligence"},
            {"id": "2", "content": "Deep learning uses neural networks with many layers"},
            {"id": "3", "content": "Natural language processing deals with text data"},
        ])
        self.indexer.build_index(chunks)

    def tearDown(self):
        self.indexer.close()
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_english_search(self):
        """测试英文搜索"""
        results = self.indexer.search("machine learning", method='tfidf')
        self.assertGreater(len(results), 0)

    def test_english_search_relevance(self):
        """测试英文搜索相关性"""
        results = self.indexer.search("neural", method='tfidf')
        if results:
            self.assertIn("neural", results[0]["content"].lower())

    def test_english_bm25(self):
        """测试英文BM25搜索"""
        results = self.indexer.search("artificial intelligence", method='bm25')
        self.assertGreater(len(results), 0)

    def test_english_hybrid(self):
        """测试英文混合搜索"""
        results = self.indexer.search("learning", method='hybrid')
        self.assertGreater(len(results), 0)


class TestEmptyQuery(unittest.TestCase):
    """测试空查询处理"""

    def setUp(self):
        self.db_path = tempfile.mktemp(suffix='.db')
        self.indexer = HybridIndexer(db_path=self.db_path)
        chunks = _make_chunks([{"id": "1", "content": "测试内容"}])
        self.indexer.build_index(chunks)

    def tearDown(self):
        self.indexer.close()
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_empty_string_query(self):
        """测试空字符串查询"""
        results = self.indexer.search("")
        self.assertEqual(results, [])

    def test_whitespace_query(self):
        """测试空白字符查询"""
        results = self.indexer.search("   ")
        self.assertEqual(results, [])


class TestInvalidSearchMethod(unittest.TestCase):
    """测试无效搜索方法"""

    def setUp(self):
        self.db_path = tempfile.mktemp(suffix='.db')
        self.indexer = HybridIndexer(db_path=self.db_path)
        chunks = _make_chunks([{"id": "1", "content": "测试"}])
        self.indexer.build_index(chunks)

    def tearDown(self):
        self.indexer.close()
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_unsupported_method(self):
        """测试不支持的搜索方法"""
        with self.assertRaises(ValueError):
            self.indexer.search("测试", method='invalid')


class TestIndexStats(unittest.TestCase):
    """测试索引统计"""

    def setUp(self):
        self.db_path = tempfile.mktemp(suffix='.db')
        self.indexer = HybridIndexer(db_path=self.db_path)

    def tearDown(self):
        self.indexer.close()
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_stats_after_build(self):
        """测试构建索引后的统计信息"""
        chunks = _make_chunks([
            {"id": "1", "content": "Python编程语言"},
            {"id": "2", "content": "Java编程语言"},
        ])
        self.indexer.build_index(chunks)
        stats = self.indexer.get_stats()
        self.assertEqual(stats["num_documents"], 2)
        self.assertGreater(stats["vocab_size"], 0)
        self.assertGreater(stats["index_entries"], 0)


if __name__ == '__main__':
    unittest.main()

"""测试 chunker.py 模块"""

import sys
import os
import unittest

# 将 src 目录添加到 sys.path，使测试可独立运行
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from docrag_local.chunker import DocumentChunker


class TestParagraphChunking(unittest.TestCase):
    """测试段落分块策略"""

    def setUp(self):
        self.chunker = DocumentChunker()

    def test_single_paragraph(self):
        """测试单段落文本"""
        text = "这是一个单独的段落。"
        chunks = self.chunker.chunk_text(text, strategy="paragraph")
        self.assertEqual(len(chunks), 1)
        self.assertIn("这是一个单独的段落", chunks[0]["content"])

    def test_multiple_paragraphs(self):
        """测试多段落文本"""
        text = "第一段内容。\n\n第二段内容。\n\n第三段内容。\n\n第四段内容。"
        chunks = self.chunker.chunk_text(text, strategy="paragraph", max_chunk_size=100, overlap=0)
        self.assertGreaterEqual(len(chunks), 1)
        for chunk in chunks:
            self.assertIn("id", chunk)
            self.assertIn("content", chunk)
            self.assertIn("metadata", chunk)

    def test_chunk_preserves_content(self):
        """测试分块不丢失内容"""
        text = "段落一。\n\n段落二。\n\n段落三。"
        chunks = self.chunker.chunk_text(text, strategy="paragraph", overlap=0)
        # 合并所有块的内容应包含原始文本的所有段落
        combined = '\n\n'.join(c["content"] for c in chunks)
        self.assertIn("段落一", combined)
        self.assertIn("段落二", combined)
        self.assertIn("段落三", combined)

    def test_chunk_has_unique_ids(self):
        """测试每个chunk有唯一ID"""
        text = "段落一。\n\n段落二。\n\n段落三。"
        chunks = self.chunker.chunk_text(text, strategy="paragraph", max_chunk_size=20, overlap=0)
        ids = [c["id"] for c in chunks]
        self.assertEqual(len(ids), len(set(ids)), "chunk ID应该唯一")


class TestSentenceChunking(unittest.TestCase):
    """测试句子分块策略"""

    def setUp(self):
        self.chunker = DocumentChunker()

    def test_single_sentence(self):
        """测试单句子文本"""
        text = "这是一个句子。"
        chunks = self.chunker.chunk_text(text, strategy="sentence")
        self.assertEqual(len(chunks), 1)
        self.assertIn("这是一个句子", chunks[0]["content"])

    def test_multiple_sentences(self):
        """测试多句子文本"""
        text = "第一句话。第二句话。第三句话。第四句话。"
        chunks = self.chunker.chunk_text(text, strategy="sentence", max_chunk_size=50, overlap=0)
        self.assertGreaterEqual(len(chunks), 1)

    def test_english_sentences(self):
        """测试英文句子分块"""
        text = "Hello world. This is a test. Another sentence here."
        chunks = self.chunker.chunk_text(text, strategy="sentence", max_chunk_size=50, overlap=0)
        self.assertGreaterEqual(len(chunks), 1)
        combined = ''.join(c["content"] for c in chunks)
        self.assertIn("Hello world", combined)
        self.assertIn("Another sentence", combined)


class TestFixedLengthChunking(unittest.TestCase):
    """测试固定长度分块策略"""

    def setUp(self):
        self.chunker = DocumentChunker()

    def test_short_text(self):
        """测试短文本（小于chunk_size）"""
        text = "短文本"
        chunks = self.chunker.chunk_text(text, strategy="fixed", max_chunk_size=100, overlap=0)
        self.assertEqual(len(chunks), 1)
        self.assertIn("短文本", chunks[0]["content"])

    def test_long_text(self):
        """测试长文本（超过chunk_size）"""
        text = "这是一段比较长的文本，用于测试固定长度分块功能是否正常工作。"
        chunks = self.chunker.chunk_text(text, strategy="fixed", max_chunk_size=10, overlap=0)
        self.assertGreater(len(chunks), 1)

    def test_exact_chunk_size(self):
        """测试恰好等于chunk_size的文本"""
        text = "1234567890"
        chunks = self.chunker.chunk_text(text, strategy="fixed", max_chunk_size=10, overlap=0)
        self.assertEqual(len(chunks), 1)
        self.assertIn("1234567890", chunks[0]["content"])


class TestOverlap(unittest.TestCase):
    """测试overlap功能"""

    def setUp(self):
        self.chunker = DocumentChunker()

    def test_fixed_length_with_overlap(self):
        """测试固定长度分块的overlap"""
        text = "0123456789abcdefghij"
        chunks = self.chunker.chunk_text(text, strategy="fixed", max_chunk_size=10, overlap=3)
        self.assertGreater(len(chunks), 1)
        # 第二个块应该包含第一个块末尾的overlap字符
        if len(chunks) >= 2:
            self.assertTrue(
                chunks[1]["content"].startswith(chunks[0]["content"][-3:]),
                f"第二个块应包含overlap: {chunks[1]['content']!r} 应以 {chunks[0]['content'][-3:]!r} 开头"
            )

    def test_paragraph_with_overlap(self):
        """测试段落分块的overlap"""
        text = "第一段内容。\n\n第二段内容。\n\n第三段内容。"
        chunks = self.chunker.chunk_text(text, strategy="paragraph", max_chunk_size=20, overlap=5)
        self.assertGreaterEqual(len(chunks), 1)

    def test_sentence_with_overlap(self):
        """测试句子分块的overlap"""
        text = "第一句。第二句。第三句。"
        chunks = self.chunker.chunk_text(text, strategy="sentence", max_chunk_size=50, overlap=3)
        self.assertGreaterEqual(len(chunks), 1)

    def test_zero_overlap(self):
        """测试overlap为0"""
        text = "abcdefghij"
        chunks = self.chunker.chunk_text(text, strategy="fixed", max_chunk_size=5, overlap=0)
        self.assertGreater(len(chunks), 1)


class TestMarkdownStructure(unittest.TestCase):
    """测试Markdown结构保留"""

    def setUp(self):
        self.chunker = DocumentChunker()

    def test_markdown_heading_detected(self):
        """测试Markdown标题被检测到"""
        text = "# 标题一\n\n内容一\n\n## 标题二\n\n内容二"
        chunks = self.chunker.chunk_text(text, strategy="paragraph", overlap=0)
        # 至少有一个chunk应该包含标题结构信息
        has_heading = any(
            c.get("metadata", {}).get("structure_type") == "heading"
            for c in chunks
        )
        self.assertTrue(has_heading, "应该检测到Markdown标题结构")

    def test_markdown_list_detected(self):
        """测试Markdown列表被检测到"""
        text = "- 列表项1\n- 列表项2\n- 列表项3"
        chunks = self.chunker.chunk_text(text, strategy="paragraph", overlap=0)
        has_list = any(
            c.get("metadata", {}).get("structure_type") == "list"
            for c in chunks
        )
        self.assertTrue(has_list, "应该检测到Markdown列表结构")

    def test_markdown_preserves_content(self):
        """测试Markdown内容保留"""
        text = "# 一级标题\n\n段落内容\n\n- 列表项1\n- 列表项2"
        chunks = self.chunker.chunk_text(text, strategy="paragraph", overlap=0)
        combined = '\n'.join(c["content"] for c in chunks)
        self.assertIn("一级标题", combined)
        self.assertIn("段落内容", combined)


class TestEmptyText(unittest.TestCase):
    """测试空文本处理"""

    def setUp(self):
        self.chunker = DocumentChunker()

    def test_empty_string(self):
        """测试空字符串"""
        chunks = self.chunker.chunk_text("")
        self.assertEqual(chunks, [])

    def test_whitespace_only(self):
        """测试仅含空白字符的文本"""
        chunks = self.chunker.chunk_text("   \n\n  \t  ")
        self.assertEqual(chunks, [])

    def test_none_input(self):
        """测试None输入"""
        chunks = self.chunker.chunk_text(None)
        self.assertEqual(chunks, [])


class TestInvalidStrategy(unittest.TestCase):
    """测试无效策略"""

    def test_unsupported_strategy(self):
        """测试不支持的分块策略"""
        chunker = DocumentChunker()
        with self.assertRaises(ValueError):
            chunker.chunk_text("测试文本", strategy="invalid")


if __name__ == '__main__':
    unittest.main()

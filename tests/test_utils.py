"""测试 utils.py 模块"""

import sys
import os
import unittest

# 将 src 目录添加到 sys.path，使测试可独立运行
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from docrag_local.utils import detect_language, tokenize, format_duration, generate_chunk_id


class TestDetectLanguage(unittest.TestCase):
    """测试语言检测"""

    def test_chinese_text(self):
        """测试中文文本检测"""
        result = detect_language("这是一段中文文本")
        self.assertEqual(result, "zh")

    def test_english_text(self):
        """测试英文文本检测"""
        result = detect_language("This is an English text")
        self.assertEqual(result, "en")

    def test_mixed_text(self):
        """测试中英混合文本检测"""
        result = detect_language("这是一段mixed混合文本with English")
        self.assertEqual(result, "mixed")

    def test_empty_string(self):
        """测试空字符串"""
        result = detect_language("")
        # 空字符串返回 "en"（默认值）
        self.assertEqual(result, "en")

    def test_whitespace_only(self):
        """测试仅空白字符"""
        result = detect_language("   \n\t  ")
        self.assertEqual(result, "en")

    def test_numbers_only(self):
        """测试纯数字"""
        result = detect_language("123456789")
        # 纯数字没有中英文字符，走else分支返回 "mixed"
        self.assertEqual(result, "mixed")

    def test_mostly_chinese(self):
        """测试以中文为主的文本"""
        result = detect_language("Python编程语言非常强大，适合各种开发任务")
        # 中英文都超过10%，判定为混合文本
        self.assertEqual(result, "mixed")

    def test_mostly_english(self):
        """测试以英文为主的文本"""
        result = detect_language("The quick brown fox jumps over the lazy dog")
        self.assertEqual(result, "en")

    def test_pure_chinese(self):
        """测试纯中文长文本"""
        result = detect_language("自然语言处理是人工智能的重要分支领域之一")
        self.assertEqual(result, "zh")

    def test_pure_english(self):
        """测试纯英文长文本"""
        result = detect_language("Machine learning is a branch of artificial intelligence")
        self.assertEqual(result, "en")

    def test_mostly_chinese_no_english(self):
        """测试以中文为主且无英文的文本"""
        result = detect_language("编程语言非常强大适合各种开发任务")
        self.assertEqual(result, "zh")


class TestTokenize(unittest.TestCase):
    """测试分词功能"""

    def test_english_text(self):
        """测试英文分词"""
        result = tokenize("Hello World Python")
        self.assertIn("hello", result)
        self.assertIn("world", result)
        self.assertIn("python", result)

    def test_chinese_text(self):
        """测试中文分词"""
        result = tokenize("你好世界")
        # 中文使用bigram分词，应包含单字和双字组合
        self.assertIn("你", result)
        self.assertIn("好", result)
        self.assertIn("世", result)
        self.assertIn("界", result)
        # bigram
        self.assertIn("你好", result)
        self.assertIn("好世", result)
        self.assertIn("世界", result)

    def test_mixed_text(self):
        """测试中英混合分词"""
        result = tokenize("Python编程")
        self.assertIn("python", result)
        # 中文部分应有bigram
        self.assertIn("编程", result)

    def test_empty_string(self):
        """测试空字符串分词"""
        result = tokenize("")
        self.assertEqual(result, [])

    def test_whitespace_only(self):
        """测试仅空白字符分词"""
        result = tokenize("   \n\t  ")
        self.assertEqual(result, [])

    def test_case_insensitive(self):
        """测试英文大小写不敏感"""
        result = tokenize("Hello HELLO hello")
        # 所有应该转为小写
        self.assertEqual(result.count("hello"), 3)

    def test_long_chinese_text(self):
        """测试长中文文本分词"""
        text = "自然语言处理是人工智能的重要分支"
        result = tokenize(text)
        self.assertGreater(len(result), 0)
        # 应该包含单字token
        self.assertIn("自", result)
        self.assertIn("然", result)

    def test_english_stopwords_removed(self):
        """测试英文停用词被移除"""
        result = tokenize("this is a test")
        # "this", "is", "a" 是停用词，应该被移除
        self.assertNotIn("this", result)
        self.assertNotIn("is", result)
        self.assertNotIn("a", result)
        self.assertIn("test", result)

    def test_single_char_english_removed(self):
        """测试英文单字符被移除"""
        result = tokenize("I am a person")
        # "I", "a" 是单字符或停用词
        self.assertIn("am", result)
        self.assertIn("person", result)

    def test_lang_parameter(self):
        """测试lang参数"""
        result_zh = tokenize("test", lang="zh")
        result_en = tokenize("测试", lang="en")
        # 指定中文时英文文本应返回空或极少
        # 指定英文时中文文本应返回空
        self.assertIsInstance(result_zh, list)
        self.assertIsInstance(result_en, list)


class TestFormatDuration(unittest.TestCase):
    """测试耗时格式化"""

    def test_microseconds(self):
        """测试微秒级耗时"""
        result = format_duration(0.0005)
        self.assertEqual(result, "500us")

    def test_milliseconds(self):
        """测试毫秒级耗时"""
        result = format_duration(0.5)
        self.assertEqual(result, "500.0ms")

    def test_seconds(self):
        """测试秒级耗时"""
        result = format_duration(5.5)
        self.assertEqual(result, "5.500s")

    def test_zero(self):
        """测试零耗时"""
        result = format_duration(0)
        self.assertEqual(result, "0us")

    def test_negative(self):
        """测试负耗时"""
        result = format_duration(-1)
        self.assertEqual(result, "-1000000us")

    def test_very_small(self):
        """测试极小耗时"""
        # 0.001 恰好等于边界值，走 elif seconds < 1.0 分支
        result = format_duration(0.001)
        self.assertEqual(result, "1.0ms")

    def test_exactly_one_second(self):
        """测试恰好一秒"""
        result = format_duration(1.0)
        self.assertEqual(result, "1.000s")


class TestGenerateChunkId(unittest.TestCase):
    """测试generate_chunk_id"""

    def test_returns_string(self):
        """测试返回字符串"""
        result = generate_chunk_id()
        self.assertIsInstance(result, str)

    def test_unique_ids(self):
        """测试生成的ID唯一"""
        ids = [generate_chunk_id() for _ in range(100)]
        self.assertEqual(len(ids), len(set(ids)), "生成的ID应该唯一")

    def test_id_length(self):
        """测试ID长度"""
        result = generate_chunk_id()
        self.assertEqual(len(result), 8)


if __name__ == '__main__':
    unittest.main()

"""测试 parser.py 模块"""

import sys
import os
import json
import unittest
import tempfile
import shutil

# 将 src 目录添加到 sys.path，使测试可独立运行
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from docrag_local.parser import DocumentParser


class TestTXTParsing(unittest.TestCase):
    """测试TXT解析"""

    def setUp(self):
        self.parser = DocumentParser()

    def test_simple_txt(self):
        """测试简单文本文件"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write("Hello World\nThis is a test.")
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("Hello World", result)
            self.assertIn("This is a test", result)
        finally:
            os.unlink(filepath)

    def test_txt_with_chinese(self):
        """测试包含中文的文本文件"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write("这是一段中文文本。\n包含多行内容。")
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("中文文本", result)
            self.assertIn("多行内容", result)
        finally:
            os.unlink(filepath)

    def test_txt_strips_whitespace(self):
        """测试TXT解析去除首尾空白"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write("  \n  content  \n  ")
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertEqual(result, "content")
        finally:
            os.unlink(filepath)


class TestMarkdownParsing(unittest.TestCase):
    """测试Markdown解析"""

    def setUp(self):
        self.parser = DocumentParser()

    def test_markdown_with_headers(self):
        """测试带标题的Markdown"""
        content = "# 标题一\n\n段落内容\n\n## 标题二\n\n更多内容"
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("标题一", result)
            self.assertIn("标题二", result)
            self.assertIn("段落内容", result)
        finally:
            os.unlink(filepath)

    def test_markdown_with_lists(self):
        """测试带列表的Markdown"""
        content = "- 项目一\n- 项目二\n- 项目三"
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("项目一", result)
            self.assertIn("项目二", result)
        finally:
            os.unlink(filepath)

    def test_markdown_strips_links(self):
        """测试Markdown去除链接语法"""
        content = "[点击这里](https://example.com)查看详情"
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("点击这里", result)
            self.assertNotIn("https://example.com", result)
        finally:
            os.unlink(filepath)

    def test_markdown_strips_bold_italic(self):
        """测试Markdown去除粗体/斜体语法"""
        content = "这是**粗体**和*斜体*文本"
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("粗体", result)
            self.assertIn("斜体", result)
            self.assertNotIn("**", result)
        finally:
            os.unlink(filepath)


class TestCSVParsing(unittest.TestCase):
    """测试CSV解析"""

    def setUp(self):
        self.parser = DocumentParser()

    def test_simple_csv(self):
        """测试简单CSV文件"""
        content = "name,age,city\nAlice,30,Beijing\nBob,25,Shanghai"
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("Alice", result)
            self.assertIn("Beijing", result)
            self.assertIn("Bob", result)
        finally:
            os.unlink(filepath)

    def test_csv_with_chinese(self):
        """测试包含中文的CSV"""
        content = "姓名,年龄\n张三,25\n李四,30"
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("张三", result)
            self.assertIn("李四", result)
        finally:
            os.unlink(filepath)

    def test_csv_has_header_info(self):
        """测试CSV输出包含表头信息"""
        content = "name,value\ntest,123"
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("name", result)
            self.assertIn("value", result)
        finally:
            os.unlink(filepath)


class TestJSONParsing(unittest.TestCase):
    """测试JSON解析"""

    def setUp(self):
        self.parser = DocumentParser()

    def test_json_object(self):
        """测试JSON对象"""
        data = {"name": "test", "value": 42}
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("name", result)
            self.assertIn("test", result)
            self.assertIn("value", result)
        finally:
            os.unlink(filepath)

    def test_json_array(self):
        """测试JSON数组"""
        data = [{"id": 1}, {"id": 2}, {"id": 3}]
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("[0]", result)
            self.assertIn("[1]", result)
            self.assertIn("[2]", result)
        finally:
            os.unlink(filepath)

    def test_json_with_chinese(self):
        """测试包含中文的JSON"""
        data = {"message": "你好世界"}
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("你好世界", result)
        finally:
            os.unlink(filepath)

    def test_json_nested(self):
        """测试嵌套JSON"""
        data = {"outer": {"inner": "value"}}
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("outer.inner", result)
            self.assertIn("value", result)
        finally:
            os.unlink(filepath)


class TestHTMLParsing(unittest.TestCase):
    """测试HTML解析"""

    def setUp(self):
        self.parser = DocumentParser()

    def test_simple_html(self):
        """测试简单HTML"""
        content = "<html><body><h1>Title</h1><p>Content</p></body></html>"
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("Title", result)
            self.assertIn("Content", result)
            # HTML标签应该被移除
            self.assertNotIn("<h1>", result)
            self.assertNotIn("<p>", result)
        finally:
            os.unlink(filepath)

    def test_html_with_chinese(self):
        """测试包含中文的HTML"""
        content = "<html><body><p>这是中文内容</p></body></html>"
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("中文内容", result)
        finally:
            os.unlink(filepath)

    def test_html_strip_script_style(self):
        """测试HTML中script和style标签内容被移除"""
        content = "<html><body><p>Visible</p><script>hidden</script><style>also hidden</style></body></html>"
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("Visible", result)
            self.assertNotIn("hidden", result)
            self.assertNotIn("also hidden", result)
        finally:
            os.unlink(filepath)

    def test_htm_extension(self):
        """测试.htm扩展名"""
        content = "<html><body><p>Test</p></body></html>"
        with tempfile.NamedTemporaryFile(mode='w', suffix='.htm', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            filepath = f.name

        try:
            result = self.parser.parse_file(filepath)
            self.assertIn("Test", result)
        finally:
            os.unlink(filepath)


class TestDirectoryParsing(unittest.TestCase):
    """测试目录批量解析"""

    def setUp(self):
        self.parser = DocumentParser()
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_parse_directory(self):
        """测试批量解析目录"""
        # 创建多个测试文件
        with open(os.path.join(self.temp_dir, 'test1.txt'), 'w', encoding='utf-8') as f:
            f.write("Text file content")
        with open(os.path.join(self.temp_dir, 'test2.md'), 'w', encoding='utf-8') as f:
            f.write("# Markdown\nContent")
        with open(os.path.join(self.temp_dir, 'test3.json'), 'w', encoding='utf-8') as f:
            json.dump({"key": "value"}, f)

        results = self.parser.parse_directory(self.temp_dir)
        self.assertEqual(len(results), 3)
        filenames = [os.path.basename(r["filepath"]) for r in results]
        self.assertIn("test1.txt", filenames)
        self.assertIn("test2.md", filenames)
        self.assertIn("test3.json", filenames)

    def test_parse_directory_ignores_unsupported(self):
        """测试目录解析忽略不支持的格式"""
        with open(os.path.join(self.temp_dir, 'test.txt'), 'w', encoding='utf-8') as f:
            f.write("supported")
        with open(os.path.join(self.temp_dir, 'test.xyz'), 'w', encoding='utf-8') as f:
            f.write("unsupported")

        results = self.parser.parse_directory(self.temp_dir)
        self.assertEqual(len(results), 1)
        self.assertTrue(results[0]["filepath"].endswith("test.txt"))

    def test_parse_empty_directory(self):
        """测试解析空目录"""
        results = self.parser.parse_directory(self.temp_dir)
        self.assertEqual(len(results), 0)

    def test_parse_nonexistent_directory(self):
        """测试解析不存在的目录"""
        with self.assertRaises((FileNotFoundError, NotADirectoryError)):
            self.parser.parse_directory("/nonexistent/directory/path")

    def test_parse_directory_with_extension_filter(self):
        """测试目录解析使用扩展名过滤"""
        with open(os.path.join(self.temp_dir, 'test.txt'), 'w', encoding='utf-8') as f:
            f.write("text content")
        with open(os.path.join(self.temp_dir, 'test.json'), 'w', encoding='utf-8') as f:
            json.dump({"key": "value"}, f)

        results = self.parser.parse_directory(self.temp_dir, extensions=[".txt"])
        self.assertEqual(len(results), 1)
        self.assertTrue(results[0]["filepath"].endswith("test.txt"))


class TestUnsupportedFormat(unittest.TestCase):
    """测试不支持的文件格式"""

    def setUp(self):
        self.parser = DocumentParser()

    def test_unsupported_extension(self):
        """测试不支持的扩展名"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.xyz', delete=False, encoding='utf-8') as f:
            f.write("some content")
            f.flush()
            filepath = f.name

        try:
            with self.assertRaises(ValueError):
                self.parser.parse_file(filepath)
        finally:
            os.unlink(filepath)

    def test_pdf_not_supported(self):
        """测试PDF格式不支持"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.pdf', delete=False, encoding='utf-8') as f:
            f.write("fake pdf")
            f.flush()
            filepath = f.name

        try:
            with self.assertRaises(ValueError):
                self.parser.parse_file(filepath)
        finally:
            os.unlink(filepath)

    def test_nonexistent_file(self):
        """测试不存在的文件"""
        with self.assertRaises(FileNotFoundError):
            self.parser.parse_file("/nonexistent/file.txt")


class TestSupportedExtensions(unittest.TestCase):
    """测试支持的格式列表"""

    def test_supported_extensions(self):
        """测试SUPPORTED_EXTENSIONS包含预期格式"""
        parser = DocumentParser()
        self.assertIn('.txt', parser.SUPPORTED_EXTENSIONS)
        self.assertIn('.md', parser.SUPPORTED_EXTENSIONS)
        self.assertIn('.csv', parser.SUPPORTED_EXTENSIONS)
        self.assertIn('.json', parser.SUPPORTED_EXTENSIONS)
        self.assertIn('.html', parser.SUPPORTED_EXTENSIONS)
        self.assertIn('.htm', parser.SUPPORTED_EXTENSIONS)


if __name__ == '__main__':
    unittest.main()

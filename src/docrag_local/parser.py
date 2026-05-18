"""
多格式文档解析模块 - 支持Markdown、TXT、CSV、JSON、HTML、XML等格式

根据文件扩展名自动选择解析器，将各种格式统一转换为纯文本。
零外部依赖，仅使用Python标准库。
"""

import csv
import io
import json
import os
import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from typing import Dict, List, Optional


class _HTMLTextExtractor(HTMLParser):
    """
    HTML文本提取器 - 继承自html.parser.HTMLParser

    去除HTML标签，保留纯文本内容，适当处理换行。
    """

    def __init__(self) -> None:
        super().__init__()
        self._result: List[str] = []
        self._skip_data = False

    def handle_starttag(self, tag: str, attrs: list) -> None:
        """处理开始标签"""
        # 块级元素前添加换行
        block_tags = {
            'p', 'div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
            'li', 'tr', 'br', 'hr', 'blockquote', 'pre',
            'table', 'ul', 'ol', 'dl', 'section', 'article',
            'header', 'footer', 'nav', 'main', 'aside',
        }
        if tag in block_tags:
            self._result.append('\n')
        # 跳过script和style标签内容
        if tag in ('script', 'style'):
            self._skip_data = True

    def handle_endtag(self, tag: str) -> None:
        """处理结束标签"""
        block_tags = {
            'p', 'div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
            'li', 'tr', 'blockquote', 'pre',
            'table', 'ul', 'ol', 'dl', 'section', 'article',
            'header', 'footer', 'nav', 'main', 'aside',
        }
        if tag in block_tags:
            self._result.append('\n')
        if tag in ('script', 'style'):
            self._skip_data = False

    def handle_data(self, data: str) -> None:
        """处理文本数据"""
        if not self._skip_data:
            self._result.append(data)

    def get_text(self) -> str:
        """获取提取的纯文本"""
        text = ''.join(self._result)
        # 合并多余空行
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()


class DocumentParser:
    """
    多格式文档解析器

    支持的文件格式：
    - .md  - Markdown文件
    - .txt - 纯文本文件
    - .csv - CSV文件
    - .json - JSON文件
    - .html - HTML文件
    - .xml - XML文件
    """

    # 支持的文件扩展名映射
    SUPPORTED_EXTENSIONS = {
        '.md': '_parse_markdown',
        '.markdown': '_parse_markdown',
        '.txt': '_parse_txt',
        '.csv': '_parse_csv',
        '.json': '_parse_json',
        '.html': '_parse_html',
        '.htm': '_parse_html',
        '.xml': '_parse_xml',
    }

    def parse_file(self, filepath: str) -> str:
        """
        解析单个文件，根据扩展名自动选择解析器

        Args:
            filepath: 文件路径

        Returns:
            解析后的纯文本内容

        Raises:
            FileNotFoundError: 文件不存在
            ValueError: 不支持的文件格式
            IOError: 文件读取失败
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"文件不存在: {filepath}")

        if not os.path.isfile(filepath):
            raise IOError(f"不是有效的文件: {filepath}")

        # 获取文件扩展名
        _, ext = os.path.splitext(filepath)
        ext = ext.lower()

        if ext not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"不支持的文件格式: {ext}，"
                f"支持的格式: {', '.join(self.SUPPORTED_EXTENSIONS.keys())}"
            )

        # 读取文件内容
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            # 尝试其他编码
            try:
                with open(filepath, 'r', encoding='gbk') as f:
                    content = f.read()
            except Exception as e:
                raise IOError(f"文件编码不支持: {filepath}, 错误: {e}")

        # 调用对应的解析方法
        parser_method = getattr(self, self.SUPPORTED_EXTENSIONS[ext])
        return parser_method(content)

    def parse_directory(
        self,
        dirpath: str,
        extensions: Optional[List[str]] = None,
    ) -> List[Dict]:
        """
        批量解析目录中的文件

        Args:
            dirpath: 目录路径
            extensions: 要解析的文件扩展名列表，None表示解析所有支持的格式

        Returns:
            解析结果列表，每个元素为 {"filepath": str, "content": str, "extension": str}

        Raises:
            FileNotFoundError: 目录不存在
            NotADirectoryError: 路径不是目录
        """
        if not os.path.exists(dirpath):
            raise FileNotFoundError(f"目录不存在: {dirpath}")

        if not os.path.isdir(dirpath):
            raise NotADirectoryError(f"不是有效的目录: {dirpath}")

        # 确定要解析的扩展名
        if extensions is None:
            target_extensions = set(self.SUPPORTED_EXTENSIONS.keys())
        else:
            target_extensions = set()
            for ext in extensions:
                if not ext.startswith('.'):
                    ext = '.' + ext
                target_extensions.add(ext.lower())

        results = []
        # 遍历目录
        for filename in os.listdir(dirpath):
            filepath = os.path.join(dirpath, filename)

            # 跳过子目录（不递归）
            if not os.path.isfile(filepath):
                continue

            _, ext = os.path.splitext(filename)
            ext = ext.lower()

            if ext not in target_extensions:
                continue

            try:
                content = self.parse_file(filepath)
                results.append({
                    "filepath": filepath,
                    "content": content,
                    "extension": ext,
                })
            except Exception as e:
                # 跳过解析失败的文件，继续处理其他文件
                print(f"警告: 解析文件失败 {filepath}: {e}")
                continue

        return results

    def _parse_markdown(self, content: str) -> str:
        """
        解析Markdown文件

        保留标题层级结构，去除链接语法但保留文本，
        去除图片语法，保留代码块内容。

        Args:
            content: Markdown原始内容

        Returns:
            纯文本内容
        """
        text = content

        # 去除图片语法 ![alt](url) -> [图片: alt]
        text = re.sub(r'!\[([^\]]*)\]\([^)]+\)', r'[图片: \1]', text)

        # 去除链接语法 [text](url) -> text
        text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)

        # 去除粗体/斜体语法
        text = re.sub(r'\*\*\*(.+?)\*\*\*', r'\1', text)  # 粗斜体
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)       # 粗体
        text = re.sub(r'\*(.+?)\*', r'\1', text)           # 斜体
        text = re.sub(r'__(.+?)__', r'\1', text)           # 粗体
        text = re.sub(r'_(.+?)_', r'\1', text)             # 斜体

        # 去除删除线
        text = re.sub(r'~~(.+?)~~', r'\1', text)

        # 去除行内代码的反引号，保留内容
        text = re.sub(r'`([^`]+)`', r'\1', text)

        # 保留代码块标记但简化显示
        # 将 ```language 替换为 [代码块开始]
        text = re.sub(r'```[\w]*\s*\n?', '[代码块]\n', text)

        # 去除水平分割线
        text = re.sub(r'^[-*_]{3,}\s*$', '', text, flags=re.MULTILINE)

        # 清理多余空行
        text = re.sub(r'\n{3,}', '\n\n', text)

        return text.strip()

    def _parse_txt(self, content: str) -> str:
        """
        解析纯文本文件

        直接返回内容，仅做基本清理。

        Args:
            content: 文本内容

        Returns:
            清理后的文本
        """
        # 去除首尾空白，合并多余空行
        text = re.sub(r'\n{3,}', '\n\n', content)
        return text.strip()

    def _parse_csv(self, content: str) -> str:
        """
        解析CSV文件

        将每行数据转为自然语言文本描述。
        第一行作为表头，后续行作为数据行。

        Args:
            content: CSV原始内容

        Returns:
            自然语言格式的文本
        """
        reader = csv.reader(io.StringIO(content))
        rows = list(reader)

        if not rows:
            return ""

        # 第一行作为表头
        headers = rows[0]
        result_parts = []

        # 添加表头信息
        result_parts.append(f"CSV数据，包含以下字段: {', '.join(headers)}")

        # 转换数据行
        for i, row in enumerate(rows[1:], 1):
            if len(row) != len(headers):
                # 字段数不匹配，跳过或简单处理
                result_parts.append(f"第{i}行: {', '.join(row)}")
                continue

            # 将每列数据与表头配对
            row_desc_parts = []
            for header, value in zip(headers, row):
                if value.strip():
                    row_desc_parts.append(f"{header}为{value}")

            if row_desc_parts:
                result_parts.append(f"第{i}行: {'; '.join(row_desc_parts)}")

        return '\n'.join(result_parts)

    def _parse_json(self, content: str) -> str:
        """
        解析JSON文件

        递归展平JSON结构为可读的自然语言文本。

        Args:
            content: JSON原始内容

        Returns:
            可读的文本描述
        """
        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            raise ValueError(f"JSON解析失败: {e}")

        return self._flatten_json(data, prefix="")

    def _flatten_json(self, data: object, prefix: str) -> str:
        """
        递归展平JSON数据为可读文本

        Args:
            data: JSON数据（可以是dict, list, 或基本类型）
            prefix: 当前层级的键名前缀

        Returns:
            展平后的文本
        """
        parts = []

        if isinstance(data, dict):
            for key, value in data.items():
                full_key = f"{prefix}.{key}" if prefix else key
                if isinstance(value, (dict, list)):
                    # 递归处理嵌套结构
                    nested = self._flatten_json(value, full_key)
                    parts.append(f"{full_key}: {nested}")
                else:
                    parts.append(f"{full_key}: {value}")

        elif isinstance(data, list):
            for i, item in enumerate(data):
                item_key = f"{prefix}[{i}]"
                if isinstance(item, (dict, list)):
                    nested = self._flatten_json(item, item_key)
                    parts.append(nested)
                else:
                    parts.append(f"{item_key}: {item}")

        else:
            parts.append(str(data))

        return '\n'.join(parts)

    def _parse_html(self, content: str) -> str:
        """
        解析HTML文件

        去除HTML标签，保留纯文本内容。

        Args:
            content: HTML原始内容

        Returns:
            提取的纯文本
        """
        extractor = _HTMLTextExtractor()
        try:
            extractor.feed(content)
        except Exception as e:
            raise ValueError(f"HTML解析失败: {e}")

        return extractor.get_text()

    def _parse_xml(self, content: str) -> str:
        """
        解析XML文件

        递归提取XML元素文本内容，保留层级结构信息。

        Args:
            content: XML原始内容

        Returns:
            提取的文本内容
        """
        try:
            root = ET.fromstring(content)
        except ET.ParseError as e:
            raise ValueError(f"XML解析失败: {e}")

        parts = []
        self._extract_xml_elements(root, parts)
        return '\n'.join(parts).strip()

    def _extract_xml_elements(
        self, element: ET.Element, parts: list, depth: int = 0
    ) -> None:
        """
        递归提取XML元素的文本内容

        Args:
            element: XML元素
            parts: 结果收集列表
            depth: 当前递归深度
        """
        # 获取当前元素的文本
        text = element.text.strip() if element.text else ""
        if text:
            indent = "  " * depth
            parts.append(f"{indent}{element.tag}: {text}")

        # 递归处理子元素
        for child in element:
            self._extract_xml_elements(child, parts, depth + 1)

        # 获取尾部文本
        tail = element.tail.strip() if element.tail else ""
        if tail:
            parts.append(tail)

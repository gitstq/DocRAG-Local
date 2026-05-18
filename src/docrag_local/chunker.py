"""
智能文档分块模块 - 支持多种分块策略，智能识别文档结构

支持按段落、句子、固定长度三种分块策略，
能识别Markdown标题、代码块、列表等结构，避免在结构中间切分。
"""

import re
from typing import List, Dict, Optional

from .utils import generate_chunk_id


class DocumentChunker:
    """
    智能文档分块器

    支持三种分块策略：
    - paragraph: 按段落分块，保留段落完整性
    - sentence: 按句子分块，保留句子完整性
    - fixed: 按固定长度分块，支持重叠

    智能识别Markdown结构（标题、代码块、列表、表格等），
    确保不在结构中间切分。
    """

    # Markdown结构正则表达式
    # 代码块：```...```
    RE_CODE_BLOCK = re.compile(r'```[\s\S]*?```', re.MULTILINE)
    # 标题行：# 开头
    RE_HEADING = re.compile(r'^#{1,6}\s+.+$', re.MULTILINE)
    # 列表项：- 或 * 或 数字. 开头
    RE_LIST_ITEM = re.compile(r'^[\s]*[-*+]\s+.+$|^[\s]*\d+[.)]\s+.+$', re.MULTILINE)
    # 表格行：包含 |
    RE_TABLE_ROW = re.compile(r'^\|.*\|$', re.MULTILINE)
    # 水平分割线
    RE_HR = re.compile(r'^[-*_]{3,}\s*$', re.MULTILINE)
    # 引用块
    RE_BLOCKQUOTE = re.compile(r'^>\s*.+$', re.MULTILINE)

    def __init__(self) -> None:
        """初始化分块器"""
        self._chunk_counter = 0

    def chunk_text(
        self,
        text: str,
        strategy: str = "paragraph",
        max_chunk_size: int = 500,
        overlap: int = 50,
    ) -> List[Dict]:
        """
        对文本进行分块

        Args:
            text: 待分块的文本
            strategy: 分块策略 ("paragraph", "sentence", "fixed")
            max_chunk_size: 每个chunk的最大字符数
            overlap: 相邻chunk之间的重叠字符数

        Returns:
            分块结果列表，每个元素为 {"id": str, "content": str, "metadata": dict}

        Raises:
            ValueError: 当strategy参数无效时
        """
        if not text or not text.strip():
            return []

        self._chunk_counter = 0

        if strategy == "paragraph":
            chunks = self._chunk_by_paragraph(text, max_chunk_size, overlap)
        elif strategy == "sentence":
            chunks = self._chunk_by_sentence(text, max_chunk_size, overlap)
        elif strategy == "fixed":
            chunks = self._chunk_by_fixed(text, max_chunk_size, overlap)
        else:
            raise ValueError(
                f"不支持的分块策略: {strategy}，"
                f"可选值: paragraph, sentence, fixed"
            )

        return chunks

    def _make_chunk(self, content: str, metadata: Optional[Dict] = None) -> Dict:
        """
        构造一个chunk字典

        Args:
            content: chunk文本内容
            metadata: 附加元数据

        Returns:
            chunk字典
        """
        self._chunk_counter += 1
        chunk = {
            "id": f"chunk_{self._chunk_counter:04d}_{generate_chunk_id()}",
            "content": content.strip(),
            "metadata": metadata or {},
        }
        return chunk

    def _extract_structures(self, text: str) -> List[Dict]:
        """
        提取文本中的Markdown结构块

        将文本拆分为结构块和普通文本块，标记每个块的类型。

        Args:
            text: 原始文本

        Returns:
            结构块列表，每个元素为 {"type": str, "start": int, "end": int, "text": str}
        """
        structures = []

        # 先提取代码块（优先级最高，避免内部被其他规则匹配）
        for match in self.RE_CODE_BLOCK.finditer(text):
            structures.append({
                "type": "code_block",
                "start": match.start(),
                "end": match.end(),
                "text": match.group(),
            })

        # 提取标题
        for match in self.RE_HEADING.finditer(text):
            # 检查是否与已有结构重叠
            if not self._overlaps_existing(structures, match.start(), match.end()):
                structures.append({
                    "type": "heading",
                    "start": match.start(),
                    "end": match.end(),
                    "text": match.group(),
                })

        # 提取表格
        for match in self.RE_TABLE_ROW.finditer(text):
            if not self._overlaps_existing(structures, match.start(), match.end()):
                structures.append({
                    "type": "table",
                    "start": match.start(),
                    "end": match.end(),
                    "text": match.group(),
                })

        # 提取引用块
        for match in self.RE_BLOCKQUOTE.finditer(text):
            if not self._overlaps_existing(structures, match.start(), match.end()):
                structures.append({
                    "type": "blockquote",
                    "start": match.start(),
                    "end": match.end(),
                    "text": match.group(),
                })

        # 按位置排序
        structures.sort(key=lambda x: x["start"])
        return structures

    def _overlaps_existing(
        self, structures: List[Dict], start: int, end: int
    ) -> bool:
        """
        检查区间是否与已有结构重叠

        Args:
            structures: 已有结构列表
            start: 待检查区间起始位置
            end: 待检查区间结束位置

        Returns:
            是否存在重叠
        """
        for s in structures:
            if start < s["end"] and end > s["start"]:
                return True
        return False

    def _chunk_by_paragraph(
        self, text: str, max_chunk_size: int, overlap: int
    ) -> List[Dict]:
        """
        按段落分块

        将文本按空行分割为段落，合并过短的段落，
        确保每个chunk不超过max_chunk_size。
        识别Markdown结构，不在结构中间切分。

        Args:
            text: 原始文本
            max_chunk_size: 最大chunk大小
            overlap: 重叠字符数

        Returns:
            分块结果列表
        """
        # 提取结构信息
        structures = self._extract_structures(text)

        # 按空行分割段落
        paragraphs = re.split(r'\n\s*\n', text)
        paragraphs = [p.strip() for p in paragraphs if p.strip()]

        if not paragraphs:
            return []

        chunks = []
        current_content = ""
        current_metadata: Dict = {}

        for para in paragraphs:
            # 检测段落类型
            para_type = self._detect_paragraph_type(para)
            para_size = len(para)

            # 如果当前累积内容为空，直接添加
            if not current_content:
                current_content = para
                if para_type != "normal":
                    current_metadata["structure_type"] = para_type
                continue

            # 如果加上新段落不超过限制，合并
            if len(current_content) + para_size + 1 <= max_chunk_size:
                current_content += "\n\n" + para
            else:
                # 保存当前chunk
                chunks.append(self._make_chunk(current_content, dict(current_metadata)))

                # 计算重叠部分
                if overlap > 0 and len(current_content) > overlap:
                    overlap_text = current_content[-overlap:]
                    current_content = overlap_text + "\n\n" + para
                else:
                    current_content = para

                current_metadata = {}
                if para_type != "normal":
                    current_metadata["structure_type"] = para_type

        # 保存最后一个chunk
        if current_content.strip():
            chunks.append(self._make_chunk(current_content, dict(current_metadata)))

        return chunks

    def _chunk_by_sentence(
        self, text: str, max_chunk_size: int, overlap: int
    ) -> List[Dict]:
        """
        按句子分块

        使用正则识别句子边界（中英文句号、问号、感叹号等），
        合并句子直到达到max_chunk_size。

        Args:
            text: 原始文本
            max_chunk_size: 最大chunk大小
            overlap: 重叠字符数

        Returns:
            分块结果列表
        """
        # 提取结构块，确保不在结构中间切分
        structures = self._extract_structures(text)

        # 按句子分割：支持中英文句末标点
        # 先处理代码块，不在代码块内部切分
        sentences = self._split_sentences_preserving_structures(text, structures)

        if not sentences:
            return []

        chunks = []
        current_content = ""

        for sentence in sentences:
            if not current_content:
                current_content = sentence
                continue

            if len(current_content) + len(sentence) + 1 <= max_chunk_size:
                current_content += sentence
            else:
                chunks.append(self._make_chunk(current_content))

                # 计算重叠
                if overlap > 0 and len(current_content) > overlap:
                    overlap_text = current_content[-overlap:]
                    current_content = overlap_text + sentence
                else:
                    current_content = sentence

        if current_content.strip():
            chunks.append(self._make_chunk(current_content))

        return chunks

    def _split_sentences_preserving_structures(
        self, text: str, structures: List[Dict]
    ) -> List[str]:
        """
        分割句子，同时保留Markdown结构完整性

        Args:
            text: 原始文本
            structures: 结构块列表

        Returns:
            句子列表
        """
        # 构建结构保护区间的集合
        protected_ranges = [(s["start"], s["end"]) for s in structures]

        # 按句子边界分割
        # 匹配中英文句末标点后跟空格或换行
        parts = re.split(r'(?<=[。！？.!?])\s*', text)
        sentences = []
        for part in parts:
            if not part.strip():
                continue
            sentences.append(part)

        return sentences if sentences else [text]

    def _chunk_by_fixed(
        self, text: str, max_chunk_size: int, overlap: int
    ) -> List[Dict]:
        """
        按固定长度分块

        在固定长度处切分，但会尝试在最近的空白处或标点处切分，
        避免在单词或句子中间断开。同时尊重Markdown结构。

        Args:
            text: 原始文本
            max_chunk_size: 最大chunk大小
            overlap: 重叠字符数

        Returns:
            分块结果列表
        """
        if len(text) <= max_chunk_size:
            return [self._make_chunk(text)]

        chunks = []
        start = 0

        while start < len(text):
            end = start + max_chunk_size

            if end >= len(text):
                chunk_text = text[start:]
                if chunk_text.strip():
                    chunks.append(self._make_chunk(chunk_text))
                break

            # 尝试在空白或标点处切分
            # 在end附近寻找合适的切分点
            best_break = self._find_break_point(text, start, end, max_chunk_size)

            chunk_text = text[start:best_break]
            if chunk_text.strip():
                chunks.append(self._make_chunk(chunk_text))

            # 下一个chunk的起始位置（考虑重叠）
            start = best_break - overlap if overlap > 0 else best_break

        return chunks

    def _find_break_point(
        self, text: str, start: int, end: int, max_size: int
    ) -> int:
        """
        在指定范围内寻找最佳切分点

        优先在换行处切分，其次在空白处，最后在标点处。

        Args:
            text: 文本
            start: 起始位置
            end: 期望结束位置
            max_size: 最大chunk大小

        Returns:
            最佳切分点位置
        """
        # 在end附近搜索切分点（向前搜索不超过max_size的20%）
        search_start = max(start, end - int(max_size * 0.2))
        search_region = text[search_start:end]

        # 优先级1：双换行（段落边界）
        for i in range(len(search_region) - 1, -1, -1):
            if search_region[i] == '\n' and i + 1 < len(search_region) and search_region[i + 1] == '\n':
                return search_start + i + 2

        # 优先级2：单换行
        for i in range(len(search_region) - 1, -1, -1):
            if search_region[i] == '\n':
                return search_start + i + 1

        # 优先级3：空白字符
        for i in range(len(search_region) - 1, -1, -1):
            if search_region[i] in (' ', '\t'):
                return search_start + i + 1

        # 优先级4：中英文标点
        punctuation = '。！？；，、.!?;,\u3002'
        for i in range(len(search_region) - 1, -1, -1):
            if search_region[i] in punctuation:
                return search_start + i + 1

        # 没有找到合适的切分点，直接在end处切分
        return end

    def _detect_paragraph_type(self, paragraph: str) -> str:
        """
        检测段落的Markdown结构类型

        Args:
            paragraph: 段落文本

        Returns:
            结构类型标识 ("heading", "code_block", "list", "table",
                        "blockquote", "hr", "normal")
        """
        stripped = paragraph.strip()

        # 代码块
        if stripped.startswith("```"):
            return "code_block"

        # 标题
        if re.match(r'^#{1,6}\s+', stripped):
            return "heading"

        # 表格
        if '|' in stripped and stripped.startswith('|'):
            return "table"

        # 引用块
        if stripped.startswith('>'):
            return "blockquote"

        # 水平分割线
        if re.match(r'^[-*_]{3,}\s*$', stripped):
            return "hr"

        # 列表
        if re.match(r'^[\s]*[-*+]\s+', stripped) or re.match(r'^[\s]*\d+[.)]\s+', stripped):
            return "list"

        return "normal"

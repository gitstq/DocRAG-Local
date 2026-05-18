"""
工具模块 - 提供停用词、语言检测、分词、格式化等通用工具函数

零外部依赖，仅使用Python标准库。
"""

import re
import time
import uuid
from typing import Set


# ============================================================
# 内置英文停用词集合
# ============================================================
STOP_WORDS: Set[str] = {
    "a", "an", "the", "and", "or", "but", "if", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "as", "is", "was", "are", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "shall", "can", "need", "dare", "ought", "used",
    "it", "its", "this", "that", "these", "those", "i", "me", "my", "myself",
    "we", "our", "ours", "ourselves", "you", "your", "yours", "yourself",
    "yourselves", "he", "him", "his", "himself", "she", "her", "hers",
    "herself", "itself", "they", "them", "their", "theirs", "themselves",
    "what", "which", "who", "whom", "when", "where", "why", "how", "all",
    "each", "every", "both", "few", "more", "most", "other", "some", "such",
    "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very",
    "just", "because", "about", "into", "through", "during", "before", "after",
    "above", "below", "between", "out", "off", "over", "under", "again",
    "further", "then", "once", "here", "there", "up", "down", "also", "while",
    "until", "against", "s", "t", "don", "didn", "doesn", "won", "wouldn",
    "shouldn", "couldn", "isn", "aren", "wasn", "weren", "hasn", "haven",
    "hadn", "mustn", "ll", "ve", "re", "d", "m", "o",
}

# ANSI颜色代码映射
_COLORS = {
    "red": "\033[91m",
    "green": "\033[92m",
    "yellow": "\033[93m",
    "blue": "\033[94m",
    "magenta": "\033[95m",
    "cyan": "\033[96m",
    "white": "\033[97m",
    "bold": "\033[1m",
    "dim": "\033[2m",
    "reset": "\033[0m",
}


def detect_language(text: str) -> str:
    """
    检测文本的主要语言

    通过统计中文字符和英文字符的比例来判断：
    - 如果中文字符占比超过30%，返回 "zh"
    - 如果英文字符占比超过70%，返回 "en"
    - 否则返回 "mixed"

    Args:
        text: 待检测的文本

    Returns:
        语言标识: "zh", "en", 或 "mixed"
    """
    if not text or not text.strip():
        return "en"

    # 统计中文字符数量（CJK统一汉字范围）
    zh_chars = len(re.findall(r'[\u4e00-\u9fff\u3400-\u4dbf]', text))
    # 统计英文字母数量
    en_chars = len(re.findall(r'[a-zA-Z]', text))
    # 总字符数（去除空白）
    total_chars = len(re.findall(r'\S', text))

    if total_chars == 0:
        return "en"

    zh_ratio = zh_chars / total_chars
    en_ratio = en_chars / total_chars

    # 如果两种语言都存在（各自占比都超过10%），判定为混合文本
    if zh_ratio > 0.1 and en_ratio > 0.1:
        return "mixed"
    elif zh_ratio > 0.3:
        return "zh"
    elif en_ratio > 0.7:
        return "en"
    else:
        return "mixed"


def tokenize(text: str, lang: str = "auto") -> list:
    """
    对文本进行分词

    - 中文：按字符级别bigram切分
    - 英文：按空格+标点切分，转小写，去停用词
    - 混合文本：同时应用中文bigram和英文分词

    Args:
        text: 待分词的文本
        lang: 语言标识 ("zh", "en", "mixed", "auto")

    Returns:
        分词结果列表
    """
    if not text or not text.strip():
        return []

    if lang == "auto":
        lang = detect_language(text)

    tokens = []

    if lang == "zh":
        tokens = _tokenize_zh(text)
    elif lang == "en":
        tokens = _tokenize_en(text)
    else:
        # 混合文本：同时应用两种分词策略
        tokens = _tokenize_zh(text) + _tokenize_en(text)

    return tokens


def _tokenize_zh(text: str) -> list:
    """
    中文分词：提取中文字符序列，生成字符级bigram

    Args:
        text: 中文文本

    Returns:
        bigram列表
    """
    # 提取所有中文字符
    zh_chars = re.findall(r'[\u4e00-\u9fff\u3400-\u4dbf]', text)
    if len(zh_chars) < 2:
        return zh_chars  # 单个字符直接返回

    # 生成bigram
    bigrams = []
    for i in range(len(zh_chars) - 1):
        bigram = zh_chars[i] + zh_chars[i + 1]
        bigrams.append(bigram)

    # 同时保留单个字符作为unigram
    return zh_chars + bigrams


def _tokenize_en(text: str) -> list:
    """
    英文分词：按空格和标点切分，转小写，去停用词

    Args:
        text: 英文文本

    Returns:
        分词结果列表
    """
    # 转小写，按非字母数字字符切分
    words = re.findall(r'[a-zA-Z][a-zA-Z0-9]*', text.lower())
    # 去除停用词和单字符词
    tokens = [w for w in words if w not in STOP_WORDS and len(w) > 1]
    return tokens


def format_duration(seconds: float) -> str:
    """
    格式化耗时显示

    Args:
        seconds: 耗时秒数

    Returns:
        格式化的时间字符串，如 "1.234s" 或 "123ms"
    """
    if seconds < 0.001:
        return f"{seconds * 1000000:.0f}us"
    elif seconds < 1.0:
        return f"{seconds * 1000:.1f}ms"
    else:
        return f"{seconds:.3f}s"


def print_colored(text: str, color: str, no_color: bool = False) -> None:
    """
    彩色终端输出

    Args:
        text: 要输出的文本
        color: 颜色名称 (red/green/yellow/blue/magenta/cyan/white/bold/dim)
        no_color: 是否禁用颜色
    """
    if no_color:
        print(text)
    else:
        color_code = _COLORS.get(color, "")
        reset_code = _COLORS.get("reset", "")
        print(f"{color_code}{text}{reset_code}")


def create_banner() -> str:
    """
    生成ASCII Art Banner

    Returns:
        Banner字符串
    """
    banner = r"""
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║   ____        _        ____                             ║
║  |  _ \ _   _| |_ ___ | __ )  ___   __ _ _ __ ___  ___  ║
║  |  |_) | | | | __/ _ \|  _ \ / _ \ / _` | '__/ _ \/ __| ║
║  |  __/| |_| | || (_) | |_) | (_) | (_| | | |  __/\__ \ ║
║  |_|    \__,_|\__\___/|____/ \___/ \__, |_|  \___||___/ ║
║                                    |___/                 ║
║      本地文档RAG智能问答引擎 v1.0.0                       ║
║      零外部依赖 · 纯Python标准库实现                       ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
"""
    return banner


def generate_chunk_id() -> str:
    """
    生成唯一的chunk ID

    Returns:
        UUID格式的字符串ID
    """
    return str(uuid.uuid4())[:8]

"""
命令行入口模块 - 使用argparse实现CLI接口

提供子命令：ingest, query, interactive, stats, clear
零外部依赖，仅使用Python标准库。
"""

import argparse
import sys
from typing import Optional

from .tui import InteractiveTUI
from .engine import RAGEngine
from .utils import create_banner, format_duration, print_colored


def _add_common_args(parser: argparse.ArgumentParser) -> None:
    """添加通用参数到子命令解析器"""
    parser.add_argument(
        "--db", "-d",
        default=".docrag/index.db",
        help="数据库文件路径 (默认: .docrag/index.db)",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        default=False,
        help="禁用彩色输出",
    )


def create_parser() -> argparse.ArgumentParser:
    """
    创建命令行参数解析器

    Returns:
        配置好的ArgumentParser实例
    """
    parser = argparse.ArgumentParser(
        prog="docrag",
        description="DocRAG - 本地文档RAG智能问答引擎 (零外部依赖)",
    )

    parser.add_argument(
        "--version", "-v",
        action="version",
        version="docrag 1.0.0",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        help="可用子命令",
    )

    # ingest 子命令
    ingest_parser = subparsers.add_parser(
        "ingest",
        help="摄入文档或目录到索引",
    )
    ingest_parser.add_argument(
        "path",
        help="文件或目录路径",
    )
    ingest_parser.add_argument(
        "--strategy", "-s",
        choices=["paragraph", "sentence", "fixed"],
        default="paragraph",
        help="分块策略 (默认: paragraph)",
    )
    ingest_parser.add_argument(
        "--chunk-size", "-c",
        type=int,
        default=500,
        help="最大chunk大小 (默认: 500)",
    )
    ingest_parser.add_argument(
        "--overlap", "-o",
        type=int,
        default=50,
        help="chunk重叠字符数 (默认: 50)",
    )
    _add_common_args(ingest_parser)

    # query 子命令
    query_parser = subparsers.add_parser(
        "query",
        help="查询问题",
    )
    query_parser.add_argument(
        "question",
        help="查询问题",
    )
    query_parser.add_argument(
        "--method", "-m",
        choices=["tfidf", "bm25", "hybrid"],
        default="hybrid",
        help="检索方法 (默认: hybrid)",
    )
    query_parser.add_argument(
        "--top-k", "-k",
        type=int,
        default=5,
        help="返回结果数量 (默认: 5)",
    )
    _add_common_args(query_parser)

    # interactive 子命令
    interactive_parser = subparsers.add_parser(
        "interactive",
        aliases=["i"],
        help="启动交互模式",
    )
    _add_common_args(interactive_parser)

    # stats 子命令
    stats_parser = subparsers.add_parser(
        "stats",
        help="查看索引统计信息",
    )
    _add_common_args(stats_parser)

    # clear 子命令
    clear_parser = subparsers.add_parser(
        "clear",
        help="清空索引",
    )
    _add_common_args(clear_parser)

    return parser


def main(argv: Optional[list] = None) -> int:
    """
    命令行入口函数

    Args:
        argv: 命令行参数列表，None表示使用sys.argv

    Returns:
        退出码 (0=成功, 1=失败)
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    # 如果没有指定子命令，显示帮助
    if not args.command:
        parser.print_help()
        return 0

    no_color = getattr(args, "no_color", False)
    db_path = getattr(args, "db", ".docrag/index.db")

    try:
        if args.command == "ingest":
            return _cmd_ingest(args, no_color)
        elif args.command == "query":
            return _cmd_query(args, no_color)
        elif args.command in ("interactive", "i"):
            return _cmd_interactive(db_path, no_color)
        elif args.command == "stats":
            return _cmd_stats(db_path, no_color)
        elif args.command == "clear":
            return _cmd_clear(db_path, no_color)
        else:
            parser.print_help()
            return 1

    except KeyboardInterrupt:
        print()
        print_colored("操作已取消", "yellow", no_color)
        return 130
    except Exception as e:
        print_colored(f"错误: {e}", "red", no_color)
        return 1


def _cmd_ingest(args: argparse.Namespace, no_color: bool) -> int:
    """
    执行摄入命令

    Args:
        args: 命令行参数
        no_color: 是否禁用颜色

    Returns:
        退出码
    """
    engine = RAGEngine(db_path=args.db)
    try:
        print_colored(f"正在摄入: {args.path}", "cyan", no_color)

        result = engine.ingest(
            filepath_or_dir=args.path,
            strategy=args.strategy,
            max_chunk_size=args.chunk_size,
            overlap=args.overlap,
        )

        elapsed = format_duration(result["elapsed"])
        print_colored(
            f"摄入完成! 处理 {result['files_processed']} 个文件，"
            f"生成 {result['total_chunks']} 个文本块，"
            f"耗时 {elapsed}",
            "green",
            no_color,
        )
        return 0
    except FileNotFoundError as e:
        print_colored(f"错误: {e}", "red", no_color)
        return 1
    except Exception as e:
        print_colored(f"摄入失败: {e}", "red", no_color)
        return 1
    finally:
        engine.close()


def _cmd_query(args: argparse.Namespace, no_color: bool) -> int:
    """
    执行查询命令

    Args:
        args: 命令行参数
        no_color: 是否禁用颜色

    Returns:
        退出码
    """
    engine = RAGEngine(db_path=args.db)
    try:
        result = engine.query(
            question=args.question,
            top_k=args.top_k,
            method=args.method,
        )

        elapsed = format_duration(result["elapsed"])

        # 显示结果
        print_colored(f"问题: {result['question']}", "bold", no_color)
        print_colored(f"检索方法: {result['method']} | 耗时: {elapsed}", "dim", no_color)
        print_colored("-" * 60, "dim", no_color)
        print()
        print(result["answer"])
        print()

        if result["sources"]:
            print_colored("-" * 60, "dim", no_color)
            print_colored(f"找到 {len(result['sources'])} 个相关结果:", "yellow", no_color)
            for i, source in enumerate(result["sources"], 1):
                print_colored(
                    f"  [{i}] 相关度: {source['score']} | "
                    f"来源: {source['source_file']}",
                    "white",
                    no_color,
                )

        return 0
    except Exception as e:
        print_colored(f"查询失败: {e}", "red", no_color)
        return 1
    finally:
        engine.close()


def _cmd_interactive(db_path: str, no_color: bool) -> int:
    """
    启动交互模式

    Args:
        db_path: 数据库路径
        no_color: 是否禁用颜色

    Returns:
        退出码
    """
    tui = InteractiveTUI(db_path=db_path, no_color=no_color)
    tui.start()
    return 0


def _cmd_stats(db_path: str, no_color: bool) -> int:
    """
    显示统计信息

    Args:
        db_path: 数据库路径
        no_color: 是否禁用颜色

    Returns:
        退出码
    """
    engine = RAGEngine(db_path=db_path)
    try:
        stats = engine.get_stats()

        print_colored("DocRAG 索引统计信息", "bold", no_color)
        print_colored("=" * 40, "dim", no_color)
        print_colored(f"  文档数量:     {stats['num_documents']}", "white", no_color)
        print_colored(f"  词汇量:       {stats['vocab_size']}", "white", no_color)
        print_colored(f"  索引条目数:   {stats['index_entries']}", "white", no_color)
        print_colored(f"  平均文档长度: {stats['avg_doc_length']}", "white", no_color)
        print_colored(f"  数据库大小:   {stats['db_size_mb']} MB", "white", no_color)
        print_colored(f"  数据库路径:   {stats['db_path']}", "dim", no_color)

        return 0
    except Exception as e:
        print_colored(f"获取统计信息失败: {e}", "red", no_color)
        return 1
    finally:
        engine.close()


def _cmd_clear(db_path: str, no_color: bool) -> int:
    """
    清空索引

    Args:
        db_path: 数据库路径
        no_color: 是否禁用颜色

    Returns:
        退出码
    """
    engine = RAGEngine(db_path=db_path)
    try:
        engine.delete_collection()
        print_colored("索引已清空", "green", no_color)
        return 0
    except Exception as e:
        print_colored(f"清空索引失败: {e}", "red", no_color)
        return 1
    finally:
        engine.close()


if __name__ == "__main__":
    sys.exit(main())

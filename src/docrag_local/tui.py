"""
终端交互界面模块 - 提供命令行交互式问答体验

支持文档摄入、查询、统计查看等功能，
使用ANSI颜色代码美化终端输出。
"""

import sys
from typing import Optional

from .engine import RAGEngine
from .utils import (
    _COLORS,
    create_banner,
    format_duration,
    print_colored,
)


class InteractiveTUI:
    """
    交互式终端界面

    提供命令行交互循环，支持以下命令：
    - /ingest <path>  - 摄入文档
    - /query <question> 或直接输入问题 - 查询
    - /stats - 查看统计
    - /method <tfidf|bm25|hybrid> - 切换检索方法
    - /top <n> - 设置返回结果数
    - /clear - 清空索引
    - /help - 帮助
    - /quit - 退出
    """

    def __init__(
        self,
        db_path: str = ".docrag/index.db",
        no_color: bool = False,
    ) -> None:
        """
        初始化交互界面

        Args:
            db_path: 数据库路径
            no_color: 是否禁用彩色输出
        """
        self.engine = RAGEngine(db_path=db_path)
        self.no_color = no_color
        self.method = "hybrid"
        self.top_k = 5

    def start(self) -> None:
        """
        启动交互循环

        显示欢迎信息，进入命令输入循环。
        """
        # 显示Banner
        banner = create_banner()
        if not self.no_color:
            banner = f"{_COLORS['cyan']}{banner}{_COLORS['reset']}"
        print(banner)

        print_colored("欢迎使用 DocRAG 本地文档智能问答引擎", "green", self.no_color)
        print_colored("输入 /help 查看可用命令，直接输入问题即可查询", "dim", self.no_color)
        print()

        # 进入交互循环
        while True:
            try:
                # 显示提示符
                prompt = "docrag> "
                if not self.no_color:
                    prompt = f"{_COLORS['green']}{prompt}{_COLORS['reset']}"

                user_input = input(prompt).strip()

                if not user_input:
                    continue

                # 处理命令
                if user_input.startswith("/"):
                    self._handle_command(user_input)
                else:
                    # 直接作为查询处理
                    self._handle_query(user_input)

            except KeyboardInterrupt:
                print()
                print_colored("\n检测到中断信号，正在退出...", "yellow", self.no_color)
                break
            except EOFError:
                print()
                break
            except Exception as e:
                print_colored(f"错误: {e}", "red", self.no_color)

        # 清理资源
        self.engine.close()
        print_colored("再见！", "cyan", self.no_color)

    def _handle_command(self, command: str) -> None:
        """
        处理斜杠命令

        Args:
            command: 用户输入的命令字符串
        """
        parts = command.split(maxsplit=1)
        cmd = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""

        if cmd == "/help":
            self._show_help()
        elif cmd == "/ingest":
            self._handle_ingest(args)
        elif cmd == "/query":
            self._handle_query(args)
        elif cmd == "/stats":
            self._handle_stats()
        elif cmd == "/method":
            self._handle_method(args)
        elif cmd == "/top":
            self._handle_top(args)
        elif cmd == "/clear":
            self._handle_clear()
        elif cmd in ("/quit", "/exit", "/q"):
            print_colored("正在退出...", "yellow", self.no_color)
            self.engine.close()
            sys.exit(0)
        else:
            print_colored(f"未知命令: {cmd}，输入 /help 查看帮助", "red", self.no_color)

    def _handle_ingest(self, path: str) -> None:
        """
        处理文档摄入命令

        Args:
            path: 文件或目录路径
        """
        if not path:
            print_colored("用法: /ingest <文件或目录路径>", "yellow", self.no_color)
            return

        print_colored(f"正在摄入: {path}", "cyan", self.no_color)

        try:
            result = self.engine.ingest(path)
            elapsed = format_duration(result["elapsed"])

            print_colored(
                f"摄入完成! 处理 {result['files_processed']} 个文件，"
                f"生成 {result['total_chunks']} 个文本块，"
                f"耗时 {elapsed}",
                "green",
                self.no_color,
            )
        except FileNotFoundError as e:
            print_colored(f"错误: {e}", "red", self.no_color)
        except Exception as e:
            print_colored(f"摄入失败: {e}", "red", self.no_color)

    def _handle_query(self, question: str) -> None:
        """
        处理查询命令

        Args:
            question: 用户问题
        """
        if not question:
            print_colored("用法: /query <问题> 或直接输入问题", "yellow", self.no_color)
            return

        print_colored(f"正在检索 [{self.method}]...", "cyan", self.no_color)

        try:
            result = self.engine.query(
                question=question,
                top_k=self.top_k,
                method=self.method,
            )

            elapsed = format_duration(result["elapsed"])

            # 显示问题
            print()
            print_colored(f"问题: {result['question']}", "bold", self.no_color)
            print_colored(f"检索方法: {result['method']} | 耗时: {elapsed}", "dim", self.no_color)
            print_colored("-" * 60, "dim", self.no_color)

            # 显示答案
            print()
            print(result["answer"])
            print()

            # 显示来源摘要
            if result["sources"]:
                print_colored("-" * 60, "dim", self.no_color)
                print_colored(f"找到 {len(result['sources'])} 个相关结果:", "yellow", self.no_color)
                for i, source in enumerate(result["sources"], 1):
                    score_color = "green" if source["score"] > 5 else "yellow" if source["score"] > 1 else "dim"
                    print_colored(
                        f"  [{i}] 相关度: {source['score']} | "
                        f"来源: {source['source_file']}",
                        score_color,
                        self.no_color,
                    )
            print()

        except Exception as e:
            print_colored(f"查询失败: {e}", "red", self.no_color)

    def _handle_stats(self) -> None:
        """处理统计信息命令"""
        try:
            stats = self.engine.get_stats()

            print_colored("索引统计信息", "bold", self.no_color)
            print_colored("=" * 40, "dim", self.no_color)
            print_colored(f"  文档数量:     {stats['num_documents']}", "white", self.no_color)
            print_colored(f"  词汇量:       {stats['vocab_size']}", "white", self.no_color)
            print_colored(f"  索引条目数:   {stats['index_entries']}", "white", self.no_color)
            print_colored(f"  平均文档长度: {stats['avg_doc_length']}", "white", self.no_color)
            print_colored(f"  数据库大小:   {stats['db_size_mb']} MB", "white", self.no_color)
            print_colored(f"  数据库路径:   {stats['db_path']}", "dim", self.no_color)
            print()

        except Exception as e:
            print_colored(f"获取统计信息失败: {e}", "red", self.no_color)

    def _handle_method(self, method: str) -> None:
        """
        处理切换检索方法命令

        Args:
            method: 检索方法名称
        """
        method = method.strip().lower()
        if method not in ("tfidf", "bm25", "hybrid"):
            print_colored(
                "用法: /method <tfidf|bm25|hybrid>",
                "yellow",
                self.no_color,
            )
            return

        self.method = method
        print_colored(f"检索方法已切换为: {method}", "green", self.no_color)

    def _handle_top(self, n_str: str) -> None:
        """
        处理设置返回结果数命令

        Args:
            n_str: 结果数量字符串
        """
        try:
            n = int(n_str.strip())
            if n < 1 or n > 50:
                print_colored("结果数量范围: 1-50", "yellow", self.no_color)
                return
            self.top_k = n
            print_colored(f"返回结果数已设置为: {n}", "green", self.no_color)
        except ValueError:
            print_colored("用法: /top <数字>", "yellow", self.no_color)

    def _handle_clear(self) -> None:
        """处理清空索引命令"""
        try:
            self.engine.delete_collection()
            print_colored("索引已清空", "green", self.no_color)
        except Exception as e:
            print_colored(f"清空索引失败: {e}", "red", self.no_color)

    def _show_help(self) -> None:
        """显示帮助信息"""
        help_text = """
可用命令:
  /ingest <path>              摄入文档或目录
  /query <question>           查询问题
  /stats                      查看索引统计信息
  /method <tfidf|bm25|hybrid> 切换检索方法 (当前: {method})
  /top <n>                    设置返回结果数 (当前: {top_k})
  /clear                      清空索引
  /help                       显示此帮助信息
  /quit                       退出程序

提示:
  - 直接输入文本即可作为问题进行查询
  - 支持 .md .txt .csv .json .html .xml 格式
  - 按 Ctrl+C 可随时退出
""".format(method=self.method, top_k=self.top_k)

        print_colored(help_text, "white", self.no_color)

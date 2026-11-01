"""
JungleScript (بیشه) - Command Line Interface (CLI), Phase Inspector & Interactive REPL
"""

import argparse
import os
import pprint
import sys
from typing import List, Optional
from . import (
    Interpreter,
    JungleError,
    Lexer,
    Parser,
    SemanticAnalyzer,
    Token,
    TokenType,
    run_jungle_code,
)


def _configure_utf8_console() -> None:
    """Ensures Windows console outputs Persian UTF-8 characters properly."""
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if stream is not None and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                pass


def format_tokens_table(tokens: List[Token]) -> str:
    headers = ["#", "Category", "TokenType", "Lexeme", "Literal", "Line:Col"]
    rows = []
    for idx, t in enumerate(tokens, start=1):
        rows.append([
            str(idx),
            t.category.value,
            t.type.name,
            repr(t.lexeme),
            repr(t.literal) if t.literal is not None else "-",
            f"{t.line}:{t.column}",
        ])
    widths = [len(h) for h in headers]
    for r in rows:
        for i, cell in enumerate(r):
            widths[i] = max(widths[i], len(cell))
    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    head = "| " + " | ".join(headers[i].ljust(widths[i]) for i in range(len(headers))) + " |"
    lines = [sep, head, sep]
    for r in rows:
        lines.append("| " + " | ".join(r[i].ljust(widths[i]) for i in range(len(headers))) + " |")
    lines.append(sep)
    return "\n".join(lines)


def run_file(
    file_path: str,
    show_tokens: bool = False,
    show_ast: bool = False,
    show_symbols: bool = False,
    weather_override: Optional[str] = None,
    fix_bidi: bool = True,
) -> int:
    if not os.path.exists(file_path):
        print(f"خطا: فایل '{file_path}' یافت نشد.", file=sys.stderr)
        return 1

    with open(file_path, "r", encoding="utf-8") as f:
        source = f.read()

    try:
        # Phase 1: Lexer
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        if show_tokens:
            print("\n=== [فاز ۱: جدول توکن‌های تحلیل‌گر لغوی (Lexical Tokens)] ===")
            print(format_tokens_table(tokens))

        # Phase 2: Parser & AST
        parser = Parser(tokens)
        program = parser.parseProgram()
        if weather_override:
            program.weather_mode = weather_override
        if show_ast:
            print("\n=== [فاز ۲: درخت نحو انتزاعی (Abstract Syntax Tree - AST)] ===")
            pprint.pprint(program, width=100)

        # Phase 3: Semantic Analysis
        semantic = SemanticAnalyzer()
        sem_scope = semantic.analyze(program)
        if show_symbols:
            print("\n=== [فاز ۳: جدول ثبت گونه‌های جنگل (Semantic Symbol Table)] ===")
            print(sem_scope.format_registry_table())

        # Phase 4: Interpreter
        interpreter = Interpreter(stdout=sys.stdout, stderr=sys.stderr, fix_bidi=fix_bidi)
        interpreter.interpret(program)

        if show_symbols:
            print("\n=== [فاز ۴: وضعیت نهایی جدول نمادها در زمان اجرا (Runtime Symbol Table)] ===")
            print(interpreter.global_scope.format_registry_table())

        return 0
    except JungleError as err:
        print(f"\n❌ {err}", file=sys.stderr)
        return 1


def run_repl() -> None:
    print("🌴===================================================================🌴")
    print("   بیشه (JungleScript v1.0) - محیط تعاملی اکوسیستم زنده (REPL)")
    print("   برای خروج دستور 'Sunset' یا 'exit' را وارد کنید.")
    print("   برای مشاهده جدول نمادها دستور ':table' را وارد کنید.")
    print("🌴===================================================================🌴")

    interpreter = Interpreter(stdout=sys.stdout, stderr=sys.stderr)
    while True:
        try:
            line = input("jungle> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n🌅 غروب خورشید (Sunset) - خروج از محیط بیشه.")
            break

        if not line:
            continue
        if line in ("exit", "quit", "Sunset"):
            interpreter._perform_sunset_cleanup()
            print("🌅 غروب خورشید (Sunset) - منابع آزاد شدند.")
            break
        if line == ":table":
            print(interpreter.current_scope.format_registry_table())
            continue

        try:
            tokens = Lexer(line).tokenize()
            program = Parser(tokens, require_sunrise=False).parseProgram()
            for stmt in program.statements:
                interpreter.visit_stmt(stmt)
        except JungleError as err:
            print(f"❌ {err}", file=sys.stderr)


def main(argv: Optional[List[str]] = None) -> int:
    _configure_utf8_console()
    parser = argparse.ArgumentParser(
        description="کامپایلر و مفسر زبان برنامه‌نویسی جنگلی بیشه (JungleScript)"
    )
    parser.add_argument("file", nargs="?", help="مسیر فایل کد منبع با پسوند .jungle")
    parser.add_argument("--tokens", action="store_true", help="نمایش جدول توکن‌های فاز ۱ (Lexer)")
    parser.add_argument("--ast", action="store_true", help="نمایش درخت نحو انتزاعی فاز ۲ (AST)")
    parser.add_argument("--symbols", action="store_true", help="نمایش جدول نمادها فاز ۳ و ۴ (Symbol Table)")
    parser.add_argument(
        "--weather",
        choices=["Sunny", "Foggy", "Stormy"],
        default=None,
        help="تنظیم حالت آب‌وهوای مفسر (Sunny: عادی، Foggy: دیباگ، Stormy: سخت‌گیرانه)",
    )
    parser.add_argument(
        "--no-bidi",
        action="store_true",
        help="غیرفعال‌سازی شکل‌دهی و معکوس‌سازی متون فارسی (جهت ترمینال‌های دارای پشتیبانی پیش‌فرض RTL)",
    )
    parser.add_argument("--repl", action="store_true", help="اجرای محیط تعاملی خط فرمان (REPL)")
    parser.add_argument("--demo", action="store_true", help="اجرای تمام نمونه‌برنامه‌های پوشه examples")

    args = parser.parse_args(argv)

    if args.demo:
        examples_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "examples")
        if not os.path.isdir(examples_dir):
            print("پوشه examples یافت نشد.", file=sys.stderr)
            return 1
        files = sorted(f for f in os.listdir(examples_dir) if f.endswith(".jungle"))
        for fname in files:
            fpath = os.path.join(examples_dir, fname)
            print(f"\n{'=' * 70}")
            print(f"🌴 اجرای نمونه‌برنامه: {fname}")
            print(f"{'=' * 70}")
            rc = run_file(
                fpath,
                show_tokens=args.tokens,
                show_ast=args.ast,
                show_symbols=args.symbols,
                weather_override=args.weather,
                fix_bidi=not args.no_bidi,
            )
            if rc != 0:
                return rc
        return 0

    if args.repl or not args.file:
        run_repl()
        return 0

    return run_file(
        args.file,
        show_tokens=args.tokens,
        show_ast=args.ast,
        show_symbols=args.symbols,
        weather_override=args.weather,
        fix_bidi=not args.no_bidi,
    )


if __name__ == "__main__":
    sys.exit(main())

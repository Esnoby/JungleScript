# ۰. معرفی ماژول، بارگذاری ابزارها و پیکربندی خروجی یونیکد کنسول {#2ecc71, 41}
# ==========================================
"""
JungleScript (بیشه) - Command Line Interface (CLI), Phase Inspector & Interactive REPL
"""

# پردازش آرگومان‌های خط فرمان: استخراج پارامترها، پرچم‌ها و مسیر فایل ورودی
import argparse
# عملیات سیستم‌عامل و فایل: بررسی وجود فایل منبع و پیمایش پوشه‌های پروژه
import os
# چاپ ساختاریافته اشیاء پیچیده: نمایش درخت نحو انتزاعی با تورفتگی منظم
import pprint
# ارتباط با جریان‌های استاندارد و سیستم: خواندن آرگومان‌ها و بازگرداندن کد وضعیت
import sys
# تعاریف تایپ‌های ایستا: تعیین مشخصات آرگومان‌ها و خروجی توابع
from typing import List, Optional

# هسته کامپایلر و مفسر بیشه: دسترسی به تمام فازها جهت اجرای خط‌لوله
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
    """پیکربندی کدبندی کنسول روی UTF-8 جهت نمایش بدون اشکال حروف فارسی در ویندوز."""
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if stream is not None and hasattr(stream, "reconfigure"):
            try:
                # فعال‌سازی انکودینگ utf-8 روی جریان خروجی استاندارد
                stream.reconfigure(encoding="utf-8")
            except Exception:
                # نادیده‌گرفتن خطا در صورت عدم پشتیبانی ترمینال یا پایتون قدیمی
                pass
# ==========================================

# ۱. قالب‌بندی و چاپ جدولی توکن‌های اسکن‌شده (Tokens Table Formatter) {#3498db, 30}
# ==========================================
def format_tokens_table(tokens: List[Token]) -> str:
    """رندر و قالب‌بندی جدولی اسکی برای پرچم --tokens جهت بازرسی خروجی فاز ۱."""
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

    # محاسبه عرض ستون‌ها بر اساس طول محتویات
    widths = [len(h) for h in headers]
    for r in rows:
        for i, cell in enumerate(r):
            widths[i] = max(widths[i], len(cell))

    # ترسیم حاشیه‌ها و ردیف‌های جدول
    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    head = "| " + " | ".join(headers[i].ljust(widths[i]) for i in range(len(headers))) + " |"
    lines = [sep, head, sep]
    for r in rows:
        lines.append("| " + " | ".join(r[i].ljust(widths[i]) for i in range(len(headers))) + " |")
    lines.append(sep)
    return "\n".join(lines)
# ==========================================

# ۲. خط‌لوله اجرای فایل و بازرسی فازهای کامپایلر (run_file Inspector) {#9b59b6, 61}
# ==========================================
def run_file(
    file_path: str,
    show_tokens: bool = False,
    show_ast: bool = False,
    show_symbols: bool = False,
    weather_override: Optional[str] = None,
    fix_bidi: bool = True,
) -> int:
    """خواندن فایل منبع .jungle و هدایت آن از فاز ۱ تا فاز ۴ همراه با بازرسی بصری اختیاری."""
    # اعتبارسنجی فیزیکی وجود فایل منبع: جلوگیری از پرتاب استثنای خام سیستم‌عامل
    if not os.path.exists(file_path):
        print(f"خطا: فایل '{file_path}' یافت نشد.", file=sys.stderr)
        return 1

    with open(file_path, "r", encoding="utf-8") as f:
        source = f.read()

    try:
        # ۲.۱. فاز ۱: تحلیل لغوی و بازرسی جدول توکن‌ها {#fa0, 7}
        # فاز ۱: تحلیل لغوی (Lexer)
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        if show_tokens:
            print("\n=== [فاز ۱: جدول توکن‌های تحلیل‌گر لغوی (Lexical Tokens)] ===")
            print(format_tokens_table(tokens))

        # ۲.۲. فاز ۲: تحلیل نحوی و نمایش درخت نحو انتزاعی {#1abc9c, 9}
        # فاز ۲: تحلیل نحوی و درخت نحو انتزاعی (Parser & AST)
        parser = Parser(tokens)
        program = parser.parseProgram()
        if weather_override:
            program.weather_mode = weather_override
        if show_ast:
            print("\n=== [فاز ۲: درخت نحو انتزاعی (Abstract Syntax Tree - AST)] ===")
            pprint.pprint(program, width=100)

        # ۲.۳. فاز ۳: تحلیل معنایی و ثبت جدول نمادهای زیستی {#e67e22, 7}
        # فاز ۳: تحلیل معنایی و جدول نمادها (Semantic Analysis)
        semantic = SemanticAnalyzer()
        sem_scope = semantic.analyze(program)
        if show_symbols:
            print("\n=== [فاز ۳: جدول ثبت گونه‌های جنگل (Semantic Symbol Table)] ===")
            print(sem_scope.format_registry_table())

        # ۲.۴. فاز ۴: ارزیابی و اجرای مفسر با سیستم بقای اصلح {#2ecc71, 14}
        # فاز ۴: ارزیابی و اجرای مفسر با سیستم بقای اصلح (Interpreter)
        interpreter = Interpreter(stdout=sys.stdout, stderr=sys.stderr, fix_bidi=fix_bidi)
        interpreter.interpret(program)

        # نمایش وضعیت نهایی جدول نمادها پس از پایان اجرای برنامه
        if show_symbols:
            print("\n=== [فاز ۴: وضعیت نهایی جدول نمادها در زمان اجرا (Runtime Symbol Table)] ===")
            print(interpreter.global_scope.format_registry_table())

        return 0
    except JungleError as err:
        # نمایش خطاهای کنترل‌شده زیست‌محیطی زبان بیشه با نشانگر قرمز در خروجی خطا
        print(f"\n❌ {err}", file=sys.stderr)
        return 1
# ==========================================

# ۳. محیط تعاملی خط فرمان بیشه (Interactive REPL) {#e67e22, 40}
# ==========================================
def run_repl() -> None:
    """اجرای محیط تعاملی خط فرمان (Read-Eval-Print Loop) جهت اجرای گام‌به‌گام دستورات بیشه."""
    print("🌴===================================================================🌴")
    print("   بیشه (JungleScript v1.0) - محیط تعاملی اکوسیستم زنده (REPL)")
    print("   برای خروج دستور 'Sunset' یا 'exit' را وارد کنید.")
    print("   برای مشاهده جدول نمادها دستور ':table' را وارد کنید.")
    print("🌴===================================================================🌴")

    interpreter = Interpreter(stdout=sys.stdout, stderr=sys.stderr)
    while True:
        # ۳.۱. دریافت دستور و مدیریت کلیدهای خروج و غروب آفتاب {#fa0, 18}
        try:
            line = input("jungle> ").strip()
        except (EOFError, KeyboardInterrupt):
            # خروج تمیز با کلیدهای میانبر Ctrl+C یا Ctrl+D
            print("\n🌅 غروب خورشید (Sunset) - خروج از محیط بیشه.")
            break

        if not line:
            continue
        if line in ("exit", "quit", "Sunset"):
            # آزادسازی منابع هنگام غروب آفتاب
            interpreter._perform_sunset_cleanup()
            print("🌅 غروب خورشید (Sunset) - منابع آزاد شدند.")
            break
        if line == ":table":
            print(interpreter.current_scope.format_registry_table())
            continue

        # ۳.۲. پارس و اجرای خط‌به‌خط دستور در مفسر تعاملی {#95c, 8}
        try:
            # پارس و اجرای تعاملی بدون الزام به درج Sunrise/Sunset در هر خط
            tokens = Lexer(line).tokenize()
            program = Parser(tokens, require_sunrise=False).parseProgram()
            for stmt in program.statements:
                interpreter.visit_stmt(stmt)
        except JungleError as err:
            print(f"❌ {err}", file=sys.stderr)
# ==========================================

# ۴. پارسر آرگومان‌ها، مدیریت پرچم‌های خط فرمان و نقطه ورود (CLI Entry Point) {#1abc9c, 72}
# ==========================================
def main(argv: Optional[List[str]] = None) -> int:
    """پیکربندی آرگومان‌ها، گزینه‌های خط فرمان و هدایت جریان اجرا به حالت مناسب."""
    # ۴.۱. تعریف آرگومان‌ها و پرچم‌های خط فرمان {#fa0, 24}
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

    # ۴.۲. مدیریت اجرای حالت دمو (demo) روی فایل‌های نمونه {#95c, 24}
    # اجرای حالت دمو: اجرای متوالی تمام برنامه‌های موجود در پوشه examples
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

    # ۴.۳. هدایت به محیط تعاملی یا اجرای فایل ورودی {#e67e22, 17}
    # ورود به محیط تعاملی در صورت عدم تعیین فایل یا استفاده از پرچم --repl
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
# ==========================================

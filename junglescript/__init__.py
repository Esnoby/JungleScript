# ۰. معرفی بسته، مستندات معماری و بارگذاری ماژول‌های داخلی {#2ecc71, 46}
# ==========================================
"""
JungleScript (بیشه) - Complete Compiler & Interpreter Package
Implements Phase 1 (Lexer), Phase 2 (Parser & AST), Phase 3 (Semantic Analyzer & Symbol Table),
and Phase 4 (AST Evaluator / Interpreter with Survival of the Fittest GC).
"""

# مدیریت جریان‌های حافظه ورودی/خروجی: ضبط خروجی متنی در صورت عدم انتقال شیء استریم
import io
# افزایش خوانایی کد و اعتبارسنجی ایستا: تعیین تایپ‌های صریح در پارامترها و خروجی
from typing import Any, Callable, Dict, Optional, TextIO

# گره ریشه درخت نحو انتزاعی: ساختار تجمیعی برنامه برای پیمایشگرها
from .ast_nodes import ProgramNode
# کلاس‌های استثنای زیست‌محیطی: پوشش کامل خطاهای ۴ فاز کامپایلر بیشه
from .errors import (
    AlienCreatureError,
    AngryBearError,
    BlackholeError,
    CliffFallError,
    CrossBreedingError,
    DuplicateSpeciesError,
    ExhaustionError,
    FoodChainViolationError,
    JungleBlackholeError,
    JungleError,
    PoacherTrapError,
    StormyWeatherError,
    UnregisteredSpeciesError,
)
# موتور اجرایی و پیمایشگر گره‌ها: اجرای کد در بستر فاز ۴
from .interpreter import Interpreter
# تحلیل‌گر لغوی فاز ۱: تبدیل متن منبع به جریان توکن‌ها
from .lexer import Lexer
# تحلیل‌گر نحوی فاز ۲: پارس جریان توکن‌ها به گره‌های انتزاعی
from .parser import Parser
# تحلیل‌گر معنایی فاز ۳: اعتبارسنجی قوانین نوع‌ها و قلمروها
from .semantic import SemanticAnalyzer
# جدول نمادها و درخت قلمروها: مدیریت ثبت زیست‌محیطی گونه‌ها و زنجیره غذایی
from .symbol_table import FOOD_CHAIN_RANK, SymbolEntry, TerritoryScope, can_absorb
# دسته‌بندی توکن‌ها و کلمات کلیدی زبان بیشه: تعریف واژگان رسمی
from .tokens import KEYWORDS, Token, TokenCategory, TokenType

# ثبت نسخه رسمی مفسر: ردیابی قابلیت‌های نگارش جاری
__version__ = "1.0.0"
# ==========================================

# ۱. تابع خط‌لوله جامع کامپایل و اجرای کد بیشه (run_jungle_code) {#3498db, 68}
# ==========================================
def run_jungle_code(
    source: str,
    stdout: Optional[TextIO] = None,
    stderr: Optional[TextIO] = None,
    input_provider: Optional[Callable[[str], str]] = None,
    require_sunrise: bool = False,
    weather_override: Optional[str] = None,
    starvation_limit: int = 10,
    enable_gc: bool = True,
    max_loop_iterations: int = 100_000,
) -> Dict[str, Any]:
    """
    Compiles and executes JungleScript (بیشه) source code through all 4 phases:
      1. Lexical Analysis (Lexer)
      2. Syntax Analysis & AST Construction (Parser)
      3. Semantic Analysis & Jungle Registry Table (SemanticAnalyzer)
      4. AST Evaluation & Survival of the Fittest GC (Interpreter)
    """
    # ۱.۱. راه‌اندازی و عایق‌سازی بافرهای خروجی و خطا {#fa0, 5}
    # عایق‌سازی خروجی استاندارد: ایجاد بافر موقت در صورت عدم تزریق استریم خارجی
    out_buf = stdout if stdout is not None else io.StringIO()
    # عایق‌سازی خطاهای استاندارد: گردآوری پیام‌های خطا برای گزارش تحلیلی
    err_buf = stderr if stderr is not None else io.StringIO()

    # ۱.۲. فاز ۱: تحلیل لغوی و استخراج توکن‌ها {#95c, 4}
    # اجرای فاز ۱ (تحلیل لغوی): استخراج توکن‌های کد منبع
    lexer = Lexer(source)
    tokens = lexer.tokenize()

    # ۱.۳. فاز ۲: تحلیل نحوی و ساخت درخت نحو انتزاعی {#1abc9c, 8}
    # اجرای فاز ۲ (تحلیل نحوی): تبدیل توکن‌ها به درخت نحو انتزاعی با پارسر بازگشتی فرودی
    parser = Parser(tokens, require_sunrise=require_sunrise)
    program: ProgramNode = parser.parseProgram()

    # اعمال تنظیمات جوی اجباری: تغییر وضعیت اقلیمی به دستور فراخواننده
    if weather_override in ("Sunny", "Foggy", "Stormy"):
        program.weather_mode = weather_override

    # ۱.۴. فاز ۳: تحلیل معنایی و ثبت زیست‌محیطی گونه‌ها {#e67e22, 4}
    # اجرای فاز ۳ (تحلیل معنایی): بررسی جدول نمادها و انطباق قوانین قلمرو و وراثت
    semantic = SemanticAnalyzer()
    semantic_scope = semantic.analyze(program)

    # ۱.۵. فاز ۴: ارزیابی درخت نحو و مفسر بقای اصلح {#2ecc71, 11}
    # اجرای فاز ۴ (ارزیابی درخت نحو): مقداردهی اولیه مفسر با پشتیبانی از سیستم بقای اصلح
    interpreter = Interpreter(
        stdout=out_buf,
        stderr=err_buf,
        input_provider=input_provider,
        starvation_limit=starvation_limit,
        enable_gc=enable_gc,
        max_loop_iterations=max_loop_iterations,
    )
    result = interpreter.interpret(program)

    # ۱.۶. گردآوری نتایج و بازگرداندن دیکشنری گزارش {#f9e, 10}
    # تکمیل متادیتای اجرایی برای بازرسی خارجی: ضمیمه‌سازی آرتیفکت‌های تمام فازها
    result["tokens"] = tokens
    result["ast"] = program
    result["semantic_scope"] = semantic_scope
    result["runtime_scope"] = interpreter.global_scope
    if isinstance(out_buf, io.StringIO):
        result["stdout_text"] = out_buf.getvalue()
    if isinstance(err_buf, io.StringIO):
        result["stderr_text"] = err_buf.getvalue()
    return result
# ==========================================

# ۲. صادرات رابط عمومی بسته و نمادهای استاندارد (__all__) {#9b59b6, 32}
# ==========================================
# تعیین رابط عمومی مجاز برای واردسازی با ستاره: سازمان‌دهی صریح نمادهای ماژول
__all__ = [
    "Lexer",
    "Parser",
    "SemanticAnalyzer",
    "Interpreter",
    "Token",
    "TokenType",
    "TokenCategory",
    "KEYWORDS",
    "ProgramNode",
    "SymbolEntry",
    "TerritoryScope",
    "FOOD_CHAIN_RANK",
    "can_absorb",
    "run_jungle_code",
    "JungleError",
    "AlienCreatureError",
    "PoacherTrapError",
    "UnregisteredSpeciesError",
    "CrossBreedingError",
    "AngryBearError",
    "FoodChainViolationError",
    "DuplicateSpeciesError",
    "JungleBlackholeError",
    "BlackholeError",
    "ExhaustionError",
    "CliffFallError",
    "StormyWeatherError",
]
# ==========================================

# ۰. معرفی ماژول و تعاریف گره پایه درخت نحو انتزاعی (AST Base) {#2ecc71, 20}
# ==========================================
"""
JungleScript (بیشه) - Phase 2: Abstract Syntax Tree (AST) Node Definitions
"""

# تولید خودکار متدهای کلاسی: حذف کدهای تکراری سازنده و مقایسه با ساختارهای داده‌ای
from dataclasses import dataclass, field
# اعتبارسنجی استاتیک انواع داده: پشتیبانی از آرایه‌ها، گزینه‌های تهی و ساختارهای زوجی
from typing import Any, List, Optional, Tuple


@dataclass
class ASTNode:
    """
    گره پایه برای تمام اجزای درخت نحو انتزاعی زبان بیشه.
    ردیابی محل خطا در متن منبع: ثبت شماره خط و ستون جهت گزارش دقیق خطاهای نحوی
    """
    line: int = 1
    column: int = 1
# ==========================================

# ۱. گره‌های پایه و ساختار عبارات و مقادیر اولیه (Primary & Value Expressions) {#3498db, 38}
# ==========================================
# ۱.۱. کلاس پایه عبارات و گره‌های لیترال مقداری {#fa0, 16}
@dataclass
class ExprNode(ASTNode):
    """کلاس پایه برای تمام گره‌های بیانی که خروجی مقداری تولید می‌کنند."""
    pass


@dataclass
class LiteralNode(ExprNode):
    """نگهداری مقادیر ثابت واقعی نظیر اعداد، رشته‌ها و مقادیر بولی."""
    # ذخیره‌سازی داده خام: مقدار متناظر در پایتون
    value: Any = None
    # تعیین گونه مقداری در زیست‌بوم زبان: پیش‌فرض روی سنگ‌واره (Fossil/Null)
    type_name: str = "Fossil"


# ۱.۲. گره شناسه متغیر و لیترال‌های ساختاری کندو و تار عنکبوت {#95c, 21}
@dataclass
class IdentifierNode(ExprNode):
    """شناسه‌های متغیرها، توابع و گونه‌های حیوانی نام‌گذاری‌شده."""
    # ثبت عنوان نمادین: نام متغیر یا تابع جهت ارجاع به جدول نمادها
    name: str = ""


@dataclass
class ArrayLiteralNode(ExprNode):
    """ساختار لیترال کندو (Hive) به صورت آرایه ترتیبی از عبارات."""
    # ذخیره‌سازی مولفه‌های کندو: نگهداری فرزندان بیانی آرایه
    elements: List[ExprNode] = field(default_factory=list)


@dataclass
class MapLiteralNode(ExprNode):
    """ساختار لیترال تار عنکبوت (SpiderWeb) به صورت نگاشت کلید-مقدار."""
    # ذخیره‌سازی زوج‌های کلید و مقدار: ساخت جدول درهم‌سازی پویای درون برنامه
    pairs: List[Tuple[ExprNode, ExprNode]] = field(default_factory=list)
# ==========================================

# ۲. گره‌های محاسباتی، عملگرها و دسترسی به اعضا (Operators & Member Access) {#9b59b6, 57}
# ==========================================
# ۲.۱. گره‌های عملگرهای دوطرفه و تک‌عاملی {#fa0, 20}
@dataclass
class BinaryOpNode(ExprNode):
    """محاسبات دوطرفه حسابی، منطقی و عملگرهای رابطه‌ای در بیشه."""
    # انتساب شاخه چپ عملیات: ارزیابی نخستین عملوند
    left: ExprNode = field(default_factory=ExprNode)
    # تعیین ماهیت عملگر: مانند breed (+), graze (-), swarm (*), twins (==)
    operator: str = ""
    # انتساب شاخه راست عملیات: ارزیابی دومین عملوند
    right: ExprNode = field(default_factory=ExprNode)


@dataclass
class UnaryOpNode(ExprNode):
    """عملگرهای یگانی نظیر معکوس‌سازی منطقی (invert) یا تبدیل گونه (absorb)."""
    # ذخیره عملگر تک‌عاملی: علامت‌های یگانی زبان
    operator: str = ""
    # عبارت هدف عملیات: عملوند تک‌گانه
    operand: ExprNode = field(default_factory=ExprNode)


# ۲.۲. گره‌های فراخوانی توابع و دسترسی به اعضا و اندیس‌ها {#1abc9c, 28}
@dataclass
class CallExprNode(ExprNode):
    """فراخوانی توابع یا صدا زدن متدهای ساختارهای داده."""
    # تابع هدف فراخوانی: شناسه یا عبارت تولیدکننده تابع
    callee: ExprNode = field(default_factory=ExprNode)
    # ارگومان‌های ورودی تابع: لیست مقادیر ارسالی به پارامترها
    args: List[ExprNode] = field(default_factory=list)


@dataclass
class MemberAccessNode(ExprNode):
    """دسترسی به ویژگی‌ها و رفتارهای یک شیء از طریق عملگر نقطه."""
    # مرجع شیء والد: آبجکت پایه جهت استخراج ویژگی
    object_expr: ExprNode = field(default_factory=ExprNode)
    # نام شناسه عضو: نام خصوصیت یا متد مورد نظر
    member_name: str = ""


@dataclass
class IndexAccessNode(ExprNode):
    """دسترسی اندیسی به خانه‌های کندو یا کلیدهای تار عنکبوت."""
    # شیء مجموعه هدف: کندو یا تار عنکبوت مورد نظر
    collection_expr: ExprNode = field(default_factory=ExprNode)
    # عبارت تعیین‌کننده اندیس یا کلید: موقعیت مکانی داده
    index_expr: ExprNode = field(default_factory=ExprNode)


# ۲.۳. گره عبارت ورودی زنده صوتی (SniffExprNode) {#2ecc71, 7}
@dataclass
class SniffExprNode(ExprNode):
    """دریافت ورودی زنده از کنسول به عنوان یک عبارت بیانی."""
    # پیام راهنمای ورودی: عبارت نمایشی پیش از انتظار ورودی
    prompt: Optional[ExprNode] = None
# ==========================================

# ۳. گره‌های پایه دستورات و اعلانات زیست‌محیطی (Declarations & Lifecycles) {#e67e22, 67}
# ==========================================
# ۳.۱. تنظیمات آب‌وهوا، واردسازی مناطق و پایه دستورات {#fa0, 19}
@dataclass
class StmtNode(ASTNode):
    """کلاس پایه برای تمام دستورات اجرایی مستقل در زبان بیشه."""
    pass


@dataclass
class WeatherPragmaNode(StmtNode):
    """پراگمای تنظیمی شرایط آب‌وهوای برنامه (Sunny، Foggy یا Stormy)."""
    # تنظیم حالت اجرایی مفسر: تعیین سطح دیباگ یا سخت‌گیری
    mode: str = "Sunny"


@dataclass
class SafariImportNode(StmtNode):
    """دستور ورود به مناطق زیست‌گاهی حفاظت‌شده و لایبرری‌های جانبی."""
    # ثبت نام منطقه مورد اکتشاف: بارگذاری توابع RiverZone، SkyZone یا DeepCave
    zone_name: str = ""


# ۳.۲. تولد، انتساب و انقراض متغیرها و گونه‌ها {#95c, 31}
@dataclass
class VarDeclNode(StmtNode):
    """تولد (تعریف) متغیر یا گونه زیستی در قلمرو فعلی با کلیدواژه birth."""
    # نام نوع زیستی متغیر: فیل، مورچه، میمون یا خرس ثابت
    var_type: str = "Monkey"
    # پشتیبانی از نوع درونی خرس: تعیین نوع مقداری که در خواب زمستانی نگهداری می‌شود
    underlying_type: Optional[str] = None
    # نام شناسه متغیر متولدشده: عنوان یکتا در قلمرو
    name: str = ""
    # عبارت مقدار اولیه: غذای آغازین متغیر در دستور feed
    initializer: Optional[ExprNode] = None
    # علامت‌گذاری گونه‌های مهاجر: قابلیت سفر به قلمروهای خارجی
    is_migratory: bool = False
    # پایش وضعیت تغییرناپذیری: نشان‌دهنده ثابت بودن خرس (خواب زمستانی)
    is_constant: bool = False


@dataclass
class AssignmentNode(StmtNode):
    """تغذیه مجدد یا تغییر مقدار یک متغیر یا عضو مجموعه."""
    # هدف تغییر مقدار: شناسه متغیر یا سلول اندیس‌دار
    target: ExprNode = field(default_factory=ExprNode)
    # مقدار جدید اختصاص‌یافته: عبارت تولیدکننده مقدار جدید
    value: ExprNode = field(default_factory=ExprNode)


@dataclass
class ExtinctNode(StmtNode):
    """انقراض عمدی و دستی یک گونه زیستی در بیشه جهت آزادسازی منابع."""
    # نام شناسه منقرض‌شونده: حذف کامل از جدول موجودات زنده
    name: str = ""


# ۳.۳. دستورات صوتی ورودی و خروجی (IOStmtNode) {#1abc9c, 15}
@dataclass
class IOStmtNode(StmtNode):
    """دستورات تعاملی ورودی/خروجی صوتی در بیشه مانند chirp، roar و listen."""
    # تعیین جنس صدای تولیدی: نوع لاگ استاندارد یا خروجی خطا
    kind: str = "chirp"
    # عبارات ارسالی برای چاپ یا صدا: لیست پیام‌های متنی و محاسباتی
    expressions: List[ExprNode] = field(default_factory=list)
    # نام متغیر پذیرنده در صورت دریافت ورودی: ذخیره‌سازی داده شنیده‌شده
    target_ident: Optional[str] = None
# ==========================================

# ۴. گره‌های کنترل جریان، تصمیم‌گیری و ساختارهای تکرار (Control Flow & Loops) {#1abc9c, 70}
# ==========================================
# ۴.۱. بلوک قلمرو و تصمیم‌گیری شکار و فرار (IfNode) {#fa0, 20}
@dataclass
class TerritoryBlockNode(StmtNode):
    """بلوک محصور قلمرویی محلی جهت ایجاد محدوده دید جدید ({ ... })."""
    # لیست دستورات درون قلمرو: توالی اجرایی داخل بلاک
    statements: List[StmtNode] = field(default_factory=list)


@dataclass
class IfNode(StmtNode):
    """ساختار تصمیم‌گیری شکار و فرار (hunt ... stalk ... flee)."""
    # شرط شکار اصلی: ارزیابی شرط بوقلمونی (Chameleon)
    condition: ExprNode = field(default_factory=ExprNode)
    # دستورات شاخه شکار موفق: بدنه اصلی دستورات در صورت برقرار بودن شرط
    then_branch: List[StmtNode] = field(default_factory=list)
    # انشعاب‌های کمین متوالی: لیست شروط ثانویه و دستورات متناظر
    stalk_branches: List[Tuple[ExprNode, List[StmtNode]]] = field(default_factory=list)
    # شاخه فرار در صورت ناکامی شکار: بدنه نهایی در غیر این صورت
    flee_branch: Optional[List[StmtNode]] = None


# ۴.۲. چهارراه‌ها و ساختارهای تکرار تعقیب و مهاجرت {#95c, 37}
@dataclass
class CrossroadsNode(StmtNode):
    """چهارراه تصمیم‌گیری الگوها (crossroads ... trail ... wilderness)."""
    # عبارت مورد سنجش در چهارراه: مقدار مبنا برای انشعاب
    expr: ExprNode = field(default_factory=ExprNode)
    # مسیرهای مشخص با ردپای معین: ردپاهای تعریف‌شده و کدهای هر ردپا
    trails: List[Tuple[ExprNode, List[StmtNode]]] = field(default_factory=list)
    # مسیر بیراهه و نامعلوم بیابانی: شاخه پیش‌فرض در صورت عدم تطابق ردپاها
    wilderness_branch: Optional[List[StmtNode]] = None


@dataclass
class WhileNode(StmtNode):
    """حلقه تعقیب و گریز شرطی در بیشه (chase)."""
    # شرط تداوم تعقیب: شرط تکرار تا زمان بقای اعتبار
    condition: ExprNode = field(default_factory=ExprNode)
    # بدنه دستورات حلقه تعقیب: عملیات درون حلقه
    body: List[StmtNode] = field(default_factory=list)


@dataclass
class MigrateNode(StmtNode):
    """حلقه مهاجرت عددی با بازه معین (migrate ... from ... to ... step)."""
    # شناسه پرنده مهاجر: متغیر شمارنده حلقه
    iterator_name: str = ""
    # نقطه آغاز حرکت مهاجرت: مقدار اولیه شمارنده
    start_expr: ExprNode = field(default_factory=ExprNode)
    # نقطه پایانی مهاجرت: مرز توقف شمارنده
    end_expr: ExprNode = field(default_factory=ExprNode)
    # گام‌های پرواز مهاجرت: میزان افزایش یا کاهش در هر تکرار
    step_expr: Optional[ExprNode] = None
    # بدنه سفر مهاجرتی: دستورات تکرارشونده
    body: List[StmtNode] = field(default_factory=list)


# ۴.۳. دستورات پرش و فرار فوری از تله {#e67e22, 11}
@dataclass
class TrapNode(StmtNode):
    """دستور فرار فوری از حلقه تکرار در صورت برخورد به تله (break)."""
    pass


@dataclass
class LeapNode(StmtNode):
    """دستور جهش به چرخه بعدی حلقه تکرار (continue)."""
    pass
# ==========================================

# ۵. گره‌های توابع گله‌ای، مدیریت خطا و ریشه کل برنامه (Functions, Exceptions & Program Root) {#467, 69}
# ==========================================
# ۵.۱. تعریف توابع گله‌ای و بازگردانی صید {#fa0, 20}
@dataclass
class FuncDeclNode(StmtNode):
    """تعریف توابع و رفتارهای گله‌ای با دستور pack."""
    # نوع بازگشتی حاصل از عملیات گله: نوع جانوری خروجی
    return_type: str = "Fossil"
    # عنوان گله یا تابع: نام قابل صدا زدن
    name: str = ""
    # لیست اعضا و پارامترهای ورودی گله: زوج‌های نوع و نام پارامتر
    params: List[Tuple[str, str]] = field(default_factory=list)
    # سلسله دستورات رفتار گله: بدنه داخلی تابع
    body: List[StmtNode] = field(default_factory=list)


@dataclass
class ReturnNode(StmtNode):
    """بازگرداندن صید یا نتیجه محاسبات به خارج از گله (fetch)."""
    # صید شکارشده برای بازگردانی: عبارت اختیاری خروجی
    value: Optional[ExprNode] = None


# ۵.۲. ماجراجویی پرمخاطره و شاخه‌های کمین خطا {#95c, 26}
@dataclass
class AmbushClause:
    """شاخه کمین و شکار خطاهای غافلگیرکننده (ambush)."""
    # گونه خطای مورد کمین: کلاس خطای مورد انتظار
    error_type: Optional[str] = None
    # نام متغیر برای ثبت شکار خطا: شناسه ارجاع به استثنا
    binding_name: Optional[str] = None
    # دستورات مدیریت وضعیت اضطراری: بدنه اقدام به هنگام وقوع خطا
    body: List[StmtNode] = field(default_factory=list)
    # ثبت خط وقوع کمین: شماره سطر جهت خطایابی
    line: int = 1


@dataclass
class VentureNode(StmtNode):
    """ماجراجویی پرمخاطره همراه با پناهگاه و کمین خطاها (venture ... ambush ... shelter)."""
    # محدوده آزمایشی ماجراجویی: بلوک کد تحت پایش خطر
    try_block: List[StmtNode] = field(default_factory=list)
    # کمینگاه‌های مقابله با خطرات: لیست بندهای مدیریت خطا
    ambush_clauses: List[AmbushClause] = field(default_factory=list)
    # پناهگاه امن پایانی: بلوک پاک‌سازی نهایی و آزادسازی منابع
    shelter_block: Optional[List[StmtNode]] = None


# ۵.۳. گره ریشه کل برنامه و دستورات منفرد {#1abc9c, 21}
@dataclass
class ExprStmtNode(StmtNode):
    """دستور حاصل از ارزیابی یک عبارت تنها مانند فراخوانی مستقیم یک تابع."""
    # عبارت مستقل اجرایی: عبارت مورد ارزیابی
    expr: ExprNode = field(default_factory=ExprNode)


@dataclass
class ProgramNode(ASTNode):
    """گره ریشه درخت نحو انتزاعی دربرگیرنده کل برنامه بیشه از طلوع تا غروب."""
    # حالت کلی وضعیت آب‌وهوای برنامه: پیش‌فرض روز آفتابی (Sunny)
    weather_mode: str = "Sunny"
    # لیست مناطق حفاظت‌شده واردشده: واردسازی پکیج‌های سفری
    imports: List[SafariImportNode] = field(default_factory=list)
    # توالی کلیه دستورات اجرایی برنامه: بدنه اصلی برنامه بیشه
    statements: List[StmtNode] = field(default_factory=list)
    # بررسی علامت طلوع آفتاب: الزامی بودن کلمه کلیدی Sunrise
    has_sunrise: bool = True
    # بررسی علامت غروب آفتاب: الزامی بودن کلمه کلیدی Sunset
    has_sunset: bool = True
# ==========================================

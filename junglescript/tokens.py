# ۰. معرفی ماژول و دسته‌بندی سطح بالای توکن‌ها (Token Categories) {#2ecc71, 43}
# ==========================================
"""
JungleScript (بیشه) - Token Definitions & Keyword Mappings
"""

# ساختار تغییرناپذیر داده‌ها: ایجاد اشیاء توکن سبک و غیرقابل تغییر پس از اسکن
from dataclasses import dataclass
# شماره‌گذاری نمادین با نوع‌های ایمن: جلوگیری از مقایسه‌های رشته‌ای پرهزینه
from enum import Enum, auto
# تعیین تایپ‌های صریح: شفاف‌سازی مقادیر لیترال و دیکشنری‌های تطبیق
from typing import Any, Dict


class TokenCategory(Enum):
    """دسته‌بندی کلان توکن‌ها منطبق بر مشخصات بخش ۸-الف سند زبان بیشه."""

    # چرخه‌های زیستی، اقلیمی و مناطق: Sunrise, Sunset, birth, feed, extinct, safari, explore, Weather, Migratory
    KW_LIFE = "KW_LIFE"
    # گونه‌های داده‌ای اولیه: Elephant, Ant, Parrot, Woodpecker, Chameleon, Monkey, Sloth, Bear, Fossil
    KW_TYPE = "KW_TYPE"
    # ساختارهای داده‌ای زیست‌محیطی: Hive, Swarm, SpiderWeb, Anthill, MigrationLine
    KW_COLL = "KW_COLL"
    # کنترل جریان و انشعابات: hunt, stalk, flee, crossroads, trail, wilderness, chase, migrate, from, to, step, trap, leap
    KW_FLOW = "KW_FLOW"
    # اعلام توابع و رفتارهای گله‌ای: pack, scent, fetch
    KW_FUNC = "KW_FUNC"
    # ساختارهای کمین و مدیریت خطاها: venture, ambush, shelter
    KW_EXCP = "KW_EXCP"
    # تعاملات صوتی ورودی و خروجی: chirp, roar, sniff, listen
    KW_IO = "KW_IO"
    # عملگرهای محاسباتی و ادغام گونه‌ها: breed, graze, swarm, share, leftover, evolve, absorb
    OP_ARITH = "OP_ARITH"
    # عملگرهای مقایسه‌ای و شروط منطقی: twins, strangers, alpha, prey, alphaOrTwin, preyOrTwin, packWith, eitherPath, invert
    OP_LOGIC = "OP_LOGIC"
    # مقادیر واقعی لیترال: INT_LIT, FLOAT_LIT, STRING_LIT, CHAR_LIT, Awake, Asleep
    LITERAL = "LITERAL"
    # شناسه‌ها و نام‌های دلخواه: Identifiers
    IDENT = "IDENT"
    # علائم نگارشی و پرانتزگذاری: ( ) { } [ ] , : .
    PUNCT = "PUNCT"
    # نشانگر پایان فایل کد منبع: End of File
    EOF = "EOF"
# ==========================================

# ۱. تعاریف جامع انواع توکن‌های زبان بیشه (Token Types Enumeration) {#467, 117}
# ==========================================
class TokenType(Enum):
    """تعریف ریزدانه‌ای تمام توکن‌های معتبر گرامر زبان برنامه‌نویسی بیشه."""

    # ۱.۱. توکن‌های چرخه‌های حیات و اقلیم {#fa0, 14}
    # چرخه‌های حیات و تنظیمات سراسری
    SUNRISE = auto()
    SUNSET = auto()
    BIRTH = auto()
    FEED = auto()
    EXTINCT = auto()
    SAFARI = auto()
    EXPLORE = auto()
    WEATHER = auto()
    SUNNY = auto()
    FOGGY = auto()
    STORMY = auto()
    MIGRATORY = auto()

    # ۱.۲. توکن‌های انواع داده‌ای اولیه و مجموعه‌ها {#95c, 18}
    # انواع داده‌ای اولیه (Primitive Data Types)
    ELEPHANT = auto()
    ANT = auto()
    PARROT = auto()
    WOODPECKER = auto()
    CHAMELEON = auto()
    MONKEY = auto()
    SLOTH = auto()
    BEAR = auto()
    FOSSIL = auto()

    # ساختارهای داده ترکیبی (Collections)
    HIVE = auto()
    SWARM_TYPE = auto()
    SPIDERWEB = auto()
    ANTHILL = auto()
    MIGRATIONLINE = auto()

    # ۱.۳. توکن‌های کنترل جریان، توابع و خطاها {#1abc9c, 25}
    # جریان‌های کنترل و حلقه‌ها (Control Flow)
    HUNT = auto()
    STALK = auto()
    FLEE = auto()
    CROSSROADS = auto()
    TRAIL = auto()
    WILDERNESS = auto()
    CHASE = auto()
    MIGRATE = auto()
    FROM = auto()
    TO = auto()
    STEP = auto()
    TRAP = auto()
    LEAP = auto()

    # زیربرنامه‌ها و رفتارهای گله‌ای (Functions)
    PACK = auto()
    SCENT = auto()
    FETCH = auto()

    # مدیریت استثنائات و کمین‌ها (Exception Handling)
    VENTURE = auto()
    AMBUSH = auto()
    SHELTER = auto()

    # ۱.۴. توکن‌های عملگرها، مقایسه‌ها و لیترال‌ها {#e67e22, 34}
    # عملیات ورودی و خروجی صوتی (I/O Operations)
    CHIRP = auto()
    ROAR = auto()
    SNIFF = auto()
    LISTEN = auto()

    # عملگرهای محاسباتی و تبدیل نژاد (Arithmetic & Type Cast)
    BREED = auto()
    GRAZE = auto()
    SWARM_OP = auto()
    SHARE = auto()
    LEFTOVER = auto()
    EVOLVE = auto()
    ABSORB = auto()

    # عملگرهای مقایسه‌ای و منطقی (Relational & Logical Operators)
    TWINS = auto()
    STRANGERS = auto()
    ALPHA = auto()
    PREY = auto()
    ALPHA_OR_TWIN = auto()
    PREY_OR_TWIN = auto()
    PACK_WITH = auto()
    EITHER_PATH = auto()
    INVERT = auto()

    # لیترال‌ها و مقادیر عینی (Literals)
    INT_LIT = auto()
    FLOAT_LIT = auto()
    STRING_LIT = auto()
    CHAR_LIT = auto()
    AWAKE = auto()
    ASLEEP = auto()

    # ۱.۵. توکن‌های شناسه‌ها، علائم نگارشی و انتهای فایل {#2ecc71, 16}
    # شناسه‌های دلخواه و نام متغیرها
    IDENTIFIER = auto()

    # علائم نگارشی و پرانتزگذاری (Punctuation)
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    LBRACKET = auto()
    RBRACKET = auto()
    COMMA = auto()
    COLON = auto()
    DOT = auto()

    # نشانگر انتهای فایل کد منبع
    EOF = auto()
# ==========================================

# ۲. جدول واژگان و کلمات کلیدی رسمی بیشه (Keywords Mapping) {#3498db, 89}
# ==========================================
# جدول نگاشت کلمات کلیدی متنی به انواع توکن‌ها جهت تشخیص سریع در اسکنر لغوی
KEYWORDS: Dict[str, TokenType] = {
    # ۲.۱. واژگان زیستی و گونه‌های داده‌ای اولیه {#fa0, 24}
    # کلمات کلیدی چرخه حیات و تنظیمات
    "Sunrise": TokenType.SUNRISE,
    "Sunset": TokenType.SUNSET,
    "birth": TokenType.BIRTH,
    "feed": TokenType.FEED,
    "extinct": TokenType.EXTINCT,
    "safari": TokenType.SAFARI,
    "explore": TokenType.EXPLORE,
    "Weather": TokenType.WEATHER,
    "Sunny": TokenType.SUNNY,
    "Foggy": TokenType.FOGGY,
    "Stormy": TokenType.STORMY,
    "Migratory": TokenType.MIGRATORY,
    # کلمات کلیدی انواع اولیه
    "Elephant": TokenType.ELEPHANT,
    "Ant": TokenType.ANT,
    "Parrot": TokenType.PARROT,
    "Woodpecker": TokenType.WOODPECKER,
    "Chameleon": TokenType.CHAMELEON,
    "Monkey": TokenType.MONKEY,
    "Sloth": TokenType.SLOTH,
    "Bear": TokenType.BEAR,
    "Fossil": TokenType.FOSSIL,

    # ۲.۲. واژگان مجموعه‌ها و ساختارهای کنترلی {#1abc9c, 21}
    # کلمات کلیدی ساختارهای مجموعه
    "Hive": TokenType.HIVE,
    "Swarm": TokenType.SWARM_TYPE,
    "SpiderWeb": TokenType.SPIDERWEB,
    "Anthill": TokenType.ANTHILL,
    "MigrationLine": TokenType.MIGRATIONLINE,
    # کلمات کلیدی ساختارهای کنترلی
    "hunt": TokenType.HUNT,
    "stalk": TokenType.STALK,
    "flee": TokenType.FLEE,
    "crossroads": TokenType.CROSSROADS,
    "trail": TokenType.TRAIL,
    "wilderness": TokenType.WILDERNESS,
    "chase": TokenType.CHASE,
    "migrate": TokenType.MIGRATE,
    "from": TokenType.FROM,
    "to": TokenType.TO,
    "step": TokenType.STEP,
    "trap": TokenType.TRAP,
    "leap": TokenType.LEAP,

    # ۲.۳. واژگان توابع، کمین‌ها و دستورات ورودی و خروجی {#e67e22, 14}
    # کلمات کلیدی توابع گله‌ای
    "pack": TokenType.PACK,
    "scent": TokenType.SCENT,
    "fetch": TokenType.FETCH,
    # کلمات کلیدی بلوک‌های کمین خطا
    "venture": TokenType.VENTURE,
    "ambush": TokenType.AMBUSH,
    "shelter": TokenType.SHELTER,
    # کلمات کلیدی دستورات ورودی و خروجی
    "chirp": TokenType.CHIRP,
    "roar": TokenType.ROAR,
    "sniff": TokenType.SNIFF,
    "listen": TokenType.LISTEN,

    # ۲.۴. واژگان عملگرهای محاسباتی، روابط و ثوابت بوقلمونی {#2ecc71, 22}
    # عملگرهای محاسباتی و زیستی
    "breed": TokenType.BREED,
    "graze": TokenType.GRAZE,
    "swarm": TokenType.SWARM_OP,
    "share": TokenType.SHARE,
    "leftover": TokenType.LEFTOVER,
    "evolve": TokenType.EVOLVE,
    "absorb": TokenType.ABSORB,
    # عملگرهای منطقی و روابط شروط
    "twins": TokenType.TWINS,
    "strangers": TokenType.STRANGERS,
    "alpha": TokenType.ALPHA,
    "prey": TokenType.PREY,
    "alphaOrTwin": TokenType.ALPHA_OR_TWIN,
    "preyOrTwin": TokenType.PREY_OR_TWIN,
    "packWith": TokenType.PACK_WITH,
    "eitherPath": TokenType.EITHER_PATH,
    "invert": TokenType.INVERT,
    # مقادیر ثابت منطقی بوقلمونی
    "Awake": TokenType.AWAKE,
    "Asleep": TokenType.ASLEEP,
}
# ==========================================

# ۳. نگاشت توکن‌ها به دسته‌بندی‌های کلان و مجموعه‌های نوع (Category Maps & Type Sets) {#e67e22, 130}
# ==========================================
# جدول نگاشت نوع توکن به طبقه‌بندی کلان جهت استفاده در جدول بازرسی فاز ۱
TOKEN_CATEGORY_MAP: Dict[TokenType, TokenCategory] = {
    # چرخه حیات
    TokenType.SUNRISE: TokenCategory.KW_LIFE,
    TokenType.SUNSET: TokenCategory.KW_LIFE,
    TokenType.BIRTH: TokenCategory.KW_LIFE,
    TokenType.FEED: TokenCategory.KW_LIFE,
    TokenType.EXTINCT: TokenCategory.KW_LIFE,
    TokenType.SAFARI: TokenCategory.KW_LIFE,
    TokenType.EXPLORE: TokenCategory.KW_LIFE,
    TokenType.WEATHER: TokenCategory.KW_LIFE,
    TokenType.SUNNY: TokenCategory.KW_LIFE,
    TokenType.FOGGY: TokenCategory.KW_LIFE,
    TokenType.STORMY: TokenCategory.KW_LIFE,
    TokenType.MIGRATORY: TokenCategory.KW_LIFE,

    # انواع داده اولیه
    TokenType.ELEPHANT: TokenCategory.KW_TYPE,
    TokenType.ANT: TokenCategory.KW_TYPE,
    TokenType.PARROT: TokenCategory.KW_TYPE,
    TokenType.WOODPECKER: TokenCategory.KW_TYPE,
    TokenType.CHAMELEON: TokenCategory.KW_TYPE,
    TokenType.MONKEY: TokenCategory.KW_TYPE,
    TokenType.SLOTH: TokenCategory.KW_TYPE,
    TokenType.BEAR: TokenCategory.KW_TYPE,
    TokenType.FOSSIL: TokenCategory.KW_TYPE,

    # ساختارهای داده
    TokenType.HIVE: TokenCategory.KW_COLL,
    TokenType.SWARM_TYPE: TokenCategory.KW_COLL,
    TokenType.SPIDERWEB: TokenCategory.KW_COLL,
    TokenType.ANTHILL: TokenCategory.KW_COLL,
    TokenType.MIGRATIONLINE: TokenCategory.KW_COLL,

    # کنترل جریان
    TokenType.HUNT: TokenCategory.KW_FLOW,
    TokenType.STALK: TokenCategory.KW_FLOW,
    TokenType.FLEE: TokenCategory.KW_FLOW,
    TokenType.CROSSROADS: TokenCategory.KW_FLOW,
    TokenType.TRAIL: TokenCategory.KW_FLOW,
    TokenType.WILDERNESS: TokenCategory.KW_FLOW,
    TokenType.CHASE: TokenCategory.KW_FLOW,
    TokenType.MIGRATE: TokenCategory.KW_FLOW,
    TokenType.FROM: TokenCategory.KW_FLOW,
    TokenType.TO: TokenCategory.KW_FLOW,
    TokenType.STEP: TokenCategory.KW_FLOW,
    TokenType.TRAP: TokenCategory.KW_FLOW,
    TokenType.LEAP: TokenCategory.KW_FLOW,

    # توابع
    TokenType.PACK: TokenCategory.KW_FUNC,
    TokenType.SCENT: TokenCategory.KW_FUNC,
    TokenType.FETCH: TokenCategory.KW_FUNC,

    # استثنائات
    TokenType.VENTURE: TokenCategory.KW_EXCP,
    TokenType.AMBUSH: TokenCategory.KW_EXCP,
    TokenType.SHELTER: TokenCategory.KW_EXCP,

    # ورودی و خروجی
    TokenType.CHIRP: TokenCategory.KW_IO,
    TokenType.ROAR: TokenCategory.KW_IO,
    TokenType.SNIFF: TokenCategory.KW_IO,
    TokenType.LISTEN: TokenCategory.KW_IO,

    # محاسباتی
    TokenType.BREED: TokenCategory.OP_ARITH,
    TokenType.GRAZE: TokenCategory.OP_ARITH,
    TokenType.SWARM_OP: TokenCategory.OP_ARITH,
    TokenType.SHARE: TokenCategory.OP_ARITH,
    TokenType.LEFTOVER: TokenCategory.OP_ARITH,
    TokenType.EVOLVE: TokenCategory.OP_ARITH,
    TokenType.ABSORB: TokenCategory.OP_ARITH,

    # منطقی
    TokenType.TWINS: TokenCategory.OP_LOGIC,
    TokenType.STRANGERS: TokenCategory.OP_LOGIC,
    TokenType.ALPHA: TokenCategory.OP_LOGIC,
    TokenType.PREY: TokenCategory.OP_LOGIC,
    TokenType.ALPHA_OR_TWIN: TokenCategory.OP_LOGIC,
    TokenType.PREY_OR_TWIN: TokenCategory.OP_LOGIC,
    TokenType.PACK_WITH: TokenCategory.OP_LOGIC,
    TokenType.EITHER_PATH: TokenCategory.OP_LOGIC,
    TokenType.INVERT: TokenCategory.OP_LOGIC,

    # لیترال‌ها
    TokenType.INT_LIT: TokenCategory.LITERAL,
    TokenType.FLOAT_LIT: TokenCategory.LITERAL,
    TokenType.STRING_LIT: TokenCategory.LITERAL,
    TokenType.CHAR_LIT: TokenCategory.LITERAL,
    TokenType.AWAKE: TokenCategory.LITERAL,
    TokenType.ASLEEP: TokenCategory.LITERAL,

    # شناسه‌ها
    TokenType.IDENTIFIER: TokenCategory.IDENT,

    # علائم نگارشی
    TokenType.LPAREN: TokenCategory.PUNCT,
    TokenType.RPAREN: TokenCategory.PUNCT,
    TokenType.LBRACE: TokenCategory.PUNCT,
    TokenType.RBRACE: TokenCategory.PUNCT,
    TokenType.LBRACKET: TokenCategory.PUNCT,
    TokenType.RBRACKET: TokenCategory.PUNCT,
    TokenType.COMMA: TokenCategory.PUNCT,
    TokenType.COLON: TokenCategory.PUNCT,
    TokenType.DOT: TokenCategory.PUNCT,

    # پایان فایل
    TokenType.EOF: TokenCategory.EOF,
}

# بهینه‌سازی بررسی نوع‌ها در پارسر: استفاده از مجموعه ست برای جستجوی O(1) در اعلان متغیرها و بازگشت توابع
TYPE_TOKEN_TYPES = {
    TokenType.ELEPHANT,
    TokenType.ANT,
    TokenType.PARROT,
    TokenType.WOODPECKER,
    TokenType.CHAMELEON,
    TokenType.MONKEY,
    TokenType.SLOTH,
    TokenType.BEAR,
    TokenType.FOSSIL,
    TokenType.HIVE,
    TokenType.SWARM_TYPE,
    TokenType.SPIDERWEB,
    TokenType.ANTHILL,
    TokenType.MIGRATIONLINE,
}
# ==========================================

# ۴. ساختار تغییرناپذیر توکن نهایی و متادیتای موقعیت مکانی (Token Dataclass) {#1abc9c, 24}
# ==========================================
@dataclass(frozen=True)
class Token:
    """
    ساختار داده‌ای تغییرناپذیر برای نگهداری مشخصات توکن‌های اسکن‌شده.
    قفل‌سازی مشخصات با frozen=True: پیشگیری از تغییرات تصادفی در خط لوله‌های بعدی
    """
    # ۴.۱. فیلدهای داده‌ای و موقعیت مکانی توکن {#fa0, 6}
    type: TokenType
    lexeme: str
    literal: Any
    line: int
    column: int

    # ۴.۲. دسته‌بندی استخراجی و نمایش استاندارد رشته‌ای {#95c, 8}
    @property
    def category(self) -> TokenCategory:
        # استخراج بی‌درنگ دسته‌بندی توکن: رجوع به جدول نگاشت بدون تکرار فیلد در حافظه
        return TOKEN_CATEGORY_MAP.get(self.type, TokenCategory.IDENT)

    def __repr__(self) -> str:
        # نمایش استاندارد جهت دیباگ در ترمینال: قالب‌بندی خوانا برای بازرس فاز ۱
        return f"Token({self.type.name}, {self.lexeme!r}, line={self.line}, col={self.column})"
# ==========================================

# ۰. معرفی سامانه خطاهای اکوسیستم بیشه و کلاس استثنای پایه (Base Jungle Exception) {#2ecc71, 33}
# ==========================================
"""
JungleScript (بیشه) - Thematic Error System (سیستم مدیریت خطاهای جنگلی)
Covers Lexical, Syntax, Semantic, and Runtime errors with thematic messages.
"""

# اعتبارسنجی استاتیک انواع: امکان تعیین اختیاری شماره خط و ستون خطاها
from typing import Optional


class JungleError(Exception):
    """کلاس پایه تمام خطاهای زیست‌محیطی در اکوسیستم کامپایلر و مفسر بیشه."""

    # ۰.۱. تعریف شناسه فاز و نام استثنا {#fa0, 3}
    phase: str = "Jungle"
    error_name: str = "JungleError"

    # ۰.۲. قالب‌بندی موقعیت مکانی و پیام خطای جنگلی {#95c, 14}
    def __init__(
        self,
        message: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
    ) -> None:
        self.raw_message = message
        self.line = line
        self.column = column
        # فرمت‌بندی موقعیت مکانی خطا: الحاق شماره خط و ستون جهت هدایت برنامه‌نویس
        loc = f" [خط {line}" + (f"، ستون {column}]" if column else "]") if line else ""
        # ساخت پیام یکپارچه تماتیک: ادغام نام فاز، عنوان خطا، موقعیت و شرح مشکل
        full_msg = f"[{self.phase} - {self.error_name}]{loc} {message}"
        super().__init__(full_msg)
# ==========================================

# ۱. خطاهای تحلیل لغوی و شناسایی موجودات فضایی (Lexical Errors) {#3498db, 25}
# ==========================================
class AlienCreatureError(JungleError):
    """وقوع خطا به هنگام مواجهه اسکنر لغوی با کاراکتر غیرمجاز یا بیگانه در کد منبع."""

    phase = "Lexical"
    error_name = "AlienCreatureError"

    def __init__(
        self,
        char: str,
        line: int,
        column: Optional[int] = None,
        detail: Optional[str] = None,
    ) -> None:
        self.char = char
        # تولید متن پیام دو زبانه زیست‌محیطی: اعلام ورود موجود ناشناخته به حریم بیشه
        msg = (
            f"Alien Creature Detected! (موجود فضایی شناسایی شد!) "
            f"موجود فضایی در جنگل! کاراکتر غیرمجاز '{char}' در خط {line} شناسایی شد."
        )
        # الصاق توضیحات تکمیلی در صورت وجود جزییات بیشتر
        if detail:
            msg += f" ({detail})"
        super().__init__(msg, line=line, column=column)
# ==========================================

# ۲. خطاهای تحلیل نحوی و تله‌های شکارچی غیرمجاز (Syntax Errors) {#9b59b6, 21}
# ==========================================
class PoacherTrapError(JungleError):
    """بروز خطا به هنگام شکست گرامر، نقض ساختار دستورات یا گم شدن علائم نگارشی."""

    phase = "Syntax"
    error_name = "PoacherTrapError"

    def __init__(
        self,
        line: int,
        detail: str = "منتظر خروج از غار '}' بودیم.",
        column: Optional[int] = None,
    ) -> None:
        self.detail = detail
        # هشدار افتادن در تله شکارچی: راهنمایی برنامه‌نویس برای رفع انسداد گرامری
        msg = (
            f"Poacher Trap Error! (خطای تله شکارچی غیرمجاز!) "
            f"خطای تله شکارچی! ساختار دستورات در خط {line} برهم خورده؛ {detail}"
        )
        super().__init__(msg, line=line, column=column)
# ==========================================

# ۳. خطاهای تحلیل معنایی، جدول ثبت گونه‌ها و قوانین ژنتیکی (Semantic Errors) {#467, 125}
# ==========================================
# ۳.۱. خطای گونه ثبت‌نشده یا منقرض‌شده (UnregisteredSpeciesError) {#fa0, 27}
class UnregisteredSpeciesError(JungleError):
    """استفاده از متغیر یا تابعی که در قلمرو جاری یا اجداد متولد نشده یا منقرض شده است."""

    phase = "Semantic"
    error_name = "UnregisteredSpeciesError"

    def __init__(
        self,
        identifier: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
        is_extinct: bool = False,
    ) -> None:
        self.identifier = identifier
        self.is_extinct = is_extinct
        # تفکیک دقیق بین گونه ناموجود و گونه منقرض‌شده: بهبود پیام‌های عیب‌یابی
        if is_extinct:
            msg = (
                f"Unregistered Species! (گونه ثبت‌نشده / منقرض‌شده!) "
                f"گونه ناشناخته! حیوانی با نام '{identifier}' منقرض شده و دیگر در جنگل وجود ندارد."
            )
        else:
            msg = (
                f"Unregistered Species! (گونه ثبت‌نشده!) "
                f"گونه ناشناخته! حیوانی با نام '{identifier}' هنوز در جنگل متولد نشده است."
            )
        super().__init__(msg, line=line, column=column)


# ۳.۲. خطای پیوند نژادی و ناسازگاری ژنتیکی (CrossBreedingError) {#95c, 24}
class CrossBreedingError(JungleError):
    """تلاش برای ترکیب یا انتساب دو گونه ناسازگار بیولوژیکی بدون تبدیل مجاز."""

    phase = "Semantic"
    error_name = "CrossBreedingError"

    def __init__(
        self,
        type1: str,
        type2: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
        detail: Optional[str] = None,
    ) -> None:
        self.type1 = type1
        self.type2 = type2
        # پیشگیری از جفت‌گیری ناسازگار: گزارش عدم امکان ترکیب دو نوع داده
        msg = (
            f"Cross-Breeding Error! (خطای پیوند نژادی!) "
            f"خطای ژنتیکی! امکان ترکیب بیولوژیکی نوع '{type1}' و '{type2}' وجود ندارد."
        )
        if detail:
            msg += f" ({detail})"
        super().__init__(msg, line=line, column=column)


# ۳.۳. خطای بیدار شدن خرس و نقض مقادیر ثابت (AngryBearError) {#1abc9c, 21}
class AngryBearError(JungleError):
    """تلاش برای تغییر یا انقراض متغیر ثابت (Bear) که در خواب زمستانی به سر می‌برد."""

    phase = "Semantic"
    error_name = "AngryBearError"

    def __init__(
        self,
        identifier: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
    ) -> None:
        self.identifier = identifier
        # دفاع از تغییرناپذیری خرس: حفظ وضعیت ثابت متغیرهای محافظت‌شده
        msg = (
            f"Angry Bear Error! (خطای خرس خشمگین!) "
            f"خرس بیدار شد! تلاش برای تغییر مقدار ثابت '{identifier}' که در خواب زمستانی است."
        )
        super().__init__(msg, line=line, column=column)


# ۳.۴. خطای نقض زنجیره غذایی در عملگر جذب (FoodChainViolationError) {#e67e22, 21}
class FoodChainViolationError(JungleError):
    """نقض هرم زنجیره غذایی در عملیات absorb (حیوان کوچک‌تر نمی‌تواند بزرگ‌تر را ببلعد)."""

    phase = "Semantic"
    error_name = "FoodChainViolationError"

    def __init__(
        self,
        target_type: str,
        source_type: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
    ) -> None:
        self.target_type = target_type
        self.source_type = source_type
        # حفاظت از سلسله‌مراتب زیستی: ممانعت از کست معکوس بدون توجیه بقا
        msg = (
            f"Food Chain Violation Error! (خطای نقض زنجیره غذایی!) "
            f"موجود کوچک‌تر ({target_type}) نمی‌تواند موجود بزرگ‌تر ({source_type}) را ببلعد (absorb)."
        )
        super().__init__(msg, line=line, column=column)


# ۳.۵. خطای تعریف تکراری موجود در قلمرو (DuplicateSpeciesError) {#2ecc71, 20}
class DuplicateSpeciesError(JungleError):
    """تعریف مجدد متغیری با همان نام درون یک قلمرو یا قلمرو سراسری."""

    phase = "Semantic"
    error_name = "DuplicateSpeciesError"

    def __init__(
        self,
        identifier: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
    ) -> None:
        self.identifier = identifier
        # جلوگیری از تداخل قلمرویی: تضمین یکتایی هویت موجودات در یک قلمرو
        msg = (
            f"Duplicate Species Error! (خطای تکرار گونه!) "
            f"موجودی با نام '{identifier}' قبلاً در همین قلمرو (Territory) متولد شده است."
        )
        super().__init__(msg, line=line, column=column)
# ==========================================

# ۴. خطاهای زمان اجرا، سیاه‌چاله‌ها، پرتگاه‌ها و خستگی مفرط (Runtime Errors) {#3498db, 93}
# ==========================================
# ۴.۱. خطای سیاه‌چاله جنگلی و تقسیم بر صفر {#fa0, 21}
class JungleBlackholeError(JungleError):
    """خطای ناشی از تقسیم یا باقیمانده بر صفر در محاسبات زمان اجرا."""

    phase = "Runtime"
    error_name = "JungleBlackholeError"

    def __init__(
        self,
        line: Optional[int] = None,
        column: Optional[int] = None,
    ) -> None:
        # مدیریت فروپاشی حسابی: پیشگیری از نتایج نامتعین ریاضی
        msg = (
            "Blackhole in the Jungle! (سیاه‌چاله در جنگل!) "
            "سیاهچاله جنگلی! تقسیم بر صفر باعث فروپاشی سیستم شد."
        )
        super().__init__(msg, line=line, column=column)


# تعریف نام مستعار برای سازگاری با نمونه‌کدهای اسناد بیشه: تطابق نام BlackholeError با مشخصات
BlackholeError = JungleBlackholeError


# ۴.۲. خطای خستگی مفرط شکارچی در حلقه ابدی {#95c, 23}
class ExhaustionError(JungleError):
    """تجاوز از حداکثر تعداد تکرار حلقه‌ها یا عمق فراخوانی‌های بازگشتی."""

    phase = "Runtime"
    error_name = "ExhaustionError"

    def __init__(
        self,
        line: Optional[int] = None,
        column: Optional[int] = None,
        detail: Optional[str] = None,
    ) -> None:
        # متوقف‌سازی حلقه‌های ابدی: پیشگیری از مسدود شدن کامل پردازنده
        msg = (
            "Exhaustion Error! (خطای خستگی مفرط!) "
            "حیوان از نفس افتاد! حلقه بی‌نهایت باعث مرگ شکارچی شد."
        )
        if detail:
            msg += f" ({detail})"
        super().__init__(msg, line=line, column=column)


# ۴.۳. خطای سقوط از پرتگاه و خروج از اندیس {#1abc9c, 23}
class CliffFallError(JungleError):
    """سقوط از پرتگاه به دلیل دسترسی به اندیس نامعتبر کندو یا کلید ناموجود در تار عنکبوت."""

    phase = "Runtime"
    error_name = "CliffFallError"

    def __init__(
        self,
        index: object = None,
        size: Optional[int] = None,
        line: Optional[int] = None,
        column: Optional[int] = None,
    ) -> None:
        self.index = index
        self.size = size
        # شفاف‌سازی موقعیت سقوط: اعلام اندیس درخواستی و گنجایش کل مخزن
        extra = f" (اندیس {index}، ظرفیت {size})" if index is not None and size is not None else ""
        msg = (
            f"Fell Off the Cliff! (سقوط از پرتگاه!) "
            f"سقوط از پرتگاه! اندیس درخواست شده خارج از محدوده کندو (Hive) است.{extra}"
        )
        super().__init__(msg, line=line, column=column)


# ۴.۴. خطای توقف در اقلیم طوفانی {#2ecc71, 19}
class StormyWeatherError(JungleError):
    """توقف فوری برنامه در آب‌وهوای طوفانی (Stormy) هنگام گرسنگی یا هشدارهای غیربحرانی."""

    phase = "Runtime"
    error_name = "StormyWeatherError"

    def __init__(
        self,
        detail: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
    ) -> None:
        # اعمال انضباط سخت‌گیرانه در حالت طوفانی: عدم اغماض در خطاهای کوچک
        msg = (
            f"Stormy Weather Error! (خطای مهلک هوای طوفانی!) "
            f"در حالت سخت‌گیرانه (Weather Stormy) اجرای برنامه متوقف شد: {detail}"
        )
        super().__init__(msg, line=line, column=column)
# ==========================================

# ۵. جدول نگاشت و انطباق خطاهای کمینگاه (Error Mapping & Ambush Dispatcher) {#1abc9c, 46}
# ==========================================
# جدول کامل نام خطاهای بیشه برای تطابق با الگوهای بلوک ambush (...)
ERROR_TYPE_MAP = {
    "JungleError": JungleError,
    "Error": JungleError,
    "AnyError": JungleError,
    "AlienCreatureError": AlienCreatureError,
    "PoacherTrapError": PoacherTrapError,
    "UnregisteredSpeciesError": UnregisteredSpeciesError,
    "CrossBreedingError": CrossBreedingError,
    "AngryBearError": AngryBearError,
    "FoodChainViolationError": FoodChainViolationError,
    "DuplicateSpeciesError": DuplicateSpeciesError,
    "JungleBlackholeError": JungleBlackholeError,
    "BlackholeError": JungleBlackholeError,
    "ExhaustionError": ExhaustionError,
    "CliffFallError": CliffFallError,
    "StormyWeatherError": StormyWeatherError,
}


def matches_error_type(err: Exception, target_name: Optional[str]) -> bool:
    """
    بررسی تطابق استثنای پرتاب‌شده با گونه هدف در بند کمین (ambush).
    پوشش حالت شکار عام: پذیرش تمام خطاهای جنگلی در صورت ذکر Any یا عدم قید نام
    """
    # ۵.۱. پوشش شکار عام و استثناهای کلی اکوسیستم {#fa0, 3}
    if target_name is None or target_name in ("Any", "Error", "JungleError", "AnyError"):
        return isinstance(err, JungleError)

    # ۵.۲. تطابق با جدول نگاشت و پیشوندها/پسوندهای استاندارد {#95c, 14}
    # انطباق از روی جدول نام‌های استاندارد
    if target_name in ERROR_TYPE_MAP:
        return isinstance(err, ERROR_TYPE_MAP[target_name])

    # بررسی نام با پیشوند Jungle: پشتیبانی از نام‌های کوتاه نظیر BlackholeError
    if f"Jungle{target_name}" in ERROR_TYPE_MAP:
        return isinstance(err, ERROR_TYPE_MAP[f"Jungle{target_name}"])

    # بررسی نام با پسوند Error: تطبیق با امضاهای مختصر
    if f"{target_name}Error" in ERROR_TYPE_MAP:
        return isinstance(err, ERROR_TYPE_MAP[f"{target_name}Error"])

    # تطبیق نام کلاس بدون در نظر گرفتن بزرگی و کوچکی حروف
    return err.__class__.__name__.lower() == target_name.lower()
# ==========================================

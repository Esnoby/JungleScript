# ۰. معرفی ماژول و بارگذاری کتابخانه‌های شکل‌دهی متن فارسی (Imports & External BiDi) {#2ecc71, 21}
# ==========================================
"""
JungleScript (بیشه) - Persian/Arabic BiDi and Reshaping Support for Windows Terminals.
Solves the issue where Windows CMD/PowerShell prints Persian text disconnected and reversed.
Includes both external library support (arabic_reshaper + python-bidi) AND a 100% self-contained
pure-Python fallback so it never fails even if pip packages are not installed.
"""

# تعاریف نوع‌های ایستا: پشتیبانی از ساختارهای نگاشت، لیست، مقادیر تهی و تاپل
from typing import Dict, List, Optional, Tuple

# بارگذاری امن کتابخانه‌های خارجی: حفظ پایداری سیستم در صورت عدم نصب arabic_reshaper و bidi
try:
    import arabic_reshaper
    from bidi.algorithm import get_display

    _HAS_EXTERNAL_BIDI = True
except ImportError:
    # عدم وابستگی اجباری به پکیج‌های ثالث: فعال‌سازی موتور بومی پایتون خالص در صورت بروز خطا
    _HAS_EXTERNAL_BIDI = False
# ==========================================

# ۱. جدول گلیف‌های حروف فارسی و حالات پیوستگی (Persian Glyph Presentation Forms) {#3498db, 46}
# ==========================================
# جدول تبدیل کدهای یونیکد پایه به اشکال پیوسته: (جدا، آغازی، میانی، پایانی)
_PERSIAN_LETTERS: Dict[str, Tuple[str, Optional[str], Optional[str], str]] = {
    # حروفی که فقط از راست می‌چسبند (غیر متصل از چپ)
    "آ": ("\uFE81", None, None, "\uFE82"),
    "ا": ("\uFE8D", None, None, "\uFE8E"),
    "أ": ("\uFE83", None, None, "\uFE84"),
    "إ": ("\uFE87", None, None, "\uFE88"),
    "د": ("\uFEA9", None, None, "\uFEAA"),
    "ذ": ("\uFEAB", None, None, "\uFEAC"),
    "ر": ("\uFEAD", None, None, "\uFEAE"),
    "ز": ("\uFEAF", None, None, "\uFEB0"),
    "ژ": ("\uFB8A", None, None, "\uFB8B"),
    "و": ("\uFEED", None, None, "\uFEEE"),
    "ؤ": ("\uFE85", None, None, "\uFE86"),
    # حروفی که از دو طرف می‌چسبند (دارای حالات آغازی و میانی)
    "ب": ("\uFE8F", "\uFE91", "\uFE92", "\uFE90"),
    "پ": ("\uFB56", "\uFB58", "\uFB59", "\uFB57"),
    "ت": ("\uFE95", "\uFE97", "\uFE98", "\uFE96"),
    "ث": ("\uFE99", "\uFE9B", "\uFE9C", "\uFE9A"),
    "ج": ("\uFE9D", "\uFE9F", "\uFEA0", "\uFE9E"),
    "چ": ("\uFB7A", "\uFB7C", "\uFB7D", "\uFB7B"),
    "ح": ("\uFEA1", "\uFEA3", "\uFEA4", "\uFEA2"),
    "خ": ("\uFEA5", "\uFEA7", "\uFEA8", "\uFEA6"),
    "س": ("\uFEB1", "\uFEB3", "\uFEB4", "\uFEB2"),
    "ش": ("\uFEB5", "\uFEB7", "\uFEB8", "\uFEB6"),
    "ص": ("\uFEB9", "\uFEBB", "\uFEBC", "\uFEBA"),
    "ض": ("\uFEBD", "\uFEBF", "\uFEC0", "\uFEBE"),
    "ط": ("\uFEC1", "\uFEC3", "\uFEC4", "\uFEC2"),
    "ظ": ("\uFEC5", "\uFEC7", "\uFEC8", "\uFEC6"),
    "ع": ("\uFEC9", "\uFECB", "\uFECC", "\uFECA"),
    "غ": ("\uFECD", "\uFECF", "\uFED0", "\uFECE"),
    "ف": ("\uFED1", "\uFED3", "\uFED4", "\uFED2"),
    "ق": ("\uFED5", "\uFED7", "\uFED8", "\uFED6"),
    "ک": ("\uFB8E", "\uFB90", "\uFB91", "\uFB8F"),
    "ك": ("\uFED9", "\uFEDB", "\uFEDC", "\uFEDA"),
    "گ": ("\uFB92", "\uFB94", "\uFB95", "\uFB93"),
    "ل": ("\uFEDD", "\uFEDF", "\uFEE0", "\uFEDE"),
    "م": ("\uFEE1", "\uFEE3", "\uFEE4", "\uFEE2"),
    "ن": ("\uFEE5", "\uFEE7", "\uFEE8", "\uFEE6"),
    "ه": ("\uFEE9", "\uFEEB", "\uFEEC", "\uFEEA"),
    "ی": ("\uFBFC", "\uFBFE", "\uFBFF", "\uFBFD"),
    "ي": ("\uFEF1", "\uFEF3", "\uFEF4", "\uFEF2"),
    "ئ": ("\uFE89", "\uFE8B", "\uFE8C", "\uFE8A"),
}
# ==========================================

# ۲. توابع کمکی تشخیص کاراکتر و اتصال حروف (Connection Predicates) {#9b59b6, 17}
# ==========================================
def _is_persian_char(ch: str) -> bool:
    """بررسی بازه یونیکد کاراکتر: تشخیص حروف الفبای فارسی، عربی و گلیف‌های ارائه‌ای."""
    return (0x0600 <= ord(ch) <= 0x06FF) or (0xFB50 <= ord(ch) <= 0xFDFF) or (0xFE70 <= ord(ch) <= 0xFEFF)


def _connects_to_left(ch: str) -> bool:
    """بررسی قابلیت اتصال به چپ: کاراکتر می‌تواند به حرف پس از خود بچسبد."""
    if ch in _PERSIAN_LETTERS:
        return _PERSIAN_LETTERS[ch][1] is not None
    return False


def _connects_to_right(ch: str) -> bool:
    """بررسی قابلیت اتصال به راست: کاراکتر می‌تواند به حرف قبل از خود بچسبد."""
    return ch in _PERSIAN_LETTERS
# ==========================================

# ۳. موتور شکل‌دهی کلمات و ترکیب متون دوجهته پایتون خالص (Pure-Python Reshaper & BiDi) {#e67e22, 104}
# ==========================================
def _shape_persian_word(word: str) -> str:
    """
    تبدیل حروف مجزای یک کلمه فارسی به حروف چسبان یونیکد بر اساس موقعیت قرارگیری.
    پشتیبانی از لیگچرهای ویژه: مدیریت ترکیب لا و لآ جهت جلوگیری از به هم ریختگی کلمات
    """
    # ۳.۱. پردازش گلیف‌ها و حل لیگچرهای لام و الف {#fa0, 56}
    n = len(word)
    shaped: List[str] = []
    i = 0
    while i < n:
        # مدیریت ترکیب گلیف‌های لام و الف (Ligatures)
        if i < n - 1 and word[i] == "ل":
            next_ch = word[i + 1]
            prev_connects = i > 0 and _connects_to_left(word[i - 1])
            if next_ch == "ا":
                shaped.append("\uFEFC" if prev_connects else "\uFEFB")
                i += 2
                continue
            if next_ch == "آ":
                shaped.append("\uFEF6" if prev_connects else "\uFEF5")
                i += 2
                continue

        ch = word[i]
        # عبور از نویسه‌های ناموجود در جدول حروفی
        if ch not in _PERSIAN_LETTERS:
            shaped.append(ch)
            i += 1
            continue

        iso, ini, med, fin = _PERSIAN_LETTERS[ch]
        # محاسبه همسایگی‌های چپ و راست برای گزینش گلیف دقیق
        prev_connects = i > 0 and _connects_to_left(word[i - 1])
        next_connects = i < n - 1 and _connects_to_right(word[i + 1])

        if ini is not None:
            # نویسه با اتصال دوطرفه
            if prev_connects and next_connects:
                shaped.append(med or iso)
            elif prev_connects:
                shaped.append(fin or iso)
            elif next_connects:
                shaped.append(ini or iso)
            else:
                shaped.append(iso)
        else:
            # نویسه با اتصال تک‌طرفه از راست
            if prev_connects:
                shaped.append(fin)
            else:
                shaped.append(iso)
        i += 1

    return "".join(shaped)


def _pure_python_bidi(text: str) -> str:
    """
    الگوریتم پایتون خالص تفکیک متون راست‌به‌چپ و چپ‌به‌راست جهت چاپ صحیح در کنسول LTR.
    تقطیع متن به خوشه‌های زبانی: تفکیک بخش‌های انگلیسی، اعداد و عبارات فارسی
    """
    # ۳.۲. خوشه‌بندی جهت متن (RTL vs LTR) {#95c, 26}
    tokens: List[Tuple[bool, str]] = []
    curr_rtl: Optional[bool] = None
    curr_buf: List[str] = []

    for ch in text:
        if _is_persian_char(ch):
            is_rtl = True
        elif ch.isalnum() and ord(ch) < 128:
            is_rtl = False
        else:
            # علائم نگارشی و فاصله‌ها جهت متن جاری را به ارث می‌برند
            is_rtl = curr_rtl if curr_rtl is not None else False

        if curr_rtl is None:
            curr_rtl = is_rtl
            curr_buf.append(ch)
        elif curr_rtl == is_rtl:
            curr_buf.append(ch)
        else:
            tokens.append((curr_rtl, "".join(curr_buf)))
            curr_rtl = is_rtl
            curr_buf = [ch]

    if curr_buf and curr_rtl is not None:
        tokens.append((curr_rtl, "".join(curr_buf)))

    # ۳.۳. شکل‌دهی و معکوس‌سازی کلمات فارسی جهت چاپ {#1abc9c, 13}
    # بازترکیب خوشه‌ها با شکل‌دهی و معکوس‌سازی مناسب
    processed: List[str] = []
    for is_rtl, segment in tokens:
        if is_rtl:
            # چسباندن حروف فارسی و معکوس‌سازی جهت نمایش در ترمینال‌های غیر RTL
            words = segment.split(" ")
            shaped_words = [_shape_persian_word(w)[::-1] for w in words]
            processed.append(" ".join(shaped_words[::-1]))
        else:
            # متون لاتین بدون دستکاری جهت نمایش صحیح حفظ می‌شوند
            processed.append(segment)

    return "".join(processed)
# ==========================================

# ۴. تابع عمومی تغییر شکل متن برای کنسول‌های ویندوز (reshape_persian_text) {#3498db, 34}
# ==========================================
def reshape_persian_text(text: str) -> str:
    """
    نقطه ورود عمومی برای قالب‌بندی متون فارسی جهت نمایش در ترمینال‌های خط فرمان ویندوز.
    استفاده از الگوریتم کتابخانه رسمی در صورت موجود بودن، یا استفاده از جایگزین بومی
    """
    # ۴.۱. بررسی اعتبارسنجی اولیه و کاراکترهای فارسی {#fa0, 8}
    if not text:
        return text

    # بهینه‌سازی محاسباتی: در صورت عدم وجود کاراکتر فارسی، متن بدون پردازش بازگردانده می‌شود
    has_persian = any(_is_persian_char(ch) for ch in text)
    if not has_persian:
        return text

    # ۴.۲. تلاش برای شکل‌دهی با کتابخانه‌های استاندارد خارجی {#95c, 14}
    # بهره‌گیری از arabic_reshaper در صورت نصب بودن در محیط پایتون
    if _HAS_EXTERNAL_BIDI:
        try:
            configuration = {
                "delete_harakat": False,
                "support_ligatures": True,
            }
            reshaper = arabic_reshaper.ArabicReshaper(configuration=configuration)
            reshaped = reshaper.reshape(text)
            return get_display(reshaped)
        except Exception:
            # مدیریت خطای احتمالی لایبرری: سوئیچ ایمن به موتور بومی پایتون
            pass

    # ۴.۳. اجرای موتور بومی پایتون خالص {#2ecc71, 2}
    # اجرای موتور بومی پایتون خالص
    return _pure_python_bidi(text)
# ==========================================

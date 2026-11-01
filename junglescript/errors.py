"""
JungleScript (بیشه) - Thematic Error System (سیستم مدیریت خطاهای جنگلی)
Covers Lexical, Syntax, Semantic, and Runtime errors with thematic messages.
"""

from typing import Optional


class JungleError(Exception):
    """Base exception for all errors in the JungleScript ecosystem."""

    phase: str = "Jungle"
    error_name: str = "JungleError"

    def __init__(
        self,
        message: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
    ) -> None:
        self.raw_message = message
        self.line = line
        self.column = column
        loc = f" [خط {line}" + (f"، ستون {column}]" if column else "]") if line else ""
        full_msg = f"[{self.phase} - {self.error_name}]{loc} {message}"
        super().__init__(full_msg)


# ============================================================================
# 1. Lexical Errors (خطاهای تحلیل لغوی)
# ============================================================================

class AlienCreatureError(JungleError):
    """Raised when the lexer encounters an illegal/unknown character."""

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
        msg = (
            f"Alien Creature Detected! (موجود فضایی شناسایی شد!) "
            f"موجود فضایی در جنگل! کاراکتر غیرمجاز '{char}' در خط {line} شناسایی شد."
        )
        if detail:
            msg += f" ({detail})"
        super().__init__(msg, line=line, column=column)


# ============================================================================
# 2. Syntax Errors (خطاهای تحلیل نحوی)
# ============================================================================

class PoacherTrapError(JungleError):
    """Raised when the parser encounters invalid syntax or missing delimiters."""

    phase = "Syntax"
    error_name = "PoacherTrapError"

    def __init__(
        self,
        line: int,
        detail: str = "منتظر خروج از غار '}' بودیم.",
        column: Optional[int] = None,
    ) -> None:
        self.detail = detail
        msg = (
            f"Poacher Trap Error! (خطای تله شکارچی غیرمجاز!) "
            f"خطای تله شکارچی! ساختار دستورات در خط {line} برهم خورده؛ {detail}"
        )
        super().__init__(msg, line=line, column=column)


# ============================================================================
# 3. Semantic Errors (خطاهای تحلیل معنایی)
# ============================================================================

class UnregisteredSpeciesError(JungleError):
    """Raised when referencing an undeclared or extinct variable/function."""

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


class CrossBreedingError(JungleError):
    """Raised when incompatible data types are combined or assigned."""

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
        msg = (
            f"Cross-Breeding Error! (خطای پیوند نژادی!) "
            f"خطای ژنتیکی! امکان ترکیب بیولوژیکی نوع '{type1}' و '{type2}' وجود ندارد."
        )
        if detail:
            msg += f" ({detail})"
        super().__init__(msg, line=line, column=column)


class AngryBearError(JungleError):
    """Raised when attempting to modify a constant (Bear) variable."""

    phase = "Semantic"
    error_name = "AngryBearError"

    def __init__(
        self,
        identifier: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
    ) -> None:
        self.identifier = identifier
        msg = (
            f"Angry Bear Error! (خطای خرس خشمگین!) "
            f"خرس بیدار شد! تلاش برای تغییر مقدار ثابت '{identifier}' که در خواب زمستانی است."
        )
        super().__init__(msg, line=line, column=column)


class FoodChainViolationError(JungleError):
    """Raised when a smaller species tries to absorb a larger species."""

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
        msg = (
            f"Food Chain Violation Error! (خطای نقض زنجیره غذایی!) "
            f"موجود کوچک‌تر ({target_type}) نمی‌تواند موجود بزرگ‌تر ({source_type}) را ببلعد (absorb)."
        )
        super().__init__(msg, line=line, column=column)


class DuplicateSpeciesError(JungleError):
    """Raised when a variable is redeclared in the same Territory scope."""

    phase = "Semantic"
    error_name = "DuplicateSpeciesError"

    def __init__(
        self,
        identifier: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
    ) -> None:
        self.identifier = identifier
        msg = (
            f"Duplicate Species Error! (خطای تکرار گونه!) "
            f"موجودی با نام '{identifier}' قبلاً در همین قلمرو (Territory) متولد شده است."
        )
        super().__init__(msg, line=line, column=column)


# ============================================================================
# 4. Runtime Errors (خطاهای زمان اجرا)
# ============================================================================

class JungleBlackholeError(JungleError):
    """Raised on division or modulo by zero."""

    phase = "Runtime"
    error_name = "JungleBlackholeError"

    def __init__(
        self,
        line: Optional[int] = None,
        column: Optional[int] = None,
    ) -> None:
        msg = (
            "Blackhole in the Jungle! (سیاه‌چاله در جنگل!) "
            "سیاهچاله جنگلی! تقسیم بر صفر باعث فروپاشی سیستم شد."
        )
        super().__init__(msg, line=line, column=column)


# Alias for compatibility with sample code using `ambush (BlackholeError)`
BlackholeError = JungleBlackholeError


class ExhaustionError(JungleError):
    """Raised when a loop or recursion exceeds maximum allowed iterations/depth."""

    phase = "Runtime"
    error_name = "ExhaustionError"

    def __init__(
        self,
        line: Optional[int] = None,
        column: Optional[int] = None,
        detail: Optional[str] = None,
    ) -> None:
        msg = (
            "Exhaustion Error! (خطای خستگی مفرط!) "
            "حیوان از نفس افتاد! حلقه بی‌نهایت باعث مرگ شکارچی شد."
        )
        if detail:
            msg += f" ({detail})"
        super().__init__(msg, line=line, column=column)


class CliffFallError(JungleError):
    """Raised when indexing out of bounds in a Hive (array/list) or collection."""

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
        extra = f" (اندیس {index}، ظرفیت {size})" if index is not None and size is not None else ""
        msg = (
            f"Fell Off the Cliff! (سقوط از پرتگاه!) "
            f"سقوط از پرتگاه! اندیس درخواست شده خارج از محدوده کندو (Hive) است.{extra}"
        )
        super().__init__(msg, line=line, column=column)


class StormyWeatherError(JungleError):
    """Raised in Weather Stormy (Strict Mode) when warnings or starvation occur."""

    phase = "Runtime"
    error_name = "StormyWeatherError"

    def __init__(
        self,
        detail: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
    ) -> None:
        msg = (
            f"Stormy Weather Error! (خطای مهلک هوای طوفانی!) "
            f"در حالت سخت‌گیرانه (Weather Stormy) اجرای برنامه متوقف شد: {detail}"
        )
        super().__init__(msg, line=line, column=column)


# Mapping of error names (including aliases) for `ambush (...)` blocks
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
    """Checks if a raised exception matches the identifier in an `ambush` clause."""
    if target_name is None or target_name in ("Any", "Error", "JungleError", "AnyError"):
        return isinstance(err, JungleError)
    # Normalize name
    if target_name in ERROR_TYPE_MAP:
        return isinstance(err, ERROR_TYPE_MAP[target_name])
    if f"Jungle{target_name}" in ERROR_TYPE_MAP:
        return isinstance(err, ERROR_TYPE_MAP[f"Jungle{target_name}"])
    if f"{target_name}Error" in ERROR_TYPE_MAP:
        return isinstance(err, ERROR_TYPE_MAP[f"{target_name}Error"])
    return err.__class__.__name__.lower() == target_name.lower()

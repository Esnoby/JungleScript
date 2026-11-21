# ۰. معرفی ماژول، هرم رتبه‌بندی زنجیره غذایی و قاعده بلعیدن (Food Chain Hierarchy) {#2ecc71, 45}
# ==========================================
"""
JungleScript (بیشه) - Phase 3: Jungle Registry Table & Territorial Scope Tree
(جدول نمادها / جدول ثبت گونه‌های جنگل و درخت محدوده دید قلمرویی)
"""

# ساختارهای داده‌ای استاندارد: تولید خودکار متدهای داده‌ای و فیلدهای کارخانه‌ای
from dataclasses import dataclass, field
# مشخص‌سازی صریح انواع: پشتیبانی از جنریک‌ها، دیکشنری‌ها و تاپل‌ها
from typing import Any, Dict, List, Optional, Tuple

# خطاهای معنایی و زیست‌محیطی: پرتاب خطا هنگام تغییر خرس، تکرار گونه یا عدم ثبت
from .errors import AngryBearError, DuplicateSpeciesError, UnregisteredSpeciesError

# هرم قدرت و وزن زیستی گونه‌ها برای قانون تبدیل نژاد با عملگر absorb
FOOD_CHAIN_RANK: Dict[str, float] = {
    "Bear": 6.0,
    "Monkey": 5.0,
    "Elephant": 4.0,
    "Parrot": 3.0,
    "Woodpecker": 2.0,
    "Chameleon": 1.5,
    "Ant": 1.0,
    "Fossil": 0.0,
}


def can_absorb(target_type: str, source_type: str) -> bool:
    """
    سنجش زیستی قانون شکار و جذب: موجود بزرگ‌تر می‌تواند موجود کوچک‌تر را ببلعد.
    حیوانات همه‌چیزخوار (Monkey و Bear): میمون و خرس به دلیل انعطاف‌پذیری ژنتیکی مجاز به جذب هستند
    """
    if target_type in ("Monkey", "Bear") or source_type == "Monkey":
        return True

    t_rank = FOOD_CHAIN_RANK.get(target_type, -1.0)
    s_rank = FOOD_CHAIN_RANK.get(source_type, -1.0)

    # مقایسه برابر در صورت ناشناخته بودن رتبه گونه‌ها
    if t_rank < 0 or s_rank < 0:
        return target_type == source_type

    # اعمال قانون بقا: رتبه جذب‌کننده باید بزرگ‌تر یا مساوی رتبه شکار باشد
    return t_rank >= s_rank
# ==========================================

# ۱. ساختار رکورد گونه‌ها در جدول ثبت جنگل (SymbolEntry Dataclass) {#3498db, 52}
# ==========================================
@dataclass
class SymbolEntry:
    """
    نمایانگر رکورد مشخصات یک موجود یا گونه زیستی در جدول نمادهای بیشه.
    منطبق بر ستون‌های جدول بخش ۸-ج مشخصات: نام، نوع، سطح قلمرو، وضعیت ثبات و گرسنگی
    """
    # ۱.۱. فیلدهای توصیف گونه و ویژگی‌های زیستی {#fa0, 14}
    name: str
    species_type: str
    scope_level: int = 0
    is_constant: bool = False
    hunger: int = 0
    value: Any = None
    underlying_type: Optional[str] = None
    is_migratory: bool = False
    is_extinct: bool = False
    is_function: bool = False
    param_types: List[Tuple[str, str]] = field(default_factory=list)
    return_type: Optional[str] = None
    born_line: int = 1

    # ۱.۲. محاسبه نوع موثر و وضعیت نمایشی گرسنگی {#95c, 16}
    @property
    def effective_type(self) -> str:
        # استخراج نوع موثر گونه: اگر خرس پوششی برای نوع دیگر باشد، نوع زیرین بازگردانده می‌شود
        if self.species_type == "Bear" and self.underlying_type:
            return self.underlying_type
        return self.species_type

    @property
    def hunger_display(self) -> str:
        # نمایش وضعیت ویژه گرسنگی: خرس در خواب زمستانی و گله‌ها خارج از چرخه گرسنگی هستند
        if self.is_constant:
            return "0 (Hibernate - خواب)"
        if self.is_function:
            return "N/A (Pack - گله)"
        return str(self.hunger)

    # ۱.۳. تبدیل رکورد به دیکشنری جهت ثبت در جدول {#1abc9c, 11}
    def to_registry_dict(self) -> Dict[str, Any]:
        # تبدیل رکورد به دیکشنری جهت رندر در جدول خروجی کنسول
        scope_label = f"{self.scope_level} ({'Global - سراسری' if self.scope_level == 0 else 'Local - محلی'})"
        return {
            "Identifier Name": self.name,
            "Type": self.species_type + (f"<{self.underlying_type}>" if self.underlying_type else ""),
            "Scope Level": scope_label,
            "IsConstant": self.is_constant,
            "Hunger": self.hunger_display,
            "Value": self.value,
        }
# ==========================================

# ۲. درخت محدوده‌های قلمرویی و مدیریت تعریف و انقراض متغیرها (TerritoryScope Core) {#467, 104}
# ==========================================
class TerritoryScope:
    """
    نمایانگر یک قلمرو محلی ({}) در ساختار درختی قلمروهای سلسله‌مراتبی بیشه.
    پایش موجودات محلی و زنجیره والدها جهت ارث‌بری و جلوگیری از دسترسی غیرمجاز
    """
    # ۲.۱. سازنده قلمرو و متد دستیابی به ریشه سراسری {#fa0, 20}
    def __init__(
        self,
        scope_level: int = 0,
        parent: Optional["TerritoryScope"] = None,
        territory_name: str = "GlobalJungle",
    ) -> None:
        self.scope_level = scope_level
        self.parent = parent
        self.territory_name = territory_name
        self.symbols: Dict[str, SymbolEntry] = {}
        self.extinct_names: Dict[str, str] = {}
        self.children: List["TerritoryScope"] = []

    def get_root(self) -> "TerritoryScope":
        # پیمایش به سمت ریشه سراسری: ثبت موجودات پرنده و مهاجر در بالاترین قلمرو
        curr = self
        while curr.parent is not None:
            curr = curr.parent
        return curr

    # ۲.۲. تولد و ثبت گونه در قلمرو محلی یا مهاجر {#95c, 13}
    def define(self, entry: SymbolEntry, line: Optional[int] = None) -> SymbolEntry:
        """ثبت تولد یک گونه در قلمرو محلی یا ریشه (برای پرندگان مهاجر Migratory)."""
        target_scope = self.get_root() if entry.is_migratory else self
        entry.scope_level = target_scope.scope_level

        # پیشگیری از تکرار نام در همان قلمرو: پرتاب خطای DuplicateSpeciesError در صورت وجود گونه زنده
        if entry.name in target_scope.symbols and not target_scope.symbols[entry.name].is_extinct:
            raise DuplicateSpeciesError(entry.name, line=line or entry.born_line)

        target_scope.symbols[entry.name] = entry
        target_scope.extinct_names.pop(entry.name, None)
        return entry

    # ۲.۳. ردیابی، جستجو و صفر کردن گرسنگی موجود {#1abc9c, 38}
    def lookup(
        self,
        name: str,
        line: Optional[int] = None,
        reset_hunger: bool = False,
    ) -> SymbolEntry:
        """
        جستجوی موجود در قلمرو جاری و بالادست تا ریشه جنگل.
        تغذیه حیوان در هنگام دسترسی: صفر کردن گرسنگی در صورت فعال بودن فلگ تغذیه
        """
        curr: Optional[TerritoryScope] = self
        was_extinct = False

        while curr is not None:
            if name in curr.symbols:
                entry = curr.symbols[name]
                if entry.is_extinct:
                    was_extinct = True
                else:
                    if reset_hunger and not entry.is_constant and not entry.is_function:
                        entry.hunger = 0
                    return entry
            if name in curr.extinct_names:
                was_extinct = True
            curr = curr.parent

        # پرتاب خطای گونه ثبت‌نشده با اطلاع‌رسانی دقیق از انقراض قبلی
        raise UnregisteredSpeciesError(name, line=line, is_extinct=was_extinct)

    def try_lookup(self, name: str) -> Optional[SymbolEntry]:
        # جستجوی آرام بدون پرتاب استثنا: بررسی وجود موجود جهت تصمیم‌گیری در مفسر
        curr: Optional[TerritoryScope] = self
        while curr is not None:
            if name in curr.symbols and not curr.symbols[name].is_extinct:
                return curr.symbols[name]
            curr = curr.parent
        return None

    # ۲.۴. انقراض و حذف گونه از قلمرو زیستی {#e67e22, 22}
    def mark_extinct(
        self,
        name: str,
        line: Optional[int] = None,
        reason: str = "extinct",
    ) -> SymbolEntry:
        """انقراض موجود زنده و حذف فیزیکی از جدول فعال‌ها."""
        curr: Optional[TerritoryScope] = self
        while curr is not None:
            if name in curr.symbols and not curr.symbols[name].is_extinct:
                entry = curr.symbols[name]
                # مصونیت خرس از انقراض دستی: خرس‌های در خواب زمستانی منقرض نمی‌شوند
                if entry.is_constant and reason == "extinct":
                    raise AngryBearError(name, line=line)
                entry.is_extinct = True
                entry.value = None
                curr.extinct_names[name] = reason
                del curr.symbols[name]
                return entry
            curr = curr.parent

        raise UnregisteredSpeciesError(name, line=line)
# ==========================================

# ۳. بازرسی، پیمایش محدوده و قالب‌بندی متنی جدول ثبت جنگل (Registry Table Formatter) {#1abc9c, 62}
# ==========================================
    # ۳.۱. ایجاد قلمرو فرزند و تجمیع نمادهای فعال {#fa0, 25}
    def create_child_territory(self, territory_name: str = "Territory") -> "TerritoryScope":
        """انشعاب قلمرو فرزند جهت بلوک‌های جدید."""
        child = TerritoryScope(
            scope_level=self.scope_level + 1,
            parent=self,
            territory_name=territory_name,
        )
        self.children.append(child)
        return child

    def all_active_entries(self) -> List[SymbolEntry]:
        """گردآوری کلیه نمادهای زنده قابل مشاهده در سلسله‌مراتب قلمرو جاری."""
        seen = set()
        result: List[SymbolEntry] = []
        curr: Optional[TerritoryScope] = self
        while curr is not None:
            for name, entry in curr.symbols.items():
                if name not in seen and not entry.is_extinct:
                    seen.add(name)
                    result.append(entry)
            curr = curr.parent
        # مرتب‌سازی بر اساس سطح قلمرو و نام نماد جهت نمایش منظم در گزارش
        result.sort(key=lambda e: (e.scope_level, e.name))
        return result

    # ۳.۲. قالب‌بندی و رسم خروجی جدولی جدول ثبت بیشه {#95c, 33}
    def format_registry_table(self) -> str:
        """تولید خروجی جدولی اسکی تمیز برای دستورهای خط فرمان و پرچم --symbols."""
        entries = [e for e in self.all_active_entries() if not e.is_function]
        if not entries:
            return "[Jungle Registry Table: Empty]"

        headers = ["Identifier Name", "Type", "Scope Level", "IsConstant", "Hunger", "Value"]
        rows = []
        for e in entries:
            d = e.to_registry_dict()
            rows.append([
                str(d["Identifier Name"]),
                str(d["Type"]),
                str(d["Scope Level"]),
                "true" if d["IsConstant"] else "false",
                str(d["Hunger"]),
                repr(d["Value"]),
            ])

        # محاسبه عرض ستون‌ها بر اساس طولانی‌ترین محتوا
        widths = [len(h) for h in headers]
        for r in rows:
            for i, cell in enumerate(r):
                widths[i] = max(widths[i], len(cell))

        # ساخت خطوط و مرزهای جدولی با تراز زیبا
        sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
        header_line = "| " + " | ".join(headers[i].ljust(widths[i]) for i in range(len(headers))) + " |"
        lines = [sep, header_line, sep]
        for r in rows:
            lines.append("| " + " | ".join(r[i].ljust(widths[i]) for i in range(len(headers))) + " |")
        lines.append(sep)
        return "\n".join(lines)
# ==========================================

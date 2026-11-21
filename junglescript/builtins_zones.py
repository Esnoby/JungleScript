# ۰. معرفی ماژول، بارگذاری وابستگی‌ها و ظرف ارزیابی تنبل (Sloth Lazy Thunk) {#2ecc71, 43}
# ==========================================
"""
JungleScript (بیشه) - Biological Collection Data Structures, Sloth Lazy Thunk,
and Safari Biome Libraries (RiverZone, SkyZone, DeepCave).
"""

# محاسبات پیشرفته ریاضی: توابع مثلثاتی، توان، لگاریتم و ثابت‌های ریاضی
import math
# تعامل با سیستم فایل برای DeepCave: بررسی وجود و حذف فایل‌ها
import os
# تولید مقادیر تصادفی: تولید اعداد رندوم در منطقه رودخانه
import random
# ساختار صف دوطرفه بهینه‌سازی‌شده: پیاده‌سازی O(1) صف مهاجرت (MigrationLine)
from collections import deque
# تعاریف نوع‌های ایستا: تعیین امضای دقیق متدها و توابع فراخوانی
from typing import Any, Callable, Dict, Iterable, List, Optional

# گره‌های بیانی درخت نحو: نگهداری کد ارزیابی‌نشده در ارزیابی تنبل
from .ast_nodes import ExprNode
# خطاهای دسترسی به اندیس، ناسازگاری گونه و سیاهچاله حسابی
from .errors import CliffFallError, CrossBreedingError, JungleBlackholeError
# قلمرو جاری: نگهداری کلوژر و حوزه متغیرها برای ارزیابی تنبل
from .symbol_table import TerritoryScope


class SlothThunk:
    """
    نگهدارنده مقادیر ارزیابی تنبل تنبل (Sloth).
    ارزیابی تاخیری عبارت: کد تنها زمانی محاسبه می‌شود که در محاسبات حیاتی یا خروجی نیاز باشد
    """

    def __init__(self, expr: ExprNode, scope: TerritoryScope) -> None:
        self.expr = expr
        self.scope = scope
        self.is_evaluated = False
        self.cached_value: Any = None

    def __repr__(self) -> str:
        # نمایش وضعیت خواب یا بیداری مقدار تنبل در کنسول
        if self.is_evaluated:
            return f"Sloth(evaluated={self.cached_value!r})"
        return "Sloth(<sleeping / unevaluated>)"
# ==========================================

# ۱. ساختار داده کندو و دسته حشرات (JungleHive & JungleSwarm) {#3498db, 120}
# ==========================================
# ۱.۱. پیاده‌سازی کلاس کندو و دسترسی به سلول‌ها (JungleHive) {#fa0, 66}
class JungleHive:
    """
    کندو (Hive) - آرایه پویا / لیست ترتیبی با سلول‌های اندیس‌گذاری‌شده شش‌ضلعی.
    پایش مرزهای آرایه: پرتاب خطای سقوط از پرتگاه (CliffFallError) در صورت دسترسی غیرمجاز
    """

    def __init__(self, items: Optional[Iterable[Any]] = None) -> None:
        self.items: List[Any] = list(items) if items is not None else []

    def get(self, index: int, line: Optional[int] = None) -> Any:
        # اعتبارسنجی اندیس عددی فیل: ممانعت از ارسال مقادیر بولی یا ناصحیح به عنوان اندیس
        if not isinstance(index, int) or isinstance(index, bool):
            raise CrossBreedingError("Elephant", type(index).__name__, line=line)
        if index < 0 or index >= len(self.items):
            raise CliffFallError(index=index, size=len(self.items), line=line)
        return self.items[index]

    def set(self, index: int, value: Any, line: Optional[int] = None) -> None:
        # تغییر مقدار سلول شش‌ضلعی با اعتبارسنجی بازه مجاز
        if not isinstance(index, int) or isinstance(index, bool):
            raise CrossBreedingError("Elephant", type(index).__name__, line=line)
        if index < 0 or index >= len(self.items):
            raise CliffFallError(index=index, size=len(self.items), line=line)
        self.items[index] = value

    def push(self, value: Any) -> int:
        # افزودن عضو به انتهای کندو و بازگرداندن اندازه جدید
        self.items.append(value)
        return len(self.items)

    def add(self, value: Any) -> int:
        return self.push(value)

    def pop(self, line: Optional[int] = None) -> Any:
        # استخراج آخرین عضو کندو: خطای پرتگاه در صورت تهی بودن
        if not self.items:
            raise CliffFallError(index=0, size=0, line=line)
        return self.items.pop()

    def removeAt(self, index: int, line: Optional[int] = None) -> Any:
        # حذف سلول در اندیس مشخص با اعتبارسنجی مرزها
        if index < 0 or index >= len(self.items):
            raise CliffFallError(index=index, size=len(self.items), line=line)
        return self.items.pop(index)

    def contains(self, value: Any) -> bool:
        return value in self.items

    def size(self) -> int:
        return len(self.items)

    def __len__(self) -> int:
        return len(self.items)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, JungleHive):
            return self.items == other.items
        if isinstance(other, list):
            return self.items == other
        return False

    def __repr__(self) -> str:
        return "[" + ", ".join(format_jungle_value(x) for x in self.items) + "]"


# ۱.۲. پیاده‌سازی دسته حشرات و اعضای یکتا (JungleSwarm) {#95c, 52}
class JungleSwarm:
    """
    دسته حشرات / گله پرندگان (Swarm) - مجموعه ریاضی از اعضای یکتا (Set).
    حذف خودکار موارد تکراری: عناصر همسان بلافاصله بلعیده و نادیده گرفته می‌شوند
    """

    def __init__(self, items: Optional[Iterable[Any]] = None) -> None:
        self.items: List[Any] = []
        if items is not None:
            for item in items:
                self.add(item)

    def add(self, value: Any) -> bool:
        # ورود شرطی به دسته: افزودن تنها در صورت عدم وجود قبلی
        if value not in self.items:
            self.items.append(value)
            return True
        return False

    def push(self, value: Any) -> bool:
        return self.add(value)

    def remove(self, value: Any, line: Optional[int] = None) -> bool:
        if value in self.items:
            self.items.remove(value)
            return True
        return False

    def contains(self, value: Any) -> bool:
        return value in self.items

    def has(self, value: Any) -> bool:
        return value in self.items

    def size(self) -> int:
        return len(self.items)

    def toHive(self) -> JungleHive:
        # تبدیل دسته حشرات به کندوی ترتیبی
        return JungleHive(self.items)

    def __len__(self) -> int:
        return len(self.items)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, JungleSwarm):
            return len(self.items) == len(other.items) and all(x in other.items for x in self.items)
        return False

    def __repr__(self) -> str:
        return "Swarm{" + ", ".join(format_jungle_value(x) for x in self.items) + "}"
# ==========================================

# ۲. ساختار داده تار عنکبوت، لانه مورچه و صف مهاجرت (SpiderWeb, Anthill & MigrationLine) {#9b59b6, 163}
# ==========================================
# ۲.۱. ساختار نگاشت کلید-مقدار تار عنکبوت (JungleSpiderWeb) {#fa0, 58}
class JungleSpiderWeb:
    """
    تار عنکبوت (SpiderWeb) - جدول درهم‌سازی کلید-مقدار (Map / Dictionary).
    شکار جفت‌های متناظر در تارهای تنیده‌شده با جستجوی سریع
    """

    def __init__(self, pairs: Optional[Dict[Any, Any]] = None) -> None:
        self.map: Dict[Any, Any] = dict(pairs) if pairs is not None else {}

    def get(self, key: Any, line: Optional[int] = None) -> Any:
        # استخراج صید متناظر با کلید: پرتاب خطای پرتگاه در صورت عدم وجود کلید
        if key not in self.map:
            raise CliffFallError(index=key, size=len(self.map), line=line)
        return self.map[key]

    def set(self, key: Any, value: Any) -> None:
        self.map[key] = value

    def put(self, key: Any, value: Any) -> None:
        self.map[key] = value

    def has(self, key: Any) -> bool:
        return key in self.map

    def contains(self, key: Any) -> bool:
        return key in self.map

    def remove(self, key: Any, line: Optional[int] = None) -> Any:
        if key not in self.map:
            raise CliffFallError(index=key, size=len(self.map), line=line)
        return self.map.pop(key)

    def keys(self) -> JungleHive:
        # استخراج کلیدهای تار عنکبوت به شکل کندوی پویا
        return JungleHive(self.map.keys())

    def values(self) -> JungleHive:
        # استخراج مقادیر تار عنکبوت به شکل کندوی پویا
        return JungleHive(self.map.values())

    def size(self) -> int:
        return len(self.map)

    def __len__(self) -> int:
        return len(self.map)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, JungleSpiderWeb):
            return self.map == other.map
        return False

    def __repr__(self) -> str:
        inner = ", ".join(
            f"{format_jungle_value(k)}: {format_jungle_value(v)}" for k, v in self.map.items()
        )
        return "{" + inner + "}"


# ۲.۲. ساختار پشته لانه مورچه (JungleAnthill) {#1abc9c, 49}
class JungleAnthill:
    """
    لانه مورچه (Anthill) - پشته LIFO (آخرین ورودی، اولین خروجی).
    ورود و خروج مورچه‌ها از دهانه دالان لانه با ترتیب معکوس
    """

    def __init__(self, items: Optional[Iterable[Any]] = None) -> None:
        self.stack: List[Any] = list(items) if items is not None else []

    def push(self, value: Any) -> int:
        # ورود مورچه به انتهای دالان لانه
        self.stack.append(value)
        return len(self.stack)

    def enter(self, value: Any) -> int:
        return self.push(value)

    def pop(self, line: Optional[int] = None) -> Any:
        # خروج آخرین مورچه واردشده: خطای سقوط از پرتگاه در صورت خالی بودن دالان
        if not self.stack:
            raise CliffFallError(index=-1, size=0, line=line)
        return self.stack.pop()

    def exit(self, line: Optional[int] = None) -> Any:
        return self.pop(line=line)

    def peek(self, line: Optional[int] = None) -> Any:
        # مشاهده مورچه حاضر در دهانه لانه بدون خروج
        if not self.stack:
            raise CliffFallError(index=-1, size=0, line=line)
        return self.stack[-1]

    def top(self, line: Optional[int] = None) -> Any:
        return self.peek(line=line)

    def isEmpty(self) -> bool:
        return len(self.stack) == 0

    def size(self) -> int:
        return len(self.stack)

    def __len__(self) -> int:
        return len(self.stack)

    def __repr__(self) -> str:
        return "Anthill[" + ", ".join(format_jungle_value(x) for x in self.stack) + "]"


# ۲.۳. ساختار صف دوطرفه کاروان مهاجرت (JungleMigrationLine) {#e67e22, 53}
class JungleMigrationLine:
    """
    صف مهاجرت (MigrationLine) - صف FIFO (اولین ورودی، اولین خروجی).
    حیواناتی که زودتر به خط مهاجرت بپیوندند، زودتر به مقصد می‌رسند
    """

    def __init__(self, items: Optional[Iterable[Any]] = None) -> None:
        self.queue: deque = deque(items) if items is not None else deque()

    def enqueue(self, value: Any) -> int:
        # پیوستن به انتهای کاروان مهاجرت
        self.queue.append(value)
        return len(self.queue)

    def join(self, value: Any) -> int:
        return self.enqueue(value)

    def push(self, value: Any) -> int:
        return self.enqueue(value)

    def dequeue(self, line: Optional[int] = None) -> Any:
        # خروج پیشگام کاروان: پرتاب خطای پرتگاه در صورت خالی بودن خط حرکت
        if not self.queue:
            raise CliffFallError(index=0, size=0, line=line)
        return self.queue.popleft()

    def leave(self, line: Optional[int] = None) -> Any:
        return self.dequeue(line=line)

    def pop(self, line: Optional[int] = None) -> Any:
        return self.dequeue(line=line)

    def front(self, line: Optional[int] = None) -> Any:
        # نگاه به سرپرست کاروان مهاجرت بدون ترخیص
        if not self.queue:
            raise CliffFallError(index=0, size=0, line=line)
        return self.queue[0]

    def peek(self, line: Optional[int] = None) -> Any:
        return self.front(line=line)

    def isEmpty(self) -> bool:
        return len(self.queue) == 0

    def size(self) -> int:
        return len(self.queue)

    def __len__(self) -> int:
        return len(self.queue)

    def __repr__(self) -> str:
        return "MigrationLine[" + ", ".join(format_jungle_value(x) for x in self.queue) + "]"
# ==========================================

# ۳. توابع کمکی قالب‌بندی مقادیر، تشخیص گونه و مقادیر اولیه پیش‌فرض (Value Formatting & Defaults) {#e67e22, 74}
# ==========================================
# ۳.۱. تابع قالب‌بندی مقادیر خام برای نمایش تماتیک بیشه {#fa0, 11}
def format_jungle_value(val: Any) -> str:
    """قالب‌بندی مقادیر خام زمان اجرا به نمایش تماتیک و رسمی زبان برنامه‌نویسی بیشه."""
    if val is None:
        return "Fossil"
    if isinstance(val, bool):
        # نگاشت بولی‌ها به بیداری و خواب: Awake به معنای True و Asleep به معنای False
        return "Awake" if val else "Asleep"
    if isinstance(val, (JungleHive, JungleSwarm, JungleSpiderWeb, JungleAnthill, JungleMigrationLine, SlothThunk)):
        return repr(val)
    return str(val)


# ۳.۲. تابع استنتاج گونه جانوری از روی مقدار پایتون {#95c, 27}
def infer_runtime_species(val: Any) -> str:
    """تشخیص گونه جانوری یا ساختار داده‌ای یک مقدار در حال اجرا در پایتون."""
    if val is None:
        return "Fossil"
    if isinstance(val, SlothThunk):
        return "Sloth"
    if isinstance(val, bool):
        return "Chameleon"
    if isinstance(val, int):
        return "Elephant"
    if isinstance(val, float):
        return "Ant"
    if isinstance(val, str):
        return "Parrot"
    if isinstance(val, JungleHive):
        return "Hive"
    if isinstance(val, JungleSwarm):
        return "Swarm"
    if isinstance(val, JungleSpiderWeb):
        return "SpiderWeb"
    if isinstance(val, JungleAnthill):
        return "Anthill"
    if isinstance(val, JungleMigrationLine):
        return "MigrationLine"
    return "Monkey"


# ۳.۳. تولید مقادیر پیش‌فرض بدو تولد گونه‌ها {#1abc9c, 32}
def default_value_for_species(species: str) -> Any:
    """تولید مقدار پیش‌فرض زمانی که حیوانی بدون دستور feed متولد می‌شود."""
    defaults = {
        "Elephant": 0,
        "Ant": 0.0,
        "Parrot": "",
        "Woodpecker": "\0",
        "Chameleon": False,
        "Monkey": None,
        "Sloth": None,
        "Bear": 0,
        "Fossil": None,
        "Hive": None,
        "Swarm": None,
        "SpiderWeb": None,
        "Anthill": None,
        "MigrationLine": None,
    }
    # مقداردهی به مجموعه‌ها به شکل نمونه‌های خالی آماده
    if species == "Hive":
        return JungleHive()
    if species == "Swarm":
        return JungleSwarm()
    if species == "SpiderWeb":
        return JungleSpiderWeb()
    if species == "Anthill":
        return JungleAnthill()
    if species == "MigrationLine":
        return JungleMigrationLine()
    return defaults.get(species, None)
# ==========================================

# ۴. ماژول‌های زیست‌گاهی مناطق سافاری و دسترسی ایمن به کاراکترها (Safari Zones & Safe Char) {#1abc9c, 91}
# ==========================================
def get_safari_zone_exports(zone_name: str, open_files_tracker: List[str]) -> Dict[str, Any]:
    """تأمین توابع توکار و ثابت‌های کتابخانه‌ای برای مناطق مختلف زیست‌بوم بیشه (Safari)."""
    # ۴.۱. توابع و ثوابت منطقه رودخانه (RiverZone) {#fa0, 19}
    # منطقه رودخانه: توابع محاسباتی، علمی، مثلثاتی و تولید اعداد تصادفی
    if zone_name == "RiverZone":
        return {
            "pi": math.pi,
            "e": math.e,
            "sqrt": lambda x: float(math.sqrt(x)),
            "abs": lambda x: abs(x),
            "sin": lambda x: float(math.sin(x)),
            "cos": lambda x: float(math.cos(x)),
            "tan": lambda x: float(math.tan(x)),
            "floor": lambda x: int(math.floor(x)),
            "ceil": lambda x: int(math.ceil(x)),
            "round": lambda x: int(round(x)),
            "min": lambda a, b: min(a, b),
            "max": lambda a, b: max(a, b),
            "log": lambda x: float(math.log(x)),
            "random": lambda: float(random.random()),
        }

    # ۴.۲. توابع پردازش رشته و کاراکتر منطقه آسمان (SkyZone) {#95c, 18}
    # منطقه آسمان: پردازش رشته‌ها، شکستن، اتصال، تبدیل حروف و برش‌های متنی
    if zone_name == "SkyZone":
        return {
            "upper": lambda s: str(s).upper(),
            "lower": lambda s: str(s).lower(),
            "trim": lambda s: str(s).strip(),
            "split": lambda s, sep=" ": JungleHive(str(s).split(str(sep))),
            "join": lambda hive, sep="": str(sep).join(
                format_jungle_value(x) for x in (hive.items if isinstance(hive, JungleHive) else list(hive))
            ),
            "replace": lambda s, old, new: str(s).replace(str(old), str(new)),
            "contains": lambda s, sub: str(sub) in str(s),
            "startsWith": lambda s, prefix: str(s).startswith(str(prefix)),
            "endsWith": lambda s, suffix: str(s).endswith(str(suffix)),
            "subParrot": lambda s, start, end: str(s)[int(start) : int(end)],
            "charAt": lambda s, idx: _safe_char_at(str(s), int(idx)),
        }

    # ۴.۳. توابع مدیریت سیستم فایل منطقه غار عمیق (DeepCave) {#e67e22, 47}
    # منطقه غار عمیق: کار با فایل‌ها، خواندن، نوشتن و ردیابی فایل‌های باز جهت بستن در غروب آفتاب
    if zone_name == "DeepCave":
        def _write_cave(path: str, content: str) -> bool:
            open_files_tracker.append(str(path))
            with open(str(path), "w", encoding="utf-8") as f:
                f.write(str(content))
            return True

        def _read_cave(path: str) -> str:
            open_files_tracker.append(str(path))
            if not os.path.exists(str(path)):
                raise CliffFallError(index=str(path), size=0)
            with open(str(path), "r", encoding="utf-8") as f:
                return f.read()

        def _append_cave(path: str, content: str) -> bool:
            open_files_tracker.append(str(path))
            with open(str(path), "a", encoding="utf-8") as f:
                f.write(str(content))
            return True

        def _cave_exists(path: str) -> bool:
            return os.path.exists(str(path))

        def _delete_cave(path: str) -> bool:
            if os.path.exists(str(path)):
                os.remove(str(path))
                return True
            return False

        return {
            "writeCave": _write_cave,
            "readCave": _read_cave,
            "appendCave": _append_cave,
            "caveExists": _cave_exists,
            "deleteCave": _delete_cave,
        }

    return {}


# ۴.۴. تابع کمکی استخراج ایمن کاراکتر (_safe_char_at) {#2ecc71, 7}
def _safe_char_at(text: str, idx: int) -> str:
    """استخراج امن کاراکتر با اعتبارسنجی مرز و پرتاب خطای سقوط از پرتگاه."""
    if idx < 0 or idx >= len(text):
        raise CliffFallError(index=idx, size=len(text))
    return text[idx]
# ==========================================

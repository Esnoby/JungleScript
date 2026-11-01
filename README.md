# 🌴 بیشه (JungleScript) — کامپایلر و مفسر زبان برنامه‌نویسی جنگلی

پیاده‌سازی کامل و استاندارد تمام فازهای کامپایلر و مفسر زبان برنامه‌نویسی **بیشه (JungleScript)** مطابق با مشخصات رسمی طراحی زبان.

---

## 🏗️ معماری و فازهای پیاده‌سازی‌شده

```
[فاز ۱: تحلیل‌گر لغوی (Lexer)] ──> [فاز ۲: پارسر کاهش فرودی و AST] ──> [فاز ۳: تحلیل معنایی و جدول نمادها] ──> [فاز ۴: مفسر Visitor و زباله‌روب] ──> [فاز ۵: مجموعه تست‌ها]
```

| ماژول | فاز | شرح وظایف |
| :--- | :--- | :--- |
| [`junglescript/tokens.py`](junglescript/tokens.py) | فاز ۱ | تعریف کلاس توکن‌ها (`TokenCategory`, `TokenType`) و جدول کلیدواژه‌های تماتیک |
| [`junglescript/lexer.py`](junglescript/lexer.py) | فاز ۱ | اسکنر کاراکتر به کاراکتر (`getNextToken`)، حذف کامنت‌های `camouflage` و `bush...clear`، پشتیبانی از کدهای دوزبانه مستندات، و تشخیص `AlienCreatureError` |
| [`junglescript/ast_nodes.py`](junglescript/ast_nodes.py) | فاز ۲ | گره‌های درخت نحو انتزاعی (`ProgramNode`, `VarDeclNode`, `BinaryOpNode`, `IfNode`, `CrossroadsNode`, ...) |
| [`junglescript/parser.py`](junglescript/parser.py) | فاز ۲ | پارسر کاهش فرودی (Recursive Descent Parser) منطبق بر گرامر BNF اصلاح‌شده و تشخیص `PoacherTrapError` |
| [`junglescript/symbol_table.py`](junglescript/symbol_table.py) | فاز ۳ | جدول ثبت گونه‌های جنگل (`Jungle Registry Table`)، درخت محدوده دید قلمرویی (`TerritoryScope`) و سلسله‌مراتب زنجیره غذایی (`FOOD_CHAIN_RANK`) |
| [`junglescript/semantic.py`](junglescript/semantic.py) | فاز ۳ | بررسی ایستا و معنایی انواع، ثوابت خرس (`AngryBearError`)، قانون بلعیدن (`FoodChainViolationError`)، شرط‌های آفتاب‌پرست (`CrossBreedingError`) و گونه‌های ثبت‌نشده (`UnregisteredSpeciesError`) |
| [`junglescript/builtins_zones.py`](junglescript/builtins_zones.py) | فاز ۴ | ساختارهای داده ترکیبی (`Hive`, `Swarm`, `SpiderWeb`, `Anthill`, `MigrationLine`)، ارزیابی تنبل (`SlothThunk`) و مناطق سافاری (`RiverZone`, `SkyZone`, `DeepCave`) |
| [`junglescript/interpreter.py`](junglescript/interpreter.py) | فاز ۴ | ارزیاب درخت (AST Evaluator) با الگوی Visitor، زباله‌روب بقای اصلح (حذف موجودات گرسنه پس از ۱۰ دستور عدم استفاده) و حالت‌های آب‌وهوا (`Weather Sunny`, `Foggy`, `Stormy`) |
| [`junglescript/errors.py`](junglescript/errors.py) | همه فازها | سیستم یکپارچه مدیریت خطاهای تماتیک جنگلی (۱۱ کلاس استثنا) |
| [`junglescript/cli.py`](junglescript/cli.py) | فاز ۵ | رابط خط فرمان، نمایشگر جدول توکن‌ها / AST / جدول نمادها، و محیط تعاملی `REPL` |

---

## 📦 پیش‌نیازها و نصب (Installation)

این پروژه با **Python 3.8+** بدون وابستگی‌های سنگین سازگار است (تنها نیازمند کتابخانه‌های مدیریت متون دوزبانه راست‌به‌چپ می‌باشد).

```bash
# ۱. ساخت محیط مجازی (اختیاری اما توصیه می‌شود)
python -m venv .venv

# فعال‌سازی در ویندوز:
.venv\Scripts\activate

# فعال‌سازی در لینوکس / مک:
source .venv/bin/activate

# ۲. نصب وابستگی‌ها
pip install -r requirements.txt
```

---

## 🚀 نحوه اجرا و استفاده

### ۱. اجرای یک فایل `.jungle`
```bash
python main.py examples/01_elephant_growth.jungle
```

### ۲. مشاهده جزئیات فازهای کامپایلر (توکن‌ها، درخت AST، جدول نمادها و حالت دیباگ مه‌آلود)
```bash
python main.py examples/01_elephant_growth.jungle --tokens --ast --symbols --weather Foggy
```

### ۳. اجرای تمامی نمونه‌برنامه‌های پوشه `examples/`
```bash
python main.py --demo
```

### ۴. ورود به محیط تعاملی (REPL)
```bash
python main.py --repl
```

### ۵. اجرای مجموعه تست‌های خودکار (Unit & Integration Tests)
```bash
python -m unittest discover -s tests -v
```

---

## 📂 فهرست نمونه‌برنامه‌ها (`examples/`)

1. [`examples/01_elephant_growth.jungle`](examples/01_elephant_growth.jungle): شبیه‌ساز رشد و تغذیه فیل با حلقه `chase` و شرط `hunt/flee`.
2. [`examples/01_elephant_bilingual.jungle`](examples/01_elephant_bilingual.jungle): نسخه دوزبانه (همراه با ترجمه‌های فارسی داخل پرانتز عیناً مطابق متن مستندات).
3. [`examples/02_factorial_pack.jungle`](examples/02_factorial_pack.jungle): محاسبه فاکتوریل به روش بازگشتی با تعریف گله (`pack`) و رایحه (`scent`).
4. [`examples/03_hive_and_exceptions.jungle`](examples/03_hive_and_exceptions.jungle): پیمایش کندو (`Hive`) با حلقه `migrate` و مدیریت خطای `CliffFallError` با `venture/ambush/shelter`.
5. [`examples/04_crossroads_and_loops.jungle`](examples/04_crossroads_and_loops.jungle): چهارراه جنگل (`crossroads/trail/wilderness`)، کنترل حلقه (`trap/leap`) و خطای `BlackholeError`.
6. [`examples/05_food_chain_and_sloth.jungle`](examples/05_food_chain_and_sloth.jungle): قانون زنجیره غذایی (`absorb`)، ارزیابی تنبل (`Sloth`)، ثوابت خرس (`Bear`) و متغیر مهاجر (`Migratory`).
7. [`examples/06_collections_ecosystem.jungle`](examples/06_collections_ecosystem.jungle): کار با ۵ ساختار داده ترکیبی (`Hive`, `Swarm`, `SpiderWeb`, `Anthill`, `MigrationLine`).
8. [`examples/07_survival_gc_foggy.jungle`](examples/07_survival_gc_foggy.jungle): آزمایش زباله‌روب بقای اصلح (Survival of the Fittest GC) و انقراض خودکار پس از ۱۰ گام گرسنگی.
9. [`examples/08_safari_zones.jungle`](examples/08_safari_zones.jungle): بارگذاری و استفاده از کتابخانه‌های `RiverZone` (ریاضی)، `SkyZone` (متن) و `DeepCave` (فایل).

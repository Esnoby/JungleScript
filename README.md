# 🌴 بیشه (JungleScript)

**بیشه** یک زبان برنامه‌نویسی با مفاهیم و کلیدواژه‌های جنگلی است. این مخزن شامل مفسر کامل زبان (لکسر، پارسر، تحلیل معنایی و مفسر) و یک **محیط توسعه‌ی تحت وب (IDE)** است که روی سیستم خودتان اجرا می‌شود.

---

## 🚀 اجرای سریع (IDE)

فقط یکی از دو فایل راه‌انداز را اجرا کنید. این فایل‌ها محیط مجازی (`venv`) را می‌سازند، وابستگی‌ها را نصب می‌کنند و سرور را بالا می‌آورند.

**لینوکس / مک**
```bash
bash setup_linux.sh
```

**ویندوز**
```bat
setup_windows.bat
```
(روی فایل دوبار کلیک کنید یا در Command Prompt اجرایش کنید.)

بعد از چند لحظه مرورگر خودکار باز می‌شود. اگر باز نشد، این آدرس را وارد کنید:

```
http://127.0.0.1:8000/
```

- برای توقف سرور در همان پنجره‌ی ترمینال `Ctrl+C` بزنید.
- اجرای دوباره‌ی همان فایل سریع‌تر است، چون `venv` موجود دوباره استفاده می‌شود.
- اگر پورت ۸۰۰۰ اشغال است، شماره‌ی پورت را به‌عنوان آرگومان بدهید:
  `bash setup_linux.sh 8080` یا `setup_windows.bat 8080`

### پیش‌نیاز

- **Python 3.12 یا بالاتر** (به‌دلیل نیاز Django 6.x).
- اتصال اینترنت برای نصب وابستگی‌ها در اولین اجرا.

در اوبونتو/دبیان اگر ماژول venv نصب نیست:
```bash
sudo apt install python3 python3-venv python3-pip
```
در ویندوز هنگام نصب Python گزینه‌ی **Add python.exe to PATH** را فعال کنید.

---

## 🖥️ کار با IDE

| بخش | توضیح |
| :--- | :--- |
| نوار کناری (Files) | فایل‌های `.jungle` پوشه‌ی `examples/`. با کلیک روی هر فایل در ویرایشگر باز می‌شود. |
| دکمه‌ی `+` | ساخت فایل جدید. پسوند `.jungle` خودکار اضافه می‌شود. |
| ویرایشگر | شماره‌ی خط، کلید Tab برابر ۴ فاصله، و نقطه‌ی آبی کنار نام فایل برای تغییرات ذخیره‌نشده. |
| **Save** | ذخیره‌ی فایل (`Ctrl+S`). |
| **Run** (سبز) | ذخیره و اجرای فایل (`F5`). |
| Terminal | خروجی و خطاهای برنامه. با کشیدن خط جداکننده اندازه‌اش تغییر می‌کند و دکمه‌ی Clear آن را پاک می‌کند. |

فایل‌ها مستقیماً در پوشه‌ی `examples/` ذخیره می‌شوند. برای تغییر پوشه، مقدار `WORKSPACE` را در `JungleScriptsGUI/Ide/views.py` عوض کنید.

---

## 🔧 نصب دستی

اگر نمی‌خواهید از اسکریپت‌ها استفاده کنید:

```bash
python -m venv venv

# لینوکس / مک
source venv/bin/activate
# ویندوز
venv\Scripts\activate

pip install -r requirements.txt

cd JungleScriptsGUI
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

---

## ⌨️ استفاده از خط فرمان

مفسر را می‌توان بدون IDE هم اجرا کرد (از پوشه‌ی اصلی پروژه):

```bash
# اجرای یک فایل
python main.py examples/01_elephant_growth.jungle

# نمایش توکن‌ها، درخت AST، جدول نمادها و حالت آب‌وهوا
python main.py examples/01_elephant_growth.jungle --tokens --ast --symbols --weather Foggy

# اجرای همه‌ی نمونه‌ها
python main.py --demo

# محیط تعاملی (REPL)
python main.py --repl

# غیرفعال‌کردن شکل‌دهی متن فارسی برای ترمینال (مناسب ترمینال‌هایی که فارسی را درست نشان می‌دهند)
python main.py examples/01_elephant_growth.jungle --no-bidi
```

---

## 📂 ساختار پروژه

```
JungleScript/
├── main.py                     نقطه‌ی ورود خط فرمان
├── junglescript/               هسته‌ی زبان (لکسر، پارسر، معنایی، مفسر)
├── examples/                   نمونه‌برنامه‌ها (فایل‌های IDE هم اینجا ذخیره می‌شوند)
├── tests/                      تست‌های خودکار
├── JungleScriptsGUI/           رابط کاربری تحت وب (Django)
│   ├── manage.py
│   ├── JungleScriptsGUI/       تنظیمات پروژه‌ی Django
│   └── Ide/                    اپ IDE (views، urls، templates، static)
├── setup_linux.sh              راه‌انداز لینوکس / مک
├── setup_windows.bat           راه‌انداز ویندوز
├── requirements.txt
└── JUNGLESCRIPT_FEATURES_MANUAL.md   راهنمای کامل امکانات زبان
```

---

## 🏗️ معماری مفسر

| ماژول | وظیفه |
| :--- | :--- |
| `tokens.py`, `lexer.py` | تحلیل لغوی، حذف کامنت‌ها، تشخیص `AlienCreatureError` |
| `ast_nodes.py`, `parser.py` | پارسر کاهش فرودی و درخت نحو انتزاعی، تشخیص `PoacherTrapError` |
| `symbol_table.py`, `semantic.py` | جدول نمادها، محدوده‌ی دید و بررسی معنایی (انواع، ثوابت، زنجیره‌ی غذایی) |
| `builtins_zones.py` | ساختارهای داده (`Hive`, `Swarm`, `SpiderWeb`, `Anthill`, `MigrationLine`) و مناطق سافاری |
| `interpreter.py` | اجرای برنامه با الگوی Visitor، زباله‌روب و حالت‌های آب‌وهوا |
| `errors.py` | خطاهای تماتیک جنگلی |
| `cli.py`, `bidi_support.py` | رابط خط فرمان، REPL و شکل‌دهی متن فارسی در ترمینال |

جزئیات کامل زبان در [`JUNGLESCRIPT_FEATURES_MANUAL.md`](JUNGLESCRIPT_FEATURES_MANUAL.md) آمده است.

---

## ✅ اجرای تست‌ها

```bash
python -m unittest discover -s tests -v
```

---

## ⚠️ محدودیت‌ها

- **ورودی تعاملی در IDE پشتیبانی نمی‌شود.** برنامه‌هایی که از `listen` یا `sniff` استفاده می‌کنند در IDE با خطای پایان ورودی متوقف می‌شوند. این برنامه‌ها را با خط فرمان اجرا کنید (`python main.py فایل.jungle`).
- **زمان اجرا محدود است.** هر اجرا حداکثر ۱۵ ثانیه فرصت دارد (`TIMEOUT` در `views.py`).
- **فقط محلی.** سرور فقط روی `127.0.0.1` اجرا می‌شود. IDE کد را روی دستگاه شما اجرا می‌کند، پس آن را روی `0.0.0.0` یا اینترنت باز نکنید.
- این یک سرور توسعه‌ی Django است و برای استقرار عمومی ساخته نشده.

---

## 🩺 عیب‌یابی

| مشکل | راه‌حل |
| :--- | :--- |
| `Python 3.12 or newer was not found` | Python 3.12+ نصب کنید و دوباره اجرا کنید. |
| خطا هنگام ساخت venv در اوبونتو | `sudo apt install python3-venv` |
| نصب وابستگی‌ها شکست خورد | اتصال اینترنت را بررسی کنید و اسکریپت را دوباره اجرا کنید. |
| `Error: That port is already in use` | پورت دیگری بدهید: `bash setup_linux.sh 8080` |
| `TemplateDoesNotExist` | مطمئن شوید `"Ide"` در `INSTALLED_APPS` فایل `settings.py` هست. |
| بعد از خراب‌شدن venv مشکل دارید | پوشه‌ی `venv` را پاک کنید و اسکریپت را دوباره اجرا کنید. |

---

## 📄 مجوز

این پروژه تحت مجوز MIT منتشر شده است (فایل [`LICENSE`](LICENSE)).

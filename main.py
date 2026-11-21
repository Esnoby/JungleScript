#!/usr/bin/env python3

# ۰. معرفی ماژول، مستندات راهنما و واردسازی وابستگی‌ها {#2ecc71, 16}
# ==========================================
"""
JungleScript (بیشه) - Main Entry Point
Usage:
    python main.py examples/01_elephant_growth.jungle
    python main.py examples/01_elephant_growth.jungle --tokens --ast --symbols --weather Foggy
    python main.py --demo
    python main.py --repl
"""

# تعامل با سیستم‌عامل: دریافت کدهای وضعیت و آرگومان‌های اجرایی خط فرمان
import sys

# اجرای رابط خط فرمان: دسترسی به کنترلر اصلی چرخه حیات زبان بیشه
from junglescript.cli import main
# ==========================================

# ۱. نقطه ورود اصلی و هدایت کد خروج {#3498db, 6}
# ==========================================
if __name__ == "__main__":
    # ۱.۱. هدایت کد وضعیت به محیط شل و خاتمه تمیز پروسه {#fa0, 2}
    # بازگرداندن کد وضعیت به محیط شل: خروج تمیز با وضعیت برگشتی از کامپایلر
    sys.exit(main())
# ==========================================

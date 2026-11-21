# ۰. معرفی ماژول، بارگذاری توکن‌ها و تابع کمکی تشخیص حروف فارسی {#2ecc71, 22}
# ==========================================
"""
JungleScript (بیشه) - Phase 1: Lexical Analyzer / Scanner (تحلیل‌گر لغوی)
Implements character-by-character scanning, `getNextToken()`, `camouflage` single-line
comments, `bush ... clear` multi-line comments, and bilingual gloss skipping.
"""

# تعریف انواع داده اختیاری و لیست‌ها: افزایش ایمنی نوع داده‌ها
from typing import List, Optional
# خطاهای مرحله لغوی و پارسینگ: کاراکتر بیگانه و تله باز ماندن بوته
from .errors import AlienCreatureError, PoacherTrapError
# ساختار توکن‌ها و کلمات کلیدی گرامر: بازشناسی واژگان زبان بیشه
from .tokens import KEYWORDS, Token, TokenType


def _is_persian_char(ch: str) -> bool:
    """بررسی یونیکد برای تشخیص الفبای فارسی/عربی جهت نادیده‌گرفتن تفاسیر درون‌خطی."""
    if not ch:
        return False
    code = ord(ch)
    return (0x0600 <= code <= 0x06FF) or (0xFB50 <= code <= 0xFDFF) or (0xFE70 <= code <= 0xFEFF)
# ==========================================

# ۱. کلاس تحلیل‌گر لغوی، پیمایشگر کاراکتری و توابع پایش نشانگر (Lexer Navigation) {#467, 48}
# ==========================================
class Lexer:
    """
    تحلیل‌گر لغوی فاز ۱ برای اسکن متنی کد منبع زبان بیشه.
    پشتیبانی همزمان از جریان برخط (getNextToken) و تبدیل دسته‌ای (tokenize)
    """

    # ۱.۱. سازنده لکسر و مقداردهی اولیه مکان‌نما {#fa0, 8}
    def __init__(self, source: str) -> None:
        self.source = source
        self.length = len(source)
        self.pos = 0
        self.line = 1
        self.column = 1
        self._eof_emitted = False

    # ۱.۲. توابع پایش و پیشروی در بافر منبع (_peek و _advance) {#95c, 18}
    def _peek(self, offset: int = 0) -> str:
        # نگاه بدون پیشروی به کاراکتر بعدی: جلوگیری از سرریز اندیس منبع
        idx = self.pos + offset
        if 0 <= idx < self.length:
            return self.source[idx]
        return "\0"

    def _advance(self) -> str:
        # پیشروی یک کاراکتر به جلو: بروزرسانی خودکار شماره خط و ستون جهت گزارش خطاها
        ch = self._peek(0)
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return ch

    # ۱.۳. توابع اعتبارسنجی نویسه‌ها و شناسه (_is_alpha و _is_alnum) {#1abc9c, 11}
    def _is_at_end(self) -> bool:
        # بررسی رسیدن به انتهای بافر متن کد منبع
        return self.pos >= self.length

    def _is_alpha(self, ch: str) -> bool:
        # نویسه‌های معتبر برای شروع شناسه و کلمات کلیدی: حروف انگلیسی و آندرلاین
        return ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ch == "_"

    def _is_alnum(self, ch: str) -> bool:
        # نویسه‌های مجاز درون بدنه شناسه‌ها: حروف الفبا به همراه ارقام عددی
        return self._is_alpha(ch) or ("0" <= ch <= "9")
# ==========================================

# ۲. پالایش تفاسیر دوزبانه و عبور از کامنت‌های استتار و بوته‌زار (Comments & Glosses) {#3498db, 73}
# ==========================================
    # ۲.۱. تشخیص و پرش از تفاسیر دوزبانه فارسی {#fa0, 36}
    def _looks_like_bilingual_gloss(self) -> bool:
        """
        بررسی شروع تفسیر دوزبانه فارسی در پرانتز نظیر (طلوع) یا (تغذیه).
        جلوگیری از اشتباه با پرانتزهای ریاضی: اسکن چند نویسه اول برای یافتن الفبای فارسی
        """
        if self._peek(0) != "(":
            return False
        lookahead = 1
        while lookahead < 20:
            ch = self._peek(lookahead)
            if ch in (" ", "\t", "\u200c"):
                lookahead += 1
                continue
            return _is_persian_char(ch)
        return False

    def _skip_bilingual_gloss(self) -> None:
        """نادیده‌گرفتن متن تفاسیر دوزبانه درون پرانتز با پشتیبانی از پرانتزهای تو در تو."""
        start_line = self.line
        start_col = self.column
        depth = 0
        while not self._is_at_end():
            ch = self._advance()
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    return
        # اعلام خطای بسته نشدن پرانتز تفسیر
        raise PoacherTrapError(
            line=start_line,
            column=start_col,
            detail="پرانتز ترجمه/توضیح بسته نشده است ')'",
        )

    # ۲.۲. عبور از کامنت تک‌خطی استتار (camouflage) {#95c, 5}
    def _skip_single_line_comment(self) -> None:
        """عبور از توضیحات تک‌خطی استتار (camouflage) تا رسیدن به انتهای خط."""
        while not self._is_at_end() and self._peek(0) != "\n":
            self._advance()

    # ۲.۳. عبور از کامنت چندخطی بوته‌زار (bush ... clear) {#1abc9c, 27}
    def _skip_multi_line_comment(self, start_line: int, start_col: int) -> None:
        """عبور از کامنت‌های چندخطی بوته‌زار (bush ... clear) تا مشاهده کلیدواژه clear."""
        while not self._is_at_end():
            # تشخیص کلمه کلیدی clear برای خروج از بوته‌زار
            if self._peek(0) == "c":
                # بررسی کاراکترهای بعدی برای کلمه clear
                matched = True
                target = "clear"
                for i, expected in enumerate(target):
                    if self._peek(i) != expected:
                        matched = False
                        break
                if matched:
                    # اطمینان از پایان مرز واژه (عدم تعلق به شناسه‌ای طولانی‌تر)
                    following = self._peek(len(target))
                    if not self._is_alnum(following):
                        for _ in range(len(target)):
                            self._advance()
                        return
            self._advance()

        # به دام افتادن در بوته‌زار: عدم مشاهده کلمه clear تا انتهای فایل
        raise PoacherTrapError(
            line=start_line,
            column=start_col,
            detail="کامنت چندخطی بوته‌زار با کلمه کلیدی 'clear' بسته نشده است.",
        )
# ==========================================

# ۳. اسکن و استخراج مقادیر واقعی رشته‌ها و اعداد (String & Numeric Literals) {#e67e22, 78}
# ==========================================
    # ۳.۱. اسکن رشته‌های طوطی و کاراکترهای دارکوب (_read_string) {#fa0, 55}
    def _read_string(self, quote_char: str, start_line: int, start_col: int) -> Token:
        """اسکن رشته‌های طوطی (Parrot) و کاراکترهای دارکوب (Woodpecker)."""
        chars: List[str] = []
        while not self._is_at_end():
            ch = self._peek(0)
            if ch == quote_char:
                # مصرف کوتیشن پایانی: بستن محدوده رشته متنی
                self._advance()
                value = "".join(chars)
                lexeme = f"{quote_char}{value}{quote_char}"
                if quote_char == "'":
                    # اعتبارسنجی طول دارکوب: الزام بر تک‌کاراکتری بودن Woodpecker
                    if len(value) != 1:
                        raise PoacherTrapError(
                            line=start_line,
                            column=start_col,
                            detail=f"نوع دارکوب (Woodpecker) باید دقیقاً شامل یک کاراکتر باشد، اما '{value}' دریافت شد.",
                        )
                    return Token(TokenType.CHAR_LIT, lexeme, value, start_line, start_col)
                return Token(TokenType.STRING_LIT, lexeme, value, start_line, start_col)

            if ch == "\n":
                # پیشگیری از رشته‌های چندخطی بدون اسکیپ: شکستن خط بدون بستن کوتیشن
                raise PoacherTrapError(
                    line=start_line,
                    column=start_col,
                    detail=f"رشته متنی طوطی (Parrot) قبل از پایان خط با {quote_char} بسته نشده است.",
                )

            if ch == "\\":
                # پردازش کاراکترهای اسکیپ: تبدیل کدهای فرار به نمادهای متناظر در رشته
                self._advance()
                if self._is_at_end():
                    break
                esc = self._advance()
                escape_map = {
                    "n": "\n",
                    "t": "\t",
                    "r": "\r",
                    '"': '"',
                    "'": "'",
                    "\\": "\\",
                    "0": "\0",
                }
                chars.append(escape_map.get(esc, esc))
            else:
                chars.append(self._advance())

        # خطای عدم بسته شدن رشته متنی تا پایان فایل
        raise PoacherTrapError(
            line=start_line,
            column=start_col,
            detail=f"رشته متنی تا پایان فایل با {quote_char} بسته نشده است.",
        )

    # ۳.۲. اسکن اعداد صحیح فیل و اعشاری مورچه (_read_number) {#95c, 19}
    def _read_number(self, first_digit: str, start_line: int, start_col: int) -> Token:
        """اسکن اعداد صحیح فیل (Elephant) و اعداد اعشاری مورچه (Ant)."""
        digits = [first_digit]
        is_float = False

        while not self._is_at_end() and ("0" <= self._peek(0) <= "9"):
            digits.append(self._advance())

        # تشخیص ممیز اعشاری با بررسی رقم بعد از نقطه
        if self._peek(0) == "." and ("0" <= self._peek(1) <= "9"):
            is_float = True
            digits.append(self._advance())
            while not self._is_at_end() and ("0" <= self._peek(0) <= "9"):
                digits.append(self._advance())

        lexeme = "".join(digits)
        if is_float:
            return Token(TokenType.FLOAT_LIT, lexeme, float(lexeme), start_line, start_col)
        return Token(TokenType.INT_LIT, lexeme, int(lexeme), start_line, start_col)
# ==========================================

# ۴. اسکنر جریان توکن‌ها و موتور استخراج توکن بعدی (getNextToken & tokenize) {#9b59b6, 110}
# ==========================================
    def getNextToken(self) -> Token:
        """
        اسکن و بازگرداندن توکن بعدی از روی جریان ورودی کد منبع.
        پالایش خودکار فضاهای خالی، تفاسیر دوزبانه و کدهای توضیحی استتار
        """
        while not self._is_at_end():
            ch = self._peek(0)

            # ۴.۱. عبور از فضاهای خالی و تفاسیر دوزبانه پرانتزی {#fa0, 13}
            # ۱. عبور از فضاهای خالی و نویسه‌های با عرض صفر
            if ch in (" ", "\t", "\r", "\n", "\u200c", "\ufeff"):
                self._advance()
                continue

            # ۲. عبور از تفاسیر دوزبانه پرانتزی نظیر (طلوع)
            if ch == "(" and self._looks_like_bilingual_gloss():
                self._skip_bilingual_gloss()
                continue

            start_line = self.line
            start_col = self.column

            # ۴.۲. پردازش شناسه‌ها، کلمات کلیدی و عبارات استتاری {#1abc9c, 25}
            if self._is_alpha(ch):
                chars = [self._advance()]
                while not self._is_at_end() and self._is_alnum(self._peek(0)):
                    chars.append(self._advance())
                word = "".join(chars)

                # مدیریت کامنت تک‌خطی استتار
                if word == "camouflage":
                    self._skip_single_line_comment()
                    continue

                # مدیریت کامنت چندخطی بوته‌زار
                if word == "bush":
                    self._skip_multi_line_comment(start_line, start_col)
                    continue

                # تطابق با کلمات کلیدی گرامر
                token_type = KEYWORDS.get(word, TokenType.IDENTIFIER)
                literal = None
                if token_type == TokenType.AWAKE:
                    literal = True
                elif token_type == TokenType.ASLEEP:
                    literal = False
                return Token(token_type, word, literal, start_line, start_col)

            # ۴.۳. پردازش اعداد، رشته‌ها و کاراکترهای لیترال {#e67e22, 10}
            # ۴. پردازش اعداد
            if "0" <= ch <= "9":
                first = self._advance()
                return self._read_number(first, start_line, start_col)

            # ۵. پردازش رشته‌ها و کاراکترها
            if ch in ('"', "'"):
                quote = self._advance()
                return self._read_string(quote, start_line, start_col)

            # ۴.۴. پردازش علائم نگارشی و تشخیص موجودات فضایی {#2ecc71, 38}
            # ۶. پردازش علائم نگارشی و عملگر تفریق یگانی
            if ch == "(":
                self._advance()
                return Token(TokenType.LPAREN, "(", None, start_line, start_col)
            if ch == ")":
                self._advance()
                return Token(TokenType.RPAREN, ")", None, start_line, start_col)
            if ch == "{":
                self._advance()
                return Token(TokenType.LBRACE, "{", None, start_line, start_col)
            if ch == "}":
                self._advance()
                return Token(TokenType.RBRACE, "}", None, start_line, start_col)
            if ch == "[":
                self._advance()
                return Token(TokenType.LBRACKET, "[", None, start_line, start_col)
            if ch == "]":
                self._advance()
                return Token(TokenType.RBRACKET, "]", None, start_line, start_col)
            if ch == ",":
                self._advance()
                return Token(TokenType.COMMA, ",", None, start_line, start_col)
            if ch == ":":
                self._advance()
                return Token(TokenType.COLON, ":", None, start_line, start_col)
            if ch == ".":
                self._advance()
                return Token(TokenType.DOT, ".", None, start_line, start_col)
            if ch == "-":
                self._advance()
                return Token(TokenType.GRAZE, "-", None, start_line, start_col)

            # ۷. تشخیص کاراکتر غیرمجاز: پرتاب خطای موجود فضایی (AlienCreatureError)
            bad_char = self._advance()
            raise AlienCreatureError(bad_char, start_line, start_col)

        return Token(TokenType.EOF, "", None, self.line, self.column)

    # ۴.۵. اسکن کل منبع و بازگرداندن توالی کامل توکن‌ها (tokenize) {#3498db, 9}
    def tokenize(self) -> List[Token]:
        """اسکن کل منبع و بازگرداندن توالی کامل توکن‌ها با پایان EOF."""
        tokens: List[Token] = []
        while True:
            tok = self.getNextToken()
            tokens.append(tok)
            if tok.type == TokenType.EOF:
                break
        return tokens
# ==========================================

"""
JungleScript (بیشه) - Phase 1: Lexical Analyzer / Scanner (تحلیل‌گر لغوی)
Implements character-by-character scanning, `getNextToken()`, `camouflage` single-line
comments, `bush ... clear` multi-line comments, and bilingual gloss skipping.
"""

from typing import List, Optional
from .errors import AlienCreatureError, PoacherTrapError
from .tokens import KEYWORDS, Token, TokenType


def _is_persian_char(ch: str) -> bool:
    """Checks if a character is in the Persian/Arabic Unicode block."""
    if not ch:
        return False
    code = ord(ch)
    return (0x0600 <= code <= 0x06FF) or (0xFB50 <= code <= 0xFDFF) or (0xFE70 <= code <= 0xFEFF)


class Lexer:
    """
    Phase 1: Lexical Analyzer (تحلیل‌گر لغوی) for JungleScript (بیشه).
    Provides both `getNextToken()` (streaming) and `tokenize()` (batch).
    """

    def __init__(self, source: str) -> None:
        self.source = source
        self.length = len(source)
        self.pos = 0
        self.line = 1
        self.column = 1
        self._eof_emitted = False

    def _peek(self, offset: int = 0) -> str:
        idx = self.pos + offset
        if 0 <= idx < self.length:
            return self.source[idx]
        return "\0"

    def _advance(self) -> str:
        ch = self._peek(0)
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return ch

    def _is_at_end(self) -> bool:
        return self.pos >= self.length

    def _is_alpha(self, ch: str) -> bool:
        return ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ch == "_"

    def _is_alnum(self, ch: str) -> bool:
        return self._is_alpha(ch) or ("0" <= ch <= "9")

    def _looks_like_bilingual_gloss(self) -> bool:
        """
        Checks if the current '(' starts an inline Persian translation gloss
        such as `(طلوع)` or `(تولد)` used in the bilingual documentation examples.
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
        """Skips a parenthesized Persian gloss `(...)`, handling nested parentheses."""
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
        raise PoacherTrapError(
            line=start_line,
            column=start_col,
            detail="پرانتز ترجمه/توضیح بسته نشده است ')'",
        )

    def _skip_single_line_comment(self) -> None:
        """Skips everything after `camouflage` until the end of the line."""
        while not self._is_at_end() and self._peek(0) != "\n":
            self._advance()

    def _skip_multi_line_comment(self, start_line: int, start_col: int) -> None:
        """Skips everything inside `bush ... clear` until standalone keyword `clear`."""
        while not self._is_at_end():
            if self._is_alpha(self._peek(0)):
                word_start = self.pos
                while not self._is_at_end() and self._is_alnum(self._peek(0)):
                    self._advance()
                word = self.source[word_start : self.pos]
                if word == "clear":
                    # If followed by a bilingual gloss like `clear (پاکسازی)`, skip that too
                    while not self._is_at_end() and self._peek(0) in (" ", "\t", "\u200c"):
                        self._advance()
                    if self._looks_like_bilingual_gloss():
                        self._skip_bilingual_gloss()
                    return
            else:
                self._advance()

        raise PoacherTrapError(
            line=start_line,
            column=start_col,
            detail="بلوک کامنت چندخطی 'bush' شروع شده اما با 'clear' بسته نشده است.",
        )

    def _read_string(self, quote_char: str, start_line: int, start_col: int) -> Token:
        """Reads a double-quoted Parrot string literal or single-quoted Woodpecker char."""
        chars: List[str] = []
        while not self._is_at_end():
            ch = self._peek(0)
            if ch == quote_char:
                self._advance()  # consume closing quote
                value = "".join(chars)
                lexeme = f"{quote_char}{value}{quote_char}"
                if quote_char == "'":
                    if len(value) != 1:
                        raise PoacherTrapError(
                            line=start_line,
                            column=start_col,
                            detail=f"نوع دارکوب (Woodpecker) باید دقیقاً شامل یک کاراکتر باشد، اما '{value}' دریافت شد.",
                        )
                    return Token(TokenType.CHAR_LIT, lexeme, value, start_line, start_col)
                return Token(TokenType.STRING_LIT, lexeme, value, start_line, start_col)

            if ch == "\n":
                raise PoacherTrapError(
                    line=start_line,
                    column=start_col,
                    detail=f"رشته متنی طوطی (Parrot) قبل از پایان خط با {quote_char} بسته نشده است.",
                )

            if ch == "\\":
                self._advance()  # consume backslash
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

        raise PoacherTrapError(
            line=start_line,
            column=start_col,
            detail=f"رشته متنی تا پایان فایل با {quote_char} بسته نشده است.",
        )

    def _read_number(self, first_digit: str, start_line: int, start_col: int) -> Token:
        """Reads an integer (Elephant) or floating-point (Ant) literal."""
        digits = [first_digit]
        is_float = False

        while not self._is_at_end() and ("0" <= self._peek(0) <= "9"):
            digits.append(self._advance())

        if self._peek(0) == "." and ("0" <= self._peek(1) <= "9"):
            is_float = True
            digits.append(self._advance())  # consume '.'
            while not self._is_at_end() and ("0" <= self._peek(0) <= "9"):
                digits.append(self._advance())

        lexeme = "".join(digits)
        if is_float:
            return Token(TokenType.FLOAT_LIT, lexeme, float(lexeme), start_line, start_col)
        return Token(TokenType.INT_LIT, lexeme, int(lexeme), start_line, start_col)

    def getNextToken(self) -> Token:
        """
        Scans and returns the next Token from the source code.
        Automatically strips whitespace, `camouflage` comments, `bush...clear` comments,
        and inline bilingual documentation glosses.
        """
        while not self._is_at_end():
            ch = self._peek(0)

            # 1. Skip whitespace and zero-width characters
            if ch in (" ", "\t", "\r", "\n", "\u200c", "\ufeff"):
                self._advance()
                continue

            # 2. Skip inline bilingual Persian translation glosses like `(طلوع)`
            if ch == "(" and self._looks_like_bilingual_gloss():
                self._skip_bilingual_gloss()
                continue

            start_line = self.line
            start_col = self.column

            # 3. Identifiers, Keywords, or Comment Keywords (`camouflage`, `bush`)
            if self._is_alpha(ch):
                chars = [self._advance()]
                while not self._is_at_end() and self._is_alnum(self._peek(0)):
                    chars.append(self._advance())
                word = "".join(chars)

                # Check for single-line comment `camouflage`
                if word == "camouflage":
                    self._skip_single_line_comment()
                    continue

                # Check for multi-line comment `bush ... clear`
                if word == "bush":
                    self._skip_multi_line_comment(start_line, start_col)
                    continue

                # Check if keyword
                token_type = KEYWORDS.get(word, TokenType.IDENTIFIER)
                literal = None
                if token_type == TokenType.AWAKE:
                    literal = True
                elif token_type == TokenType.ASLEEP:
                    literal = False
                return Token(token_type, word, literal, start_line, start_col)

            # 4. Numbers (INT_LIT / FLOAT_LIT)
            if "0" <= ch <= "9":
                first = self._advance()
                return self._read_number(first, start_line, start_col)

            # 5. Strings & Characters
            if ch in ('"', "'"):
                quote = self._advance()
                return self._read_string(quote, start_line, start_col)

            # 6. Punctuation & Unary minus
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

            # 7. Unrecognized character -> AlienCreatureError!
            bad_char = self._advance()
            raise AlienCreatureError(bad_char, start_line, start_col)

        return Token(TokenType.EOF, "", None, self.line, self.column)

    def tokenize(self) -> List[Token]:
        """Scans the entire source and returns a list of tokens ending with EOF."""
        tokens: List[Token] = []
        while True:
            tok = self.getNextToken()
            tokens.append(tok)
            if tok.type == TokenType.EOF:
                break
        return tokens

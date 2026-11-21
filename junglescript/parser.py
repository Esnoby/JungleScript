# ۰. معرفی ماژول، بارگذاری گره‌ها و توابع ناوبری و مصرف توکن‌ها (Parser Setup & Navigation) {#2ecc71, 109}
# ==========================================
"""
JungleScript (بیشه) - Phase 2: Syntax Analyzer (Recursive Descent Parser)
Maps the extended BNF grammar of JungleScript directly to recursive descent methods
and constructs the Abstract Syntax Tree (AST).
"""

# تعاریف نوع‌های ایستا برای لیست‌ها، گزینه‌های تهی و تاپل‌ها
from typing import List, Optional, Tuple

# گره‌های مختلف درخت نحو انتزاعی فاز ۲ جهت نمونه‌سازی در متدهای پارسر
from .ast_nodes import (
    AmbushClause,
    ArrayLiteralNode,
    AssignmentNode,
    BinaryOpNode,
    CallExprNode,
    CrossroadsNode,
    ExprNode,
    ExprStmtNode,
    ExtinctNode,
    FuncDeclNode,
    IdentifierNode,
    IfNode,
    IndexAccessNode,
    IOStmtNode,
    LeapNode,
    LiteralNode,
    MapLiteralNode,
    MemberAccessNode,
    MigrateNode,
    ProgramNode,
    ReturnNode,
    SafariImportNode,
    SniffExprNode,
    StmtNode,
    TerritoryBlockNode,
    TrapNode,
    UnaryOpNode,
    VarDeclNode,
    VentureNode,
    WeatherPragmaNode,
    WhileNode,
)
# خطای گیر افتادن در تله شکارچی برای انحراف از قواعد گرامری زبان بیشه
from .errors import PoacherTrapError
# تعاریف توکن‌ها و واژگان زبان بیشه
from .tokens import TYPE_TOKEN_TYPES, Token, TokenType


class Parser:
    """
    تحلیل‌گر نحوی فاز ۲ به روش کاهش فرودی بازگشتی (Recursive Descent) برای بیشه.
    ترسیم قواعد زبان بر متدهای مجزا و تبدیل توکن‌های خطی به ساختار درختی AST
    """

    # ۰.۱. سازنده پارسر و متدهای پایش توکن‌ها بدون پیشروی {#fa0, 26}
    def __init__(self, tokens: List[Token], require_sunrise: bool = False) -> None:
        self.tokens = tokens
        self.current = 0
        self.require_sunrise = require_sunrise

    def _peek(self, offset: int = 0) -> Token:
        # نگاه به توکن بدون پیشروی: بازگرداندن توکن EOF در صورت خروج از محدوده
        idx = self.current + offset
        if 0 <= idx < len(self.tokens):
            return self.tokens[idx]
        return self.tokens[-1]

    def _previous(self) -> Token:
        # دریافت آخرین توکن مصرف‌شده
        return self.tokens[self.current - 1]

    def _is_at_end(self) -> bool:
        # بررسی رسیدن به نشانه پایان فایل (EOF)
        return self._peek().type == TokenType.EOF

    def _check(self, *types: TokenType) -> bool:
        # سنجش نوع توکن فعلی بدون مصرف آن
        if self._is_at_end():
            return False
        return self._peek().type in types

    # ۰.۲. متدهای تطبیق و پیشروی در توکن‌ها (_match و _advance) {#95c, 13}
    def _match(self, *types: TokenType) -> bool:
        # تطبیق و مصرف توکن در صورت همخوانی با یکی از نوع‌های مجاز
        if self._check(*types):
            self._advance()
            return True
        return False

    def _advance(self) -> Token:
        # گامی به جلو در توکن‌ها و بازگرداندن توکن ردشده
        if not self._is_at_end():
            self.current += 1
        return self._previous()

    # ۰.۳. متد مصرف اجباری توکن همراه با پرتاب خطای تله شکارچی (_consume) {#1abc9c, 10}
    def _consume(self, token_type: TokenType, error_detail: str) -> Token:
        """مصرف اجباری توکن معین و پرتاب PoacherTrapError در صورت عدم تطابق."""
        if self._check(token_type):
            return self._advance()
        tok = self._peek()
        raise PoacherTrapError(
            line=tok.line,
            column=tok.column,
            detail=f"{error_detail} (توکن دریافتی: '{tok.lexeme or 'EOF'}')",
        )
# ==========================================

# ۱. گرامر سطح بالای برنامه و چرخه طلوع و غروب خورشید (Program Lifecycle Rules) {#3498db, 83}
# ==========================================
    def parse(self) -> ProgramNode:
        return self.parseProgram()

    def parseProgram(self) -> ProgramNode:
        """
        قاعده کلان کل برنامه از طلوع تا غروب خورشید:
        <Program> ::= (<WeatherPragma> | <SafariImport>)* "Sunrise" <StatementList> "Sunset"
        """
        # ۱.۱. پارس پراگماهای آب‌وهوا و مناطق سافاری قبل از طلوع {#fa0, 15}
        weather_mode = "Sunny"
        imports: List[SafariImportNode] = []
        statements: List[StmtNode] = []

        # پذیرش پراگماهای آب‌وهوا و واردسازی سافاری قبل از آغاز طلوع خورشید
        while self._check(TokenType.WEATHER, TokenType.SAFARI, TokenType.EXPLORE):
            if self._check(TokenType.WEATHER):
                pragma = self.parseWeatherPragma()
                weather_mode = pragma.mode
                statements.append(pragma)
            else:
                imp = self.parseSafariImport()
                imports.append(imp)
                statements.append(imp)

        # ۱.۲. بررسی و مصرف کلمه کلیدی آغازین طلوع خورشید (Sunrise) {#95c, 14}
        has_sunrise = False
        has_sunset = False

        if self._match(TokenType.SUNRISE):
            has_sunrise = True
        elif self.require_sunrise:
            # الزام به طلوع خورشید در صورت فعال بودن پرچم ساختار سخت‌گیرانه
            tok = self._peek()
            raise PoacherTrapError(
                line=tok.line,
                column=tok.column,
                detail="برنامه در بیشه باید با دستور 'Sunrise' (طلوع خورشید) آغاز شود.",
            )

        # ۱.۳. پارس توالی دستورات تا مشاهده کلمه کلیدی Sunset {#1abc9c, 9}
        # پارس و پیمایش دستورات تا مشاهده کلمه کلیدی Sunset یا رسیدن به انتهای فایل
        while not self._is_at_end() and not self._check(TokenType.SUNSET):
            stmt = self.parseStatement()
            if isinstance(stmt, WeatherPragmaNode):
                weather_mode = stmt.mode
            elif isinstance(stmt, SafariImportNode):
                imports.append(stmt)
            statements.append(stmt)

        # ۱.۴. مصرف غروب خورشید، بررسی عدم حضور کدهای سرگردان و ساخت گره ریشه {#e67e22, 31}
        if has_sunrise:
            self._consume(
                TokenType.SUNSET,
                "برنامه با 'Sunrise' آغاز شده اما در پایان منتظر دستور 'Sunset' (غروب خورشید) بودیم.",
            )
            has_sunset = True
        elif self._match(TokenType.SUNSET):
            raise PoacherTrapError(
                line=self._previous().line,
                column=self._previous().column,
                detail="دستور 'Sunset' بدون شروع با 'Sunrise' مشاهده شد.",
            )

        # اعتبارسنجی عدم وجود دستورات سرگردان پس از غروب خورشید
        if not self._is_at_end():
            tok = self._peek()
            raise PoacherTrapError(
                line=tok.line,
                column=tok.column,
                detail=f"دستور غیرمجاز '{tok.lexeme}' پس از غروب خورشید (Sunset) یافت شد.",
            )

        return ProgramNode(
            line=1,
            column=1,
            weather_mode=weather_mode,
            imports=imports,
            statements=statements,
            has_sunrise=has_sunrise,
            has_sunset=has_sunset,
        )
# ==========================================

# ۲. تحلیل نحوی دستورات پایه، اقلیم، سافاری و اعلانات متغیرها (Basic Declarations & IO) {#9b59b6, 203}
# ==========================================
    # ۲.۱. تفکیک و هدایت انواع دستورات (parseStatement) {#fa0, 47}
    def parseStatementList(self, *stop_tokens: TokenType) -> List[StmtNode]:
        """پارس توالی از دستورات تا رسیدن به یکی از نشانگرهای توقف یا پایان فایل."""
        stmts: List[StmtNode] = []
        while not self._is_at_end() and not self._check(*stop_tokens):
            stmts.append(self.parseStatement())
        return stmts

    def parseStatement(self) -> StmtNode:
        """تشخیص و هدایت شاخه گرامری مناسب بر اساس توکن آغازین دستور."""
        tok = self._peek()

        if self._check(TokenType.WEATHER):
            return self.parseWeatherPragma()
        if self._check(TokenType.SAFARI, TokenType.EXPLORE):
            return self.parseSafariImport()
        if self._check(TokenType.BIRTH, TokenType.MIGRATORY):
            return self.parseVarDecl()
        if self._check(TokenType.EXTINCT):
            return self.parseExtinctStmt()
        if self._check(TokenType.CHIRP, TokenType.ROAR, TokenType.SNIFF, TokenType.LISTEN):
            return self.parseIOStmt()
        if self._check(TokenType.HUNT):
            return self.parseIfStmt()
        if self._check(TokenType.CROSSROADS):
            return self.parseCrossroadsStmt()
        if self._check(TokenType.CHASE):
            return self.parseWhileStmt()
        if self._check(TokenType.MIGRATE):
            return self.parseMigrateStmt()
        if self._check(TokenType.TRAP):
            t = self._advance()
            return TrapNode(line=t.line, column=t.column)
        if self._check(TokenType.LEAP):
            t = self._advance()
            return LeapNode(line=t.line, column=t.column)
        if self._check(TokenType.PACK):
            return self.parseFuncDecl()
        if self._check(TokenType.FETCH):
            return self.parseReturnStmt()
        if self._check(TokenType.VENTURE):
            return self.parseExceptionStmt()
        if self._check(TokenType.LBRACE):
            return self.parseTerritoryBlock()

        # هدایت به پارس انتساب یا دستورات بیانی
        return self.parseAssignmentOrExprStmt()

    # ۲.۲. پارس تنظیمات اقلیمی، واردسازی سافاری و اعتبارسنجی نوع گونه {#1abc9c, 33}
    def parseWeatherPragma(self) -> WeatherPragmaNode:
        """پارس دستور تنظیم آب‌وهوا: Weather (Sunny | Foggy | Stormy)."""
        w_tok = self._consume(TokenType.WEATHER, "منتظر کلیدواژه 'Weather' بودیم.")
        if self._match(TokenType.SUNNY, TokenType.FOGGY, TokenType.STORMY):
            mode_tok = self._previous()
            return WeatherPragmaNode(mode=mode_tok.lexeme, line=w_tok.line, column=w_tok.column)
        tok = self._peek()
        raise PoacherTrapError(
            line=tok.line,
            column=tok.column,
            detail="وضعیت آب‌وهوا باید یکی از 'Sunny'، 'Foggy' یا 'Stormy' باشد.",
        )

    def parseSafariImport(self) -> SafariImportNode:
        """پارس دستور ورود به منطقه سافاری: (safari | explore) IDENTIFIER."""
        s_tok = self._advance()
        zone_tok = self._consume(
            TokenType.IDENTIFIER,
            "پس از دستور 'safari'/'explore' نام منطقه زیستی (مانند RiverZone، SkyZone، DeepCave) الزامی است.",
        )
        return SafariImportNode(zone_name=zone_tok.lexeme, line=s_tok.line, column=s_tok.column)

    def parseType(self) -> str:
        """استخراج نام یکی از گونه‌های رسمی زبان بیشه."""
        if self._check(*TYPE_TOKEN_TYPES):
            return self._advance().lexeme
        tok = self._peek()
        raise PoacherTrapError(
            line=tok.line,
            column=tok.column,
            detail=f"منتظر نام یک گونه زیستی معتبر (مانند Elephant، Ant، Parrot، ...) بودیم، اما '{tok.lexeme}' یافت شد.",
        )

    # ۲.۳. پارس تولد گونه، انتساب یا انقراض دستی (VarDecl & Assignment) {#e67e22, 70}
    def parseVarDecl(self) -> VarDeclNode:
        """پارس تعریف متغیر: ('Migratory')? 'birth' ('Migratory')? Type (Type)? IDENTIFIER ('feed' Expr)?."""
        start_tok = self._peek()
        is_migratory = False

        if self._match(TokenType.MIGRATORY):
            is_migratory = True

        self._consume(TokenType.BIRTH, "منتظر کلیدواژه 'birth' برای تولد متغیر بودیم.")

        if self._match(TokenType.MIGRATORY):
            is_migratory = True

        var_type = self.parseType()
        is_constant = var_type == "Bear"
        underlying_type: Optional[str] = None

        # پشتیبانی از نوع زیرین صریح برای خرس: مانند birth Bear Elephant maxLimit
        if is_constant and self._check(*TYPE_TOKEN_TYPES):
            underlying_type = self.parseType()

        ident_tok = self._consume(
            TokenType.IDENTIFIER,
            f"پس از تعیین گونه '{var_type}'، منتظر نام شناسه (Identifier) متغیر بودیم.",
        )

        initializer: Optional[ExprNode] = None
        if self._match(TokenType.FEED):
            initializer = self.parseExpression()

        return VarDeclNode(
            line=start_tok.line,
            column=start_tok.column,
            var_type=var_type,
            underlying_type=underlying_type,
            name=ident_tok.lexeme,
            initializer=initializer,
            is_migratory=is_migratory,
            is_constant=is_constant,
        )

    def parseExtinctStmt(self) -> ExtinctNode:
        """پارس دستور انقراض دستی: extinct IDENTIFIER."""
        tok = self._consume(TokenType.EXTINCT, "منتظر کلیدواژه 'extinct' بودیم.")
        ident = self._consume(
            TokenType.IDENTIFIER,
            "پس از کلیدواژه 'extinct' نام موجودی که باید منقرض شود الزامی است.",
        )
        return ExtinctNode(name=ident.lexeme, line=tok.line, column=tok.column)

    def parseAssignmentOrExprStmt(self) -> StmtNode:
        """تشخیص تمایز میان تغذیه مجدد (feed) و عبارت ساده اجرایی."""
        expr = self.parseExpression()
        if self._match(TokenType.FEED):
            feed_tok = self._previous()
            if not isinstance(expr, (IdentifierNode, IndexAccessNode, MemberAccessNode)):
                raise PoacherTrapError(
                    line=feed_tok.line,
                    column=feed_tok.column,
                    detail="سمت چپ دستور تغذیه ('feed') باید یک شناسه متغیر یا خانه کندو باشد.",
                )
            value = self.parseExpression()
            return AssignmentNode(
                line=expr.line,
                column=expr.column,
                target=expr,
                value=value,
            )
        return ExprStmtNode(line=expr.line, column=expr.column, expr=expr)

    # ۲.۴. پارس دستورات تعاملی صوتی و بلوک‌های قلمرو محلی (IO & Territory) {#2ecc71, 47}
    def parseIOStmt(self) -> IOStmtNode:
        """پارس دستورات صوتی خروجی chirp/roar یا ورودی sniff/listen."""
        io_tok = self._advance()
        kind = io_tok.lexeme
        self._consume(TokenType.LPAREN, f"پس از دستور '{kind}' منتظر '(' بودیم.")

        if kind in ("sniff", "listen"):
            ident_tok = self._consume(
                TokenType.IDENTIFIER,
                f"در دستور ورودی '{kind}' منتظر نام متغیر مقصد بودیم.",
            )
            self._consume(TokenType.RPAREN, f"منتظر بستن پرانتز ')' در دستور '{kind}' بودیم.")
            return IOStmtNode(
                line=io_tok.line,
                column=io_tok.column,
                kind=kind,
                expressions=[],
                target_ident=ident_tok.lexeme,
            )

        exprs: List[ExprNode] = []
        if not self._check(TokenType.RPAREN):
            exprs.append(self.parseExpression())
            while self._match(TokenType.COMMA):
                exprs.append(self.parseExpression())

        self._consume(TokenType.RPAREN, f"منتظر بستن پرانتز ')' پس از دستور '{kind}' بودیم.")
        return IOStmtNode(
            line=io_tok.line,
            column=io_tok.column,
            kind=kind,
            expressions=exprs,
        )

    def parseTerritoryBlock(self) -> TerritoryBlockNode:
        """پارس بلوک محلی مستقل قلمرو: { ... }."""
        lbrace = self._consume(TokenType.LBRACE, "منتظر ورود به قلمرو '{' بودیم.")
        stmts = self.parseStatementList(TokenType.RBRACE)
        self._consume(TokenType.RBRACE, "منتظر خروج از غار/قلمرو '}' بودیم.")
        return TerritoryBlockNode(line=lbrace.line, column=lbrace.column, statements=stmts)

    def _parseBracedStatements(self, context_msg: str) -> List[StmtNode]:
        """کمکی برای مصرف دستورات درون دو آکولاد { ... } همراه با پیام متنی خطا."""
        self._consume(TokenType.LBRACE, f"منتظر شروع بلوک '{{' در {context_msg} بودیم.")
        stmts = self.parseStatementList(TokenType.RBRACE)
        self._consume(TokenType.RBRACE, "منتظر خروج از غار '}' بودیم.")
        return stmts
# ==========================================

# ۳. تحلیل نحوی ساختارهای شرطی، چهارراه‌ها، حلقه‌ها و توابع گله‌ای (Control Flow & Functions) {#e67e22, 205}
# ==========================================
    # ۳.۱. پارس ساختار تصمیم‌گیری شکار و چهارراه‌ها (hunt & crossroads) {#fa0, 64}
    def parseIfStmt(self) -> IfNode:
        """پارس ساختار تصمیم‌گیری شکار: hunt (cond) { ... } (stalk)* (flee)?"""
        hunt_tok = self._consume(TokenType.HUNT, "منتظر کلیدواژه 'hunt' بودیم.")
        self._consume(TokenType.LPAREN, "پس از 'hunt' منتظر '(' برای نوشتن شرط شکار بودیم.")
        condition = self.parseExpression()
        self._consume(TokenType.RPAREN, "منتظر بستن پرانتز شرط ')' در دستور 'hunt' بودیم.")
        then_branch = self._parseBracedStatements("دستور شرطی 'hunt'")

        stalk_branches: List[Tuple[ExprNode, List[StmtNode]]] = []
        while self._match(TokenType.STALK):
            self._consume(TokenType.LPAREN, "پس از 'stalk' منتظر '(' برای شرط کمین بودیم.")
            stalk_cond = self.parseExpression()
            self._consume(TokenType.RPAREN, "منتظر بستن پرانتز شرط ')' در دستور 'stalk' بودیم.")
            stalk_body = self._parseBracedStatements("دستور 'stalk'")
            stalk_branches.append((stalk_cond, stalk_body))

        flee_branch: Optional[List[StmtNode]] = None
        if self._match(TokenType.FLEE):
            flee_branch = self._parseBracedStatements("دستور 'flee'")

        return IfNode(
            line=hunt_tok.line,
            column=hunt_tok.column,
            condition=condition,
            then_branch=then_branch,
            stalk_branches=stalk_branches,
            flee_branch=flee_branch,
        )

    def parseCrossroadsStmt(self) -> CrossroadsNode:
        """پارس چهارراه انشعابی: crossroads (expr) { (trail val { ... })* (wilderness { ... })? }."""
        cr_tok = self._consume(TokenType.CROSSROADS, "منتظر کلیدواژه 'crossroads' بودیم.")
        self._consume(TokenType.LPAREN, "پس از 'crossroads' منتظر '(' بودیم.")
        expr = self.parseExpression()
        self._consume(TokenType.RPAREN, "منتظر ')' پس از عبارت 'crossroads' بودیم.")
        self._consume(TokenType.LBRACE, "منتظر '{' برای شروع چهارراه 'crossroads' بودیم.")

        trails: List[Tuple[ExprNode, List[StmtNode]]] = []
        wilderness_branch: Optional[List[StmtNode]] = None

        while not self._is_at_end() and not self._check(TokenType.RBRACE):
            if self._match(TokenType.TRAIL):
                trail_val = self.parseExpression()
                trail_body = self._parseBracedStatements("مسیر 'trail'")
                trails.append((trail_val, trail_body))
            elif self._match(TokenType.WILDERNESS):
                wilderness_branch = self._parseBracedStatements("بخش 'wilderness'")
            else:
                tok = self._peek()
                raise PoacherTrapError(
                    line=tok.line,
                    column=tok.column,
                    detail=f"درون چهارراه (crossroads) فقط مسیرهای 'trail' یا 'wilderness' مجاز هستند، اما '{tok.lexeme}' دیده شد.",
                )

        self._consume(TokenType.RBRACE, "منتظر خروج از چهارراه '}' بودیم.")
        return CrossroadsNode(
            line=cr_tok.line,
            column=cr_tok.column,
            expr=expr,
            trails=trails,
            wilderness_branch=wilderness_branch,
        )

    # ۳.۲. پارس حلقه‌های تعقیب شرطی و مهاجرت شمارشی (chase & migrate) {#95c, 41}
    def parseWhileStmt(self) -> WhileNode:
        """پارس حلقه تعقیب شرطی: chase (condition) { ... }."""
        chase_tok = self._consume(TokenType.CHASE, "منتظر کلیدواژه 'chase' بودیم.")
        self._consume(TokenType.LPAREN, "پس از 'chase' منتظر '(' برای شرط تعقیب بودیم.")
        condition = self.parseExpression()
        self._consume(TokenType.RPAREN, "منتظر بستن پرانتز ')' در حلقه 'chase' بودیم.")
        body = self._parseBracedStatements("حلقه 'chase'")
        return WhileNode(
            line=chase_tok.line,
            column=chase_tok.column,
            condition=condition,
            body=body,
        )

    def parseMigrateStmt(self) -> MigrateNode:
        """پارس حلقه شمارشی مهاجرت: migrate iter from start to end (step s)? { ... }."""
        mig_tok = self._consume(TokenType.MIGRATE, "منتظر کلیدواژه 'migrate' بودیم.")
        iter_tok = self._consume(
            TokenType.IDENTIFIER,
            "پس از 'migrate' منتظر نام متغیر شمارنده مهاجرت بودیم.",
        )
        self._consume(TokenType.FROM, "در حلقه 'migrate' منتظر کلیدواژه 'from' (مبدا) بودیم.")
        start_expr = self.parseExpression()
        self._consume(TokenType.TO, "در حلقه 'migrate' منتظر کلیدواژه 'to' (مقصد) بودیم.")
        end_expr = self.parseExpression()

        step_expr: Optional[ExprNode] = None
        if self._match(TokenType.STEP):
            step_expr = self.parseExpression()

        body = self._parseBracedStatements("حلقه مهاجرت 'migrate'")
        return MigrateNode(
            line=mig_tok.line,
            column=mig_tok.column,
            iterator_name=iter_tok.lexeme,
            start_expr=start_expr,
            end_expr=end_expr,
            step_expr=step_expr,
            body=body,
        )

    # ۳.۳. پارس توابع گله‌ای و بازگردانی صید (pack & fetch) {#1abc9c, 46}
    def parseFuncDecl(self) -> FuncDeclNode:
        """پارس تعریف رفتار گله‌ای: pack ReturnType name (scent Type p1, ...) { ... }."""
        pack_tok = self._consume(TokenType.PACK, "منتظر کلیدواژه 'pack' برای تعریف گله/تابع بودیم.")
        return_type = self.parseType()
        func_name_tok = self._consume(
            TokenType.IDENTIFIER,
            "پس از نوع بازگشتی تابع، منتظر نام گله (Identifier) بودیم.",
        )
        self._consume(TokenType.LPAREN, f"پس از نام تابع '{func_name_tok.lexeme}' منتظر '(' بودیم.")

        params: List[Tuple[str, str]] = []
        if not self._check(TokenType.RPAREN):
            while True:
                self._consume(
                    TokenType.SCENT,
                    "پارامترهای ورودی گله باید با کلیدواژه 'scent' (رایحه) مشخص شوند.",
                )
                p_type = self.parseType()
                p_name = self._consume(
                    TokenType.IDENTIFIER,
                    f"پس از نوع پارامتر '{p_type}' منتظر نام پارامتر بودیم.",
                )
                params.append((p_type, p_name.lexeme))
                if not self._match(TokenType.COMMA):
                    break

        self._consume(TokenType.RPAREN, "منتظر بستن پرانتز پارامترهای تابع ')' بودیم.")
        body = self._parseBracedStatements(f"تابع '{func_name_tok.lexeme}'")

        return FuncDeclNode(
            line=pack_tok.line,
            column=pack_tok.column,
            return_type=return_type,
            name=func_name_tok.lexeme,
            params=params,
            body=body,
        )

    def parseReturnStmt(self) -> ReturnNode:
        """پارس بازگرداندن صید: fetch (expr)?."""
        fetch_tok = self._consume(TokenType.FETCH, "منتظر کلیدواژه 'fetch' بودیم.")
        if self._check(TokenType.RBRACE, TokenType.SUNSET):
            return ReturnNode(line=fetch_tok.line, column=fetch_tok.column, value=None)
        val = self.parseExpression()
        return ReturnNode(line=fetch_tok.line, column=fetch_tok.column, value=val)

    # ۳.۴. پارس ماجراجویی پرخطر، کمینگاه‌ها و پناهگاه (venture, ambush, shelter) {#2ecc71, 48}
    def parseExceptionStmt(self) -> VentureNode:
        """پارس ساختار ماجراجویی پرخطر: venture { ... } (ambush { ... })+ (shelter { ... })?."""
        ven_tok = self._consume(TokenType.VENTURE, "منتظر کلیدواژه 'venture' بودیم.")
        try_block = self._parseBracedStatements("بلوک 'venture'")

        ambush_clauses: List[AmbushClause] = []
        while self._match(TokenType.AMBUSH):
            amb_tok = self._previous()
            err_type: Optional[str] = None
            bind_name: Optional[str] = None
            if self._match(TokenType.LPAREN):
                if not self._check(TokenType.RPAREN):
                    err_tok = self._consume(
                        TokenType.IDENTIFIER,
                        "در بخش 'ambush' منتظر نام خطا (مانند BlackholeError یا CliffFallError) بودیم.",
                    )
                    err_type = err_tok.lexeme
                    if self._check(TokenType.IDENTIFIER):
                        bind_name = self._advance().lexeme
                self._consume(TokenType.RPAREN, "منتظر بستن پرانتز ')' پس از نام خطا در 'ambush' بودیم.")
            amb_body = self._parseBracedStatements("بلوک 'ambush'")
            ambush_clauses.append(
                AmbushClause(
                    error_type=err_type,
                    binding_name=bind_name,
                    body=amb_body,
                    line=amb_tok.line,
                )
            )

        shelter_block: Optional[List[StmtNode]] = None
        if self._match(TokenType.SHELTER):
            shelter_block = self._parseBracedStatements("بلوک 'shelter'")

        if not ambush_clauses and shelter_block is None:
            raise PoacherTrapError(
                line=ven_tok.line,
                column=ven_tok.column,
                detail="بلوک 'venture' باید حداقل دارای یک بخش 'ambush' (کمین) یا 'shelter' (پناهگاه) باشد.",
            )

        return VentureNode(
            line=ven_tok.line,
            column=ven_tok.column,
            try_block=try_block,
            ambush_clauses=ambush_clauses,
            shelter_block=shelter_block,
        )
# ==========================================

# ۴. سلسله‌مراتب اولویت عبارات، عملگرها و فراخوانی‌ها (Expression Precedence & Primaries) {#1abc9c, 265}
# ==========================================
    # ۴.۱. سطوح اولویت عبارات منطقی، مقایسه‌ای و برابری {#fa0, 68}
    def parseExpression(self) -> ExprNode:
        return self.parseLogicOr()

    def parseLogicOr(self) -> ExprNode:
        """سطح اولویت منطقی: eitherPath (||)."""
        expr = self.parseLogicAnd()
        while self._match(TokenType.EITHER_PATH):
            op_tok = self._previous()
            right = self.parseLogicAnd()
            expr = BinaryOpNode(
                line=op_tok.line,
                column=op_tok.column,
                left=expr,
                operator=op_tok.lexeme,
                right=right,
            )
        return expr

    def parseLogicAnd(self) -> ExprNode:
        """سطح اولویت منطقی: packWith (&&)."""
        expr = self.parseEquality()
        while self._match(TokenType.PACK_WITH):
            op_tok = self._previous()
            right = self.parseEquality()
            expr = BinaryOpNode(
                line=op_tok.line,
                column=op_tok.column,
                left=expr,
                operator=op_tok.lexeme,
                right=right,
            )
        return expr

    def parseEquality(self) -> ExprNode:
        """سطح اولویت برابری: twins (==) و strangers (!=)."""
        expr = self.parseRelational()
        while self._match(TokenType.TWINS, TokenType.STRANGERS):
            op_tok = self._previous()
            right = self.parseRelational()
            expr = BinaryOpNode(
                line=op_tok.line,
                column=op_tok.column,
                left=expr,
                operator=op_tok.lexeme,
                right=right,
            )
        return expr

    def parseRelational(self) -> ExprNode:
        """سطح اولویت مقایسه‌ای: alpha (>)، prey (<)، alphaOrTwin (>=) و preyOrTwin (<=)."""
        expr = self.parseAdditive()
        while self._match(
            TokenType.ALPHA,
            TokenType.PREY,
            TokenType.ALPHA_OR_TWIN,
            TokenType.PREY_OR_TWIN,
        ):
            op_tok = self._previous()
            right = self.parseAdditive()
            expr = BinaryOpNode(
                line=op_tok.line,
                column=op_tok.column,
                left=expr,
                operator=op_tok.lexeme,
                right=right,
            )
        return expr

    # ۴.۲. سطوح اولویت عملگرهای حسابی، ضرب، تقسیم و توان {#95c, 45}
    def parseAdditive(self) -> ExprNode:
        """سطح اولویت جمع و تفریق: breed (+) و graze (-)."""
        expr = self.parseMultiplicative()
        while self._match(TokenType.BREED, TokenType.GRAZE):
            op_tok = self._previous()
            right = self.parseMultiplicative()
            expr = BinaryOpNode(
                line=op_tok.line,
                column=op_tok.column,
                left=expr,
                operator="graze" if op_tok.lexeme == "-" else op_tok.lexeme,
                right=right,
            )
        return expr

    def parseMultiplicative(self) -> ExprNode:
        """سطح اولویت ضرب و تقسیم: swarm (*)، share (/) و leftover (%)."""
        expr = self.parsePower()
        while self._match(TokenType.SWARM_OP, TokenType.SHARE, TokenType.LEFTOVER):
            op_tok = self._previous()
            right = self.parsePower()
            expr = BinaryOpNode(
                line=op_tok.line,
                column=op_tok.column,
                left=expr,
                operator=op_tok.lexeme,
                right=right,
            )
        return expr

    def parsePower(self) -> ExprNode:
        """سطح اولویت توان: evolve (^)."""
        expr = self.parseUnary()
        while self._match(TokenType.EVOLVE):
            op_tok = self._previous()
            right = self.parseUnary()
            expr = BinaryOpNode(
                line=op_tok.line,
                column=op_tok.column,
                left=expr,
                operator=op_tok.lexeme,
                right=right,
            )
        return expr

    # ۴.۳. عملگرهای یگانی و پسوندی فراخوانی، اندیس و دات {#e67e22, 61}
    def parseUnary(self) -> ExprNode:
        """عملگرهای یگانی: invert (!)، absorb و منفی/graze (-)."""
        if self._match(TokenType.INVERT, TokenType.ABSORB, TokenType.GRAZE):
            op_tok = self._previous()
            op_name = "graze" if op_tok.lexeme == "-" else op_tok.lexeme
            operand = self.parseUnary()
            return UnaryOpNode(
                line=op_tok.line,
                column=op_tok.column,
                operator=op_name,
                operand=operand,
            )
        return self.parsePostfix()

    def parsePostfix(self) -> ExprNode:
        """عملگرهای پسوندی: فراخوانی با پرانتز ()، اندیس کروشه [] و ویژگی دات ."""
        expr = self.parsePrimary()
        while True:
            if self._match(TokenType.LPAREN):
                lparen = self._previous()
                args: List[ExprNode] = []
                if not self._check(TokenType.RPAREN):
                    args.append(self.parseExpression())
                    while self._match(TokenType.COMMA):
                        args.append(self.parseExpression())
                self._consume(TokenType.RPAREN, "منتظر بستن پرانتز فراخوانی تابع ')' بودیم.")
                expr = CallExprNode(
                    line=lparen.line,
                    column=lparen.column,
                    callee=expr,
                    args=args,
                )
            elif self._match(TokenType.LBRACKET):
                lbracket = self._previous()
                index_expr = self.parseExpression()
                self._consume(TokenType.RBRACKET, "منتظر بستن کروشه اندیس کندو ']' بودیم.")
                expr = IndexAccessNode(
                    line=lbracket.line,
                    column=lbracket.column,
                    collection_expr=expr,
                    index_expr=index_expr,
                )
            elif self._match(TokenType.DOT):
                dot_tok = self._previous()
                if self._check(TokenType.IDENTIFIER) or self._peek().lexeme.isidentifier():
                    member_tok = self._advance()
                else:
                    member_tok = self._consume(
                        TokenType.IDENTIFIER,
                        "پس از '.' منتظر نام ویژگی یا متد بودیم.",
                    )
                expr = MemberAccessNode(
                    line=dot_tok.line,
                    column=dot_tok.column,
                    object_expr=expr,
                    member_name=member_tok.lexeme,
                )
            else:
                break
        return expr

    # ۴.۴. عبارات اولیه، لیترال‌ها، کندو و تار عنکبوت (parsePrimary) {#2ecc71, 85}
    def parsePrimary(self) -> ExprNode:
        """عبارات اولیه، لیترال‌ها، شناسه‌ها و مقادیر مستقیم مجموعه‌ها."""
        tok = self._peek()

        if self._match(TokenType.INT_LIT):
            return LiteralNode(line=tok.line, column=tok.column, value=tok.literal, type_name="Elephant")

        if self._match(TokenType.FLOAT_LIT):
            return LiteralNode(line=tok.line, column=tok.column, value=tok.literal, type_name="Ant")

        if self._match(TokenType.STRING_LIT):
            return LiteralNode(line=tok.line, column=tok.column, value=tok.literal, type_name="Parrot")

        if self._match(TokenType.CHAR_LIT):
            return LiteralNode(line=tok.line, column=tok.column, value=tok.literal, type_name="Woodpecker")

        if self._match(TokenType.AWAKE, TokenType.ASLEEP):
            return LiteralNode(line=tok.line, column=tok.column, value=tok.literal, type_name="Chameleon")

        if self._match(TokenType.FOSSIL):
            return LiteralNode(line=tok.line, column=tok.column, value=None, type_name="Fossil")

        if self._match(TokenType.SNIFF, TokenType.LISTEN):
            self._consume(TokenType.LPAREN, f"پس از '{tok.lexeme}' منتظر '(' بودیم.")
            prompt: Optional[ExprNode] = None
            if not self._check(TokenType.RPAREN):
                prompt = self.parseExpression()
            self._consume(TokenType.RPAREN, f"منتظر ')' پس از '{tok.lexeme}' بودیم.")
            return SniffExprNode(line=tok.line, column=tok.column, prompt=prompt)

        if self._match(TokenType.IDENTIFIER):
            return IdentifierNode(line=tok.line, column=tok.column, name=tok.lexeme)

        # پشتیبانی از سازنده‌های مجموعه‌ها به عنوان شناسه: مانند Swarm(1, 2, 3)
        if self._check(
            TokenType.HIVE,
            TokenType.SWARM_TYPE,
            TokenType.SPIDERWEB,
            TokenType.ANTHILL,
            TokenType.MIGRATIONLINE,
        ):
            coll_tok = self._advance()
            return IdentifierNode(line=coll_tok.line, column=coll_tok.column, name=coll_tok.lexeme)

        # لیترال کندو: [1, 2, 3]
        if self._match(TokenType.LBRACKET):
            elements: List[ExprNode] = []
            if not self._check(TokenType.RBRACKET):
                elements.append(self.parseExpression())
                while self._match(TokenType.COMMA):
                    if self._check(TokenType.RBRACKET):
                        break
                    elements.append(self.parseExpression())
            self._consume(TokenType.RBRACKET, "منتظر بستن کروشه کندو ']' بودیم.")
            return ArrayLiteralNode(line=tok.line, column=tok.column, elements=elements)

        # لیترال تار عنکبوت: {"k": v, ...}
        if self._match(TokenType.LBRACE):
            pairs: List[Tuple[ExprNode, ExprNode]] = []
            if not self._check(TokenType.RBRACE):
                k = self.parseExpression()
                self._consume(TokenType.COLON, "در تعریف تار عنکبوت (SpiderWeb) میان کلید و مقدار منتظر ':' بودیم.")
                v = self.parseExpression()
                pairs.append((k, v))
                while self._match(TokenType.COMMA):
                    if self._check(TokenType.RBRACE):
                        break
                    k = self.parseExpression()
                    self._consume(TokenType.COLON, "در تعریف تار عنکبوت (SpiderWeb) میان کلید و مقدار منتظر ':' بودیم.")
                    v = self.parseExpression()
                    pairs.append((k, v))
            self._consume(TokenType.RBRACE, "منتظر بستن آکولاد '}' در تعریف تار عنکبوت بودیم.")
            return MapLiteralNode(line=tok.line, column=tok.column, pairs=pairs)

        # عبارت محصور در پرانتز: (expr)
        if self._match(TokenType.LPAREN):
            expr = self.parseExpression()
            self._consume(TokenType.RPAREN, "منتظر بستن پرانتز ')' بودیم.")
            return expr

        raise PoacherTrapError(
            line=tok.line,
            column=tok.column,
            detail=f"عبارت نامعتبر در خط {tok.line}؛ توکن غیرمنتظره '{tok.lexeme or 'EOF'}' مشاهده شد.",
        )
# ==========================================

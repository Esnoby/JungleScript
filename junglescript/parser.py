"""
JungleScript (بیشه) - Phase 2: Syntax Analyzer (Recursive Descent Parser)
Maps the extended BNF grammar of JungleScript directly to recursive descent methods
and constructs the Abstract Syntax Tree (AST).
"""

from typing import List, Optional, Tuple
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
from .errors import PoacherTrapError
from .tokens import TYPE_TOKEN_TYPES, Token, TokenType


class Parser:
    """
    Phase 2: Recursive Descent Parser (پارسر کاهش فرودی) for JungleScript (بیشه).
    """

    def __init__(self, tokens: List[Token], require_sunrise: bool = False) -> None:
        self.tokens = tokens
        self.current = 0
        self.require_sunrise = require_sunrise

    # ========================================================================
    # Token Navigation Helpers
    # ========================================================================

    def _peek(self, offset: int = 0) -> Token:
        idx = self.current + offset
        if 0 <= idx < len(self.tokens):
            return self.tokens[idx]
        return self.tokens[-1]  # EOF

    def _previous(self) -> Token:
        return self.tokens[self.current - 1]

    def _is_at_end(self) -> bool:
        return self._peek().type == TokenType.EOF

    def _check(self, *types: TokenType) -> bool:
        if self._is_at_end():
            return False
        return self._peek().type in types

    def _match(self, *types: TokenType) -> bool:
        if self._check(*types):
            self._advance()
            return True
        return False

    def _advance(self) -> Token:
        if not self._is_at_end():
            self.current += 1
        return self._previous()

    def _consume(self, token_type: TokenType, error_detail: str) -> Token:
        if self._check(token_type):
            return self._advance()
        tok = self._peek()
        raise PoacherTrapError(
            line=tok.line,
            column=tok.column,
            detail=f"{error_detail} (توکن دریافتی: '{tok.lexeme or 'EOF'}')",
        )

    # ========================================================================
    # Top-Level Program Rule
    # <Program> ::= (<WeatherPragma> | <SafariImport>)* "Sunrise" <StatementList> "Sunset"
    # ========================================================================

    def parse(self) -> ProgramNode:
        return self.parseProgram()

    def parseProgram(self) -> ProgramNode:
        weather_mode = "Sunny"
        imports: List[SafariImportNode] = []
        statements: List[StmtNode] = []

        # Allow Weather pragmas and safari imports before Sunrise
        while self._check(TokenType.WEATHER, TokenType.SAFARI, TokenType.EXPLORE):
            if self._check(TokenType.WEATHER):
                pragma = self.parseWeatherPragma()
                weather_mode = pragma.mode
                statements.append(pragma)
            else:
                imp = self.parseSafariImport()
                imports.append(imp)
                statements.append(imp)

        has_sunrise = False
        has_sunset = False

        if self._match(TokenType.SUNRISE):
            has_sunrise = True
        elif self.require_sunrise:
            tok = self._peek()
            raise PoacherTrapError(
                line=tok.line,
                column=tok.column,
                detail="برنامه در بیشه باید با دستور 'Sunrise' (طلوع خورشید) آغاز شود.",
            )

        # Parse statements until Sunset or EOF
        while not self._is_at_end() and not self._check(TokenType.SUNSET):
            stmt = self.parseStatement()
            if isinstance(stmt, WeatherPragmaNode):
                weather_mode = stmt.mode
            elif isinstance(stmt, SafariImportNode):
                imports.append(stmt)
            statements.append(stmt)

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

        # Check for trailing unexpected tokens after Sunset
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

    # ========================================================================
    # Statement Rules
    # ========================================================================

    def parseStatementList(self, *stop_tokens: TokenType) -> List[StmtNode]:
        stmts: List[StmtNode] = []
        while not self._is_at_end() and not self._check(*stop_tokens):
            stmts.append(self.parseStatement())
        return stmts

    def parseStatement(self) -> StmtNode:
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

        # Otherwise, parse assignment or expression statement
        return self.parseAssignmentOrExprStmt()

    def parseWeatherPragma(self) -> WeatherPragmaNode:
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
        s_tok = self._advance()  # safari or explore
        zone_tok = self._consume(
            TokenType.IDENTIFIER,
            "پس از دستور 'safari'/'explore' نام منطقه زیستی (مانند RiverZone، SkyZone، DeepCave) الزامی است.",
        )
        return SafariImportNode(zone_name=zone_tok.lexeme, line=s_tok.line, column=s_tok.column)

    def parseType(self) -> str:
        if self._check(*TYPE_TOKEN_TYPES):
            return self._advance().lexeme
        tok = self._peek()
        raise PoacherTrapError(
            line=tok.line,
            column=tok.column,
            detail=f"منتظر نام یک گونه زیستی معتبر (مانند Elephant، Ant، Parrot، ...) بودیم، اما '{tok.lexeme}' یافت شد.",
        )

    def parseVarDecl(self) -> VarDeclNode:
        """
        <VarDecl> ::= ("Migratory")? "birth" ("Migratory")? <Type> (<Type>)? IDENTIFIER ("feed" <Expression>)?
        """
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

        # Allow optional explicit subtype for Bear: e.g. `birth Bear Elephant maxLimit feed 100`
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
        tok = self._consume(TokenType.EXTINCT, "منتظر کلیدواژه 'extinct' بودیم.")
        ident = self._consume(
            TokenType.IDENTIFIER,
            "پس از کلیدواژه 'extinct' نام موجودی که باید منقرض شود الزامی است.",
        )
        return ExtinctNode(name=ident.lexeme, line=tok.line, column=tok.column)

    def parseAssignmentOrExprStmt(self) -> StmtNode:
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

    def parseIOStmt(self) -> IOStmtNode:
        """
        <IOStmt> ::= "chirp" "(" <ExprList> ")"
                   | "roar" "(" <ExprList> ")"
                   | ("sniff" | "listen") "(" IDENTIFIER ")"
        """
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
        lbrace = self._consume(TokenType.LBRACE, "منتظر ورود به قلمرو '{' بودیم.")
        stmts = self.parseStatementList(TokenType.RBRACE)
        self._consume(TokenType.RBRACE, "منتظر خروج از غار/قلمرو '}' بودیم.")
        return TerritoryBlockNode(line=lbrace.line, column=lbrace.column, statements=stmts)

    def _parseBracedStatements(self, context_msg: str) -> List[StmtNode]:
        self._consume(TokenType.LBRACE, f"منتظر شروع بلوک '{{' در {context_msg} بودیم.")
        stmts = self.parseStatementList(TokenType.RBRACE)
        self._consume(TokenType.RBRACE, "منتظر خروج از غار '}' بودیم.")
        return stmts

    def parseIfStmt(self) -> IfNode:
        """
        <IfStmt> ::= "hunt" "(" <Expression> ")" "{" <StatementList> "}"
                     (<StalkList>)?
                     ("flee" "{" <StatementList> "}")?
        """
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
        """
        <CrossroadsStmt> ::= "crossroads" "(" <Expression> ")" "{"
                             ("trail" <Expression> "{" <StatementList> "}")*
                             ("wilderness" "{" <StatementList> "}")?
                             "}"
        """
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

    def parseWhileStmt(self) -> WhileNode:
        """
        <WhileStmt> ::= "chase" "(" <Expression> ")" "{" <StatementList> "}"
        """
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
        """
        <MigrateStmt> ::= "migrate" IDENTIFIER "from" <Expression> "to" <Expression> ("step" <Expression>)? "{" <StatementList> "}"
        """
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

    def parseFuncDecl(self) -> FuncDeclNode:
        """
        <FuncDecl>  ::= "pack" <Type> IDENTIFIER "(" <ParamList> ")" "{" <StatementList> "}"
        <ParamList> ::= "scent" <Type> IDENTIFIER ("," "scent" <Type> IDENTIFIER)* | ε
        """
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
        fetch_tok = self._consume(TokenType.FETCH, "منتظر کلیدواژه 'fetch' بودیم.")
        # Check if fetch has an expression or is at end of block
        if self._check(TokenType.RBRACE, TokenType.SUNSET):
            return ReturnNode(line=fetch_tok.line, column=fetch_tok.column, value=None)
        val = self.parseExpression()
        return ReturnNode(line=fetch_tok.line, column=fetch_tok.column, value=val)

    def parseExceptionStmt(self) -> VentureNode:
        """
        <ExceptionStmt> ::= "venture" "{" <StatementList> "}"
                            ("ambush" ("(" IDENTIFIER (IDENTIFIER)? ")")? "{" <StatementList> "}")+
                            ("shelter" "{" <StatementList> "}")?
        """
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

    # ========================================================================
    # Expression Precedence Hierarchy (BNF Expressions)
    # ========================================================================

    def parseExpression(self) -> ExprNode:
        return self.parseLogicOr()

    def parseLogicOr(self) -> ExprNode:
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

    def parseAdditive(self) -> ExprNode:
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

    def parseUnary(self) -> ExprNode:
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
                # Allow identifiers or keywords used as method names (like `share`, `trap`, etc.)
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

    def parsePrimary(self) -> ExprNode:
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

        # Allow collection type constructors in expressions: e.g. `Swarm(1, 2, 3)` or `SpiderWeb()`
        if self._check(
            TokenType.HIVE,
            TokenType.SWARM_TYPE,
            TokenType.SPIDERWEB,
            TokenType.ANTHILL,
            TokenType.MIGRATIONLINE,
        ):
            coll_tok = self._advance()
            return IdentifierNode(line=coll_tok.line, column=coll_tok.column, name=coll_tok.lexeme)

        # Array / List literal: `[10, 20, 30]`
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

        # Map / SpiderWeb literal: `{"k": v, ...}`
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

        # Parenthesized expression: `(<Expression>)`
        if self._match(TokenType.LPAREN):
            expr = self.parseExpression()
            self._consume(TokenType.RPAREN, "منتظر بستن پرانتز ')' بودیم.")
            return expr

        raise PoacherTrapError(
            line=tok.line,
            column=tok.column,
            detail=f"عبارت نامعتبر در خط {tok.line}؛ توکن غیرمنتظره '{tok.lexeme or 'EOF'}' مشاهده شد.",
        )

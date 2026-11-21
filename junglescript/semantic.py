# ۰. معرفی ماژول، مجموعه‌های رده‌بندی انواع و امضای توابع عمومی و مناطق سافاری {#2ecc71, 119}
# ==========================================
"""
JungleScript (بیشه) - Phase 3: Semantic Analyzer (تحلیل‌گر معنایی)
Performs static type checking, symbol table population, territorial scope validation,
Bear constant immutability checks, Chameleon condition checks, and Food Chain absorb rules.
"""

# تعاریف مجموعه‌ها، لیست‌ها و گزینه‌های اختیاری جهت اعتبارسنجی ایستا
from typing import List, Optional, Set
# ساختار گره‌های بیانی و دستوری درخت نحو انتزاعی فاز ۲
from .ast_nodes import (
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
# خطاهای ژنتیکی، نقض زنجیره غذایی، تغییر خرس و خطاهای اقلیم طوفانی
from .errors import (
    AngryBearError,
    CrossBreedingError,
    FoodChainViolationError,
    JungleError,
    PoacherTrapError,
    StormyWeatherError,
    UnregisteredSpeciesError,
    matches_error_type,
)
# جدول نمادها، سلسله‌مراتب قلمروها و قانون جذب زنجیره غذایی
from .symbol_table import SymbolEntry, TerritoryScope, can_absorb

# دسته‌بندی گونه‌های عددی: فیل (صحیح) و مورچه (اعشاری)
NUMERIC_TYPES = {"Elephant", "Ant"}
# دسته‌بندی مجموعه‌های زیست‌بوم بیشه
COLLECTION_TYPES = {"Hive", "Swarm", "SpiderWeb", "Anthill", "MigrationLine"}
# گونه‌های پویا و منعطف: میمون همه‌چیزخوار و تنبل ارزیابی تاخیری
DYNAMIC_TYPES = {"Monkey", "Sloth"}

# امضای توابع پیش‌فرض سراسری اکوسیستم بیشه
GLOBAL_BUILTINS = {
    "size": ("Elephant", [("Monkey", "collection")]),
    "length": ("Elephant", [("Monkey", "item")]),
    "typeOf": ("Parrot", [("Monkey", "item")]),
    "speciesOf": ("Parrot", [("Monkey", "item")]),
    "toElephant": ("Elephant", [("Monkey", "val")]),
    "toAnt": ("Ant", [("Monkey", "val")]),
    "toParrot": ("Parrot", [("Monkey", "val")]),
    "Hive": ("Hive", []),
    "Swarm": ("Swarm", []),
    "SpiderWeb": ("SpiderWeb", []),
    "Anthill": ("Anthill", []),
    "MigrationLine": ("MigrationLine", []),
}

# امضای کتابخانه‌های مناطق حفاظت‌شده سافاری (RiverZone، SkyZone و DeepCave)
SAFARI_ZONE_SIGNATURES = {
    "RiverZone": {
        "sqrt": ("Ant", [("Ant", "x")]),
        "abs": ("Ant", [("Ant", "x")]),
        "sin": ("Ant", [("Ant", "x")]),
        "cos": ("Ant", [("Ant", "x")]),
        "tan": ("Ant", [("Ant", "x")]),
        "floor": ("Elephant", [("Ant", "x")]),
        "ceil": ("Elephant", [("Ant", "x")]),
        "round": ("Elephant", [("Ant", "x")]),
        "min": ("Ant", [("Ant", "a"), ("Ant", "b")]),
        "max": ("Ant", [("Ant", "a"), ("Ant", "b")]),
        "log": ("Ant", [("Ant", "x")]),
        "random": ("Ant", []),
        "pi": ("Ant", None),  # ثوابت خرس
        "e": ("Ant", None),
    },
    "SkyZone": {
        "upper": ("Parrot", [("Parrot", "text")]),
        "lower": ("Parrot", [("Parrot", "text")]),
        "trim": ("Parrot", [("Parrot", "text")]),
        "split": ("Hive", [("Parrot", "text"), ("Parrot", "sep")]),
        "join": ("Parrot", [("Hive", "items"), ("Parrot", "sep")]),
        "replace": ("Parrot", [("Parrot", "text"), ("Parrot", "old"), ("Parrot", "new")]),
        "contains": ("Chameleon", [("Parrot", "text"), ("Parrot", "sub")]),
        "startsWith": ("Chameleon", [("Parrot", "text"), ("Parrot", "prefix")]),
        "endsWith": ("Chameleon", [("Parrot", "text"), ("Parrot", "suffix")]),
        "subParrot": ("Parrot", [("Parrot", "text"), ("Elephant", "start"), ("Elephant", "end")]),
        "charAt": ("Woodpecker", [("Parrot", "text"), ("Elephant", "index")]),
    },
    "DeepCave": {
        "writeCave": ("Chameleon", [("Parrot", "path"), ("Parrot", "content")]),
        "readCave": ("Parrot", [("Parrot", "path")]),
        "appendCave": ("Chameleon", [("Parrot", "path"), ("Parrot", "content")]),
        "caveExists": ("Chameleon", [("Parrot", "path")]),
        "deleteCave": ("Chameleon", [("Parrot", "path")]),
    },
}
# ==========================================

# ۱. تحلیل‌گر معنایی، مقداردهی توابع سراسری و بارگذاری مناطق زیستگاهی (SemanticAnalyzer Core) {#3498db, 74}
# ==========================================
class SemanticAnalyzer:
    """
    تحلیل‌گر معنایی فاز ۳ برای ساخت درخت قلمروها و اعتبارسنجی قوانین نوع‌ها.
    بررسی تغییرناپذیری خرس‌ها، شروط بوقلمونی، سازگاری نژادی و رتبه‌بندی هرم غذایی
    """

    # ۱.۱. سازنده تحلیل‌گر معنایی و مقداردهی توابع سراسری {#fa0, 25}
    def __init__(self) -> None:
        self.global_scope = TerritoryScope(scope_level=0, territory_name="GlobalJungle")
        self.current_scope = self.global_scope
        self.weather_mode = "Sunny"
        self.loop_depth = 0
        self.crossroads_depth = 0
        self.current_func_return_type: Optional[str] = None
        self.warnings: List[str] = []
        # ثبت توابع پایه در قلمرو سراسری
        self._register_global_builtins()

    def _register_global_builtins(self) -> None:
        # ثبت توابع توکار پیش‌فرض در ریشه جدول ثبت جنگل
        for name, (ret_type, params) in GLOBAL_BUILTINS.items():
            self.global_scope.define(
                SymbolEntry(
                    name=name,
                    species_type="pack",
                    scope_level=0,
                    is_function=True,
                    param_types=params,
                    return_type=ret_type,
                )
            )

    # ۱.۲. بارگذاری مناطق زیستگاهی سافاری و متد اصلی تحلیل (analyze) {#95c, 39}
    def _register_safari_zone(self, zone_name: str, line: int) -> None:
        """بارگذاری توابع و ثوابت یک منطقه سافاری حفاظت‌شده در جدول نمادهای سراسری."""
        if zone_name not in SAFARI_ZONE_SIGNATURES:
            raise UnregisteredSpeciesError(zone_name, line=line)
        for name, (ret_type, params) in SAFARI_ZONE_SIGNATURES[zone_name].items():
            if self.global_scope.try_lookup(name) is not None:
                continue
            if params is None:
                # ثبت ثابت خرس در خواب زمستانی
                self.global_scope.define(
                    SymbolEntry(
                        name=name,
                        species_type="Bear",
                        underlying_type=ret_type,
                        scope_level=0,
                        is_constant=True,
                        born_line=line,
                    )
                )
            else:
                # ثبت رفتار گله‌ای
                self.global_scope.define(
                    SymbolEntry(
                        name=name,
                        species_type="pack",
                        scope_level=0,
                        is_function=True,
                        param_types=params,
                        return_type=ret_type,
                        born_line=line,
                    )
                )

    def analyze(self, program: ProgramNode) -> TerritoryScope:
        """پیمایش ریشه برنامه و اعتبارسنجی تمام گزاره‌های درون آن."""
        self.weather_mode = program.weather_mode
        for stmt in program.statements:
            self._analyze_stmt(stmt)
        return self.global_scope
# ==========================================

# ۲. تحلیل معنایی دستورات، چرخه‌های حیات، کنترل جریان و توابع (Statement Analysis) {#9b59b6, 366}
# ==========================================
    # ۲.۱. توزیع‌کننده دستورات و شروط بوقلمونی (_analyze_stmt) {#fa0, 110}
    def _analyze_stmt(self, stmt: StmtNode) -> None:
        """بررسی معنایی دستور متناسب با گره انتزاعی متناظر."""
        if isinstance(stmt, WeatherPragmaNode):
            # تغییر شرایط آب‌وهوایی در زمان تحلیل معنایی
            self.weather_mode = stmt.mode
            return

        if isinstance(stmt, SafariImportNode):
            # ورود به منطقه سافاری و تزریق نمادهای جدید به قلمرو
            self._register_safari_zone(stmt.zone_name, stmt.line)
            return

        if isinstance(stmt, VarDeclNode):
            self._analyze_var_decl(stmt)
            return

        if isinstance(stmt, AssignmentNode):
            self._analyze_assignment(stmt)
            return

        if isinstance(stmt, ExtinctNode):
            # انقراض متغیر: خرس‌های ثابت در خواب زمستانی هرگز منقرض نمی‌شوند
            entry = self.current_scope.lookup(stmt.name, line=stmt.line)
            if entry.is_constant:
                raise AngryBearError(stmt.name, line=stmt.line)
            if entry.scope_level == self.current_scope.scope_level:
                self.current_scope.mark_extinct(stmt.name, line=stmt.line, reason="extinct")
            return

        if isinstance(stmt, IOStmtNode):
            if stmt.kind in ("sniff", "listen") and stmt.target_ident:
                # بازرسی هدف در دریافت ورودی: تغذیه حیوان و بررسی عدم ثبات خرس
                entry = self.current_scope.lookup(stmt.target_ident, line=stmt.line, reset_hunger=True)
                if entry.is_constant:
                    raise AngryBearError(stmt.target_ident, line=stmt.line)
            else:
                for expr in stmt.expressions:
                    self._analyze_expr(expr)
            return

        if isinstance(stmt, TerritoryBlockNode):
            # ورود به قلمرو محلی جدید و خروج تضمینی در بلوک finally
            self._enter_territory("TerritoryBlock")
            try:
                for s in stmt.statements:
                    self._analyze_stmt(s)
            finally:
                self._exit_territory()
            return

        if isinstance(stmt, IfNode):
            # اعتبارسنجی شرط بوقلمونی (Chameleon) برای دستور hunt
            cond_type = self._analyze_expr(stmt.condition)
            self._require_chameleon_condition(cond_type, stmt.condition.line, "hunt")

            self._enter_territory("HuntTerritory")
            try:
                for s in stmt.then_branch:
                    self._analyze_stmt(s)
            finally:
                self._exit_territory()

            # بررسی شاخه‌های کمین شرطی stalk
            for stalk_cond, stalk_body in stmt.stalk_branches:
                sc_type = self._analyze_expr(stalk_cond)
                self._require_chameleon_condition(sc_type, stalk_cond.line, "stalk")
                self._enter_territory("StalkTerritory")
                try:
                    for s in stalk_body:
                        self._analyze_stmt(s)
                finally:
                    self._exit_territory()

            # بررسی شاخه فرار flee
            if stmt.flee_branch is not None:
                self._enter_territory("FleeTerritory")
                try:
                    for s in stmt.flee_branch:
                        self._analyze_stmt(s)
                finally:
                    self._exit_territory()
            return

        if isinstance(stmt, CrossroadsNode):
            # بررسی چهارراه و سازگاری ردپاها (trails) با نوع متغیر مبنا
            cr_type = self._analyze_expr(stmt.expr)
            self.crossroads_depth += 1
            try:
                for trail_val, trail_body in stmt.trails:
                    tv_type = self._analyze_expr(trail_val)
                    if not self._are_types_compatible(cr_type, tv_type):
                        raise CrossBreedingError(cr_type, tv_type, line=trail_val.line)
                    self._enter_territory("TrailTerritory")
                    try:
                        for s in trail_body:
                            self._analyze_stmt(s)
                    finally:
                        self._exit_territory()

                if stmt.wilderness_branch is not None:
                    self._enter_territory("WildernessTerritory")
                    try:
                        for s in stmt.wilderness_branch:
                            self._analyze_stmt(s)
                    finally:
                        self._exit_territory()
            finally:
                self.crossroads_depth -= 1
            return

        # ۲.۲. حلقه‌های تعقیب و مهاجرت، تله‌ها و رفتارهای گله‌ای (chase, migrate, pack, venture) {#1abc9c, 165}
        if isinstance(stmt, WhileNode):
            # بررسی شرط حلقه تعقیب (chase) با الزام به نوع بوقلمونی
            cond_type = self._analyze_expr(stmt.condition)
            self._require_chameleon_condition(cond_type, stmt.condition.line, "chase")

            self.loop_depth += 1
            self._enter_territory("ChaseTerritory")
            try:
                for s in stmt.body:
                    self._analyze_stmt(s)
            finally:
                self._exit_territory()
                self.loop_depth -= 1
            return

        if isinstance(stmt, MigrateNode):
            # بررسی حلقه مهاجرت عددی و سازگاری نوع‌های بازه
            start_t = self._analyze_expr(stmt.start_expr)
            end_t = self._analyze_expr(stmt.end_expr)
            if start_t not in NUMERIC_TYPES | DYNAMIC_TYPES:
                raise CrossBreedingError("Elephant", start_t, line=stmt.start_expr.line)
            if end_t not in NUMERIC_TYPES | DYNAMIC_TYPES:
                raise CrossBreedingError("Elephant", end_t, line=stmt.end_expr.line)
            if stmt.step_expr is not None:
                step_t = self._analyze_expr(stmt.step_expr)
                if step_t not in NUMERIC_TYPES | DYNAMIC_TYPES:
                    raise CrossBreedingError("Elephant", step_t, line=stmt.step_expr.line)

            iter_species = "Ant" if "Ant" in (start_t, end_t) else "Elephant"
            self.loop_depth += 1
            self._enter_territory("MigrateTerritory")
            try:
                if self.current_scope.try_lookup(stmt.iterator_name) is None:
                    self.current_scope.define(
                        SymbolEntry(
                            name=stmt.iterator_name,
                            species_type=iter_species,
                            scope_level=self.current_scope.scope_level,
                            born_line=stmt.line,
                        ),
                        line=stmt.line,
                    )
                for s in stmt.body:
                    self._analyze_stmt(s)
            finally:
                self._exit_territory()
                self.loop_depth -= 1
            return

        if isinstance(stmt, TrapNode):
            # بررسی کاربرد مجاز دستور خروج trap در داخل حلقه یا چهارراه
            if self.loop_depth == 0 and self.crossroads_depth == 0:
                raise PoacherTrapError(
                    line=stmt.line,
                    column=stmt.column,
                    detail="دستور 'trap' (تله/خروج) فقط در داخل حلقه‌ها (chase/migrate) یا چهارراه (crossroads) مجاز است.",
                )
            return

        if isinstance(stmt, LeapNode):
            # بررسی کاربرد مجاز دستور leap تنها در درون حلقه‌ها
            if self.loop_depth == 0:
                raise PoacherTrapError(
                    line=stmt.line,
                    column=stmt.column,
                    detail="دستور 'leap' (پرش به تکرار بعد) فقط در داخل حلقه‌ها (chase/migrate) مجاز است.",
                )
            return

        if isinstance(stmt, FuncDeclNode):
            # ثبت امضای گله و اعتبارسنجی بدنه در قلمرو اختصاصی تابع
            func_entry = SymbolEntry(
                name=stmt.name,
                species_type="pack",
                scope_level=self.current_scope.scope_level,
                is_function=True,
                param_types=stmt.params,
                return_type=stmt.return_type,
                born_line=stmt.line,
            )
            self.current_scope.define(func_entry, line=stmt.line)

            prev_ret = self.current_func_return_type
            self.current_func_return_type = stmt.return_type
            self._enter_territory(f"Pack_{stmt.name}")
            try:
                for p_type, p_name in stmt.params:
                    self.current_scope.define(
                        SymbolEntry(
                            name=p_name,
                            species_type=p_type,
                            scope_level=self.current_scope.scope_level,
                            is_constant=(p_type == "Bear"),
                            born_line=stmt.line,
                        ),
                        line=stmt.line,
                    )
                for s in stmt.body:
                    self._analyze_stmt(s)
            finally:
                self._exit_territory()
                self.current_func_return_type = prev_ret
            return

        if isinstance(stmt, ReturnNode):
            # اعتبارسنجی همخوانی نوع صید بازگشتی با امضای گله
            if stmt.value is not None:
                val_type = self._analyze_expr(stmt.value)
                if (
                    self.current_func_return_type
                    and self.current_func_return_type != "Fossil"
                    and not self._are_types_compatible(self.current_func_return_type, val_type)
                ):
                    raise CrossBreedingError(
                        self.current_func_return_type,
                        val_type,
                        line=stmt.line,
                        detail="نوع مقدار بازگشتی با نوع تعریف‌شده در گله (pack) همخوانی ندارد.",
                    )
            return

        if isinstance(stmt, VentureNode):
            # تحلیل بلوک ماجراجویی و کمین‌های خطایاب
            self._enter_territory("VentureTerritory")
            try:
                for s in stmt.try_block:
                    try:
                        self._analyze_stmt(s)
                    except JungleError as err:
                        if not any(matches_error_type(err, c.error_type) for c in stmt.ambush_clauses):
                            raise
            finally:
                self._exit_territory()

            for clause in stmt.ambush_clauses:
                self._enter_territory("AmbushTerritory")
                try:
                    if clause.binding_name:
                        self.current_scope.define(
                            SymbolEntry(
                                name=clause.binding_name,
                                species_type="Parrot",
                                scope_level=self.current_scope.scope_level,
                                born_line=clause.line,
                            ),
                            line=clause.line,
                        )
                    for s in clause.body:
                        self._analyze_stmt(s)
                finally:
                    self._exit_territory()

            if stmt.shelter_block is not None:
                self._enter_territory("ShelterTerritory")
                try:
                    for s in stmt.shelter_block:
                        self._analyze_stmt(s)
                finally:
                    self._exit_territory()
            return

        if isinstance(stmt, ExprStmtNode):
            self._analyze_expr(stmt.expr)
            return

    # ۲.۳. اعتبارسنجی قوانین تولد گونه‌ها و تطابق غذای اولیه (_analyze_var_decl) {#e67e22, 49}
    def _analyze_var_decl(self, stmt: VarDeclNode) -> None:
        """اعتبارسنجی قوانین تولد گونه‌ها و تطابق غذای اولیه (feed)."""
        init_type: Optional[str] = None
        target_effective = stmt.underlying_type or stmt.var_type

        if stmt.initializer is not None:
            if isinstance(stmt.initializer, UnaryOpNode) and stmt.initializer.operator == "absorb":
                # اعمال قانون هرم غذایی بر روی عملگر جذب
                src_type = self._analyze_expr(stmt.initializer.operand)
                if not can_absorb(target_effective, src_type):
                    raise FoodChainViolationError(
                        target_effective,
                        src_type,
                        line=stmt.line,
                        column=stmt.column,
                    )
                init_type = target_effective
            else:
                init_type = self._analyze_expr(stmt.initializer, allow_single_char_as_woodpecker=(target_effective == "Woodpecker"))
                if not self._are_types_compatible(target_effective, init_type):
                    raise CrossBreedingError(
                        target_effective,
                        init_type,
                        line=stmt.line,
                        column=stmt.column,
                    )
        elif stmt.is_constant and self.weather_mode == "Stormy":
            # اجبار تغذیه در لحظه تولد خرس در هوای طوفانی
            raise StormyWeatherError(
                f"در حالت طوفانی (Weather Stormy) گونه ثابت خرس '{stmt.name}' باید در لحظه تولد تغذیه (feed) شود.",
                line=stmt.line,
            )

        underlying = stmt.underlying_type
        if stmt.var_type == "Bear" and underlying is None and init_type is not None:
            underlying = init_type

        entry = SymbolEntry(
            name=stmt.name,
            species_type=stmt.var_type,
            underlying_type=underlying,
            scope_level=0 if stmt.is_migratory else self.current_scope.scope_level,
            is_constant=stmt.is_constant,
            is_migratory=stmt.is_migratory,
            hunger=0,
            born_line=stmt.line,
        )
        self.current_scope.define(entry, line=stmt.line)

    # ۲.۴. بررسی انتساب و دفاع از تغییرناپذیری خرس ثابت (_analyze_assignment) {#2ecc71, 36}
    def _analyze_assignment(self, stmt: AssignmentNode) -> None:
        """بررسی تغییر مقدار و مصونیت خرس‌های ثابت در برابر انتساب مجدد."""
        if isinstance(stmt.target, IdentifierNode):
            entry = self.current_scope.lookup(stmt.target.name, line=stmt.line, reset_hunger=True)
            if entry.is_constant:
                # بیدار شدن خرس و اعتراض به تغییر مقدار ثابت
                raise AngryBearError(entry.name, line=stmt.line, column=stmt.column)

            target_type = entry.effective_type
            if isinstance(stmt.value, UnaryOpNode) and stmt.value.operator == "absorb":
                src_type = self._analyze_expr(stmt.value.operand)
                if not can_absorb(target_type, src_type):
                    raise FoodChainViolationError(
                        target_type,
                        src_type,
                        line=stmt.line,
                        column=stmt.column,
                    )
            else:
                val_type = self._analyze_expr(
                    stmt.value,
                    allow_single_char_as_woodpecker=(target_type == "Woodpecker"),
                )
                if not self._are_types_compatible(target_type, val_type):
                    raise CrossBreedingError(
                        target_type,
                        val_type,
                        line=stmt.line,
                        column=stmt.column,
                    )
        elif isinstance(stmt.target, IndexAccessNode):
            self._analyze_expr(stmt.target)
            self._analyze_expr(stmt.value)
        else:
            self._analyze_expr(stmt.target)
            self._analyze_expr(stmt.value)
# ==========================================

# ۳. ارزیابی عبارات، استنتاج انواع زیستی و اعتبارسنجی عملگرها (Expression Analysis) {#e67e22, 150}
# ==========================================
    # ۳.۱. توزیع‌کننده ارزیابی عبارات و تحلیل لیترال‌ها و شناسه‌ها {#fa0, 38}
    def _analyze_expr(
        self,
        expr: ExprNode,
        allow_single_char_as_woodpecker: bool = False,
    ) -> str:
        """تحلیل نوع بیانی و استنتاج نوع گونه حاصل از محاسبات."""
        if isinstance(expr, LiteralNode):
            if (
                allow_single_char_as_woodpecker
                and expr.type_name == "Parrot"
                and isinstance(expr.value, str)
                and len(expr.value) == 1
            ):
                return "Woodpecker"
            return expr.type_name

        if isinstance(expr, IdentifierNode):
            entry = self.current_scope.lookup(expr.name, line=expr.line, reset_hunger=True)
            if entry.is_function:
                return entry.return_type or "Monkey"
            return entry.effective_type

        if isinstance(expr, ArrayLiteralNode):
            for el in expr.elements:
                self._analyze_expr(el)
            return "Hive"

        if isinstance(expr, MapLiteralNode):
            for k, v in expr.pairs:
                self._analyze_expr(k)
                self._analyze_expr(v)
            return "SpiderWeb"

        if isinstance(expr, SniffExprNode):
            if expr.prompt is not None:
                self._analyze_expr(expr.prompt)
            return "Monkey"

        # ۳.۲. ارزیابی عملگرهای دوطرفه، هرم غذایی و عملگرهای یگانی {#95c, 63}
        if isinstance(expr, UnaryOpNode):
            op_type = self._analyze_expr(expr.operand)
            if expr.operator == "invert":
                if op_type not in {"Chameleon"} | DYNAMIC_TYPES:
                    raise CrossBreedingError(
                        "Chameleon",
                        op_type,
                        line=expr.line,
                        detail="عملگر 'invert' فقط روی گونه Chameleon قابل اعمال است.",
                    )
                return "Chameleon"
            if expr.operator == "graze":
                if op_type not in NUMERIC_TYPES | DYNAMIC_TYPES:
                    raise CrossBreedingError("Elephant", op_type, line=expr.line)
                return op_type
            if expr.operator == "absorb":
                return "Monkey"
            return op_type

        if isinstance(expr, BinaryOpNode):
            left_t = self._analyze_expr(expr.left)
            right_t = self._analyze_expr(expr.right)
            op = expr.operator

            # عملگرهای منطقی packWith (&&) و eitherPath (||)
            if op in ("packWith", "eitherPath"):
                if left_t not in {"Chameleon"} | DYNAMIC_TYPES:
                    raise CrossBreedingError("Chameleon", left_t, line=expr.line)
                if right_t not in {"Chameleon"} | DYNAMIC_TYPES:
                    raise CrossBreedingError("Chameleon", right_t, line=expr.line)
                return "Chameleon"

            # عملگرهای برابری twins (==) و strangers (!=)
            if op in ("twins", "strangers"):
                if not self._are_types_comparable(left_t, right_t, equality=True):
                    raise CrossBreedingError(left_t, right_t, line=expr.line)
                return "Chameleon"

            # عملگرهای رابطه‌ای alpha (>)، prey (<)، alphaOrTwin (>=) و preyOrTwin (<=)
            if op in ("alpha", "prey", "alphaOrTwin", "preyOrTwin"):
                if not self._are_types_comparable(left_t, right_t, equality=False):
                    raise CrossBreedingError(left_t, right_t, line=expr.line)
                return "Chameleon"

            # عملگرهای حسابی breed (+)، graze (-)، swarm (*)، share (/)، leftover (%) و evolve (^)
            if op == "breed":
                if left_t in DYNAMIC_TYPES or right_t in DYNAMIC_TYPES:
                    return "Monkey"
                if left_t == "Parrot" and right_t == "Parrot":
                    return "Parrot"
                if left_t == "Hive" and right_t == "Hive":
                    return "Hive"
                if left_t in NUMERIC_TYPES and right_t in NUMERIC_TYPES:
                    return "Ant" if "Ant" in (left_t, right_t) else "Elephant"
                raise CrossBreedingError(left_t, right_t, line=expr.line)

            if op in ("graze", "swarm", "share", "leftover", "evolve"):
                if left_t in DYNAMIC_TYPES or right_t in DYNAMIC_TYPES:
                    return "Monkey"
                if left_t in NUMERIC_TYPES and right_t in NUMERIC_TYPES:
                    return "Ant" if "Ant" in (left_t, right_t) else "Elephant"
                raise CrossBreedingError(left_t, right_t, line=expr.line)

        # ۳.۳. ارزیابی فراخوانی توابع، دسترسی به اعضا، اندیس‌ها و مجموعه‌ها {#1abc9c, 44}
        if isinstance(expr, IndexAccessNode):
            coll_t = self._analyze_expr(expr.collection_expr)
            idx_t = self._analyze_expr(expr.index_expr)
            if coll_t == "Hive" and idx_t not in {"Elephant"} | DYNAMIC_TYPES:
                raise CrossBreedingError(
                    "Elephant",
                    idx_t,
                    line=expr.line,
                    detail="اندیس کندو (Hive) باید عدد صحیح (Elephant) باشد.",
                )
            return "Monkey"

        if isinstance(expr, MemberAccessNode):
            self._analyze_expr(expr.object_expr)
            return "Monkey"

        if isinstance(expr, CallExprNode):
            for arg in expr.args:
                self._analyze_expr(arg)
            if isinstance(expr.callee, IdentifierNode):
                entry = self.current_scope.lookup(expr.callee.name, line=expr.line)
                if entry.is_function:
                    # اعتبارسنجی تعداد و نوع رایحه‌ها (پارامترها)
                    if entry.param_types and entry.name not in GLOBAL_BUILTINS:
                        if len(expr.args) != len(entry.param_types):
                            raise PoacherTrapError(
                                line=expr.line,
                                column=expr.column,
                                detail=(
                                    f"گله '{entry.name}' انتظار {len(entry.param_types)} رایحه (پارامتر) را دارد، "
                                    f"اما {len(expr.args)} مقدار ارسال شده است."
                                ),
                            )
                        for arg_node, (expected_type, _) in zip(expr.args, entry.param_types):
                            actual_type = self._analyze_expr(arg_node)
                            if not self._are_types_compatible(expected_type, actual_type):
                                raise CrossBreedingError(expected_type, actual_type, line=arg_node.line)
                    return entry.return_type or "Monkey"
                return entry.effective_type
            elif isinstance(expr.callee, MemberAccessNode):
                self._analyze_expr(expr.callee.object_expr)
                return "Monkey"

        return "Monkey"
# ==========================================

# ۴. قواعد انطباق‌پذیری انواع، اعتبارسنجی بوقلمونی و مدیریت سلسله‌مراتب قلمروها (Semantic Helpers) {#1abc9c, 47}
# ==========================================
    # ۴.۱. بررسی انطباق بیولوژیکی انواع و اعتبارسنجی شرط بوقلمونی {#fa0, 35}
    def _require_chameleon_condition(self, cond_type: str, line: int, keyword: str) -> None:
        """اجبار به بولی بودن شروط در شروط شکار و حلقه‌ها."""
        if cond_type not in {"Chameleon"} | DYNAMIC_TYPES:
            raise CrossBreedingError(
                "Chameleon",
                cond_type,
                line=line,
                detail=f"عبارت داخل دستور '{keyword}' باید از نوع Chameleon (مقادیر Awake یا Asleep) باشد.",
            )

    def _are_types_compatible(self, target_type: str, value_type: str) -> bool:
        """بررسی سازگاری زیستی دو نوع برای انتساب یا بازگشت."""
        if target_type == value_type:
            return True
        if target_type in DYNAMIC_TYPES or value_type in DYNAMIC_TYPES:
            return True
        if target_type == "Bear":
            return True
        # پذیرش انتساب لیترال آرایه برای مجموعه‌های Swarm، Anthill و MigrationLine
        if target_type in {"Swarm", "Anthill", "MigrationLine"} and value_type == "Hive":
            return True
        return False

    def _are_types_comparable(self, left_t: str, right_t: str, equality: bool = False) -> bool:
        """بررسی امکان مقایسه زیستی دو گونه در عملگرهای شرطی."""
        if left_t == right_t:
            return True
        if left_t in DYNAMIC_TYPES or right_t in DYNAMIC_TYPES:
            return True
        if left_t in NUMERIC_TYPES and right_t in NUMERIC_TYPES:
            return True
        if equality and (left_t == "Fossil" or right_t == "Fossil"):
            return True
        return False

    # ۴.۲. مدیریت ورود و خروج به قلمروهای محلی (_enter_scope و _exit_scope) {#95c, 8}
    def _enter_territory(self, name: str) -> None:
        """ایجاد و ورود به قلمرو فرزند جدید."""
        self.current_scope = self.current_scope.create_child_territory(name)

    def _exit_territory(self) -> None:
        """خروج از قلمرو جاری و بازگشت به قلمرو والد."""
        if self.current_scope.parent is not None:
            self.current_scope = self.current_scope.parent
# ==========================================

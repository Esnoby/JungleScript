# ۰. معرفی ماژول، سیگنال‌های کنترلی درون‌برنامه و کلاس تابع گله‌ای (Interpreter Setup & Signals) {#2ecc71, 175}
# ==========================================
"""
JungleScript (بیشه) - Phase 4: AST Evaluator / Interpreter (مفسر و ارزیاب درخت نحو انتزاعی)
Implements the Visitor pattern over AST nodes, Survival of the Fittest Garbage Collector,
Food Chain Type Casting (`absorb`), Sloth Lazy Evaluation, and Weather Modes.
"""

# تعامل با سیستم‌عامل و جریان‌های خروجی: دریافت ورودی و ارسال پیام به stdout/stderr
import sys
# تولید خودکار کلاس‌های داده‌ای: ساخت رکورد سبک برای نگهداری توابع کاربر
from dataclasses import dataclass
# اعتبارسنجی ایستا: تعیین تایپ‌های متدها، توابع بازگشتی و مجموعه‌ها
from typing import Any, Callable, Dict, List, Optional, Set, TextIO

# گره‌های نحو انتزاعی فاز ۲ برای پیمایش و اجرا در الگوی Visitor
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
# شکل‌دهی متون فارسی جهت نمایش منظم و بدون قطعی در کنسول ویندوز
from .bidi_support import reshape_persian_text
# ساختارهای داده‌ای زیست‌محیطی و مقادیر پیش‌فرض
from .builtins_zones import (
    JungleAnthill,
    JungleHive,
    JungleMigrationLine,
    JungleSpiderWeb,
    JungleSwarm,
    SlothThunk,
    default_value_for_species,
    format_jungle_value,
    get_safari_zone_exports,
    infer_runtime_species,
)
# خطاهای زمان اجرای بیشه نظیر سیاه‌چاله حسابی، سقوط از پرتگاه و خرس خشمگین
from .errors import (
    AngryBearError,
    CliffFallError,
    CrossBreedingError,
    ExhaustionError,
    FoodChainViolationError,
    JungleBlackholeError,
    JungleError,
    PoacherTrapError,
    StormyWeatherError,
    UnregisteredSpeciesError,
    matches_error_type,
)
# جدول نمادها، قلمروها و قاعده زیستی شکار و جذب (absorb)
from .symbol_table import SymbolEntry, TerritoryScope, can_absorb


# ۰.۱. تعریف سیگنال‌های کنترلی و ساختار تابع گله‌ای (Internal Control Signals & PackFunction) {#fa0, 0}
class _TrapSignal(Exception):
    """سیگنال کنترل جریان داخلی برای دستور trap (معادل break)."""


class _LeapSignal(Exception):
    """سیگنال کنترل جریان داخلی برای دستور leap (معادل continue)."""


class _FetchSignal(Exception):
    """سیگنال کنترل جریان داخلی برای دستور fetch (معادل return)."""

    def __init__(self, value: Any) -> None:
        self.value = value


@dataclass
class PackFunction:
    """نمایانگر زمان اجرای یک گله (تابع) تعریف‌شده توسط کاربر با کلوژر قلمرو والد."""

    decl: FuncDeclNode
    closure_scope: TerritoryScope


class Interpreter:
    """مفسر فاز ۴ زبان بیشه مبتنی بر الگوی Visitor و مدیریت چرخه حیات با زباله‌روب بقای اصلح."""

    # ۰.۲. سازنده مفسر و تنظیمات زیست‌محیطی (Interpreter Constructor & Environmental Config) {#95c, 39}
    def __init__(
        self,
        stdout: Optional[TextIO] = None,
        stderr: Optional[TextIO] = None,
        input_provider: Optional[Callable[[str], str]] = None,
        max_loop_iterations: int = 100_000,
        max_recursion_depth: int = 500,
        starvation_limit: int = 10,
        enable_gc: bool = True,
        fix_bidi: bool = True,
    ) -> None:
        self.stdout = stdout if stdout is not None else sys.stdout
        self.stderr = stderr if stderr is not None else sys.stderr
        self.input_provider = input_provider if input_provider is not None else input

        self.max_loop_iterations = max_loop_iterations
        self.max_recursion_depth = max_recursion_depth
        self.starvation_limit = starvation_limit
        self.enable_gc = enable_gc
        self.fix_bidi = fix_bidi

        self.global_scope = TerritoryScope(scope_level=0, territory_name="GlobalJungle")
        self.current_scope = self.global_scope
        self.weather_mode = "Sunny"
        self.call_depth = 0
        self.step_counter = 0

        self.outputs: List[str] = []
        self.errors_output: List[str] = []
        self.foggy_logs: List[str] = []
        self.gc_extinct_history: List[str] = []
        self.open_files_tracker: List[str] = []
        self.sunset_completed: bool = False

        self._touched_entries: Set[str] = set()
        self._born_in_current_step: Set[str] = set()

        self._register_builtin_functions()

    # ۰.۳. ثبت توابع توکار اولیه در قلمرو سراسری (Builtin Functions Registration) {#3498db, 26}
    def _register_builtin_functions(self) -> None:
        """ثبت توابع توکار اجرایی در جدول نمادهای سراسری زمان اجرا."""
        builtins_map: Dict[str, Callable[..., Any]] = {
            "size": lambda x: len(x) if hasattr(x, "__len__") else 0,
            "length": lambda x: len(str(x)) if isinstance(x, str) else (len(x) if hasattr(x, "__len__") else 0),
            "typeOf": lambda x: infer_runtime_species(x),
            "speciesOf": lambda x: infer_runtime_species(x),
            "toElephant": lambda x: int(float(x)) if isinstance(x, (int, float, str)) else int(bool(x)),
            "toAnt": lambda x: float(x),
            "toParrot": lambda x: format_jungle_value(x),
            "Hive": lambda *args: JungleHive(args[0].items if len(args) == 1 and isinstance(args[0], JungleHive) else args),
            "Swarm": lambda *args: JungleSwarm(args[0].items if len(args) == 1 and isinstance(args[0], JungleHive) else args),
            "SpiderWeb": lambda *args: JungleSpiderWeb(args[0].map if len(args) == 1 and isinstance(args[0], JungleSpiderWeb) else None),
            "Anthill": lambda *args: JungleAnthill(args[0].items if len(args) == 1 and isinstance(args[0], JungleHive) else args),
            "MigrationLine": lambda *args: JungleMigrationLine(args[0].items if len(args) == 1 and isinstance(args[0], JungleHive) else args),
        }
        for name, fn in builtins_map.items():
            self.global_scope.define(
                SymbolEntry(
                    name=name,
                    species_type="pack",
                    scope_level=0,
                    is_function=True,
                    value=fn,
                )
            )
# ==========================================

# ۱. چرخه اجرای برنامه، پاک‌سازی غروب آفتاب و زباله‌روب بقای اصلح (Lifecycle, Sunset & GC) {#3498db, 110}
# ==========================================
    # ۱.۱. اجرای برنامه و چرخه حیات اصلی (Program Interpretation Loop) {#fa0, 19}
    def interpret(self, program: ProgramNode) -> Dict[str, Any]:
        """اجرای گره ریشه برنامه و هدایت تمام دستورات به همراه بازگرداندن گزارش تشخیصی."""
        self.weather_mode = program.weather_mode
        try:
            for stmt in program.statements:
                self.visit_stmt(stmt)
        finally:
            if program.has_sunset:
                self._perform_sunset_cleanup()

        return {
            "outputs": self.outputs,
            "errors_output": self.errors_output,
            "foggy_logs": self.foggy_logs,
            "gc_extinct_history": self.gc_extinct_history,
            "weather_mode": self.weather_mode,
            "sunset_completed": self.sunset_completed,
        }

    # ۱.۲. پاک‌سازی منابع در غروب آفتاب (Sunset Resource Cleanup) {#95c, 9}
    def _perform_sunset_cleanup(self) -> None:
        """آزادسازی خودکار منابع باز، بستن فایل‌ها و اتمام چرخه حیات با غروب آفتاب (Sunset)."""
        self.open_files_tracker.clear()
        self.sunset_completed = True
        if self.weather_mode == "Foggy":
            msg = "[FOGGY SUNSET] 🌅 غروب خورشید (Sunset): تمامی منابع جنگل آزادسازی و فایل‌ها بسته شدند."
            self.foggy_logs.append(msg)
            print(msg, file=self.stdout)

    # ۱.۳. مدیریت گام‌های اجرایی و پایش ردپای متغیرها (Step Management & Variable Tracking) {#2ecc71, 34}
    def _begin_step(self) -> None:
        """آغاز یک گام اجرایی: پاک‌سازی ردپای متغیرهای لمس‌شده برای پایش گرسنگی."""
        self._touched_entries.clear()
        self._born_in_current_step.clear()

    def _end_step(self, stmt: StmtNode) -> None:
        """پایان گام اتمیک: افزایش گرسنگی متغیرهای بلااستفاده و ثبت لاگ مه آلود (Foggy)."""
        if isinstance(
            stmt,
            (
                IfNode,
                CrossroadsNode,
                WhileNode,
                MigrateNode,
                FuncDeclNode,
                VentureNode,
                TerritoryBlockNode,
                WeatherPragmaNode,
                SafariImportNode,
            ),
        ):
            return

        self.step_counter += 1

        if self.enable_gc and self.starvation_limit > 0:
            self._tick_hunger_and_collect(stmt.line)

        if self.weather_mode == "Foggy":
            table_str = self.current_scope.format_registry_table()
            log_entry = f"[FOGGY DEBUG - خط {stmt.line} - گام {self.step_counter} ({stmt.__class__.__name__})]\n{table_str}"
            self.foggy_logs.append(log_entry)
            print(log_entry, file=self.stdout)

    # ۱.۴. موتور زباله‌روب بقای اصلح و اعمال انقراض (Survival of the Fittest GC Engine) {#e67e22, 42}
    def _tick_hunger_and_collect(self, current_line: int) -> None:
        """
        موتور زباله‌روب بقای اصلح (Survival of the Fittest GC):
        افزایش گرسنگی متغیرهای فعال بدون استفاده؛ انقراض موجود در صورت رسیدن به سقف گرسنگی
        """
        scopes_to_check: List[TerritoryScope] = []
        curr: Optional[TerritoryScope] = self.current_scope
        while curr is not None:
            scopes_to_check.append(curr)
            if self.call_depth > 0 and curr.territory_name.startswith("Pack_"):
                break
            curr = curr.parent

        starved_entries: List[tuple[TerritoryScope, SymbolEntry]] = []

        for scope in scopes_to_check:
            for name, entry in list(scope.symbols.items()):
                # معافیت خرس‌های در خواب زمستانی، توابع گله‌ای و موجودات منقرض‌شده
                if entry.is_constant or entry.is_function or entry.is_extinct:
                    continue
                if name in self._born_in_current_step or name in self._touched_entries:
                    continue
                entry.hunger += 1
                if entry.hunger >= self.starvation_limit:
                    starved_entries.append((scope, entry))

        # اعمال انقراض به موجودات تلف‌شده از گرسنگی
        for scope, entry in starved_entries:
            scope.mark_extinct(entry.name, line=current_line, reason="starvation")
            self.gc_extinct_history.append(entry.name)
            if self.weather_mode == "Foggy":
                msg = (
                    f"[FOGGY GC - خط {current_line}] 🦴 موجود '{entry.name}' ({entry.species_type}) "
                    f"پس از {self.starvation_limit} دستور عدم فعالیت به دلیل گرسنگی منقرض شد (extinct)!"
                )
                self.foggy_logs.append(msg)
                print(msg, file=self.stdout)
            if self.weather_mode == "Stormy":
                raise StormyWeatherError(
                    f"موجود '{entry.name}' به علت عدم استفاده تا {self.starvation_limit} دستور از گرسنگی تلف شد!",
                    line=current_line,
                )
# ==========================================

# ۲. الگوی پیمایشگر دستورات اجرایی، تعاریف متغیرها و ورودی/خروجی (Statement Visitors) {#9b59b6, 220}
# ==========================================
    # ۲.۱. توزیع‌کننده دستورات به متدهای اختصاصی (Statement Dispatcher) {#fa0, 79}
    def visit_stmt(self, stmt: StmtNode) -> None:
        """هدایت اجرای هر دستور متناسب با نوع گره به متد اختصاصی."""
        self._begin_step()

        if isinstance(stmt, WeatherPragmaNode):
            self.weather_mode = stmt.mode
            return

        if isinstance(stmt, SafariImportNode):
            self._visit_safari_import(stmt)
            return

        if isinstance(stmt, VarDeclNode):
            self._visit_var_decl(stmt)
            self._end_step(stmt)
            return

        if isinstance(stmt, AssignmentNode):
            self._visit_assignment(stmt)
            self._end_step(stmt)
            return

        if isinstance(stmt, ExtinctNode):
            self.current_scope.mark_extinct(stmt.name, line=stmt.line, reason="extinct")
            self._end_step(stmt)
            return

        if isinstance(stmt, IOStmtNode):
            self._visit_io_stmt(stmt)
            self._end_step(stmt)
            return

        if isinstance(stmt, TerritoryBlockNode):
            self._execute_block(stmt.statements, "TerritoryBlock")
            return

        if isinstance(stmt, IfNode):
            self._visit_if_stmt(stmt)
            return

        if isinstance(stmt, CrossroadsNode):
            self._visit_crossroads_stmt(stmt)
            return

        if isinstance(stmt, WhileNode):
            self._visit_while_stmt(stmt)
            return

        if isinstance(stmt, MigrateNode):
            self._visit_migrate_stmt(stmt)
            return

        if isinstance(stmt, TrapNode):
            self._end_step(stmt)
            raise _TrapSignal()

        if isinstance(stmt, LeapNode):
            self._end_step(stmt)
            raise _LeapSignal()

        if isinstance(stmt, FuncDeclNode):
            self._visit_func_decl(stmt)
            return

        if isinstance(stmt, ReturnNode):
            val = self.visit_expr(stmt.value) if stmt.value is not None else None
            val = self._force_sloth(val)
            self._end_step(stmt)
            raise _FetchSignal(val)

        if isinstance(stmt, VentureNode):
            self._visit_venture_stmt(stmt)
            return

        if isinstance(stmt, ExprStmtNode):
            self.visit_expr(stmt.expr)
            self._end_step(stmt)
            return

    # ۲.۲. واردسازی مناطق حفاظت‌شده سافاری (Safari Zone Import Handler) {#1abc9c, 27}
    def _visit_safari_import(self, stmt: SafariImportNode) -> None:
        """واردسازی و ثبت گونه‌ها و رفتارهای یک منطقه حفاظت‌شده در زمان اجرا."""
        exports = get_safari_zone_exports(stmt.zone_name, self.open_files_tracker)
        if not exports:
            raise UnregisteredSpeciesError(stmt.zone_name, line=stmt.line)
        for name, obj in exports.items():
            if callable(obj):
                entry = SymbolEntry(
                    name=name,
                    species_type="pack",
                    scope_level=0,
                    is_function=True,
                    value=obj,
                    born_line=stmt.line,
                )
            else:
                entry = SymbolEntry(
                    name=name,
                    species_type="Bear",
                    underlying_type=infer_runtime_species(obj),
                    scope_level=0,
                    is_constant=True,
                    value=obj,
                    born_line=stmt.line,
                )
            self.global_scope.symbols[name] = entry

    # ۲.۳. تعریف و تولد متغیرها و گونه‌های داده‌ای (Variable Declaration & Birth Handler) {#2ecc71, 44}
    def _visit_var_decl(self, stmt: VarDeclNode) -> None:
        """اجرای دستور تولد (birth) و مقداردهی اولیه متغیر در قلمرو جاری."""
        target_type = stmt.underlying_type or stmt.var_type

        if stmt.var_type == "Sloth":
            # ارزیابی تنبل: تا زمان نیاز مقدار ارزیابی نمی‌شود
            if stmt.initializer is not None:
                val: Any = SlothThunk(stmt.initializer, self.current_scope)
            else:
                val = None
        elif stmt.initializer is not None:
            if isinstance(stmt.initializer, UnaryOpNode) and stmt.initializer.operator == "absorb":
                raw_val = self._force_sloth(self.visit_expr(stmt.initializer.operand))
                val = self._perform_absorb(target_type, raw_val, stmt.line)
            else:
                raw_val = self._force_sloth(self.visit_expr(stmt.initializer))
                val = self._coerce_and_validate_type(target_type, raw_val, stmt.line)
        else:
            if stmt.is_constant and self.weather_mode == "Stormy":
                raise StormyWeatherError(
                    f"در حالت طوفانی (Weather Stormy) گونه ثابت خرس '{stmt.name}' باید در لحظه تولد تغذیه (feed) شود.",
                    line=stmt.line,
                )
            val = default_value_for_species(target_type)

        underlying = stmt.underlying_type
        if stmt.var_type == "Bear" and underlying is None and val is not None:
            underlying = infer_runtime_species(val)

        entry = SymbolEntry(
            name=stmt.name,
            species_type=stmt.var_type,
            underlying_type=underlying,
            scope_level=0 if stmt.is_migratory else self.current_scope.scope_level,
            is_constant=stmt.is_constant,
            is_migratory=stmt.is_migratory,
            hunger=0,
            value=val,
            born_line=stmt.line,
        )
        self.current_scope.define(entry, line=stmt.line)
        self._born_in_current_step.add(stmt.name)
        self._touched_entries.add(stmt.name)

    # ۲.۴. تغذیه و انتساب متغیرها و اعضای مجموعه‌ها (Assignment & Feeding Handler) {#e67e22, 40}
    def _visit_assignment(self, stmt: AssignmentNode) -> None:
        """اجرای دستور تغذیه (feed) و تغییر مقدار متغیر یا عضو مجموعه."""
        if isinstance(stmt.target, IdentifierNode):
            entry = self.current_scope.lookup(stmt.target.name, line=stmt.line, reset_hunger=True)
            self._touched_entries.add(entry.name)

            if entry.is_constant:
                raise AngryBearError(entry.name, line=stmt.line, column=stmt.column)

            target_type = entry.effective_type

            if entry.species_type == "Sloth":
                entry.value = SlothThunk(stmt.value, self.current_scope)
                return

            if isinstance(stmt.value, UnaryOpNode) and stmt.value.operator == "absorb":
                raw_val = self._force_sloth(self.visit_expr(stmt.value.operand))
                entry.value = self._perform_absorb(target_type, raw_val, stmt.line)
            else:
                raw_val = self._force_sloth(self.visit_expr(stmt.value))
                entry.value = self._coerce_and_validate_type(target_type, raw_val, stmt.line)
            return

        if isinstance(stmt.target, IndexAccessNode):
            coll = self._force_sloth(self.visit_expr(stmt.target.collection_expr))
            idx = self._force_sloth(self.visit_expr(stmt.target.index_expr))
            val = self._force_sloth(self.visit_expr(stmt.value))
            if isinstance(stmt.target.collection_expr, IdentifierNode):
                self._touched_entries.add(stmt.target.collection_expr.name)

            if isinstance(coll, JungleHive):
                coll.set(idx, val, line=stmt.line)
            elif isinstance(coll, JungleSpiderWeb):
                coll.set(idx, val)
            else:
                raise CrossBreedingError("Hive/SpiderWeb", infer_runtime_species(coll), line=stmt.line)
            return

        raise PoacherTrapError(line=stmt.line, detail="مقصد تغذیه (feed) نامعتبر است.")

    # ۲.۵. اجرای دستورات صوتی ورودی و خروجی (Voice I/O Statements Handler) {#3498db, 23}
    def _visit_io_stmt(self, stmt: IOStmtNode) -> None:
        """اجرای دستورات ورودی و خروجی صوتی در محیط بیشه."""
        if stmt.kind in ("sniff", "listen") and stmt.target_ident:
            entry = self.current_scope.lookup(stmt.target_ident, line=stmt.line, reset_hunger=True)
            self._touched_entries.add(entry.name)
            if entry.is_constant:
                raise AngryBearError(entry.name, line=stmt.line)
            raw_input = self.input_provider("").lstrip("\ufeff")
            entry.value = self._convert_input_to_species(entry.effective_type, raw_input, stmt.line)
            return

        evaluated_parts = [format_jungle_value(self._force_sloth(self.visit_expr(e))) for e in stmt.expressions]
        text = " ".join(evaluated_parts)
        display_text = reshape_persian_text(text) if self.fix_bidi else text

        if stmt.kind == "chirp":
            self.outputs.append(text)
            print(display_text, file=self.stdout, flush=True)
        elif stmt.kind == "roar":
            roar_text = f"🦁 ROAR: {text.upper()}"
            roar_display = f"🦁 ROAR: {display_text.upper()}"
            self.errors_output.append(roar_text)
            print(roar_display, file=self.stderr, flush=True)
# ==========================================

# ۳. الگوی پیمایشگر ساختارهای کنترلی، شروط، حلقه‌ها و توابع (Control Flow & Exceptions Visitors) {#e67e22, 189}
# ==========================================
    # ۳.۱. انشعابات شرطی شکار و کمین (Hunt, Stalk & Flee Branches) {#fa0, 23}
    def _visit_if_stmt(self, stmt: IfNode) -> None:
        """اجرای انشعاب شکار و کمین: hunt ... stalk ... flee."""
        self._begin_step()
        cond_val = self._force_sloth(self.visit_expr(stmt.condition))
        self._ensure_boolean(cond_val, stmt.condition.line, "hunt")
        self._end_step(ExprStmtNode(line=stmt.condition.line, expr=stmt.condition))

        if cond_val is True:
            self._execute_block(stmt.then_branch, "HuntTerritory")
            return

        for stalk_cond, stalk_body in stmt.stalk_branches:
            self._begin_step()
            sc_val = self._force_sloth(self.visit_expr(stalk_cond))
            self._ensure_boolean(sc_val, stalk_cond.line, "stalk")
            self._end_step(ExprStmtNode(line=stalk_cond.line, expr=stalk_cond))
            if sc_val is True:
                self._execute_block(stalk_body, "StalkTerritory")
                return

        if stmt.flee_branch is not None:
            self._execute_block(stmt.flee_branch, "FleeTerritory")

    # ۳.۲. انشعاب چندمسیره چهارراه تصمیم‌گیری (Crossroads & Trails Decision) {#95c, 19}
    def _visit_crossroads_stmt(self, stmt: CrossroadsNode) -> None:
        """اجرای چهارراه تصمیم‌گیری: تطابق مقدار با ردپاهای مشخص."""
        self._begin_step()
        target_val = self._force_sloth(self.visit_expr(stmt.expr))
        self._end_step(ExprStmtNode(line=stmt.line, expr=stmt.expr))

        matched = False
        try:
            for trail_expr, trail_body in stmt.trails:
                t_val = self._force_sloth(self.visit_expr(trail_expr))
                if target_val == t_val and type(target_val) is type(t_val):
                    matched = True
                    self._execute_block(trail_body, "TrailTerritory")
                    break
            if not matched and stmt.wilderness_branch is not None:
                self._execute_block(stmt.wilderness_branch, "WildernessTerritory")
        except _TrapSignal:
            pass

    # ۳.۳. حلقه تکرار شرطی تعقیب (Chase While Loop) {#2ecc71, 23}
    def _visit_while_stmt(self, stmt: WhileNode) -> None:
        """اجرای حلقه تعقیب شرطی: chase."""
        iterations = 0
        while True:
            self._begin_step()
            cond_val = self._force_sloth(self.visit_expr(stmt.condition))
            self._ensure_boolean(cond_val, stmt.condition.line, "chase")
            self._end_step(ExprStmtNode(line=stmt.condition.line, expr=stmt.condition))

            if not cond_val:
                break

            iterations += 1
            if iterations > self.max_loop_iterations:
                raise ExhaustionError(line=stmt.line)

            try:
                self._execute_block(stmt.body, "ChaseTerritory")
            except _TrapSignal:
                break
            except _LeapSignal:
                continue

    # ۳.۴. حلقه پیمایش بازه‌ای مهاجرت (Migrate Range Loop) {#3498db, 54}
    def _visit_migrate_stmt(self, stmt: MigrateNode) -> None:
        """اجرای حلقه مهاجرت عددی: migrate."""
        start_val = self._force_sloth(self.visit_expr(stmt.start_expr))
        end_val = self._force_sloth(self.visit_expr(stmt.end_expr))
        step_val = self._force_sloth(self.visit_expr(stmt.step_expr)) if stmt.step_expr is not None else 1

        if not isinstance(start_val, (int, float)) or isinstance(start_val, bool):
            raise CrossBreedingError("Elephant", infer_runtime_species(start_val), line=stmt.line)
        if not isinstance(end_val, (int, float)) or isinstance(end_val, bool):
            raise CrossBreedingError("Elephant", infer_runtime_species(end_val), line=stmt.line)
        if not isinstance(step_val, (int, float)) or isinstance(step_val, bool):
            raise CrossBreedingError("Elephant", infer_runtime_species(step_val), line=stmt.line)
        if step_val == 0:
            raise ExhaustionError(line=stmt.line, detail="گام حرکت (step) در حلقه migrate نمی‌تواند صفر باشد.")

        iter_species = "Ant" if isinstance(start_val, float) or isinstance(end_val, float) or isinstance(step_val, float) else "Elephant"

        migrate_scope = self.current_scope.create_child_territory("MigrateTerritory")
        prev_scope = self.current_scope
        self.current_scope = migrate_scope

        try:
            iter_entry = SymbolEntry(
                name=stmt.iterator_name,
                species_type=iter_species,
                scope_level=migrate_scope.scope_level,
                value=start_val,
                born_line=stmt.line,
            )
            migrate_scope.define(iter_entry, line=stmt.line)

            curr = start_val
            iterations = 0
            while (step_val > 0 and curr <= end_val) or (step_val < 0 and curr >= end_val):
                iterations += 1
                if iterations > self.max_loop_iterations:
                    raise ExhaustionError(line=stmt.line)

                iter_entry.value = curr
                iter_entry.hunger = 0

                try:
                    for s in stmt.body:
                        iter_entry.hunger = 0
                        self.visit_stmt(s)
                except _TrapSignal:
                    break
                except _LeapSignal:
                    pass

                curr = curr + step_val
        finally:
            self.current_scope = prev_scope

    # ۳.۵. تعریف گله و تابع کاربری (Pack Function Declaration) {#1abc9c, 15}
    def _visit_func_decl(self, stmt: FuncDeclNode) -> None:
        """ایجاد و ثبت شیء تابع گله‌ای همراه با ثبت کلوژر قلمرو."""
        pack_fn = PackFunction(decl=stmt, closure_scope=self.current_scope)
        entry = SymbolEntry(
            name=stmt.name,
            species_type="pack",
            scope_level=self.current_scope.scope_level,
            is_function=True,
            param_types=stmt.params,
            return_type=stmt.return_type,
            value=pack_fn,
            born_line=stmt.line,
        )
        self.current_scope.define(entry, line=stmt.line)

    # ۳.۶. مدیریت خطاها با ماجراجویی و کمین (Venture & Ambush Exception Handling) {#9b59b6, 36}
    def _visit_venture_stmt(self, stmt: VentureNode) -> None:
        """اجرای بلوک ماجراجویی همراه با کمین خطاها و پناهگاه امن."""
        try:
            self._execute_block(stmt.try_block, "VentureTerritory")
        except (_TrapSignal, _LeapSignal, _FetchSignal):
            raise
        except JungleError as err:
            handled = False
            for clause in stmt.ambush_clauses:
                if matches_error_type(err, clause.error_type):
                    handled = True
                    ambush_scope = self.current_scope.create_child_territory("AmbushTerritory")
                    prev_scope = self.current_scope
                    self.current_scope = ambush_scope
                    try:
                        if clause.binding_name:
                            ambush_scope.define(
                                SymbolEntry(
                                    name=clause.binding_name,
                                    species_type="Parrot",
                                    scope_level=ambush_scope.scope_level,
                                    value=str(err),
                                    born_line=clause.line,
                                )
                            )
                        for s in clause.body:
                            self.visit_stmt(s)
                    finally:
                        self.current_scope = prev_scope
                    break
            if not handled:
                raise
        finally:
            if stmt.shelter_block is not None:
                self._execute_block(stmt.shelter_block, "ShelterTerritory")

    # ۳.۷. اجرای محصور بلوک درون قلمرو جدید (Territory Block Execution) {#fa0, 10}
    def _execute_block(self, statements: List[StmtNode], territory_name: str) -> None:
        """اجرای ایمن مجموعه‌ای از دستورات درون یک قلمرو جدید."""
        child_scope = self.current_scope.create_child_territory(territory_name)
        prev_scope = self.current_scope
        self.current_scope = child_scope
        try:
            for s in statements:
                self.visit_stmt(s)
        finally:
            self.current_scope = prev_scope
# ==========================================

# ۴. الگوی پیمایشگر عبارات، عملگرهای محاسباتی و فراخوانی گله‌ها (Expression Visitors & Operations) {#1abc9c, 243}
# ==========================================
    # ۴.۱. ارزیابی عبارات اتمیک، آرایه‌ها، نقشه‌ها و عملگرهای یگانی (Expression Dispatcher & Literals) {#fa0, 76}
    def visit_expr(self, expr: ExprNode) -> Any:
        """ارزیابی گره‌های بیانی و استخراج مقادیر زمان اجرا."""
        if isinstance(expr, LiteralNode):
            return expr.value

        if isinstance(expr, IdentifierNode):
            entry = self.current_scope.lookup(expr.name, line=expr.line, reset_hunger=True)
            self._touched_entries.add(entry.name)
            return entry.value

        if isinstance(expr, ArrayLiteralNode):
            items = [self._force_sloth(self.visit_expr(el)) for el in expr.elements]
            return JungleHive(items)

        if isinstance(expr, MapLiteralNode):
            pairs = {}
            for k_node, v_node in expr.pairs:
                k = self._force_sloth(self.visit_expr(k_node))
                v = self._force_sloth(self.visit_expr(v_node))
                pairs[k] = v
            return JungleSpiderWeb(pairs)

        if isinstance(expr, SniffExprNode):
            prompt_str = ""
            if expr.prompt is not None:
                prompt_str = format_jungle_value(self._force_sloth(self.visit_expr(expr.prompt)))
            display_prompt = reshape_persian_text(prompt_str) if self.fix_bidi else prompt_str
            return self.input_provider(display_prompt)

        if isinstance(expr, UnaryOpNode):
            val = self._force_sloth(self.visit_expr(expr.operand))
            if expr.operator == "invert":
                self._ensure_boolean(val, expr.line, "invert")
                return not val
            if expr.operator == "graze":
                if not isinstance(val, (int, float)) or isinstance(val, bool):
                    raise CrossBreedingError("Elephant/Ant", infer_runtime_species(val), line=expr.line)
                return -val
            if expr.operator == "absorb":
                return self._perform_absorb("Elephant", val, expr.line)
            return val

        if isinstance(expr, BinaryOpNode):
            return self._visit_binary_op(expr)

        if isinstance(expr, IndexAccessNode):
            coll = self._force_sloth(self.visit_expr(expr.collection_expr))
            idx = self._force_sloth(self.visit_expr(expr.index_expr))
            if isinstance(expr.collection_expr, IdentifierNode):
                self._touched_entries.add(expr.collection_expr.name)

            if isinstance(coll, JungleHive):
                return coll.get(idx, line=expr.line)
            if isinstance(coll, JungleSpiderWeb):
                return coll.get(idx, line=expr.line)
            if isinstance(coll, str):
                if not isinstance(idx, int) or isinstance(idx, bool):
                    raise CrossBreedingError("Elephant", infer_runtime_species(idx), line=expr.line)
                if idx < 0 or idx >= len(coll):
                    raise CliffFallError(index=idx, size=len(coll), line=expr.line)
                return coll[idx]
            raise CrossBreedingError("Hive/SpiderWeb", infer_runtime_species(coll), line=expr.line)

        if isinstance(expr, MemberAccessNode):
            obj = self._force_sloth(self.visit_expr(expr.object_expr))
            if isinstance(expr.object_expr, IdentifierNode):
                self._touched_entries.add(expr.object_expr.name)
            if hasattr(obj, expr.member_name):
                return getattr(obj, expr.member_name)
            raise UnregisteredSpeciesError(f"{infer_runtime_species(obj)}.{expr.member_name}", line=expr.line)

        if isinstance(expr, CallExprNode):
            return self._visit_call_expr(expr)

        return None

    # ۴.۲. ارزیابی عملگرهای دوتایی منطقی، رابطه‌ای و حسابی (Binary Operations Evaluator) {#95c, 98}
    def _visit_binary_op(self, expr: BinaryOpNode) -> Any:
        """محاسبه عملگرهای دوتایی حسابی، منطقی و رابطه‌ای."""
        op = expr.operator

        # ارزیابی اتصال کوتاه عملگرهای منطقی
        if op == "packWith":
            left_val = self._force_sloth(self.visit_expr(expr.left))
            self._ensure_boolean(left_val, expr.line, "packWith")
            if not left_val:
                return False
            right_val = self._force_sloth(self.visit_expr(expr.right))
            self._ensure_boolean(right_val, expr.line, "packWith")
            return bool(left_val and right_val)

        if op == "eitherPath":
            left_val = self._force_sloth(self.visit_expr(expr.left))
            self._ensure_boolean(left_val, expr.line, "eitherPath")
            if left_val:
                return True
            right_val = self._force_sloth(self.visit_expr(expr.right))
            self._ensure_boolean(right_val, expr.line, "eitherPath")
            return bool(left_val or right_val)

        left_val = self._force_sloth(self.visit_expr(expr.left))
        right_val = self._force_sloth(self.visit_expr(expr.right))
        left_species = infer_runtime_species(left_val)
        right_species = infer_runtime_species(right_val)

        # عملگرهای برابری: twins (==) و strangers (!=)
        if op == "twins":
            if isinstance(left_val, bool) != isinstance(right_val, bool):
                raise CrossBreedingError(left_species, right_species, line=expr.line)
            return left_val == right_val

        if op == "strangers":
            if isinstance(left_val, bool) != isinstance(right_val, bool):
                raise CrossBreedingError(left_species, right_species, line=expr.line)
            return left_val != right_val

        # عملگرهای رابطه‌ای: alpha (>)، prey (<)، alphaOrTwin (>=) و preyOrTwin (<=)
        if op in ("alpha", "prey", "alphaOrTwin", "preyOrTwin"):
            if (
                isinstance(left_val, (int, float))
                and not isinstance(left_val, bool)
                and isinstance(right_val, (int, float))
                and not isinstance(right_val, bool)
            ) or (isinstance(left_val, str) and isinstance(right_val, str)):
                if op == "alpha":
                    return left_val > right_val
                if op == "prey":
                    return left_val < right_val
                if op == "alphaOrTwin":
                    return left_val >= right_val
                if op == "preyOrTwin":
                    return left_val <= right_val
            raise CrossBreedingError(left_species, right_species, line=expr.line)

        # عملگر زاد و ولد جمع: breed (+)
        if op == "breed":
            if isinstance(left_val, str) and isinstance(right_val, str):
                return left_val + right_val
            if isinstance(left_val, JungleHive) and isinstance(right_val, JungleHive):
                return JungleHive(left_val.items + right_val.items)
            if (
                isinstance(left_val, (int, float))
                and not isinstance(left_val, bool)
                and isinstance(right_val, (int, float))
                and not isinstance(right_val, bool)
            ):
                return left_val + right_val
            raise CrossBreedingError(left_species, right_species, line=expr.line)

        # سایر عملگرهای محاسباتی: تفریق، ضرب، تقسیم، باقیمانده و توان
        if (
            isinstance(left_val, (int, float))
            and not isinstance(left_val, bool)
            and isinstance(right_val, (int, float))
            and not isinstance(right_val, bool)
        ):
            if op == "graze":
                return left_val - right_val
            if op == "swarm":
                return left_val * right_val
            if op == "share":
                if right_val == 0:
                    raise JungleBlackholeError(line=expr.line, column=expr.column)
                if isinstance(left_val, int) and isinstance(right_val, int):
                    return left_val // right_val if left_val % right_val == 0 else left_val / right_val
                return left_val / right_val
            if op == "leftover":
                if right_val == 0:
                    raise JungleBlackholeError(line=expr.line, column=expr.column)
                return left_val % right_val
            if op == "evolve":
                return left_val ** right_val

        raise CrossBreedingError(left_species, right_species, line=expr.line)

    # ۴.۳. ارزیابی و اجرای فراخوانی توابع گله‌ای و توکار (Call Expression Evaluator) {#e67e22, 64}
    def _visit_call_expr(self, expr: CallExprNode) -> Any:
        """فراخوانی توابع گله‌ای و توابع کتابخانه‌ای توکار."""
        callee = self.visit_expr(expr.callee)
        args = [self._force_sloth(self.visit_expr(arg)) for arg in expr.args]

        if isinstance(callee, PackFunction):
            decl = callee.decl
            if len(args) != len(decl.params):
                raise PoacherTrapError(
                    line=expr.line,
                    column=expr.column,
                    detail=(
                        f"گله '{decl.name}' انتظار {len(decl.params)} رایحه (پارامتر) را دارد، "
                        f"اما {len(args)} مقدار ارسال شده است."
                    ),
                )

            if self.call_depth >= self.max_recursion_depth:
                raise ExhaustionError(
                    line=expr.line,
                    detail=f"عمق فراخوانی بازگشتی گله '{decl.name}' از حد مجاز ({self.max_recursion_depth}) فراتر رفت.",
                )

            func_scope = callee.closure_scope.create_child_territory(f"Pack_{decl.name}")
            for (p_type, p_name), arg_val in zip(decl.params, args):
                coerced = self._coerce_and_validate_type(p_type, arg_val, expr.line)
                func_scope.define(
                    SymbolEntry(
                        name=p_name,
                        species_type=p_type,
                        scope_level=func_scope.scope_level,
                        is_constant=(p_type == "Bear"),
                        value=coerced,
                        born_line=decl.line,
                    )
                )

            prev_scope = self.current_scope
            self.current_scope = func_scope
            self.call_depth += 1
            try:
                for s in decl.body:
                    self.visit_stmt(s)
            except _FetchSignal as ret:
                if decl.return_type != "Fossil" and ret.value is not None:
                    return self._coerce_and_validate_type(decl.return_type, ret.value, expr.line)
                return ret.value
            finally:
                self.call_depth -= 1
                self.current_scope = prev_scope

            return default_value_for_species(decl.return_type)

        if callable(callee):
            try:
                return callee(*args)
            except JungleError:
                raise
            except ZeroDivisionError:
                raise JungleBlackholeError(line=expr.line)
            except IndexError:
                raise CliffFallError(line=expr.line)

        raise PoacherTrapError(line=expr.line, detail=f"موجود '{callee}' یک گله (pack) قابل فراخوانی نیست.")
# ==========================================

# ۵. ارزیابی اجباری تنبل، تبدیل نژاد جذب و انطباق نوع‌های زمان اجرا (Sloth, Absorb & Coercion) {#e74c3c, 165}
# ==========================================
    # ۵.۱. ارزیابی اجباری تنبل تنبل‌ها (Sloth Thunk Forcing) {#fa0, 14}
    def _force_sloth(self, val: Any) -> Any:
        """ارزیابی اجباری عبارت تاخیری تنبل (SlothThunk) به محض نیاز در محاسبات."""
        while isinstance(val, SlothThunk):
            if not val.is_evaluated:
                prev_scope = self.current_scope
                self.current_scope = val.scope
                try:
                    val.cached_value = self.visit_expr(val.expr)
                    val.is_evaluated = True
                finally:
                    self.current_scope = prev_scope
            val = val.cached_value
        return val

    # ۵.۲. اعمال تبدیل نوع زیستی شکار و جذب (Food Chain Absorb Conversion) {#2ecc71, 41}
    def _perform_absorb(self, target_type: str, val: Any, line: int) -> Any:
        """اجرای تبدیل نوع با هرم زنجیره غذایی زیستی (absorb)."""
        source_type = infer_runtime_species(val)
        if isinstance(val, str) and len(val) == 1 and source_type == "Parrot" and target_type != "Woodpecker":
            pass

        if not can_absorb(target_type, source_type):
            raise FoodChainViolationError(target_type, source_type, line=line)

        try:
            if target_type in ("Elephant", "Bear"):
                if isinstance(val, bool):
                    return 1 if val else 0
                if isinstance(val, (int, float)):
                    return int(val)
                if isinstance(val, str):
                    if len(val) == 1 and not val.isdigit():
                        return ord(val)
                    return int(float(val.strip()))
            if target_type == "Parrot":
                return format_jungle_value(val)
            if target_type == "Woodpecker":
                if isinstance(val, bool):
                    return "1" if val else "0"
                s = str(val)
                return s[0] if s else "\0"
            if target_type == "Chameleon":
                if isinstance(val, (int, float)):
                    return val != 0
                if isinstance(val, str):
                    return val.lower() in ("awake", "true", "1")
                return bool(val)
            if target_type == "Ant":
                return float(val)
            if target_type == "Monkey":
                return val
        except (ValueError, TypeError):
            raise CrossBreedingError(target_type, source_type, line=line)

        return val

    # ۵.۳. اعتبارسنجی و انطباق نوع داده‌ای زمان اجرا (Runtime Type Validation & Coercion) {#3498db, 73}
    def _coerce_and_validate_type(self, target_type: str, val: Any, line: int) -> Any:
        """اعتبارسنجی انطباق نوع داده زمان اجرا با نوع اعلام‌شده برای متغیر یا پارامتر."""
        if target_type in ("Monkey", "Bear", "Sloth"):
            return val
        if target_type == "Fossil":
            return None

        actual_type = infer_runtime_species(val)

        if target_type == "Elephant":
            if isinstance(val, int) and not isinstance(val, bool):
                return val
            if isinstance(val, float) and val.is_integer():
                return int(val)
            raise CrossBreedingError("Elephant", actual_type, line=line)

        if target_type == "Ant":
            if isinstance(val, float):
                return val
            if isinstance(val, int) and not isinstance(val, bool):
                return float(val)
            raise CrossBreedingError("Ant", actual_type, line=line)

        if target_type == "Parrot":
            if isinstance(val, str):
                return val
            raise CrossBreedingError("Parrot", actual_type, line=line)

        if target_type == "Woodpecker":
            if isinstance(val, str) and len(val) == 1:
                return val
            raise CrossBreedingError("Woodpecker", actual_type, line=line)

        if target_type == "Chameleon":
            if isinstance(val, bool):
                return val
            raise CrossBreedingError("Chameleon", actual_type, line=line)

        if target_type == "Hive":
            if isinstance(val, JungleHive):
                return val
            if isinstance(val, list):
                return JungleHive(val)
            raise CrossBreedingError("Hive", actual_type, line=line)

        if target_type == "Swarm":
            if isinstance(val, JungleSwarm):
                return val
            if isinstance(val, JungleHive):
                return JungleSwarm(val.items)
            raise CrossBreedingError("Swarm", actual_type, line=line)

        if target_type == "SpiderWeb":
            if isinstance(val, JungleSpiderWeb):
                return val
            raise CrossBreedingError("SpiderWeb", actual_type, line=line)

        if target_type == "Anthill":
            if isinstance(val, JungleAnthill):
                return val
            if isinstance(val, JungleHive):
                return JungleAnthill(val.items)
            raise CrossBreedingError("Anthill", actual_type, line=line)

        if target_type == "MigrationLine":
            if isinstance(val, JungleMigrationLine):
                return val
            if isinstance(val, JungleHive):
                return JungleMigrationLine(val.items)
            raise CrossBreedingError("MigrationLine", actual_type, line=line)

        return val

    # ۵.۴. توابع کمکی اعتبارسنجی شرط و تبدیل ورودی (Boolean Validation & Console Input Conversion) {#95c, 31}
    def _ensure_boolean(self, val: Any, line: int, context: str) -> None:
        """اطمینان از بولی بودن مقدار ورودی در شروط منطقی."""
        if not isinstance(val, bool):
            raise CrossBreedingError(
                "Chameleon",
                infer_runtime_species(val),
                line=line,
                detail=f"در '{context}' مقدار شرط باید از گونه Chameleon (Awake/Asleep) باشد.",
            )

    def _convert_input_to_species(self, species: str, raw: str, line: int) -> Any:
        """تبدیل رشته خام ورودی دریافتی از کنسول به گونه مقصد."""
        s = raw.strip().replace("ï»¿", "").replace("\ufeff", "")
        try:
            if species == "Elephant":
                return int(s)
            if species == "Ant":
                return float(s)
            if species == "Chameleon":
                if s in ("Awake", "true", "True", "1"):
                    return True
                if s in ("Asleep", "false", "False", "0"):
                    return False
                raise CrossBreedingError("Chameleon", "Parrot", line=line)
            if species == "Woodpecker":
                if len(raw) >= 1:
                    return raw[0]
                return "\0"
            return s
        except ValueError:
            raise CrossBreedingError(species, "Parrot", line=line, detail=f"ورودی '{raw}' قابل تبدیل به گونه '{species}' نیست.")
# ==========================================

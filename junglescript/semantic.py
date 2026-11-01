"""
JungleScript (بیشه) - Phase 3: Semantic Analyzer (تحلیل‌گر معنایی)
Performs static type checking, symbol table population, territorial scope validation,
Bear constant immutability checks, Chameleon condition checks, and Food Chain absorb rules.
"""

from typing import List, Optional, Set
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
from .symbol_table import SymbolEntry, TerritoryScope, can_absorb


NUMERIC_TYPES = {"Elephant", "Ant"}
COLLECTION_TYPES = {"Hive", "Swarm", "SpiderWeb", "Anthill", "MigrationLine"}
DYNAMIC_TYPES = {"Monkey", "Sloth"}


# Built-in functions available globally or via `safari <Zone>`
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
        "pi": ("Ant", None),  # Constant
        "e": ("Ant", None),   # Constant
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


class SemanticAnalyzer:
    """
    Phase 3: Semantic Analyzer (تحلیل‌گر معنایی) for JungleScript (بیشه).
    Walks the AST, builds the Scope Tree (TerritoryScope), and validates all semantic rules.
    """

    def __init__(self) -> None:
        self.global_scope = TerritoryScope(scope_level=0, territory_name="GlobalJungle")
        self.current_scope = self.global_scope
        self.weather_mode = "Sunny"
        self.loop_depth = 0
        self.crossroads_depth = 0
        self.current_func_return_type: Optional[str] = None
        self.warnings: List[str] = []
        self._register_global_builtins()

    def _register_global_builtins(self) -> None:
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

    def _register_safari_zone(self, zone_name: str, line: int) -> None:
        if zone_name not in SAFARI_ZONE_SIGNATURES:
            raise UnregisteredSpeciesError(zone_name, line=line)
        for name, (ret_type, params) in SAFARI_ZONE_SIGNATURES[zone_name].items():
            if self.global_scope.try_lookup(name) is not None:
                continue
            if params is None:
                # Constant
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
        self.weather_mode = program.weather_mode
        for stmt in program.statements:
            self._analyze_stmt(stmt)
        return self.global_scope

    # ========================================================================
    # Statement Analysis
    # ========================================================================

    def _analyze_stmt(self, stmt: StmtNode) -> None:
        if isinstance(stmt, WeatherPragmaNode):
            self.weather_mode = stmt.mode
            return

        if isinstance(stmt, SafariImportNode):
            self._register_safari_zone(stmt.zone_name, stmt.line)
            return

        if isinstance(stmt, VarDeclNode):
            self._analyze_var_decl(stmt)
            return

        if isinstance(stmt, AssignmentNode):
            self._analyze_assignment(stmt)
            return

        if isinstance(stmt, ExtinctNode):
            entry = self.current_scope.lookup(stmt.name, line=stmt.line)
            if entry.is_constant:
                raise AngryBearError(stmt.name, line=stmt.line)
            if entry.scope_level == self.current_scope.scope_level:
                self.current_scope.mark_extinct(stmt.name, line=stmt.line, reason="extinct")
            return

        if isinstance(stmt, IOStmtNode):
            if stmt.kind in ("sniff", "listen") and stmt.target_ident:
                entry = self.current_scope.lookup(stmt.target_ident, line=stmt.line, reset_hunger=True)
                if entry.is_constant:
                    raise AngryBearError(stmt.target_ident, line=stmt.line)
            else:
                for expr in stmt.expressions:
                    self._analyze_expr(expr)
            return

        if isinstance(stmt, TerritoryBlockNode):
            self._enter_territory("TerritoryBlock")
            try:
                for s in stmt.statements:
                    self._analyze_stmt(s)
            finally:
                self._exit_territory()
            return

        if isinstance(stmt, IfNode):
            cond_type = self._analyze_expr(stmt.condition)
            self._require_chameleon_condition(cond_type, stmt.condition.line, "hunt")

            self._enter_territory("HuntTerritory")
            try:
                for s in stmt.then_branch:
                    self._analyze_stmt(s)
            finally:
                self._exit_territory()

            for stalk_cond, stalk_body in stmt.stalk_branches:
                sc_type = self._analyze_expr(stalk_cond)
                self._require_chameleon_condition(sc_type, stalk_cond.line, "stalk")
                self._enter_territory("StalkTerritory")
                try:
                    for s in stalk_body:
                        self._analyze_stmt(s)
                finally:
                    self._exit_territory()

            if stmt.flee_branch is not None:
                self._enter_territory("FleeTerritory")
                try:
                    for s in stmt.flee_branch:
                        self._analyze_stmt(s)
                finally:
                    self._exit_territory()
            return

        if isinstance(stmt, CrossroadsNode):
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

        if isinstance(stmt, WhileNode):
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
            if self.loop_depth == 0 and self.crossroads_depth == 0:
                raise PoacherTrapError(
                    line=stmt.line,
                    column=stmt.column,
                    detail="دستور 'trap' (تله/خروج) فقط در داخل حلقه‌ها (chase/migrate) یا چهارراه (crossroads) مجاز است.",
                )
            return

        if isinstance(stmt, LeapNode):
            if self.loop_depth == 0:
                raise PoacherTrapError(
                    line=stmt.line,
                    column=stmt.column,
                    detail="دستور 'leap' (پرش به تکرار بعد) فقط در داخل حلقه‌ها (chase/migrate) مجاز است.",
                )
            return

        if isinstance(stmt, FuncDeclNode):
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

    def _analyze_var_decl(self, stmt: VarDeclNode) -> None:
        init_type: Optional[str] = None
        target_effective = stmt.underlying_type or stmt.var_type

        if stmt.initializer is not None:
            if isinstance(stmt.initializer, UnaryOpNode) and stmt.initializer.operator == "absorb":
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

    def _analyze_assignment(self, stmt: AssignmentNode) -> None:
        if isinstance(stmt.target, IdentifierNode):
            entry = self.current_scope.lookup(stmt.target.name, line=stmt.line, reset_hunger=True)
            if entry.is_constant:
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

    # ========================================================================
    # Expression Analysis & Type Inference
    # ========================================================================

    def _analyze_expr(
        self,
        expr: ExprNode,
        allow_single_char_as_woodpecker: bool = False,
    ) -> str:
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
                # Standalone absorb expression returns Monkey (checked against target in VarDecl/Assignment)
                return "Monkey"
            return op_type

        if isinstance(expr, BinaryOpNode):
            left_t = self._analyze_expr(expr.left)
            right_t = self._analyze_expr(expr.right)
            op = expr.operator

            # Logical operators: packWith (&&), eitherPath (||)
            if op in ("packWith", "eitherPath"):
                if left_t not in {"Chameleon"} | DYNAMIC_TYPES:
                    raise CrossBreedingError("Chameleon", left_t, line=expr.line)
                if right_t not in {"Chameleon"} | DYNAMIC_TYPES:
                    raise CrossBreedingError("Chameleon", right_t, line=expr.line)
                return "Chameleon"

            # Equality operators: twins (==), strangers (!=)
            if op in ("twins", "strangers"):
                if not self._are_types_comparable(left_t, right_t, equality=True):
                    raise CrossBreedingError(left_t, right_t, line=expr.line)
                return "Chameleon"

            # Relational operators: alpha (>), prey (<), alphaOrTwin (>=), preyOrTwin (<=)
            if op in ("alpha", "prey", "alphaOrTwin", "preyOrTwin"):
                if not self._are_types_comparable(left_t, right_t, equality=False):
                    raise CrossBreedingError(left_t, right_t, line=expr.line)
                return "Chameleon"

            # Arithmetic operators: breed (+), graze (-), swarm (*), share (/), leftover (%), evolve (^)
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
                    # Validate argument count and types if fixed signature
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

    # ========================================================================
    # Helper Rules
    # ========================================================================

    def _require_chameleon_condition(self, cond_type: str, line: int, keyword: str) -> None:
        if cond_type not in {"Chameleon"} | DYNAMIC_TYPES:
            raise CrossBreedingError(
                "Chameleon",
                cond_type,
                line=line,
                detail=f"عبارت داخل دستور '{keyword}' باید از نوع Chameleon (مقادیر Awake یا Asleep) باشد.",
            )

    def _are_types_compatible(self, target_type: str, value_type: str) -> bool:
        if target_type == value_type:
            return True
        if target_type in DYNAMIC_TYPES or value_type in DYNAMIC_TYPES:
            return True
        if target_type == "Bear":
            return True
        # Allow initializing Swarm, Anthill, MigrationLine from an array literal `[...]` (inferred as Hive)
        if target_type in {"Swarm", "Anthill", "MigrationLine"} and value_type == "Hive":
            return True
        return False

    def _are_types_comparable(self, left_t: str, right_t: str, equality: bool = False) -> bool:
        if left_t == right_t:
            return True
        if left_t in DYNAMIC_TYPES or right_t in DYNAMIC_TYPES:
            return True
        if left_t in NUMERIC_TYPES and right_t in NUMERIC_TYPES:
            return True
        if equality and (left_t == "Fossil" or right_t == "Fossil"):
            return True
        return False

    def _enter_territory(self, name: str) -> None:
        self.current_scope = self.current_scope.create_child_territory(name)

    def _exit_territory(self) -> None:
        if self.current_scope.parent is not None:
            self.current_scope = self.current_scope.parent

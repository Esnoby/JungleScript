"""
JungleScript (بیشه) - Phase 2: Abstract Syntax Tree (AST) Node Definitions
"""

from dataclasses import dataclass, field
from typing import Any, List, Optional, Tuple


@dataclass
class ASTNode:
    line: int = 1
    column: int = 1


# ============================================================================
# Expressions (عبارات)
# ============================================================================

@dataclass
class ExprNode(ASTNode):
    pass


@dataclass
class LiteralNode(ExprNode):
    value: Any = None
    type_name: str = "Fossil"  # Elephant, Ant, Parrot, Woodpecker, Chameleon, Fossil


@dataclass
class IdentifierNode(ExprNode):
    name: str = ""


@dataclass
class BinaryOpNode(ExprNode):
    left: ExprNode = field(default_factory=ExprNode)
    operator: str = ""  # breed, graze, swarm, share, leftover, evolve, twins, strangers, alpha, prey, alphaOrTwin, preyOrTwin, packWith, eitherPath
    right: ExprNode = field(default_factory=ExprNode)


@dataclass
class UnaryOpNode(ExprNode):
    operator: str = ""  # invert, absorb, graze
    operand: ExprNode = field(default_factory=ExprNode)


@dataclass
class CallExprNode(ExprNode):
    callee: ExprNode = field(default_factory=ExprNode)
    args: List[ExprNode] = field(default_factory=list)


@dataclass
class MemberAccessNode(ExprNode):
    object_expr: ExprNode = field(default_factory=ExprNode)
    member_name: str = ""


@dataclass
class IndexAccessNode(ExprNode):
    collection_expr: ExprNode = field(default_factory=ExprNode)
    index_expr: ExprNode = field(default_factory=ExprNode)


@dataclass
class ArrayLiteralNode(ExprNode):
    elements: List[ExprNode] = field(default_factory=list)


@dataclass
class MapLiteralNode(ExprNode):
    pairs: List[Tuple[ExprNode, ExprNode]] = field(default_factory=list)


@dataclass
class SniffExprNode(ExprNode):
    prompt: Optional[ExprNode] = None


# ============================================================================
# Statements (دستورات)
# ============================================================================

@dataclass
class StmtNode(ASTNode):
    pass


@dataclass
class WeatherPragmaNode(StmtNode):
    mode: str = "Sunny"  # Sunny, Foggy, Stormy


@dataclass
class SafariImportNode(StmtNode):
    zone_name: str = ""  # RiverZone, SkyZone, DeepCave


@dataclass
class VarDeclNode(StmtNode):
    var_type: str = "Monkey"
    underlying_type: Optional[str] = None  # Used when Bear wraps an explicit type
    name: str = ""
    initializer: Optional[ExprNode] = None
    is_migratory: bool = False
    is_constant: bool = False


@dataclass
class AssignmentNode(StmtNode):
    target: ExprNode = field(default_factory=ExprNode)  # IdentifierNode or IndexAccessNode
    value: ExprNode = field(default_factory=ExprNode)


@dataclass
class ExtinctNode(StmtNode):
    name: str = ""


@dataclass
class IOStmtNode(StmtNode):
    kind: str = "chirp"  # chirp, roar, sniff, listen
    expressions: List[ExprNode] = field(default_factory=list)
    target_ident: Optional[str] = None


@dataclass
class TerritoryBlockNode(StmtNode):
    statements: List[StmtNode] = field(default_factory=list)


@dataclass
class IfNode(StmtNode):
    condition: ExprNode = field(default_factory=ExprNode)
    then_branch: List[StmtNode] = field(default_factory=list)
    stalk_branches: List[Tuple[ExprNode, List[StmtNode]]] = field(default_factory=list)
    flee_branch: Optional[List[StmtNode]] = None


@dataclass
class CrossroadsNode(StmtNode):
    expr: ExprNode = field(default_factory=ExprNode)
    trails: List[Tuple[ExprNode, List[StmtNode]]] = field(default_factory=list)
    wilderness_branch: Optional[List[StmtNode]] = None


@dataclass
class WhileNode(StmtNode):
    condition: ExprNode = field(default_factory=ExprNode)
    body: List[StmtNode] = field(default_factory=list)


@dataclass
class MigrateNode(StmtNode):
    iterator_name: str = ""
    start_expr: ExprNode = field(default_factory=ExprNode)
    end_expr: ExprNode = field(default_factory=ExprNode)
    step_expr: Optional[ExprNode] = None
    body: List[StmtNode] = field(default_factory=list)


@dataclass
class TrapNode(StmtNode):
    pass


@dataclass
class LeapNode(StmtNode):
    pass


@dataclass
class FuncDeclNode(StmtNode):
    return_type: str = "Fossil"
    name: str = ""
    params: List[Tuple[str, str]] = field(default_factory=list)  # List of (param_type, param_name)
    body: List[StmtNode] = field(default_factory=list)


@dataclass
class ReturnNode(StmtNode):
    value: Optional[ExprNode] = None


@dataclass
class AmbushClause:
    error_type: Optional[str] = None
    binding_name: Optional[str] = None
    body: List[StmtNode] = field(default_factory=list)
    line: int = 1


@dataclass
class VentureNode(StmtNode):
    try_block: List[StmtNode] = field(default_factory=list)
    ambush_clauses: List[AmbushClause] = field(default_factory=list)
    shelter_block: Optional[List[StmtNode]] = None


@dataclass
class ExprStmtNode(StmtNode):
    expr: ExprNode = field(default_factory=ExprNode)


@dataclass
class ProgramNode(ASTNode):
    weather_mode: str = "Sunny"
    imports: List[SafariImportNode] = field(default_factory=list)
    statements: List[StmtNode] = field(default_factory=list)
    has_sunrise: bool = True
    has_sunset: bool = True

"""
JungleScript (بیشه) - Complete Compiler & Interpreter Package
Implements Phase 1 (Lexer), Phase 2 (Parser & AST), Phase 3 (Semantic Analyzer & Symbol Table),
and Phase 4 (AST Evaluator / Interpreter with Survival of the Fittest GC).
"""

import io
from typing import Any, Callable, Dict, Optional, TextIO
from .ast_nodes import ProgramNode
from .errors import (
    AlienCreatureError,
    AngryBearError,
    BlackholeError,
    CliffFallError,
    CrossBreedingError,
    DuplicateSpeciesError,
    ExhaustionError,
    FoodChainViolationError,
    JungleBlackholeError,
    JungleError,
    PoacherTrapError,
    StormyWeatherError,
    UnregisteredSpeciesError,
)
from .interpreter import Interpreter
from .lexer import Lexer
from .parser import Parser
from .semantic import SemanticAnalyzer
from .symbol_table import FOOD_CHAIN_RANK, SymbolEntry, TerritoryScope, can_absorb
from .tokens import KEYWORDS, Token, TokenCategory, TokenType


__version__ = "1.0.0"


def run_jungle_code(
    source: str,
    stdout: Optional[TextIO] = None,
    stderr: Optional[TextIO] = None,
    input_provider: Optional[Callable[[str], str]] = None,
    require_sunrise: bool = False,
    weather_override: Optional[str] = None,
    starvation_limit: int = 10,
    enable_gc: bool = True,
    max_loop_iterations: int = 100_000,
) -> Dict[str, Any]:
    """
    Compiles and executes JungleScript (بیشه) source code through all 4 phases:
      1. Lexical Analysis (Lexer)
      2. Syntax Analysis & AST Construction (Parser)
      3. Semantic Analysis & Jungle Registry Table (SemanticAnalyzer)
      4. AST Evaluation & Survival of the Fittest GC (Interpreter)
    """
    out_buf = stdout if stdout is not None else io.StringIO()
    err_buf = stderr if stderr is not None else io.StringIO()

    # Phase 1: Lexical Analysis
    lexer = Lexer(source)
    tokens = lexer.tokenize()

    # Phase 2: Syntax Analysis (Recursive Descent Parser)
    parser = Parser(tokens, require_sunrise=require_sunrise)
    program: ProgramNode = parser.parseProgram()

    if weather_override in ("Sunny", "Foggy", "Stormy"):
        program.weather_mode = weather_override

    # Phase 3: Semantic Analysis & Scope Tree
    semantic = SemanticAnalyzer()
    semantic_scope = semantic.analyze(program)

    # Phase 4: AST Evaluator / Interpreter
    interpreter = Interpreter(
        stdout=out_buf,
        stderr=err_buf,
        input_provider=input_provider,
        starvation_limit=starvation_limit,
        enable_gc=enable_gc,
        max_loop_iterations=max_loop_iterations,
    )
    result = interpreter.interpret(program)
    result["tokens"] = tokens
    result["ast"] = program
    result["semantic_scope"] = semantic_scope
    result["runtime_scope"] = interpreter.global_scope
    if isinstance(out_buf, io.StringIO):
        result["stdout_text"] = out_buf.getvalue()
    if isinstance(err_buf, io.StringIO):
        result["stderr_text"] = err_buf.getvalue()
    return result


__all__ = [
    "Lexer",
    "Parser",
    "SemanticAnalyzer",
    "Interpreter",
    "Token",
    "TokenType",
    "TokenCategory",
    "KEYWORDS",
    "ProgramNode",
    "SymbolEntry",
    "TerritoryScope",
    "FOOD_CHAIN_RANK",
    "can_absorb",
    "run_jungle_code",
    "JungleError",
    "AlienCreatureError",
    "PoacherTrapError",
    "UnregisteredSpeciesError",
    "CrossBreedingError",
    "AngryBearError",
    "FoodChainViolationError",
    "DuplicateSpeciesError",
    "JungleBlackholeError",
    "BlackholeError",
    "ExhaustionError",
    "CliffFallError",
    "StormyWeatherError",
]

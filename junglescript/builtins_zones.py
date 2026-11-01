"""
JungleScript (بیشه) - Biological Collection Data Structures, Sloth Lazy Thunk,
and Safari Biome Libraries (RiverZone, SkyZone, DeepCave).
"""

import math
import os
import random
from collections import deque
from typing import Any, Callable, Dict, Iterable, List, Optional
from .ast_nodes import ExprNode
from .errors import CliffFallError, CrossBreedingError, JungleBlackholeError
from .symbol_table import TerritoryScope


# ============================================================================
# 1. Lazy Evaluation Container: Sloth (تنبل)
# ============================================================================

class SlothThunk:
    """
    Represents a Sloth (تنبل) lazy-evaluated value.
    The expression is NOT evaluated until it is needed in a vital calculation or I/O.
    """

    def __init__(self, expr: ExprNode, scope: TerritoryScope) -> None:
        self.expr = expr
        self.scope = scope
        self.is_evaluated = False
        self.cached_value: Any = None

    def __repr__(self) -> str:
        if self.is_evaluated:
            return f"Sloth(evaluated={self.cached_value!r})"
        return "Sloth(<sleeping / unevaluated>)"


# ============================================================================
# 2. Composite Ecosystem Data Structures (ساختارهای داده ترکیبی)
# ============================================================================

class JungleHive:
    """Hive (کندو) - Dynamic Array / List with hexagonal index cells."""

    def __init__(self, items: Optional[Iterable[Any]] = None) -> None:
        self.items: List[Any] = list(items) if items is not None else []

    def get(self, index: int, line: Optional[int] = None) -> Any:
        if not isinstance(index, int) or isinstance(index, bool):
            raise CrossBreedingError("Elephant", type(index).__name__, line=line)
        if index < 0 or index >= len(self.items):
            raise CliffFallError(index=index, size=len(self.items), line=line)
        return self.items[index]

    def set(self, index: int, value: Any, line: Optional[int] = None) -> None:
        if not isinstance(index, int) or isinstance(index, bool):
            raise CrossBreedingError("Elephant", type(index).__name__, line=line)
        if index < 0 or index >= len(self.items):
            raise CliffFallError(index=index, size=len(self.items), line=line)
        self.items[index] = value

    def push(self, value: Any) -> int:
        self.items.append(value)
        return len(self.items)

    def add(self, value: Any) -> int:
        return self.push(value)

    def pop(self, line: Optional[int] = None) -> Any:
        if not self.items:
            raise CliffFallError(index=0, size=0, line=line)
        return self.items.pop()

    def removeAt(self, index: int, line: Optional[int] = None) -> Any:
        if index < 0 or index >= len(self.items):
            raise CliffFallError(index=index, size=len(self.items), line=line)
        return self.items.pop(index)

    def contains(self, value: Any) -> bool:
        return value in self.items

    def size(self) -> int:
        return len(self.items)

    def __len__(self) -> int:
        return len(self.items)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, JungleHive):
            return self.items == other.items
        if isinstance(other, list):
            return self.items == other
        return False

    def __repr__(self) -> str:
        return "[" + ", ".join(format_jungle_value(x) for x in self.items) + "]"


class JungleSwarm:
    """
    Swarm (دسته حشرات / گله پرندگان) - Set of unique elements.
    Duplicate elements are immediately swallowed and ignored upon entry.
    """

    def __init__(self, items: Optional[Iterable[Any]] = None) -> None:
        self.items: List[Any] = []
        if items is not None:
            for item in items:
                self.add(item)

    def add(self, value: Any) -> bool:
        if value not in self.items:
            self.items.append(value)
            return True
        return False

    def push(self, value: Any) -> bool:
        return self.add(value)

    def remove(self, value: Any, line: Optional[int] = None) -> bool:
        if value in self.items:
            self.items.remove(value)
            return True
        return False

    def contains(self, value: Any) -> bool:
        return value in self.items

    def has(self, value: Any) -> bool:
        return value in self.items

    def size(self) -> int:
        return len(self.items)

    def toHive(self) -> JungleHive:
        return JungleHive(self.items)

    def __len__(self) -> int:
        return len(self.items)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, JungleSwarm):
            return len(self.items) == len(other.items) and all(x in other.items for x in self.items)
        return False

    def __repr__(self) -> str:
        return "Swarm{" + ", ".join(format_jungle_value(x) for x in self.items) + "}"


class JungleSpiderWeb:
    """SpiderWeb (تار عنکبوت) - Key-Value Hash Table / Map."""

    def __init__(self, pairs: Optional[Dict[Any, Any]] = None) -> None:
        self.map: Dict[Any, Any] = dict(pairs) if pairs is not None else {}

    def get(self, key: Any, line: Optional[int] = None) -> Any:
        if key not in self.map:
            raise CliffFallError(index=key, size=len(self.map), line=line)
        return self.map[key]

    def set(self, key: Any, value: Any) -> None:
        self.map[key] = value

    def put(self, key: Any, value: Any) -> None:
        self.map[key] = value

    def has(self, key: Any) -> bool:
        return key in self.map

    def contains(self, key: Any) -> bool:
        return key in self.map

    def remove(self, key: Any, line: Optional[int] = None) -> Any:
        if key not in self.map:
            raise CliffFallError(index=key, size=len(self.map), line=line)
        return self.map.pop(key)

    def keys(self) -> JungleHive:
        return JungleHive(self.map.keys())

    def values(self) -> JungleHive:
        return JungleHive(self.map.values())

    def size(self) -> int:
        return len(self.map)

    def __len__(self) -> int:
        return len(self.map)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, JungleSpiderWeb):
            return self.map == other.map
        return False

    def __repr__(self) -> str:
        inner = ", ".join(
            f"{format_jungle_value(k)}: {format_jungle_value(v)}" for k, v in self.map.items()
        )
        return "{" + inner + "}"


class JungleAnthill:
    """
    Anthill (لانه مورچه) - Stack (LIFO: Last-In, First-Out).
    The last ant entering the tunnel is the first ant to exit.
    """

    def __init__(self, items: Optional[Iterable[Any]] = None) -> None:
        self.stack: List[Any] = list(items) if items is not None else []

    def push(self, value: Any) -> int:
        self.stack.append(value)
        return len(self.stack)

    def enter(self, value: Any) -> int:
        return self.push(value)

    def pop(self, line: Optional[int] = None) -> Any:
        if not self.stack:
            raise CliffFallError(index=-1, size=0, line=line)
        return self.stack.pop()

    def exit(self, line: Optional[int] = None) -> Any:
        return self.pop(line=line)

    def peek(self, line: Optional[int] = None) -> Any:
        if not self.stack:
            raise CliffFallError(index=-1, size=0, line=line)
        return self.stack[-1]

    def top(self, line: Optional[int] = None) -> Any:
        return self.peek(line=line)

    def isEmpty(self) -> bool:
        return len(self.stack) == 0

    def size(self) -> int:
        return len(self.stack)

    def __len__(self) -> int:
        return len(self.stack)

    def __repr__(self) -> str:
        return "Anthill[" + ", ".join(format_jungle_value(x) for x in self.stack) + "]"


class JungleMigrationLine:
    """
    MigrationLine (صف مهاجرت) - Queue (FIFO: First-In, First-Out).
    The first animal entering the migration line reaches the destination first.
    """

    def __init__(self, items: Optional[Iterable[Any]] = None) -> None:
        self.queue: deque = deque(items) if items is not None else deque()

    def enqueue(self, value: Any) -> int:
        self.queue.append(value)
        return len(self.queue)

    def join(self, value: Any) -> int:
        return self.enqueue(value)

    def push(self, value: Any) -> int:
        return self.enqueue(value)

    def dequeue(self, line: Optional[int] = None) -> Any:
        if not self.queue:
            raise CliffFallError(index=0, size=0, line=line)
        return self.queue.popleft()

    def leave(self, line: Optional[int] = None) -> Any:
        return self.dequeue(line=line)

    def pop(self, line: Optional[int] = None) -> Any:
        return self.dequeue(line=line)

    def front(self, line: Optional[int] = None) -> Any:
        if not self.queue:
            raise CliffFallError(index=0, size=0, line=line)
        return self.queue[0]

    def peek(self, line: Optional[int] = None) -> Any:
        return self.front(line=line)

    def isEmpty(self) -> bool:
        return len(self.queue) == 0

    def size(self) -> int:
        return len(self.queue)

    def __len__(self) -> int:
        return len(self.queue)

    def __repr__(self) -> str:
        return "MigrationLine[" + ", ".join(format_jungle_value(x) for x in self.queue) + "]"


# ============================================================================
# 3. Value Formatting & Type Inference Helpers
# ============================================================================

def format_jungle_value(val: Any) -> str:
    """Formats a runtime value into its thematic JungleScript representation."""
    if val is None:
        return "Fossil"
    if isinstance(val, bool):
        return "Awake" if val else "Asleep"
    if isinstance(val, (JungleHive, JungleSwarm, JungleSpiderWeb, JungleAnthill, JungleMigrationLine, SlothThunk)):
        return repr(val)
    return str(val)


def infer_runtime_species(val: Any) -> str:
    """Returns the JungleScript species name for a Python runtime value."""
    if val is None:
        return "Fossil"
    if isinstance(val, SlothThunk):
        return "Sloth"
    if isinstance(val, bool):
        return "Chameleon"
    if isinstance(val, int):
        return "Elephant"
    if isinstance(val, float):
        return "Ant"
    if isinstance(val, str):
        return "Parrot"
    if isinstance(val, JungleHive):
        return "Hive"
    if isinstance(val, JungleSwarm):
        return "Swarm"
    if isinstance(val, JungleSpiderWeb):
        return "SpiderWeb"
    if isinstance(val, JungleAnthill):
        return "Anthill"
    if isinstance(val, JungleMigrationLine):
        return "MigrationLine"
    return "Monkey"


def default_value_for_species(species: str) -> Any:
    """Returns the default value when a creature is born without an initial `feed`."""
    defaults = {
        "Elephant": 0,
        "Ant": 0.0,
        "Parrot": "",
        "Woodpecker": "\0",
        "Chameleon": False,
        "Monkey": None,
        "Sloth": None,
        "Bear": 0,
        "Fossil": None,
        "Hive": None,
        "Swarm": None,
        "SpiderWeb": None,
        "Anthill": None,
        "MigrationLine": None,
    }
    if species == "Hive":
        return JungleHive()
    if species == "Swarm":
        return JungleSwarm()
    if species == "SpiderWeb":
        return JungleSpiderWeb()
    if species == "Anthill":
        return JungleAnthill()
    if species == "MigrationLine":
        return JungleMigrationLine()
    return defaults.get(species, None)


# ============================================================================
# 4. Safari Biome Modules (RiverZone, SkyZone, DeepCave)
# ============================================================================

def get_safari_zone_exports(zone_name: str, open_files_tracker: List[str]) -> Dict[str, Any]:
    """Returns the runtime functions and constants exported by a Safari Zone."""
    if zone_name == "RiverZone":
        return {
            "pi": math.pi,
            "e": math.e,
            "sqrt": lambda x: float(math.sqrt(x)),
            "abs": lambda x: abs(x),
            "sin": lambda x: float(math.sin(x)),
            "cos": lambda x: float(math.cos(x)),
            "tan": lambda x: float(math.tan(x)),
            "floor": lambda x: int(math.floor(x)),
            "ceil": lambda x: int(math.ceil(x)),
            "round": lambda x: int(round(x)),
            "min": lambda a, b: min(a, b),
            "max": lambda a, b: max(a, b),
            "log": lambda x: float(math.log(x)),
            "random": lambda: float(random.random()),
        }

    if zone_name == "SkyZone":
        return {
            "upper": lambda s: str(s).upper(),
            "lower": lambda s: str(s).lower(),
            "trim": lambda s: str(s).strip(),
            "split": lambda s, sep=" ": JungleHive(str(s).split(str(sep))),
            "join": lambda hive, sep="": str(sep).join(
                format_jungle_value(x) for x in (hive.items if isinstance(hive, JungleHive) else list(hive))
            ),
            "replace": lambda s, old, new: str(s).replace(str(old), str(new)),
            "contains": lambda s, sub: str(sub) in str(s),
            "startsWith": lambda s, prefix: str(s).startswith(str(prefix)),
            "endsWith": lambda s, suffix: str(s).endswith(str(suffix)),
            "subParrot": lambda s, start, end: str(s)[int(start) : int(end)],
            "charAt": lambda s, idx: _safe_char_at(str(s), int(idx)),
        }

    if zone_name == "DeepCave":
        def _write_cave(path: str, content: str) -> bool:
            open_files_tracker.append(str(path))
            with open(str(path), "w", encoding="utf-8") as f:
                f.write(str(content))
            return True

        def _read_cave(path: str) -> str:
            open_files_tracker.append(str(path))
            if not os.path.exists(str(path)):
                raise CliffFallError(index=str(path), size=0)
            with open(str(path), "r", encoding="utf-8") as f:
                return f.read()

        def _append_cave(path: str, content: str) -> bool:
            open_files_tracker.append(str(path))
            with open(str(path), "a", encoding="utf-8") as f:
                f.write(str(content))
            return True

        def _cave_exists(path: str) -> bool:
            return os.path.exists(str(path))

        def _delete_cave(path: str) -> bool:
            if os.path.exists(str(path)):
                os.remove(str(path))
                return True
            return False

        return {
            "writeCave": _write_cave,
            "readCave": _read_cave,
            "appendCave": _append_cave,
            "caveExists": _cave_exists,
            "deleteCave": _delete_cave,
        }

    return {}


def _safe_char_at(text: str, idx: int) -> str:
    if idx < 0 or idx >= len(text):
        raise CliffFallError(index=idx, size=len(text))
    return text[idx]

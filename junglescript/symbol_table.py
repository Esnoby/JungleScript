"""
JungleScript (بیشه) - Phase 3: Jungle Registry Table & Territorial Scope Tree
(جدول نمادها / جدول ثبت گونه‌های جنگل و درخت محدوده دید قلمرویی)
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
from .errors import AngryBearError, DuplicateSpeciesError, UnregisteredSpeciesError


# Food Chain Size Hierarchy (زنجیره غذایی برای تبدیل نوع با absorb)
FOOD_CHAIN_RANK: Dict[str, float] = {
    "Bear": 6.0,
    "Monkey": 5.0,
    "Elephant": 4.0,
    "Parrot": 3.0,
    "Woodpecker": 2.0,
    "Chameleon": 1.5,
    "Ant": 1.0,
    "Fossil": 0.0,
}


def can_absorb(target_type: str, source_type: str) -> bool:
    """
    Returns True if `target_type` is higher or equal in the biological food chain
    than `source_type` (a larger creature can absorb a smaller one).
    """
    if target_type in ("Monkey", "Bear") or source_type == "Monkey":
        return True
    t_rank = FOOD_CHAIN_RANK.get(target_type, -1.0)
    s_rank = FOOD_CHAIN_RANK.get(source_type, -1.0)
    if t_rank < 0 or s_rank < 0:
        return target_type == source_type
    return t_rank >= s_rank


@dataclass
class SymbolEntry:
    """
    Represents a single species entry in the Jungle Registry Table (جدول ثبت جنگل).
    Matches Section 8-C of the specification:
    | Identifier Name | Type | Scope Level | IsConstant | Hunger |
    """

    name: str
    species_type: str
    scope_level: int = 0
    is_constant: bool = False
    hunger: int = 0
    value: Any = None
    underlying_type: Optional[str] = None
    is_migratory: bool = False
    is_extinct: bool = False
    is_function: bool = False
    param_types: List[Tuple[str, str]] = field(default_factory=list)
    return_type: Optional[str] = None
    born_line: int = 1

    @property
    def effective_type(self) -> str:
        if self.species_type == "Bear" and self.underlying_type:
            return self.underlying_type
        return self.species_type

    @property
    def hunger_display(self) -> str:
        if self.is_constant:
            return "0 (Hibernate - خواب)"
        if self.is_function:
            return "N/A (Pack - گله)"
        return str(self.hunger)

    def to_registry_dict(self) -> Dict[str, Any]:
        scope_label = f"{self.scope_level} ({'Global - سراسری' if self.scope_level == 0 else 'Local - محلی'})"
        return {
            "Identifier Name": self.name,
            "Type": self.species_type + (f"<{self.underlying_type}>" if self.underlying_type else ""),
            "Scope Level": scope_label,
            "IsConstant": self.is_constant,
            "Hunger": self.hunger_display,
            "Value": self.value,
        }


class TerritoryScope:
    """
    Represents a single Territory (`{}` block) in the Scope Tree (درخت محدوده دید).
    """

    def __init__(
        self,
        scope_level: int = 0,
        parent: Optional["TerritoryScope"] = None,
        territory_name: str = "GlobalJungle",
    ) -> None:
        self.scope_level = scope_level
        self.parent = parent
        self.territory_name = territory_name
        self.symbols: Dict[str, SymbolEntry] = {}
        self.extinct_names: Dict[str, str] = {}  # name -> reason ("extinct" or "starvation")
        self.children: List["TerritoryScope"] = []

    def get_root(self) -> "TerritoryScope":
        curr = self
        while curr.parent is not None:
            curr = curr.parent
        return curr

    def define(self, entry: SymbolEntry, line: Optional[int] = None) -> SymbolEntry:
        """Registers a new creature or pack in this territory (or root if Migratory)."""
        target_scope = self.get_root() if entry.is_migratory else self
        entry.scope_level = target_scope.scope_level

        if entry.name in target_scope.symbols and not target_scope.symbols[entry.name].is_extinct:
            raise DuplicateSpeciesError(entry.name, line=line or entry.born_line)

        target_scope.symbols[entry.name] = entry
        target_scope.extinct_names.pop(entry.name, None)
        return entry

    def lookup(
        self,
        name: str,
        line: Optional[int] = None,
        reset_hunger: bool = False,
    ) -> SymbolEntry:
        """
        Looks up an identifier from the current territory up the parent chain.
        Raises UnregisteredSpeciesError if not found or extinct.
        """
        curr: Optional[TerritoryScope] = self
        was_extinct = False

        while curr is not None:
            if name in curr.symbols:
                entry = curr.symbols[name]
                if entry.is_extinct:
                    was_extinct = True
                else:
                    if reset_hunger and not entry.is_constant and not entry.is_function:
                        entry.hunger = 0
                    return entry
            if name in curr.extinct_names:
                was_extinct = True
            curr = curr.parent

        raise UnregisteredSpeciesError(name, line=line, is_extinct=was_extinct)

    def try_lookup(self, name: str) -> Optional[SymbolEntry]:
        curr: Optional[TerritoryScope] = self
        while curr is not None:
            if name in curr.symbols and not curr.symbols[name].is_extinct:
                return curr.symbols[name]
            curr = curr.parent
        return None

    def mark_extinct(
        self,
        name: str,
        line: Optional[int] = None,
        reason: str = "extinct",
    ) -> SymbolEntry:
        """Removes a creature from the active registry and marks it extinct."""
        curr: Optional[TerritoryScope] = self
        while curr is not None:
            if name in curr.symbols and not curr.symbols[name].is_extinct:
                entry = curr.symbols[name]
                if entry.is_constant and reason == "extinct":
                    raise AngryBearError(name, line=line)
                entry.is_extinct = True
                entry.value = None
                curr.extinct_names[name] = reason
                del curr.symbols[name]
                return entry
            curr = curr.parent

        raise UnregisteredSpeciesError(name, line=line)

    def create_child_territory(self, territory_name: str = "Territory") -> "TerritoryScope":
        child = TerritoryScope(
            scope_level=self.scope_level + 1,
            parent=self,
            territory_name=territory_name,
        )
        self.children.append(child)
        return child

    def all_active_entries(self) -> List[SymbolEntry]:
        """Returns all active non-extinct symbol entries visible in the scope chain."""
        seen = set()
        result: List[SymbolEntry] = []
        curr: Optional[TerritoryScope] = self
        while curr is not None:
            for name, entry in curr.symbols.items():
                if name not in seen and not entry.is_extinct:
                    seen.add(name)
                    result.append(entry)
            curr = curr.parent
        result.sort(key=lambda e: (e.scope_level, e.name))
        return result

    def format_registry_table(self) -> str:
        """Formats the Jungle Registry Table as a clean ASCII/Unicode table."""
        entries = [e for e in self.all_active_entries() if not e.is_function]
        if not entries:
            return "[Jungle Registry Table: Empty]"

        headers = ["Identifier Name", "Type", "Scope Level", "IsConstant", "Hunger", "Value"]
        rows = []
        for e in entries:
            d = e.to_registry_dict()
            rows.append([
                str(d["Identifier Name"]),
                str(d["Type"]),
                str(d["Scope Level"]),
                "true" if d["IsConstant"] else "false",
                str(d["Hunger"]),
                repr(d["Value"]),
            ])

        widths = [len(h) for h in headers]
        for r in rows:
            for i, cell in enumerate(r):
                widths[i] = max(widths[i], len(cell))

        sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
        header_line = "| " + " | ".join(headers[i].ljust(widths[i]) for i in range(len(headers))) + " |"
        lines = [sep, header_line, sep]
        for r in rows:
            lines.append("| " + " | ".join(r[i].ljust(widths[i]) for i in range(len(headers))) + " |")
        lines.append(sep)
        return "\n".join(lines)

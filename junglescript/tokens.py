"""
JungleScript (بیشه) - Token Definitions & Keyword Mappings
"""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Any, Dict


class TokenCategory(Enum):
    """High-level token classification matching Section 8-A of the specification."""

    KW_LIFE = "KW_LIFE"       # Sunrise, Sunset, birth, feed, extinct, safari, explore, Weather, Migratory
    KW_TYPE = "KW_TYPE"       # Elephant, Ant, Parrot, Woodpecker, Chameleon, Monkey, Sloth, Bear, Fossil
    KW_COLL = "KW_COLL"       # Hive, Swarm, SpiderWeb, Anthill, MigrationLine
    KW_FLOW = "KW_FLOW"       # hunt, stalk, flee, crossroads, trail, wilderness, chase, migrate, from, to, step, trap, leap
    KW_FUNC = "KW_FUNC"       # pack, scent, fetch
    KW_EXCP = "KW_EXCP"       # venture, ambush, shelter
    KW_IO = "KW_IO"           # chirp, roar, sniff, listen
    OP_ARITH = "OP_ARITH"     # breed, graze, swarm, share, leftover, evolve, absorb
    OP_LOGIC = "OP_LOGIC"     # twins, strangers, alpha, prey, alphaOrTwin, preyOrTwin, packWith, eitherPath, invert
    LITERAL = "LITERAL"       # INT_LIT, FLOAT_LIT, STRING_LIT, CHAR_LIT, Awake, Asleep
    IDENT = "IDENT"           # Identifiers
    PUNCT = "PUNCT"           # ( ) { } [ ] , : .
    EOF = "EOF"


class TokenType(Enum):
    # Lifecycle & Global Pragmas
    SUNRISE = auto()
    SUNSET = auto()
    BIRTH = auto()
    FEED = auto()
    EXTINCT = auto()
    SAFARI = auto()
    EXPLORE = auto()
    WEATHER = auto()
    SUNNY = auto()
    FOGGY = auto()
    STORMY = auto()
    MIGRATORY = auto()

    # Primitive Data Types
    ELEPHANT = auto()
    ANT = auto()
    PARROT = auto()
    WOODPECKER = auto()
    CHAMELEON = auto()
    MONKEY = auto()
    SLOTH = auto()
    BEAR = auto()
    FOSSIL = auto()

    # Collection Data Types
    HIVE = auto()
    SWARM_TYPE = auto()       # 'Swarm' (Set collection)
    SPIDERWEB = auto()
    ANTHILL = auto()
    MIGRATIONLINE = auto()

    # Control Flow
    HUNT = auto()
    STALK = auto()
    FLEE = auto()
    CROSSROADS = auto()
    TRAIL = auto()
    WILDERNESS = auto()
    CHASE = auto()
    MIGRATE = auto()
    FROM = auto()
    TO = auto()
    STEP = auto()
    TRAP = auto()
    LEAP = auto()

    # Subprograms / Functions
    PACK = auto()
    SCENT = auto()
    FETCH = auto()

    # Exception Handling
    VENTURE = auto()
    AMBUSH = auto()
    SHELTER = auto()

    # I/O Operations
    CHIRP = auto()
    ROAR = auto()
    SNIFF = auto()
    LISTEN = auto()

    # Arithmetic & Type Cast Operators
    BREED = auto()            # +
    GRAZE = auto()            # -
    SWARM_OP = auto()         # 'swarm' (*)
    SHARE = auto()            # /
    LEFTOVER = auto()         # %
    EVOLVE = auto()           # ^
    ABSORB = auto()           # Food chain type casting

    # Relational & Logical Operators
    TWINS = auto()            # ==
    STRANGERS = auto()        # !=
    ALPHA = auto()            # >
    PREY = auto()             # <
    ALPHA_OR_TWIN = auto()    # >=
    PREY_OR_TWIN = auto()     # <=
    PACK_WITH = auto()        # &&
    EITHER_PATH = auto()      # ||
    INVERT = auto()           # !

    # Literals
    INT_LIT = auto()
    FLOAT_LIT = auto()
    STRING_LIT = auto()
    CHAR_LIT = auto()
    AWAKE = auto()            # True
    ASLEEP = auto()           # False

    # Identifiers
    IDENTIFIER = auto()

    # Punctuation
    LPAREN = auto()           # (
    RPAREN = auto()           # )
    LBRACE = auto()           # {
    RBRACE = auto()           # }
    LBRACKET = auto()         # [
    RBRACKET = auto()         # ]
    COMMA = auto()            # ,
    COLON = auto()            # :
    DOT = auto()              # .

    # End of File
    EOF = auto()


KEYWORDS: Dict[str, TokenType] = {
    # KW_LIFE
    "Sunrise": TokenType.SUNRISE,
    "Sunset": TokenType.SUNSET,
    "birth": TokenType.BIRTH,
    "feed": TokenType.FEED,
    "extinct": TokenType.EXTINCT,
    "safari": TokenType.SAFARI,
    "explore": TokenType.EXPLORE,
    "Weather": TokenType.WEATHER,
    "Sunny": TokenType.SUNNY,
    "Foggy": TokenType.FOGGY,
    "Stormy": TokenType.STORMY,
    "Migratory": TokenType.MIGRATORY,
    # KW_TYPE
    "Elephant": TokenType.ELEPHANT,
    "Ant": TokenType.ANT,
    "Parrot": TokenType.PARROT,
    "Woodpecker": TokenType.WOODPECKER,
    "Chameleon": TokenType.CHAMELEON,
    "Monkey": TokenType.MONKEY,
    "Sloth": TokenType.SLOTH,
    "Bear": TokenType.BEAR,
    "Fossil": TokenType.FOSSIL,
    # KW_COLL
    "Hive": TokenType.HIVE,
    "Swarm": TokenType.SWARM_TYPE,
    "SpiderWeb": TokenType.SPIDERWEB,
    "Anthill": TokenType.ANTHILL,
    "MigrationLine": TokenType.MIGRATIONLINE,
    # KW_FLOW
    "hunt": TokenType.HUNT,
    "stalk": TokenType.STALK,
    "flee": TokenType.FLEE,
    "crossroads": TokenType.CROSSROADS,
    "trail": TokenType.TRAIL,
    "wilderness": TokenType.WILDERNESS,
    "chase": TokenType.CHASE,
    "migrate": TokenType.MIGRATE,
    "from": TokenType.FROM,
    "to": TokenType.TO,
    "step": TokenType.STEP,
    "trap": TokenType.TRAP,
    "leap": TokenType.LEAP,
    # KW_FUNC
    "pack": TokenType.PACK,
    "scent": TokenType.SCENT,
    "fetch": TokenType.FETCH,
    # KW_EXCP
    "venture": TokenType.VENTURE,
    "ambush": TokenType.AMBUSH,
    "shelter": TokenType.SHELTER,
    # KW_IO
    "chirp": TokenType.CHIRP,
    "roar": TokenType.ROAR,
    "sniff": TokenType.SNIFF,
    "listen": TokenType.LISTEN,
    # OP_ARITH
    "breed": TokenType.BREED,
    "graze": TokenType.GRAZE,
    "swarm": TokenType.SWARM_OP,
    "share": TokenType.SHARE,
    "leftover": TokenType.LEFTOVER,
    "evolve": TokenType.EVOLVE,
    "absorb": TokenType.ABSORB,
    # OP_LOGIC
    "twins": TokenType.TWINS,
    "strangers": TokenType.STRANGERS,
    "alpha": TokenType.ALPHA,
    "prey": TokenType.PREY,
    "alphaOrTwin": TokenType.ALPHA_OR_TWIN,
    "preyOrTwin": TokenType.PREY_OR_TWIN,
    "packWith": TokenType.PACK_WITH,
    "eitherPath": TokenType.EITHER_PATH,
    "invert": TokenType.INVERT,
    # Boolean Literals
    "Awake": TokenType.AWAKE,
    "Asleep": TokenType.ASLEEP,
}


TOKEN_CATEGORY_MAP: Dict[TokenType, TokenCategory] = {
    TokenType.SUNRISE: TokenCategory.KW_LIFE,
    TokenType.SUNSET: TokenCategory.KW_LIFE,
    TokenType.BIRTH: TokenCategory.KW_LIFE,
    TokenType.FEED: TokenCategory.KW_LIFE,
    TokenType.EXTINCT: TokenCategory.KW_LIFE,
    TokenType.SAFARI: TokenCategory.KW_LIFE,
    TokenType.EXPLORE: TokenCategory.KW_LIFE,
    TokenType.WEATHER: TokenCategory.KW_LIFE,
    TokenType.SUNNY: TokenCategory.KW_LIFE,
    TokenType.FOGGY: TokenCategory.KW_LIFE,
    TokenType.STORMY: TokenCategory.KW_LIFE,
    TokenType.MIGRATORY: TokenCategory.KW_LIFE,

    TokenType.ELEPHANT: TokenCategory.KW_TYPE,
    TokenType.ANT: TokenCategory.KW_TYPE,
    TokenType.PARROT: TokenCategory.KW_TYPE,
    TokenType.WOODPECKER: TokenCategory.KW_TYPE,
    TokenType.CHAMELEON: TokenCategory.KW_TYPE,
    TokenType.MONKEY: TokenCategory.KW_TYPE,
    TokenType.SLOTH: TokenCategory.KW_TYPE,
    TokenType.BEAR: TokenCategory.KW_TYPE,
    TokenType.FOSSIL: TokenCategory.KW_TYPE,

    TokenType.HIVE: TokenCategory.KW_COLL,
    TokenType.SWARM_TYPE: TokenCategory.KW_COLL,
    TokenType.SPIDERWEB: TokenCategory.KW_COLL,
    TokenType.ANTHILL: TokenCategory.KW_COLL,
    TokenType.MIGRATIONLINE: TokenCategory.KW_COLL,

    TokenType.HUNT: TokenCategory.KW_FLOW,
    TokenType.STALK: TokenCategory.KW_FLOW,
    TokenType.FLEE: TokenCategory.KW_FLOW,
    TokenType.CROSSROADS: TokenCategory.KW_FLOW,
    TokenType.TRAIL: TokenCategory.KW_FLOW,
    TokenType.WILDERNESS: TokenCategory.KW_FLOW,
    TokenType.CHASE: TokenCategory.KW_FLOW,
    TokenType.MIGRATE: TokenCategory.KW_FLOW,
    TokenType.FROM: TokenCategory.KW_FLOW,
    TokenType.TO: TokenCategory.KW_FLOW,
    TokenType.STEP: TokenCategory.KW_FLOW,
    TokenType.TRAP: TokenCategory.KW_FLOW,
    TokenType.LEAP: TokenCategory.KW_FLOW,

    TokenType.PACK: TokenCategory.KW_FUNC,
    TokenType.SCENT: TokenCategory.KW_FUNC,
    TokenType.FETCH: TokenCategory.KW_FUNC,

    TokenType.VENTURE: TokenCategory.KW_EXCP,
    TokenType.AMBUSH: TokenCategory.KW_EXCP,
    TokenType.SHELTER: TokenCategory.KW_EXCP,

    TokenType.CHIRP: TokenCategory.KW_IO,
    TokenType.ROAR: TokenCategory.KW_IO,
    TokenType.SNIFF: TokenCategory.KW_IO,
    TokenType.LISTEN: TokenCategory.KW_IO,

    TokenType.BREED: TokenCategory.OP_ARITH,
    TokenType.GRAZE: TokenCategory.OP_ARITH,
    TokenType.SWARM_OP: TokenCategory.OP_ARITH,
    TokenType.SHARE: TokenCategory.OP_ARITH,
    TokenType.LEFTOVER: TokenCategory.OP_ARITH,
    TokenType.EVOLVE: TokenCategory.OP_ARITH,
    TokenType.ABSORB: TokenCategory.OP_ARITH,

    TokenType.TWINS: TokenCategory.OP_LOGIC,
    TokenType.STRANGERS: TokenCategory.OP_LOGIC,
    TokenType.ALPHA: TokenCategory.OP_LOGIC,
    TokenType.PREY: TokenCategory.OP_LOGIC,
    TokenType.ALPHA_OR_TWIN: TokenCategory.OP_LOGIC,
    TokenType.PREY_OR_TWIN: TokenCategory.OP_LOGIC,
    TokenType.PACK_WITH: TokenCategory.OP_LOGIC,
    TokenType.EITHER_PATH: TokenCategory.OP_LOGIC,
    TokenType.INVERT: TokenCategory.OP_LOGIC,

    TokenType.INT_LIT: TokenCategory.LITERAL,
    TokenType.FLOAT_LIT: TokenCategory.LITERAL,
    TokenType.STRING_LIT: TokenCategory.LITERAL,
    TokenType.CHAR_LIT: TokenCategory.LITERAL,
    TokenType.AWAKE: TokenCategory.LITERAL,
    TokenType.ASLEEP: TokenCategory.LITERAL,

    TokenType.IDENTIFIER: TokenCategory.IDENT,

    TokenType.LPAREN: TokenCategory.PUNCT,
    TokenType.RPAREN: TokenCategory.PUNCT,
    TokenType.LBRACE: TokenCategory.PUNCT,
    TokenType.RBRACE: TokenCategory.PUNCT,
    TokenType.LBRACKET: TokenCategory.PUNCT,
    TokenType.RBRACKET: TokenCategory.PUNCT,
    TokenType.COMMA: TokenCategory.PUNCT,
    TokenType.COLON: TokenCategory.PUNCT,
    TokenType.DOT: TokenCategory.PUNCT,

    TokenType.EOF: TokenCategory.EOF,
}


TYPE_TOKEN_TYPES = {
    TokenType.ELEPHANT,
    TokenType.ANT,
    TokenType.PARROT,
    TokenType.WOODPECKER,
    TokenType.CHAMELEON,
    TokenType.MONKEY,
    TokenType.SLOTH,
    TokenType.BEAR,
    TokenType.FOSSIL,
    TokenType.HIVE,
    TokenType.SWARM_TYPE,
    TokenType.SPIDERWEB,
    TokenType.ANTHILL,
    TokenType.MIGRATIONLINE,
}


@dataclass(frozen=True)
class Token:
    type: TokenType
    lexeme: str
    literal: Any
    line: int
    column: int

    @property
    def category(self) -> TokenCategory:
        return TOKEN_CATEGORY_MAP.get(self.type, TokenCategory.IDENT)

    def __repr__(self) -> str:
        return f"Token({self.type.name}, {self.lexeme!r}, line={self.line}, col={self.column})"

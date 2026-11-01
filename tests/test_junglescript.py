"""
Comprehensive Automated Test Suite for JungleScript (بیشه) Compiler & Interpreter.
Tests all 5 phases:
  - Phase 1: Lexical Analyzer (Tokens, Comments, Bilingual Glosses, AlienCreatureError)
  - Phase 2: Recursive Descent Parser & AST (Grammar rules, Precedence, PoacherTrapError)
  - Phase 3: Semantic Analyzer & Symbol Table (Types, Bear, FoodChain, Territorial Scope)
  - Phase 4: Interpreter, Collections, Sloth, GC, Weather Modes, Safari Zones, Runtime Errors
  - Phase 5: End-to-End Sample Programs from the Specification
"""

import os
import unittest
from junglescript import (
    AlienCreatureError,
    AngryBearError,
    BlackholeError,
    CliffFallError,
    CrossBreedingError,
    DuplicateSpeciesError,
    ExhaustionError,
    FoodChainViolationError,
    JungleBlackholeError,
    Lexer,
    Parser,
    PoacherTrapError,
    SemanticAnalyzer,
    StormyWeatherError,
    TokenCategory,
    TokenType,
    UnregisteredSpeciesError,
    run_jungle_code,
)


class TestPhase1Lexer(unittest.TestCase):
    """Tests Phase 1: Lexical Analyzer / Scanner."""

    def test_keywords_and_categories(self) -> None:
        code = "Sunrise birth Elephant e1 feed 10 breed 5 Awake Sunset"
        tokens = Lexer(code).tokenize()
        types = [t.type for t in tokens]
        self.assertEqual(
            types,
            [
                TokenType.SUNRISE,
                TokenType.BIRTH,
                TokenType.ELEPHANT,
                TokenType.IDENTIFIER,
                TokenType.FEED,
                TokenType.INT_LIT,
                TokenType.BREED,
                TokenType.INT_LIT,
                TokenType.AWAKE,
                TokenType.SUNSET,
                TokenType.EOF,
            ],
        )
        self.assertEqual(tokens[0].category, TokenCategory.KW_LIFE)
        self.assertEqual(tokens[2].category, TokenCategory.KW_TYPE)
        self.assertEqual(tokens[3].category, TokenCategory.IDENT)
        self.assertEqual(tokens[5].category, TokenCategory.LITERAL)
        self.assertEqual(tokens[6].category, TokenCategory.OP_ARITH)

    def test_camouflage_and_bush_clear_comments(self) -> None:
        code = """
        Sunrise
          camouflage این خط کاملاً نادیده گرفته می‌شود
          bush
            این یک توضیح چندخطی در بوته‌زار است
            birth Elephant hiddenVar feed 999
          clear
          birth Elephant visibleVar feed 42
        Sunset
        """
        tokens = Lexer(code).tokenize()
        ident_names = [t.lexeme for t in tokens if t.type == TokenType.IDENTIFIER]
        self.assertEqual(ident_names, ["visibleVar"])

    def test_unclosed_bush_raises_poacher_trap(self) -> None:
        code = """
        Sunrise
          bush
            بدون بسته شدن با کلمه کلیدی
        Sunset
        """
        with self.assertRaises(PoacherTrapError):
            Lexer(code).tokenize()

    def test_bilingual_inline_glosses_skipped(self) -> None:
        code = 'Sunrise (طلوع) birth (تولد) Elephant (فیل) x feed (تغذیه) 7 Sunset (غروب)'
        tokens = Lexer(code).tokenize()
        types = [t.type for t in tokens]
        self.assertEqual(
            types,
            [
                TokenType.SUNRISE,
                TokenType.BIRTH,
                TokenType.ELEPHANT,
                TokenType.IDENTIFIER,
                TokenType.FEED,
                TokenType.INT_LIT,
                TokenType.SUNSET,
                TokenType.EOF,
            ],
        )

    def test_alien_creature_error_on_illegal_characters(self) -> None:
        for bad_char in ("@", "$", "#", "~"):
            with self.subTest(bad_char=bad_char):
                with self.assertRaises(AlienCreatureError) as ctx:
                    Lexer(f"Sunrise\nbirth Elephant x feed 10 {bad_char}\nSunset").tokenize()
                self.assertIn(bad_char, str(ctx.exception))
                self.assertEqual(ctx.exception.line, 2)

    def test_woodpecker_char_literal(self) -> None:
        tokens = Lexer("birth Woodpecker ch feed 'A'").tokenize()
        self.assertEqual(tokens[4].type, TokenType.CHAR_LIT)
        self.assertEqual(tokens[4].literal, "A")

        # Multi-character single-quoted literal is invalid for Woodpecker
        with self.assertRaises(PoacherTrapError):
            Lexer("birth Woodpecker ch feed 'AB'").tokenize()


class TestPhase2Parser(unittest.TestCase):
    """Tests Phase 2: Recursive Descent Parser & AST."""

    def test_sunrise_without_sunset_raises_poacher_trap(self) -> None:
        code = """
        Sunrise
          birth Elephant e1 feed 10
        """
        with self.assertRaises(PoacherTrapError):
            run_jungle_code(code)

    def test_sunset_without_sunrise_raises_poacher_trap(self) -> None:
        code = """
        birth Elephant e1 feed 10
        Sunset
        """
        with self.assertRaises(PoacherTrapError):
            run_jungle_code(code)

    def test_unclosed_brace_raises_poacher_trap(self) -> None:
        code = """
        Sunrise
          hunt (Awake) {
            chirp("Hello")
        Sunset
        """
        with self.assertRaises(PoacherTrapError):
            run_jungle_code(code)

    def test_operator_precedence(self) -> None:
        code = """
        Sunrise
          camouflage 2 + 3 * 4 ^ 2 = 2 + 3 * 16 = 50
          birth Elephant res feed 2 breed 3 swarm 4 evolve 2
          chirp(res)
        Sunset
        """
        res = run_jungle_code(code)
        self.assertEqual(res["outputs"], ["50"])


class TestPhase3SemanticAndErrors(unittest.TestCase):
    """Tests Phase 3: Semantic Analysis, Symbol Table, Type Checking, and Error Rules."""

    def test_unregistered_species_error(self) -> None:
        code = """
        Sunrise
          chirp(unknownAnimal)
        Sunset
        """
        with self.assertRaises(UnregisteredSpeciesError):
            run_jungle_code(code)

    def test_duplicate_species_error_in_same_territory(self) -> None:
        code = """
        Sunrise
          birth Elephant leo feed 10
          birth Elephant leo feed 20
        Sunset
        """
        with self.assertRaises(DuplicateSpeciesError):
            run_jungle_code(code)

    def test_angry_bear_error_on_constant_mutation(self) -> None:
        code = """
        Sunrise
          birth Bear maxLimit feed 100
          maxLimit feed 200
        Sunset
        """
        with self.assertRaises(AngryBearError):
            run_jungle_code(code)

    def test_cross_breeding_error_on_type_mismatch(self) -> None:
        code = """
        Sunrise
          birth Elephant num feed "NotANumber"
        Sunset
        """
        with self.assertRaises(CrossBreedingError):
            run_jungle_code(code)

        code2 = """
        Sunrise
          birth Elephant a feed 10
          birth Parrot b feed "hello"
          birth Elephant c feed a breed b
        Sunset
        """
        with self.assertRaises(CrossBreedingError):
            run_jungle_code(code2)

    def test_condition_must_be_chameleon(self) -> None:
        code = """
        Sunrise
          birth Elephant count feed 5
          hunt (count) {
            chirp("Should fail semantic check")
          }
        Sunset
        """
        with self.assertRaises(CrossBreedingError):
            run_jungle_code(code)

    def test_food_chain_absorb_valid_and_violation(self) -> None:
        # Valid: Elephant (larger) absorbs Ant (smaller)
        valid_code = """
        Sunrise
          birth Elephant phant feed 100
          birth Ant worker feed 3.1415
          phant feed absorb worker
          chirp(phant)
        Sunset
        """
        res = run_jungle_code(valid_code)
        self.assertEqual(res["outputs"], ["3"])

        # Invalid: Ant (smaller) tries to absorb Elephant (larger) -> FoodChainViolationError
        invalid_code = """
        Sunrise
          birth Elephant phant feed 100
          birth Ant worker feed 3.1415
          worker feed absorb phant
        Sunset
        """
        with self.assertRaises(FoodChainViolationError):
            run_jungle_code(invalid_code)

    def test_trap_outside_loop_raises_poacher_trap(self) -> None:
        code = """
        Sunrise
          trap
        Sunset
        """
        with self.assertRaises(PoacherTrapError):
            run_jungle_code(code)


class TestPhase4RuntimeAndFeatures(unittest.TestCase):
    """Tests Phase 4: Runtime Execution, Operators, Control Flow, Collections, GC, Weather."""

    def test_all_arithmetic_and_logical_operators(self) -> None:
        code = """
        Sunrise
          birth Elephant e1 feed 10
          birth Elephant e2 feed 5
          birth Elephant sum feed e1 breed e2
          birth Elephant diff feed e1 graze e2
          birth Elephant prod feed e1 swarm e2
          birth Elephant div feed e1 share e2
          birth Elephant rem feed e1 leftover e2
          birth Elephant pow feed e1 evolve 2
          chirp(sum, diff, prod, div, rem, pow)

          birth Chameleon c1 feed (e1 alpha e2) packWith (e2 prey e1)
          birth Chameleon c2 feed (e1 twins 10) eitherPath (e1 strangers 10)
          birth Chameleon c3 feed invert Asleep
          chirp(c1, c2, c3)
        Sunset
        """
        res = run_jungle_code(code)
        self.assertEqual(res["outputs"], ["15 5 50 2 0 100", "Awake Awake Awake"])

    def test_hunt_stalk_flee_conditional(self) -> None:
        code = """
        Sunrise
          birth Elephant e1 feed 10
          birth Elephant e2 feed 10
          hunt (e1 alpha e2) {
            chirp("alpha")
          } stalk (e1 twins e2) {
            chirp("twins")
          } flee {
            chirp("prey")
          }
        Sunset
        """
        res = run_jungle_code(code)
        self.assertEqual(res["outputs"], ["twins"])

    def test_crossroads_trail_wilderness(self) -> None:
        code = """
        Sunrise
          birth Elephant choice feed 99
          crossroads (choice) {
            trail 1 {
              chirp("Path 1")
              trap
            }
            trail 2 {
              chirp("Path 2")
              trap
            }
            wilderness {
              chirp("Lost in wilderness")
            }
          }
        Sunset
        """
        res = run_jungle_code(code)
        self.assertEqual(res["outputs"], ["Lost in wilderness"])

    def test_territorial_scoping_and_migratory(self) -> None:
        # Local variable inside {} cannot escape Territory
        local_code = """
        Sunrise
          {
            birth Elephant local Cub feed 1
          }
        Sunset
        """
        # Proper syntax test for local variable non-visibility outside {}
        code_scope = """
        Sunrise
          {
            birth Elephant secretFox feed 42
          }
          chirp(secretFox)
        Sunset
        """
        with self.assertRaises(UnregisteredSpeciesError):
            run_jungle_code(code_scope)

        # Migratory variable CAN escape Territory
        migratory_code = """
        Sunrise
          {
            birth Migratory Elephant migratoryBird feed 77
          }
          chirp(migratoryBird)
        Sunset
        """
        res = run_jungle_code(migratory_code)
        self.assertEqual(res["outputs"], ["77"])

    def test_manual_extinct(self) -> None:
        code = """
        Sunrise
          birth Elephant dino feed 500
          chirp(dino)
          extinct dino
          chirp(dino)
        Sunset
        """
        with self.assertRaises(UnregisteredSpeciesError):
            run_jungle_code(code)

    def test_survival_of_the_fittest_gc(self) -> None:
        code = """
        Sunrise
          birth Elephant lazyDeer feed 10
          birth Bear hibernatingBear feed 999
          birth Elephant busyBee feed 0

          busyBee feed busyBee breed 1
          busyBee feed busyBee breed 1
          busyBee feed busyBee breed 1
          busyBee feed busyBee breed 1
          busyBee feed busyBee breed 1
          busyBee feed busyBee breed 1
          busyBee feed busyBee breed 1
          busyBee feed busyBee breed 1
          busyBee feed busyBee breed 1
          busyBee feed busyBee breed 1

          camouflage hibernatingBear should NEVER starve, busyBee was fed, lazyDeer starved!
          chirp(hibernatingBear, busyBee)
        Sunset
        """
        res = run_jungle_code(code)
        self.assertEqual(res["outputs"], ["999 10"])
        self.assertIn("lazyDeer", res["gc_extinct_history"])

    def test_weather_stormy_raises_on_starvation(self) -> None:
        code = """
        Weather Stormy
        Sunrise
          birth Elephant neglectedAntelope feed 10
          birth Elephant hunter feed 1
          hunter feed hunter breed 1
          hunter feed hunter breed 1
          hunter feed hunter breed 1
          hunter feed hunter breed 1
          hunter feed hunter breed 1
          hunter feed hunter breed 1
          hunter feed hunter breed 1
          hunter feed hunter breed 1
          hunter feed hunter breed 1
          hunter feed hunter breed 1
        Sunset
        """
        with self.assertRaises(StormyWeatherError):
            run_jungle_code(code)

    def test_weather_foggy_logs_symbol_table(self) -> None:
        code = """
        Weather Foggy
        Sunrise
          birth Elephant jumbo feed 15
          jumbo feed jumbo breed 5
        Sunset
        """
        res = run_jungle_code(code)
        self.assertTrue(len(res["foggy_logs"]) >= 2)
        self.assertIn("jumbo", res["foggy_logs"][0])

    def test_sloth_lazy_evaluation(self) -> None:
        code = """
        Sunrise
          birth Elephant base feed 10
          birth Sloth bombSloth feed 100 share 0
          birth Sloth calcSloth feed base swarm 5
          chirp(calcSloth)
        Sunset
        """
        res = run_jungle_code(code)
        self.assertEqual(res["outputs"], ["50"])

        # Now if bombSloth IS evaluated, it raises JungleBlackholeError
        crash_code = """
        Sunrise
          birth Sloth bombSloth feed 100 share 0
          chirp(bombSloth)
        Sunset
        """
        with self.assertRaises(JungleBlackholeError):
            run_jungle_code(crash_code)

    def test_monkey_dynamic_typing(self) -> None:
        code = """
        Sunrise
          birth Monkey trickster feed 10
          chirp(trickster)
          trickster feed "کلام طوطی"
          chirp(trickster)
          trickster feed Awake
          chirp(trickster)
        Sunset
        """
        res = run_jungle_code(code)
        self.assertEqual(res["outputs"], ["10", "کلام طوطی", "Awake"])

    def test_collections_hive_swarm_spiderweb_anthill_migrationline(self) -> None:
        code = """
        Sunrise
          birth Hive h feed [1, 2, 3]
          h[1] feed 20
          chirp(h[1], h.size())

          birth Swarm s feed [4, 5, 4, 6, 5]
          chirp(s.size(), s.contains(5))

          birth SpiderWeb web feed {"a": 10}
          web["b"] feed 20
          chirp(web["a"] breed web["b"])

          birth Anthill stack feed [10, 20]
          stack.push(30)
          chirp(stack.pop(), stack.pop())

          birth MigrationLine q feed ["first", "second"]
          q.enqueue("third")
          chirp(q.dequeue(), q.dequeue())
        Sunset
        """
        res = run_jungle_code(code)
        self.assertEqual(
            res["outputs"],
            [
                "20 3",
                "3 Awake",
                "30",
                "30 20",
                "first second",
            ],
        )

    def test_runtime_errors_blackhole_clifffall_exhaustion(self) -> None:
        # 1. JungleBlackholeError
        with self.assertRaises(JungleBlackholeError):
            run_jungle_code("Sunrise\nbirth Elephant x feed 10 share 0\nSunset")

        # 2. CliffFallError
        with self.assertRaises(CliffFallError):
            run_jungle_code("Sunrise\nbirth Hive h feed [1, 2]\nchirp(h[10])\nSunset")

        # 3. ExhaustionError on infinite loop
        with self.assertRaises(ExhaustionError):
            run_jungle_code(
                "Sunrise\nchase (Awake) {\n  chirp(1)\n}\nSunset",
                max_loop_iterations=50,
            )

    def test_sniff_and_listen_input(self) -> None:
        inputs = iter(["42", "سلام جنگل"])
        code = """
        Sunrise
          birth Elephant age
          sniff(age)
          birth Parrot greeting
          listen(greeting)
          chirp(age breed 8, greeting)
        Sunset
        """
        res = run_jungle_code(code, input_provider=lambda _: next(inputs))
        self.assertEqual(res["outputs"], ["50 سلام جنگل"])


class TestPhase5SamplePrograms(unittest.TestCase):
    """Tests all sample `.jungle` files in the `examples/` directory."""

    def test_all_example_files_execute_cleanly(self) -> None:
        examples_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "examples",
        )
        files = sorted(f for f in os.listdir(examples_dir) if f.endswith(".jungle"))
        self.assertGreaterEqual(len(files), 9)

        for fname in files:
            with self.subTest(file=fname):
                fpath = os.path.join(examples_dir, fname)
                with open(fpath, "r", encoding="utf-8") as f:
                    src = f.read()
                res = run_jungle_code(src)
                self.assertTrue(res["sunset_completed"])


if __name__ == "__main__":
    unittest.main()

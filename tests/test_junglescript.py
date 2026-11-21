# ۰. معرفی بسته آزمون‌های جامع خودکار و بارگذاری نیازمندی‌ها (Test Suite Setup) {#2ecc71, 39}
# ==========================================
"""
Comprehensive Automated Test Suite for JungleScript (بیشه) Compiler & Interpreter.
Tests all 5 phases:
  - Phase 1: Lexical Analyzer (Tokens, Comments, Bilingual Glosses, AlienCreatureError)
  - Phase 2: Recursive Descent Parser & AST (Grammar rules, Precedence, PoacherTrapError)
  - Phase 3: Semantic Analyzer & Symbol Table (Types, Bear, FoodChain, Territorial Scope)
  - Phase 4: Interpreter, Collections, Sloth, GC, Weather Modes, Safari Zones, Runtime Errors
  - Phase 5: End-to-End Sample Programs from the Specification
"""

# ۰.۱. بارگذاری ماژول‌ها و کلاس‌های فازهای مختلف بیشه (Imports & Suite Prerequisites) {#fa0, 0}
# دسترسی به فایل‌ها و مسیرهای سیستم‌عامل برای پوشه نمونه‌برنامه‌ها
import os
# فریم‌ورک استاندارد تست واحد در پایتون: اجرای کیس‌های تست و گزارش تفصیلی
import unittest

# بارگذاری تمامی اجزای اکوسیستم بیشه جهت آزمون‌های ایزوله و یکپارچه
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
# ==========================================

# ۱. آزمون‌های فاز اول: تحلیل‌گر لغوی و استخراج توکن‌ها (Phase 1 Lexer Tests) {#3498db, 98}
# ==========================================
class TestPhase1Lexer(unittest.TestCase):
    """مجموعه آزمون‌های فاز ۱: تحلیل‌گر لغوی و اسکنر توکن‌ها (Lexer)."""

    # ۱.۱. آزمون کلمات کلیدی، دسته‌بندی توکن‌ها و کامنت‌های استتار (Keywords, Categories & Comments) {#fa0, 54}
    def test_keywords_and_categories(self) -> None:
        # اعتبارسنجی استخراج صحیح کلمات کلیدی و دسته‌بندی توکن‌ها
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
        # سنجش نادیده‌گرفتن کامنت‌های تک‌خطی استتار و چندخطی بوته‌زار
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
        # خطای عدم بسته شدن کامنت چندخطی بوته‌زار
        code = """
        Sunrise
          bush
            بدون بسته شدن با کلمه کلیدی
        Sunset
        """
        with self.assertRaises(PoacherTrapError):
            Lexer(code).tokenize()

    # ۱.۲. آزمون پالایش تفاسیر فارسی، خطای موجود فضایی و دارکوب (Bilingual Glosses, Aliens & Woodpecker) {#95c, 37}
    def test_bilingual_inline_glosses_skipped(self) -> None:
        # پالایش تفاسیر فارسی درون پرانتز بدون مداخله در تحلیل توکن‌ها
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

    def test_alien_creature_error_on_illegal_char(self) -> None:
        # پرتاب خطای موجود فضایی در مواجهه با کاراکترهای نامعتبر
        for bad_char in ["$", "@", "~", "#", "%", "`", "\\", ";"]:
            with self.subTest(char=bad_char):
                with self.assertRaises(AlienCreatureError) as ctx:
                    Lexer(f"Sunrise\nbirth Elephant x feed 10 {bad_char}\nSunset").tokenize()
                self.assertIn(bad_char, str(ctx.exception))
                self.assertEqual(ctx.exception.line, 2)

    def test_woodpecker_char_literal(self) -> None:
        # اعتبارسنجی تک‌کاراکتری بودن لیترال دارکوب
        tokens = Lexer("birth Woodpecker ch feed 'A'").tokenize()
        self.assertEqual(tokens[4].type, TokenType.CHAR_LIT)
        self.assertEqual(tokens[4].literal, "A")

        # چندکاراکتری بودن کوتیشن تکی دارکوب مجاز نیست
        with self.assertRaises(PoacherTrapError):
            Lexer("birth Woodpecker ch feed 'AB'").tokenize()
# ==========================================

# ۲. آزمون‌های فاز دوم: تحلیل‌گر نحوی و پارسر بازگشتی فرودی (Phase 2 Parser Tests) {#9b59b6, 47}
# ==========================================
class TestPhase2Parser(unittest.TestCase):
    """مجموعه آزمون‌های فاز ۲: تحلیل‌گر نحوی و پارسر کاهش فرودی (Parser & AST)."""

    # ۲.۱. آزمون ساختار طلوع و غروب و خطاهای گرامری (Sunrise, Sunset & Grammar Syntax Errors) {#fa0, 29}
    def test_sunrise_without_sunset_raises_poacher_trap(self) -> None:
        # برنامه آغازشده با طلوع باید حتماً با غروب خورشید خاتمه یابد
        code = """
        Sunrise
          birth Elephant e1 feed 10
        """
        with self.assertRaises(PoacherTrapError):
            run_jungle_code(code)

    def test_sunset_without_sunrise_raises_poacher_trap(self) -> None:
        # غروب خورشید بدون طلوع قبلی غیرمجاز است
        code = """
        birth Elephant e1 feed 10
        Sunset
        """
        with self.assertRaises(PoacherTrapError):
            run_jungle_code(code)

    def test_unclosed_brace_raises_poacher_trap(self) -> None:
        # به دام افتادن در تله شکارچی در صورت بسته نشدن آکولاد بلوک
        code = """
        Sunrise
          hunt (Awake) {
            chirp("Hello")
        Sunset
        """
        with self.assertRaises(PoacherTrapError):
            run_jungle_code(code)

    # ۲.۲. آزمون تقدم عملگرها در درخت نحو انتزاعی (Operator Precedence in AST) {#1abc9c, 11}
    def test_operator_precedence(self) -> None:
        # سنجش ترتیب اولویت عملگرها: توان بالاتر از ضرب، و ضرب بالاتر از جمع
        code = """
        Sunrise
          camouflage 2 + 3 * 4 ^ 2 = 2 + 3 * 16 = 50
          birth Elephant res feed 2 breed 3 swarm 4 evolve 2
          chirp(res)
        Sunset
        """
        res = run_jungle_code(code)
        self.assertEqual(res["outputs"], ["50"])
# ==========================================

# ۳. آزمون‌های فاز سوم: تحلیل‌گر معنایی، جدول نمادها و قوانین هرم غذایی (Phase 3 Semantic Tests) {#e67e22, 106}
# ==========================================
class TestPhase3SemanticAndErrors(unittest.TestCase):
    """مجموعه آزمون‌های فاز ۳: تحلیل معنایی، جدول نمادها، کنترل قلمرو و هرم غذایی."""

    # ۳.۱. آزمون خطاهای گونه ناشناخته، تکراری و خرس خشمگین (Scope, Unregistered, Duplicate & Bear) {#fa0, 32}
    def test_unregistered_species_error(self) -> None:
        # پرتاب خطا در صورت ارجاع به گونه ثبت‌نشده یا متولد‌نشده
        code = """
        Sunrise
          chirp(unknownAnimal)
        Sunset
        """
        with self.assertRaises(UnregisteredSpeciesError):
            run_jungle_code(code)

    def test_duplicate_species_error_in_same_territory(self) -> None:
        # ممانعت از تولد همزمان دو موجود با نام یکسان در یک قلمرو
        code = """
        Sunrise
          birth Elephant leo feed 10
          birth Elephant leo feed 20
        Sunset
        """
        with self.assertRaises(DuplicateSpeciesError):
            run_jungle_code(code)

    def test_angry_bear_error_on_constant_mutation(self) -> None:
        # بیدار شدن خرس و پرتاب استثنا در صورت تغییر مقدار ثابت
        code = """
        Sunrise
          birth Bear maxLimit feed 100
          maxLimit feed 200
        Sunset
        """
        with self.assertRaises(AngryBearError):
            run_jungle_code(code)

    # ۳.۲. آزمون تطابق نژادی و شرط بوقلمونی (Cross Breeding & Chameleon Condition) {#95c, 33}
    def test_cross_breeding_error_on_type_mismatch(self) -> None:
        # جلوگیری از انتساب یا ترکیب دو گونه زیستی ناسازگار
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
        # اجبار به بوقلمونی بودن نوع شرط در ساختارهای تصمیمی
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

    # ۳.۳. آزمون هرم غذایی و تله خارج از حلقه (Food Chain Absorb & Illegal Trap) {#2ecc71, 33}
    def test_food_chain_absorb_valid_and_violation(self) -> None:
        # تبدیل موفق: حیوان بزرگ‌تر (فیل) می‌تواند کوچک‌تر (مورچه) را جذب کند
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

        # نقض هرم غذایی: حیوان کوچک‌تر (مورچه) نمی‌تواند بزرگ‌تر (فیل) را ببلعد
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
        # دستور trap بیرون از حلقه یا چهارراه خطا پرتاب می‌کند
        code = """
        Sunrise
          trap
        Sunset
        """
        with self.assertRaises(PoacherTrapError):
            run_jungle_code(code)
# ==========================================

# ۴. آزمون‌های فاز چهارم: مفسر زمان اجرا، عملگرها، مجموعه‌ها، تنبل و زباله‌روب (Phase 4 Runtime Tests) {#1abc9c, 277}
# ==========================================
class TestPhase4RuntimeAndFeatures(unittest.TestCase):
    """مجموعه آزمون‌های فاز ۴: ارزیابی درخت نحو، ساختارهای ترکیبی، زباله‌روب بقای اصلح و اقلیم."""

    # ۴.۱. آزمون عملگرهای محاسباتی و انشعابات شکار و چهارراه (Arithmetic, Logic, Hunt & Crossroads) {#fa0, 64}
    def test_all_arithmetic_and_logical_operators(self) -> None:
        # ارزیابی صحت تمامی عملگرهای حسابی و مقایسه‌ای در مفسر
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
        # اجرای شاخه‌های شکار، کمین و فرار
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
        # اجرای ساختار چهارراه و ورود به بیابان در صورت عدم تطابق ردپاها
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

    # ۴.۲. آزمون قلمروها، پرندگان مهاجر، انقراض و زباله‌روب بقای اصلح (Territories, Migratory, Extinct & GC) {#95c, 65}
    def test_territorial_scoping_and_migratory(self) -> None:
        # متغیر محلی درون قلمرو خارج از آن در دسترس نیست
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

        # پرنده مهاجر (Migratory) مرز قلمرو محلی را درنوردیده و در ریشه ثبت می‌شود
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
        # آزادسازی منابع با دستور extinct و غیرقابل دسترس شدن شناسه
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
        # انقراض متغیر تنبل به دلیل گرسنگی و حفظ متغیر در خواب زمستانی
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

    # ۴.۳. آزمون اقلیم طوفانی، مه‌آلود و ارزیابی تاخیری تنبل (Weather Modes & Sloth Lazy Evaluation) {#2ecc71, 58}
    def test_weather_stormy_raises_on_starvation(self) -> None:
        # توقف اجرای برنامه در آب‌وهوای طوفانی هنگام تلف شدن موجود از گرسنگی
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
        # ثبت وضعیت جدول نمادها در اقلیم مه‌آلود (Foggy)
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
        # عدم ارزیابی عبارت تقسیم بر صفر در مقدار تنبل تا زمان عدم فراخوانی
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

        # پرتاب خطای سیاه‌چاله در صورت ارزیابی اجباری عبارت منفجرشونده
        crash_code = """
        Sunrise
          birth Sloth bombSloth feed 100 share 0
          chirp(bombSloth)
        Sunset
        """
        with self.assertRaises(JungleBlackholeError):
            run_jungle_code(crash_code)

    # ۴.۴. آزمون گونه میمون، مجموعه‌های ترکیبی و استثنائات زمان اجرا (Monkey, Collections, Errors & IO) {#e67e22, 81}
    def test_monkey_dynamic_typing(self) -> None:
        # انعطاف‌پذیری گونه میمون در پذیرش انواع مختلف داده در زمان اجرا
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
        # اعتبارسنجی رفتارهای مجموعه‌های ترکیبی بیشه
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
        # ۱. خطای سیاه‌چاله حسابی (تقسیم بر صفر)
        with self.assertRaises(JungleBlackholeError):
            run_jungle_code("Sunrise\nbirth Elephant x feed 10 share 0\nSunset")

        # ۲. خطای سقوط از پرتگاه (اندیس خارج از محدوده)
        with self.assertRaises(CliffFallError):
            run_jungle_code("Sunrise\nbirth Hive h feed [1, 2]\nchirp(h[10])\nSunset")

        # ۳. خطای خستگی مفرط در حلقه بی‌پایان
        with self.assertRaises(ExhaustionError):
            run_jungle_code(
                "Sunrise\nchase (Awake) {\n  chirp(1)\n}\nSunset",
                max_loop_iterations=50,
            )

    def test_sniff_and_listen_input(self) -> None:
        # شبیه‌سازی ورودی زنده با تابع تأمین‌کننده ورودی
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
# ==========================================

# ۵. آزمون‌های فاز پنجم: اجرای یکپارچه کدهای نمونه و نقطه ورود تست (Phase 5 E2E & Runner) {#e74c3c, 26}
# ==========================================
class TestPhase5SamplePrograms(unittest.TestCase):
    """آزمون‌های یکپارچه سرتاسری: اجرای کامل تمام فایل‌های .jungle موجود در پوشه examples."""

    # ۵.۱. آزمون اجرای سرتاسری برنامه‌های پوشه نمونه‌ها (End-to-End Example Suite Runner) {#fa0, 20}
    def test_all_example_files_execute_cleanly(self) -> None:
        examples_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "examples",
        )
        files = sorted(f for f in os.listdir(examples_dir) if f.endswith(".jungle"))
        self.assertGreaterEqual(len(files), 9)

        # اجرای تمامی نمونه‌ها و اطمینان از رسیدن به Sunset بدون شکست
        for fname in files:
            with self.subTest(file=fname):
                fpath = os.path.join(examples_dir, fname)
                with open(fpath, "r", encoding="utf-8") as f:
                    src = f.read()
                res = run_jungle_code(src)
                self.assertTrue(res["sunset_completed"])


if __name__ == "__main__":
    unittest.main()
# ==========================================

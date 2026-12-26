import io
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from calculator import main  # noqa: E402
from calculator.core import CalculatorError, evaluate  # noqa: E402


class TestEvaluate(unittest.TestCase):
    def test_valid_expressions(self):
        cases = [
            ("2+3*4", 14.0),
            ("(2+3)*4", 20.0),
            ("10/4", 2.5),
            ("2**3**2", 512.0),
            ("-3+5", 2.0),
            ("-(2+3)", -5.0),
            ("1.5*2", 3.0),
            ("  2  +  3  ", 5.0),
            ("4/2", 2.0),
            ("10%3", 1.0),
            ("-2**2", -4.0),
            ("2**-2", 0.25),
            ("+3", 3.0),
            (".5*2", 1.0),
            ("((1+2)*(3+4))", 21.0),
            ("1 + 2 * 3 - 4 / 2", 5.0),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                self.assertEqual(evaluate(text), expected)

    def test_returns_float(self):
        self.assertIsInstance(evaluate("2+2"), float)

    def test_invalid_expressions(self):
        cases = [
            "",
            "   ",
            "1/0",
            "1%0",
            "(1+2",
            "1+2)",
            "1+",
            "2 3",
            "2a",
            "2++*3",
            "(-2)**0.5",
            "10**1000",
            "0**-1",
            "()",
            "*3",
            "1.2.3",
        ]
        for text in cases:
            with self.subTest(text=text):
                with self.assertRaises(CalculatorError):
                    evaluate(text)


def run_main(args):
    stdout = io.StringIO()
    stderr = io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        code = main(args)
    return code, stdout.getvalue(), stderr.getvalue()


class TestCli(unittest.TestCase):
    def test_one_shot_success(self):
        code, out, err = run_main(["2 + 3 * 4"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "14\n")
        self.assertEqual(err, "")

    def test_unquoted_form(self):
        code, out, err = run_main(["2", "+", "3"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "5\n")
        self.assertEqual(err, "")

    def test_leading_unary_minus_regression(self):
        for args, expected in [(["-3+5"], "2\n"), (["-(2+3)"], "-5\n")]:
            with self.subTest(args=args):
                code, out, err = run_main(args)
                self.assertEqual(code, 0)
                self.assertEqual(out, expected)
                self.assertEqual(err, "")

    def test_double_dash_terminator(self):
        code, out, err = run_main(["--", "-3+5"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "2\n")
        self.assertEqual(err, "")

    def test_formatting(self):
        for expr, expected in [("4 / 2", "2\n"), ("10 / 4", "2.5\n")]:
            with self.subTest(expr=expr):
                code, out, err = run_main([expr])
                self.assertEqual(code, 0)
                self.assertEqual(out, expected)

    def test_error_returns_1_without_traceback(self):
        code, out, err = run_main(["1 / 0"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Error: "))
        self.assertIn("division by zero", err)
        self.assertNotIn("Traceback", err)

    def test_help(self):
        for flag in ("-h", "--help"):
            with self.subTest(flag=flag):
                code, out, err = run_main([flag])
                self.assertEqual(code, 0)
                self.assertIn("Usage", out)
                self.assertEqual(err, "")


class TestInteractive(unittest.TestCase):
    def run_interactive(self, side_effect):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with (
            redirect_stdout(stdout),
            redirect_stderr(stderr),
            patch("builtins.input", side_effect=side_effect),
        ):
            code = main([])
        return code, stdout.getvalue(), stderr.getvalue()

    def test_loop_evaluates_and_continues_after_error(self):
        stdout = io.StringIO()
        stderr = io.StringIO()
        stdin = io.StringIO("1 + 2\n1/0\n\nquit\n")
        with (
            redirect_stdout(stdout),
            redirect_stderr(stderr),
            patch.object(sys, "stdin", stdin),
        ):
            code = main([])
        self.assertEqual(code, 0)
        self.assertIn("calculator> ", stdout.getvalue())
        self.assertIn("3\n", stdout.getvalue())
        self.assertTrue(stderr.getvalue().startswith("Error: "))
        self.assertNotIn("Traceback", stderr.getvalue())

    def test_quit_words(self):
        for word in ("quit", "exit", "q"):
            with self.subTest(word=word):
                code, out, err = self.run_interactive(["2+2", word])
                self.assertEqual(code, 0)
                self.assertIn("4\n", out)

    def test_eof_exits_cleanly(self):
        code, out, err = self.run_interactive([EOFError])
        self.assertEqual(code, 0)

    def test_keyboard_interrupt_exits_cleanly(self):
        code, out, err = self.run_interactive([KeyboardInterrupt])
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()

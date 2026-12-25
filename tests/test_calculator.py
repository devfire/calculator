import contextlib
import io
import unittest

from calculator import calculate, main


class CalculateTests(unittest.TestCase):
    def test_each_operator(self):
        self.assertEqual(calculate("2 + 3"), 5.0)
        self.assertEqual(calculate("5 - 2"), 3.0)
        self.assertEqual(calculate("3 * 4"), 12.0)
        self.assertEqual(calculate("10 / 4"), 2.5)

    def test_returns_float(self):
        self.assertIsInstance(calculate("2 + 2"), float)

    def test_precedence(self):
        self.assertEqual(calculate("2 + 3 * 4"), 14.0)
        self.assertEqual(calculate("2 * 3 + 4"), 10.0)
        self.assertEqual(calculate("10 - 6 / 2"), 7.0)

    def test_parentheses(self):
        self.assertEqual(calculate("(2 + 3) * 4"), 20.0)
        self.assertEqual(calculate("((1 + 2) * (3 + 4))"), 21.0)

    def test_floats(self):
        self.assertEqual(calculate("1.5 + 1.5"), 3.0)
        self.assertAlmostEqual(calculate("0.1 + 0.2"), 0.3)
        self.assertEqual(calculate("2.5 * 4"), 10.0)

    def test_unary(self):
        self.assertEqual(calculate("-3"), -3.0)
        self.assertEqual(calculate("+3"), 3.0)
        self.assertEqual(calculate("2 + -3"), -1.0)
        self.assertEqual(calculate("-(2 + 3)"), -5.0)
        self.assertEqual(calculate("--3"), 3.0)
        self.assertEqual(calculate("3 * -2"), -6.0)

    def test_whitespace(self):
        self.assertEqual(calculate("  2+3  "), 5.0)

    def test_division_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            calculate("1 / 0")
        with self.assertRaises(ZeroDivisionError):
            calculate("1 / (2 - 2)")

    def test_empty_and_invalid_syntax(self):
        for expr in ["", "   ", "2 +", "(2 + 3", "2 3", "2 + * 3"]:
            with self.subTest(expr=expr):
                with self.assertRaises(ValueError):
                    calculate(expr)

    def test_rejected_constructs(self):
        for expr in ["foo", "foo(1)", "x + 1", "2 ** 3", "5 % 2", "5 // 2", "'a'", "True", "1j", "[1, 2]", "1 if True else 2"]:
            with self.subTest(expr=expr):
                with self.assertRaises(ValueError):
                    calculate(expr)


class MainTests(unittest.TestCase):
    def run_main(self, argv):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = main(argv)
        return code, stdout.getvalue(), stderr.getvalue()

    def test_success_integer_result(self):
        code, out, err = self.run_main(["2 + 3 * 4"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "14\n")
        self.assertEqual(err, "")

    def test_success_float_result(self):
        code, out, err = self.run_main(["10 / 4"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "2.5\n")
        self.assertEqual(err, "")

    def test_success_multiple_argv(self):
        code, out, err = self.run_main(["2", "+", "3"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "5\n")

    def test_empty_input_returns_2(self):
        for argv in [[], [""], ["   "]]:
            with self.subTest(argv=argv):
                code, out, err = self.run_main(argv)
                self.assertEqual(code, 2)
                self.assertEqual(out, "")
                self.assertIn("Usage:", err)

    def test_division_by_zero_returns_1(self):
        code, out, err = self.run_main(["1 / 0"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("Error:", err)

    def test_invalid_expression_returns_1(self):
        for argv in [["foo(1)"], ["foo"], ["2 +"]]:
            with self.subTest(argv=argv):
                code, out, err = self.run_main(argv)
                self.assertEqual(code, 1)
                self.assertEqual(out, "")
                self.assertIn("Error:", err)


if __name__ == "__main__":
    unittest.main()

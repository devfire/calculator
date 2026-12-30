import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from calculator import calculate, format_result, main


def run_main(argv):
    stdout = io.StringIO()
    stderr = io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        main(argv)
    return stdout.getvalue(), stderr.getvalue()


def run_main_expect_exit(argv):
    stdout = io.StringIO()
    stderr = io.StringIO()
    code = None
    with redirect_stdout(stdout), redirect_stderr(stderr):
        try:
            main(argv)
        except SystemExit as exc:
            code = exc.code
    if code is None:
        raise AssertionError(f"main({argv!r}) did not raise SystemExit")
    return code, stdout.getvalue(), stderr.getvalue()


class TestCalculate(unittest.TestCase):
    def test_addition(self):
        self.assertEqual(calculate(2.0, "+", 3.0), 5.0)

    def test_subtraction(self):
        self.assertEqual(calculate(5.0, "-", 3.0), 2.0)

    def test_multiplication(self):
        self.assertEqual(calculate(2.5, "*", 4.0), 10.0)

    def test_division(self):
        self.assertEqual(calculate(1.0, "/", 3.0), 1.0 / 3.0)

    def test_negatives(self):
        self.assertEqual(calculate(-2.0, "*", 3.0), -6.0)
        self.assertEqual(calculate(-2.0, "+", -3.0), -5.0)

    def test_division_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            calculate(1.0, "/", 0.0)


class TestFormatResult(unittest.TestCase):
    def test_integral(self):
        self.assertEqual(format_result(5.0), "5")
        self.assertEqual(format_result(-5.0), "-5")

    def test_negative_zero(self):
        self.assertEqual(format_result(-0.0), "0")

    def test_non_integral(self):
        self.assertEqual(format_result(0.1 + 0.2), "0.3")
        self.assertEqual(format_result(1.0 / 3.0), "0.3333333333")


class TestMain(unittest.TestCase):
    def test_addition(self):
        stdout, _ = run_main(["2", "+", "3"])
        self.assertEqual(stdout, "5\n")

    def test_subtraction(self):
        stdout, _ = run_main(["5", "-", "3"])
        self.assertEqual(stdout, "2\n")

    def test_multiplication(self):
        stdout, _ = run_main(["2.5", "*", "4"])
        self.assertEqual(stdout, "10\n")

    def test_division(self):
        stdout, _ = run_main(["1", "/", "3"])
        self.assertEqual(stdout, "0.3333333333\n")

    def test_float_addition_formatting(self):
        stdout, _ = run_main(["0.1", "+", "0.2"])
        self.assertEqual(stdout, "0.3\n")

    def test_negative_operands(self):
        stdout, _ = run_main(["-2", "+", "-3"])
        self.assertEqual(stdout, "-5\n")

    def test_division_by_zero(self):
        code, stdout, stderr = run_main_expect_exit(["1", "/", "0"])
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")
        self.assertIn("division by zero", stderr)

    def test_invalid_operator(self):
        code, stdout, _ = run_main_expect_exit(["2", "%", "3"])
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")

    def test_missing_operand(self):
        code, stdout, _ = run_main_expect_exit(["2", "+"])
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")

    def test_non_numeric_operand(self):
        code, stdout, _ = run_main_expect_exit(["two", "+", "3"])
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")


if __name__ == "__main__":
    unittest.main()

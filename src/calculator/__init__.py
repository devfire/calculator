"""Command-line calculator."""

import sys

from calculator.core import CalculatorError, evaluate

HELP = """Usage:
  calculator "EXPRESSION"
  calculator EXPRESSION
  calculator          (interactive prompt)

Examples:
  calculator "2 + 3 * 4"    prints 14
  calculator "-3+5"         prints 2
  calculator 2 + 3          prints 5

Supported operators: + - * / % ** and parentheses.
In interactive mode, type quit, exit, or q to leave.
"""


def _format_result(result: float) -> str:
    if result.is_integer():
        return str(int(result))
    return repr(result)


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] in ("-h", "--help"):
        print(HELP, end="")
        return 0
    if args and args[0] == "--":
        args = args[1:]
    if args:
        try:
            result = evaluate(" ".join(args))
        except CalculatorError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        print(_format_result(result))
        return 0
    while True:
        try:
            line = input("calculator> ")
        except (EOFError, KeyboardInterrupt):
            return 0
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.lower() in ("quit", "exit", "q"):
            return 0
        try:
            result = evaluate(stripped)
        except CalculatorError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            continue
        print(_format_result(result))

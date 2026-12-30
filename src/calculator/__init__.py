import argparse


def calculate(left: float, operator: str, right: float) -> float:
    if operator == "+":
        return left + right
    if operator == "-":
        return left - right
    if operator == "*":
        return left * right
    if operator == "/":
        if right == 0:
            raise ZeroDivisionError("division by zero")
        return left / right
    raise ValueError(f"unknown operator: {operator!r}")


def format_result(value: float) -> str:
    if value.is_integer():
        return str(int(value))
    return format(value, ".10g")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Basic calculator: calculator LEFT OPERATOR RIGHT"
    )
    parser.add_argument("left", type=float, help="left operand")
    parser.add_argument(
        "operator", choices=["+", "-", "*", "/"], help="operator"
    )
    parser.add_argument("right", type=float, help="right operand")
    args = parser.parse_args(argv)
    try:
        result = calculate(args.left, args.operator, args.right)
    except ZeroDivisionError:
        parser.error("division by zero")
    print(format_result(result))

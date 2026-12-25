import ast
import sys


def calculate(expression: str) -> float:
    """Evaluate a basic arithmetic expression and return its result as a float.

    Supports ``+``, ``-``, ``*``, ``/``, parentheses, and unary ``+``/``-``
    with integers and floats. Raises :exc:`ValueError` for invalid syntax
    or unsupported constructs, and :exc:`ZeroDivisionError` for division
    by zero.
    """
    if not expression or not expression.strip():
        raise ValueError("empty expression")
    try:
        tree = ast.parse(expression.strip(), mode="eval")
    except SyntaxError as exc:
        raise ValueError(f"invalid expression: {exc.msg}") from exc
    return float(_evaluate(tree))


def _evaluate(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _evaluate(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValueError(f"unsupported constant: {node.value!r}")
        return float(node.value)
    if isinstance(node, ast.BinOp):
        left = _evaluate(node.left)
        right = _evaluate(node.right)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            if right == 0:
                raise ZeroDivisionError("division by zero")
            return left / right
        raise ValueError(f"unsupported operator: {type(node.op).__name__}")
    if isinstance(node, ast.UnaryOp):
        operand = _evaluate(node.operand)
        if isinstance(node.op, ast.UAdd):
            return +operand
        if isinstance(node.op, ast.USub):
            return -operand
        raise ValueError(f"unsupported operator: {type(node.op).__name__}")
    raise ValueError(f"unsupported expression: {type(node).__name__}")


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    expression = " ".join(argv).strip()
    if not expression:
        print('Usage: calculator "2 + 3 * 4"', file=sys.stderr)
        return 2
    try:
        result = calculate(expression)
    except (ValueError, ZeroDivisionError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    if result.is_integer():
        print(int(result))
    else:
        print(result)
    return 0
"""Pure arithmetic expression evaluation (no I/O)."""

import math
from dataclasses import dataclass


class CalculatorError(Exception):
    """Raised for every user-facing calculation failure."""


@dataclass(frozen=True)
class _Token:
    kind: str  # "number", "op", "lparen", "rparen"
    text: str
    value: float | None = None


def _tokenize(text: str) -> list[_Token]:
    tokens: list[_Token] = []
    i = 0
    n = len(text)
    while i != n:
        ch = text[i]
        if ch.isspace():
            i += 1
            continue
        if ch.isdigit() or ch == ".":
            start = i
            seen_dot = False
            seen_digit = False
            while i != n:
                c = text[i]
                if c.isdigit():
                    seen_digit = True
                    i += 1
                elif c == "." and not seen_dot:
                    seen_dot = True
                    i += 1
                else:
                    break
            if not seen_digit:
                raise CalculatorError(f"invalid character: {ch!r}")
            num_text = text[start:i]
            try:
                value = float(num_text)
            except ValueError:
                raise CalculatorError(f"invalid number: {num_text!r}") from None
            tokens.append(_Token("number", num_text, value))
            continue
        if ch == "*":
            if text[i + 1 : i + 2] == "*":
                tokens.append(_Token("op", "**"))
                i += 2
            else:
                tokens.append(_Token("op", "*"))
                i += 1
            continue
        if ch in "+-/%":
            tokens.append(_Token("op", ch))
            i += 1
            continue
        if ch == "(":
            tokens.append(_Token("lparen", ch))
            i += 1
            continue
        if ch == ")":
            tokens.append(_Token("rparen", ch))
            i += 1
            continue
        raise CalculatorError(f"invalid character: {ch!r}")
    return tokens


class _Parser:
    def __init__(self, tokens: list[_Token]):
        self._tokens = tokens
        self._pos = 0

    def _peek(self) -> _Token | None:
        if self._pos == len(self._tokens):
            return None
        return self._tokens[self._pos]

    def _advance(self) -> _Token:
        token = self._tokens[self._pos]
        self._pos += 1
        return token

    def _match_op(self, *ops: str) -> str | None:
        token = self._peek()
        if token is not None and token.kind == "op" and token.text in ops:
            self._advance()
            return token.text
        return None

    def expect_end(self) -> None:
        token = self._peek()
        if token is None:
            return
        if token.kind == "rparen":
            raise CalculatorError("unexpected ')': mismatched parenthesis")
        raise CalculatorError(f"unexpected token: {token.text!r}")

    def parse_expression(self) -> float:
        result = self.parse_term()
        while True:
            op = self._match_op("+", "-")
            if op is None:
                return result
            rhs = self.parse_term()
            result = result + rhs if op == "+" else result - rhs

    def parse_term(self) -> float:
        result = self.parse_factor()
        while True:
            op = self._match_op("*", "/", "%")
            if op is None:
                return result
            rhs = self.parse_factor()
            if op == "*":
                result = result * rhs
            elif op == "/":
                if rhs == 0.0:
                    raise CalculatorError("division by zero")
                result = result / rhs
            else:
                if rhs == 0.0:
                    raise CalculatorError("modulo by zero")
                result = result % rhs

    def parse_factor(self) -> float:
        if self._match_op("+") is not None:
            return self.parse_factor()
        if self._match_op("-") is not None:
            return -self.parse_factor()
        return self.parse_power()

    def parse_power(self) -> float:
        base = self.parse_primary()
        if self._match_op("**") is None:
            return base
        exponent = self.parse_factor()
        try:
            result = base**exponent
        except ZeroDivisionError:
            raise CalculatorError("zero cannot be raised to a negative power") from None
        except OverflowError:
            raise CalculatorError("result is too large") from None
        except (ArithmeticError, TypeError, ValueError) as exc:
            raise CalculatorError(f"invalid exponentiation: {exc}") from None
        if isinstance(result, complex):
            raise CalculatorError("result is not a real number")
        return result

    def parse_primary(self) -> float:
        token = self._peek()
        if token is None:
            raise CalculatorError("missing operand: unexpected end of expression")
        if token.kind == "number":
            self._advance()
            if token.value is None:
                raise CalculatorError(f"invalid number: {token.text!r}")
            return token.value
        if token.kind == "lparen":
            self._advance()
            result = self.parse_expression()
            closing = self._peek()
            if closing is None or closing.kind != "rparen":
                raise CalculatorError("mismatched parenthesis: expected ')'")
            self._advance()
            return result
        if token.kind == "rparen":
            raise CalculatorError("unexpected ')': mismatched parenthesis")
        raise CalculatorError(f"missing operand before {token.text!r}")


def evaluate(text: str) -> float:
    """Evaluate an arithmetic expression, returning a finite float.

    Raises CalculatorError for empty input, invalid characters, malformed
    expressions, division/modulo by zero, and non-real/non-finite results.
    """
    tokens = _tokenize(text)
    if not tokens:
        raise CalculatorError("empty expression")
    parser = _Parser(tokens)
    try:
        result = parser.parse_expression()
    except RecursionError:
        raise CalculatorError("expression is too deeply nested") from None
    parser.expect_end()
    if isinstance(result, complex):
        raise CalculatorError("result is not a real number")
    if not math.isfinite(result):
        raise CalculatorError("result is not finite")
    return float(result)
# Calculator

A basic calculator CLI that evaluates an arithmetic expression from the
command line and prints the result.

## Usage

```console
$ uv run calculator "2 + 3 * 4"
14
$ uv run calculator "10 / 4"
2.5
$ uv run calculator 2 + 3
5
```

## Supported operations

- Addition, subtraction, multiplication, and division: `+ - * /`
- Parentheses for grouping
- Unary plus and minus, for example `-3` or `-(2 + 3)`
- Integers and floats

Operator precedence is respected, so `2 + 3 * 4` evaluates to `14`.

Anything else (names, function calls, other operators, invalid syntax)
is rejected with an error.

## Exit codes

- `0` — success; the result is printed to stdout
- `1` — invalid expression or division by zero; an `Error: ...` message
  is printed to stderr
- `2` — no expression given; a usage message is printed to stderr

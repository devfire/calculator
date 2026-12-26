# Calculator

A basic command-line calculator that evaluates arithmetic expressions.

## Running

With [uv](https://docs.astral.sh/uv/), from the project directory:

```sh
uv run calculator "2 + 3 * 4"
```

Or install the package and run the `calculator` command:

```sh
pip install .
calculator "2 + 3 * 4"
```

## One-shot mode

Pass an expression as arguments and the result is printed to stdout:

```sh
calculator "2 + 3 * 4"    # prints 14
calculator "10 / 4"       # prints 2.5
calculator "-3+5"         # prints 2
calculator "-(2+3)"       # prints -5
calculator 2 + 3          # prints 5 (unquoted form also works)
```

Quote expressions containing shell metacharacters such as `*`, `**`,
`(`, `)`, and `%` so the shell does not expand or interpret them.
Whole-number results print without a decimal point (`4 / 2` prints `2`).

Run `calculator --help` for a short usage summary.

## Interactive mode

Run with no arguments to start a prompt:

```sh
calculator
```

```text
calculator> 1 + 2
3
calculator> quit
```

Type `quit`, `exit`, or `q` to leave, or press Ctrl-D (EOF) or Ctrl-C.
Blank lines are ignored, and an error does not end the session: the
error is reported and the prompt continues.

## Supported syntax

- Operators: `+`, `-`, `*`, `/`, `%`, `**` (exponentiation)
- Parentheses for grouping
- Unary `+` and `-` (for example `-3+5`, `-(2+3)`)
- Integers and decimals, with arbitrary whitespace

`*`, `/`, and `%` bind more tightly than `+` and `-`; `**` binds most
tightly and is right-associative. This matches Python, so
`2**3**2` is 512 and `-2**2` is -4.

## Errors

Invalid expressions, division or modulo by zero, and results that are
not finite real numbers print `Error: ...` to stderr. In one-shot mode
the exit code is 1; on success it is 0.

## Tests

```sh
python -m unittest discover -s tests -v
```

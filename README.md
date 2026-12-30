# Calculator

A basic one-shot CLI calculator.

## Usage

```
calculator LEFT OPERATOR RIGHT
```

`LEFT` and `RIGHT` are numbers (integers or decimals, negatives allowed).
`OPERATOR` is one of `+`, `-`, `*`, `/`. Quote `'*'` in the shell so it is
not glob-expanded. The result is printed alone on stdout.

```
$ calculator 2 + 3
5
$ calculator 2.5 '*' 4
10
$ calculator 1 / 3
0.3333333333
```

Division by zero prints an error to stderr and exits with code 2, with
nothing on stdout. Missing or invalid arguments likewise exit with code 2.
Use `-h` / `--help` for usage.

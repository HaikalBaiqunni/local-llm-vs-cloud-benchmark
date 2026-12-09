```python
"""
task3.py

Provides a function `evaluate(expr: str) -> float` that parses and evaluates
arithmetic expressions without using eval or similar shortcuts.

Supported features
-----------------
* Integers and decimal numbers
* Binary operators: +, -, *, /
* Unary minus (e.g. "-3", "-(1+2)", "2*-3")
* Parentheses
* Arbitrary whitespace
* Standard precedence and left‑associativity for binary operators

Error handling
--------------
* Empty string, trailing operator, unbalanced parentheses,
  two numbers in a row, unknown characters, or the "**" operator
  raise a ValueError.
* Division by zero raises ZeroDivisionError.
"""

from __future__ import annotations
from typing import List, Tuple, Union


# --------------------------------------------------------------------------- #
# Tokenisation
# --------------------------------------------------------------------------- #
Token = Tuple[str, Union[float, str]]  # (type, value)


def _tokenize(expr: str) -> List[Token]:
    """
    Convert the input string into a list of tokens.

    Tokens are:
        ('NUMBER', float_value)
        ('PLUS', '+')
        ('MINUS', '-')
        ('MUL', '*')
        ('DIV', '/')
        ('LPAREN', '(')
        ('RPAREN', ')')
    """
    tokens: List[Token] = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        # Number (integer or decimal)
        if ch.isdigit() or ch == '.':
            start = i
            has_dot = False

            if ch == '.':
                has_dot = True
                i += 1
                if i >= n or not expr[i].isdigit():
                    raise ValueError(f"Invalid number at position {start}")
                while i < n and expr[i].isdigit():
                    i += 1
            else:
                while i < n and expr[i].isdigit():
                    i += 1
                if i < n and expr[i] == '.':
                    has_dot = True
                    i += 1
                    while i < n and expr[i].isdigit():
                        i += 1

            num_str = expr[start:i]
            try:
                value = float(num_str)
            except ValueError:
                raise ValueError(f"Invalid number: {num_str}")
            tokens.append(('NUMBER', value))
            continue

        # Operators and parentheses
        if ch in '+-*/()':
            # Check for disallowed "**"
            if ch == '*':
                if i + 1 < n and expr[i + 1] == '*':
                    raise ValueError("Invalid operator '**'")
                tokens.append(('MUL', ch))
            elif ch == '/':
                tokens.append(('DIV', ch))
            elif ch == '+':
                tokens.append(('PLUS', ch))
            elif ch == '-':
                tokens.append(('MINUS', ch))
            elif ch == '(':
                tokens.append(('LPAREN', ch))
            elif ch == ')':
                tokens.append(('RPAREN', ch))
            i += 1
            continue

        # Any other character is illegal
        raise ValueError(f"Unknown character '{ch}' at position {i}")

    return tokens


# --------------------------------------------------------------------------- #
# Parser / Evaluator
# --------------------------------------------------------------------------- #
class _Parser:
    """
    Recursive‑descent parser that evaluates the expression on the fly.
    """

    def __init__(self, tokens: List[Token]) -> None:
        self.tokens = tokens
        self.pos: int = 0

    def _current(self) -> Token | None:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def _current_type(self) -> str | None:
        tok = self._current()
        return tok[0] if tok else None

    def _advance(self) -> None:
        self.pos += 1

    def parse_expression(self) -> float:
        value = self._parse_term()
        while self._current_type() in ('PLUS', 'MINUS'):
            op = self._current_type()
            self._advance()
            right = self._parse_term()
            if op == 'PLUS':
                value += right
            else:
                value -= right
        return value

    def _parse_term(self) -> float:
        value = self._parse_factor()
        while self._current_type() in ('MUL', 'DIV'):
            op = self._current_type()
            self._advance()
            right = self._parse_factor()
            if op == 'MUL':
                value *= right
            else:
                if right == 0:
                    raise ZeroDivisionError("division by zero")
                value /= right
        return value

    def _parse_factor(self) -> float:
        # Unary minus
        if self._current_type() == 'MINUS':
            self._advance()
            return -self._parse_factor()
        return self._parse_primary()

    def _parse_primary(self) -> float:
        tok = self._current()
        if tok is None:
            raise ValueError("Unexpected end of expression")

        typ, val = tok
        if typ == 'NUMBER':
            self._advance()
            return val
        if typ == 'LPAREN':
            self._advance()
            value = self.parse_expression()
            if self._current_type() != 'RPAREN':
                raise ValueError("Unbalanced parentheses")
            self._advance()
            return value

        # Anything else is a syntax error
        raise ValueError(f"Unexpected token {val!r}")


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #
def evaluate(expr: str) -> float:
    """
    Evaluate an arithmetic expression.

    Parameters
    ----------
    expr : str
        The arithmetic expression to evaluate.  The expression may contain
        integers, decimals, +, -, *, /, parentheses, unary minus,
        and arbitrary whitespace.

    Returns
    -------
    float
        The result of the expression.

    Raises
    ------
    ValueError
        If the expression is empty, contains invalid syntax, or has
        unbalanced parentheses, two numbers in a row, unknown characters,
        or the "**" operator.
    ZeroDivisionError
        If a division by zero occurs.
    """
    if not expr or expr.strip() == '':
        raise ValueError("Empty expression")

    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("Empty expression")

    parser = _Parser(tokens)
    result = parser.parse_expression()

    if parser.pos != len(tokens):
        # Any remaining tokens indicate a syntax error
        raise ValueError("Unexpected token after complete parsing")

    return result
```
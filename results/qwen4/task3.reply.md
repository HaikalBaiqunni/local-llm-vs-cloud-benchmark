```python
"""Evaluate arithmetic expressions without ``eval``/``exec``/``ast``.

The module contains a hand written lexer plus a recursive descent parser for
the grammar::

    expression := term (('+' | '-') term)*
    term       := factor (('*' | '/') factor)*
    factor     := ('+' | '-') factor        # unary sign (right nested)
                | primary
    primary    := NUMBER | '(' expression ')'

Numbers may be written as ``42``, ``3.14``, ``7.`` or ``-.5``; whitespace is
ignored wherever it separates tokens.  Precedence and left associativity fall
out of the grammar above (``*``/``/`` bind tighter than ``+``/``-``, and a loop
in ``_expression``/``_term`` folds to the left).

Errors raised by :func:`evaluate`::

    ValueError        -- any syntactically invalid expression
    ZeroDivisionError -- division by zero
"""

from __future__ import annotations

import re
from typing import List, NamedTuple, NoReturn, Optional, Sequence, Union

__all__ = ["evaluate"]


class _Token(NamedTuple):
    """A lexical token: either a number or a single operator character."""

    kind: str                    # "num" or "op"
    value: Union[float, str]     # float for numbers, one char for operators
    pos: int                     # index of the token in the source string


_NUMBER_RE = re.compile(r"\d+\.\d*|\.\d+|\d+")
_OPERATOR_CHARS = frozenset("+-*/()")
_ADDITIVE = ("+", "-")
_MULTIPLICATIVE = ("*", "/")


def _tokenize(expr: str) -> List[_Token]:
    """Split *expr* into tokens, raising ``ValueError`` on bad characters."""
    tokens: List[_Token] = []
    i, n = 0, len(expr)

    while i < n:
        char = expr[i]

        if char.isspace():
            i += 1
            continue

        match = _NUMBER_RE.match(expr, i)
        if match is not None:
            tokens.append(_Token("num", float(match.group()), i))
            i = match.end()
            continue

        if char in _OPERATOR_CHARS:
            # Exponentiation (and any doubled operator) is never valid here.
            if expr.startswith("**", i):
                raise ValueError(
                    f"operator '**' is not supported at position {i}"
                )
            tokens.append(_Token("op", char, i))
            i += 1
            continue

        raise ValueError(f"unexpected character {char!r} at position {i}")

    return tokens


class _Parser:
    """Recursive descent parser turning a token list into a number."""

    __slots__ = ("_tokens", "_pos")

    def __init__(self, tokens: Sequence[_Token]) -> None:
        self._tokens: List[_Token] = list(tokens)
        self._pos: int = 0

    # ------------------------------------------------------------------ API

    def parse(self) -> float:
        """Parse the whole token stream and return its value."""
        value = self._expression()
        leftover = self._peek()
        if leftover is not None:
            self._fail("unexpected trailing input", leftover)
        return value

    # -------------------------------------------------------------- helpers

    def _peek(self) -> Optional[_Token]:
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return None

    def _advance(self) -> _Token:
        token = self._peek()
        if token is None:
            self._fail("unexpected end of input", None)
        assert token is not None  # for type checkers; _fail never returns
        self._pos += 1
        return token

    def _at_operator(self, *operators: str) -> Optional[_Token]:
        """Return the next token if it is one of *operators*, else ``None``."""
        token = self._peek()
        if token is not None and token.kind == "op" and token.value in operators:
            return token
        return None

    def _fail(self, message: str, token: Optional[_Token]) -> NoReturn:
        if token is None:
            raise ValueError(f"{message} (unexpected end of input)")
        raise ValueError(f"{message} at position {token.pos}: {token.value!r}")

    # -------------------------------------------------------------- grammar

    def _expression(self) -> float:
        value = self._term()
        while True:
            token = self._at_operator(*_ADDITIVE)
            if token is None:
                return value
            self._advance()
            rhs = self._term()
            value = value + rhs if token.value == "+" else value - rhs

    def _term(self) -> float:
        value = self._factor()
        while True:
            token = self._at_operator(*_MULTIPLICATIVE)
            if token is None:
                return value
            self._advance()
            rhs = self._factor()
            if token.value == "*":
                value *= rhs
            else:
                if rhs == 0.0:
                    raise ZeroDivisionError("division by zero")
                value /= rhs

    def _factor(self) -> float:
        token = self._at_operator("+", "-")
        if token is not None:
            self._advance()
            operand = self._factor()
            return -operand if token.value == "-" else operand
        return self._primary()

    def _primary(self) -> float:
        token = self._peek()
        if token is None:
            self._fail("expected a number or '('", None)

        assert token is not None  # for type checkers; _fail never returns

        if token.kind == "num":
            self._advance()
            return float(token.value)

        if token.value == "(":
            self._advance()
            value = self._expression()
            closing = self._peek()
            if closing is None:
                self._fail("missing closing parenthesis", None)
            assert closing is not None  # for type checkers; _fail never returns
            if closing.kind != "op" or closing.value != ")":
                self._fail("expected ')'", closing)
            self._advance()
            return value

        self._fail("unexpected token", token)


def evaluate(expr: str) -> float:
    """Evaluate the arithmetic expression *expr* and return it as a ``float``.

    Supports integers, decimals, ``+ - * /``, parentheses, unary minus/plus
    (e.g. ``"-3"``, ``"-(1+2)"``, ``"2*-3"``) and arbitrary whitespace.

    >>> evaluate(" 2*(3 + -4.5)/3 ")
    -1.0
    """
    if not isinstance(expr, str):
        raise TypeError(f"expr must be a string, not {type(expr).__name__}")

    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("empty or whitespace-only expression")

    try:
        return _Parser(tokens).parse()
    except RecursionError as exc:  # pathological nesting depth
        raise ValueError("expression is nested too deeply") from exc
```
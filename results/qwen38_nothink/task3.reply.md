```python
"""Module for evaluating arithmetic expressions without using eval/exec/ast."""


class _Tokenizer:
    """Tokenizes an arithmetic expression string into tokens."""

    def __init__(self, expr: str) -> None:
        self.expr = expr
        self.pos = 0
        self.length = len(expr)

    def peek(self) -> str | None:
        """Return the next character without consuming it, or None if at end."""
        # Skip whitespace to find the next meaningful char
        i = self.pos
        while i < self.length and self.expr[i].isspace():
            i += 1
        if i >= self.length:
            return None
        return self.expr[i]

    def advance(self) -> str | None:
        """Consume and return the next non-whitespace character, or None."""
        if self.pos >= self.length:
            return None
        ch = self.expr[self.pos]
        self.pos += 1
        return ch

    def skip_whitespace(self) -> None:
        """Advance past any whitespace characters."""
        while self.pos < self.length and self.expr[self.pos].isspace():
            self.pos += 1


class _Parser:
    """Recursive descent parser for arithmetic expressions.

    Grammar:
        expr   := term (('+' | '-') term)*
        term   := factor (('*' | '/') factor)*
        factor := ('-' | '+')? atom
        atom   := NUMBER | '(' expr ')'
    """

    def __init__(self, tokenizer: _Tokenizer) -> None:
        self.tok = tokenizer

    def parse(self) -> float:
        """Parse the entire expression and return its value."""
        # Skip leading whitespace
        self.tok.skip_whitespace()

        if self.tok.peek() is None:
            raise ValueError("Empty expression")

        result = self._expr()

        # After parsing, there should be no more non-whitespace characters
        self.tok.skip_whitespace()
        if self.tok.pos < self.tok.length:
            # There's leftover content
            ch = self.tok.expr[self.tok.pos]
            raise ValueError(f"Unexpected character or trailing expression at position {self.tok.pos}: '{ch}'")

        return result

    def _expr(self) -> float:
        """Parse an expression: term (('+' | '-') term)*"""
        left = self._term()

        while True:
            # Skip whitespace to peek at next operator
            saved_pos = self.tok.pos
            self.tok.skip_whitespace()

            if self.tok.peek() in ('+', '-'):
                op = self.tok.advance()
                right = self._term()
                if op == '+':
                    left = left + right
                else:
                    left = left - right
            else:
                # Restore position since we didn't consume an operator
                self.tok.pos = saved_pos
                break

        return left

    def _term(self) -> float:
        """Parse a term: factor (('*' | '/') factor)*"""
        left = self._factor()

        while True:
            saved_pos = self.tok.pos
            self.tok.skip_whitespace()

            if self.tok.peek() in ('*', '/'):
                op = self.tok.advance()
                right = self._factor()
                if op == '*':
                    left = left * right
                else:
                    if right == 0.0:
                        raise ZeroDivisionError("division by zero")
                    left = left / right
            else:
                self.tok.pos = saved_pos
                break

        return left

    def _factor(self) -> float:
        """Parse a factor: ('-' | '+')? atom"""
        # Check for unary minus or plus
        saved_pos = self.tok.pos
        self.tok.skip_whitespace()

        if self.tok.peek() in ('-', '+'):
            op = self.tok.advance()
            value = self._factor()  # Allow chaining: e.g., --3, -+3
            if op == '-':
                return -value
            else:
                return value
        else:
            self.tok.pos = saved_pos
            return self._atom()

    def _atom(self) -> float:
        """Parse an atom: NUMBER | '(' expr ')'"""
        self.tok.skip_whitespace()

        ch = self.tok.peek()
        if ch is None:
            raise ValueError("Unexpected end of expression")

        if ch == '(':
            # Consume the opening parenthesis
            self.tok.advance()
            value = self._expr()
            # Expect closing parenthesis
            self.tok.skip_whitespace()
            next_ch = self.tok.peek()
            if next_ch != ')':
                raise ValueError("Expected ')' but found " + (repr(next_ch) if next_ch is not None else "end of expression"))
            self.tok.advance()  # consume ')'
            return value

        elif ch.isdigit() or ch == '.':
            # Parse a number
            num_str = self._parse_number()
            return float(num_str)

        else:
            raise ValueError(f"Unexpected character '{ch}' at position {self.tok.pos}")

    def _parse_number(self) -> str:
        """Parse a numeric literal (integer or decimal)."""
        start = self.tok.pos
        has_dot = False

        while self.tok.pos < self.tok.length:
            ch = self.tok.expr[self.tok.pos]
            if ch.isdigit():
                self.tok.pos += 1
            elif ch == '.' and not has_dot:
                has_dot = True
                self.tok.pos += 1
            else:
                break

        num_str = self.tok.expr[start:self.tok.pos]

        # Validate the number string
        if not num_str or num_str == '.':
            raise ValueError(f"Invalid number at position {start}")

        return num_str


def evaluate(expr: str) -> float:
    """Evaluate an arithmetic expression string and return the result as a float.

    Args:
        expr: A string containing an arithmetic expression with integers, decimals,
              operators + - * /, parentheses, unary minus/plus, and whitespace.

    Returns:
        The numeric result of evaluating the expression.

    Raises:
        ValueError: If the expression has a syntax error (empty string, unbalanced
                    parentheses, trailing operator, two numbers in a row, unknown
                    characters, etc.).
        ZeroDivisionError: If division by zero is attempted.
    """
    tokenizer = _Tokenizer(expr)
    parser = _Parser(tokenizer)
    return parser.parse()
```
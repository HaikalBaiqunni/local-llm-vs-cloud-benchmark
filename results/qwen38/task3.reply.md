```python
from __future__ import annotations


def evaluate(expr: str) -> float:
    """Evaluate an arithmetic expression.

    Supports integers, decimals, +, -, *, /, parentheses, unary minus/plus,
    and arbitrary whitespace. Raises ValueError for invalid syntax and
    ZeroDivisionError when dividing by zero.
    """
    if not isinstance(expr, str):
        raise TypeError("expr must be a string")

    values: list[float] = []
    ops: list[str] = []
    i = 0
    n = len(expr)

    def error(message: str) -> None:
        raise ValueError(message)

    def skip_whitespace() -> None:
        nonlocal i
        while i < n and expr[i].isspace():
            i += 1

    def parse_number() -> float:
        nonlocal i
        start = i
        seen_dot = False
        has_digit = False

        while i < n:
            ch = expr[i]
            if ch.isdigit():
                has_digit = True
                i += 1
            elif ch == "." and not seen_dot:
                seen_dot = True
                i += 1
            else:
                break

        if not has_digit:
            error("invalid number")

        return float(expr[start:i])

    def precedence(op: str) -> int:
        if op in ("+", "-"):
            return 1
        if op in ("*", "/"):
            return 2
        if op in ("u-", "u+"):
            return 3
        error("unknown operator")

    def is_left_associative(op: str) -> bool:
        return op not in ("u-", "u+")

    def apply_operator(op: str) -> None:
        if op == "u-":
            if not values:
                error("invalid expression")
            x = values.pop()
            values.append(-x)
        elif op == "u+":
            if not values:
                error("invalid expression")
            values.append(values.pop())
        else:
            if len(values) < 2:
                error("invalid expression")

            b = values.pop()
            a = values.pop()

            if op == "+":
                values.append(a + b)
            elif op == "-":
                values.append(a - b)
            elif op == "*":
                values.append(a * b)
            elif op == "/":
                if b == 0.0:
                    raise ZeroDivisionError("division by zero")
                values.append(a / b)
            else:
                error("unknown operator")

    def push_operator(op: str) -> None:
        current_prec = precedence(op)

        while ops:
            top = ops[-1]
            if top == "(":
                break

            top_prec = precedence(top)
            if top_prec > current_prec or (top_prec == current_prec and is_left_associative(top)):
                apply_operator(ops.pop())
            else:
                break

        ops.append(op)

    def last_token_was_value() -> bool:
        return bool(values) and not any(op != "(" for op in reversed(ops))

    skip_whitespace()
    if i == n:
        error("empty expression")

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if ch.isdigit() or ch == ".":
            values.append(parse_number())
            continue

        if ch in "+-*/":
            unary_context = (
                not last_token_was_value()
                and not ops
            ) or any(
                top != "(" for top in reversed(ops)
            )

            # More precise context check:
            top_is_operator_or_unary = False
            if ops:
                top_is_operator_or_unary = ops[-1] != "("
            unary_context = not values or top_is_operator_or_unary or not ops

            if ch in "+-" and (not values or top_is_operator_or_unary):
                op = "u+" if ch == "+" else "u-"
                push_operator(op)
            else:
                push_operator(ch)

            i += 1
            continue

        if ch == "(":
            if values:
                error("unexpected '('")
            ops.append("(")
            i += 1
            continue

        if ch == ")":
            found_paren = False
            while ops and ops[-1] != "(":
                apply_operator(ops.pop())

            if not ops:
                error("unbalanced parentheses")

            ops.pop()
            found_paren = True
            i += 1
            continue

        error(f"unexpected character {ch!r}")

    while ops:
        op = ops.pop()
        if op == "(":
            error("unbalanced parentheses")
        apply_operator(op)

    if len(values) != 1:
        error("invalid expression")

    return float(values[0])
```
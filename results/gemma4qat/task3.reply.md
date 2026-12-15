```python
def tokenize(expr: str) -> list:
    """Converts a mathematical expression string into a list of tokens."""
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        char = expr[i]
        if char.isspace():
            i += 1
            continue
        if char.isdigit() or char == '.':
            start = i
            dot_count = 0
            if char == '.':
                dot_count += 1
                i += 1
            while i < n and (expr[i].isdigit() or expr[i] == '.'):
                if expr[i] == '.':
                    dot_count += 1
                i += 1
                if dot_count > 1:
                    raise ValueError("Invalid number format")
            num_str = expr[start:i]
            try:
                tokens.append(float(num_str))
            except ValueError:
                raise ValueError("Invalid number")
        elif char in "+-*/()":
            if char == '*' and i + 1 < n and expr[i+1] == '*':
                raise ValueError("Invalid operator **")
            tokens.append(char)
            i += 1
        else:
            raise ValueError(f"Unknown character: {char}")
    return tokens

class Parser:
    """A recursive descent parser for arithmetic expressions."""
    def __init__(self, tokens: list):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self):
        token = self.peek()
        self.pos += 1
        return token

    def parse(self) -> float:
        result = self.parse_expression()
        if self.pos < len(self.tokens):
            raise ValueError("Trailing tokens in expression")
        return result

    def parse_expression(self) -> float:
        """Handles addition and subtraction (lowest precedence)."""
        val = self.parse_term()
        while self.peek() in ('+', '-'):
            op = self.consume()
            right = self.parse_term()
            if op == '+':
                val += right
            else:
                val -= right
        return val

    def parse_term(self) -> float:
        """Handles multiplication and division."""
        val = self.parse_unary()
        while self.peek() in ('*', '/'):
            op = self.consume()
            right = self.parse_unary()
            if op == '*':
                val *= right
            else:
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                val /= right
        return val

    def parse_unary(self) -> float:
        """Handles unary minus."""
        if self.peek() == '-':
            self.consume()
            return -self.parse_unary()
        return self.parse_primary()

    def parse_primary(self) -> float:
        """Handles numbers and parenthesized expressions."""
        token = self.peek()
        if token == '(':
            self.consume()
            val = self.parse_expression()
            if self.peek() != ')':
                raise ValueError("Unbalanced parentheses")
            self.consume()
            return val
        elif isinstance(token, float):
            return self.consume()
        else:
            raise ValueError("Expected number or '('")

def evaluate(expr: str) -> float:
    """
    Evaluates an arithmetic expression string.
    
    Supports: integers, decimals, +, -, *, /, (), unary minus, and whitespace.
    Standard precedence and left-associativity apply.
    """
    if not expr or not expr.strip():
        raise ValueError("Empty expression")
    
    tokens = tokenize(expr)
    if not tokens:
        raise ValueError("Empty expression")
        
    parser = Parser(tokens)
    return parser.parse()
```
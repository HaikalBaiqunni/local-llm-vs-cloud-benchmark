```python
def evaluate(expr: str) -> float:
    """
    Evaluates an arithmetic expression and returns the result as a float.
    Supports numbers, +, -, *, /, (), and unary minus.
    """

    def tokenize(s: str):
        tokens = []
        i = 0
        while i < len(s):
            char = s[i]
            if char.isspace():
                i += 1
                continue
            if char.isdigit() or char == '.':
                start = i
                dots = 0
                while i < len(s) and (s[i].isdigit() or s[i] == '.'):
                    if s[i] == '.':
                        dots += 1
                    i += 1
                if dots > 1:
                    raise ValueError("Invalid number format")
                num_str = s[start:i]
                if num_str == '.':
                    raise ValueError("Invalid number format")
                try:
                    tokens.append(('NUMBER', float(num_str)))
                except ValueError:
                    raise ValueError("Invalid number format")
            elif char == '+':
                tokens.append(('PLUS', '+'))
                i += 1
            elif char == '-':
                tokens.append(('MINUS', '-'))
                i += 1
            elif char == '*':
                if i + 1 < len(s) and s[i+1] == '*':
                    raise ValueError("** is not supported")
                tokens.append(('MUL', '*'))
                i += 1
            elif char == '/':
                tokens.append(('DIV', '/'))
                i += 1
            elif char == '(':
                tokens.append(('LPAREN', '('))
                i += 1
            elif char == ')':
                tokens.append(('RPAREN', ')'))
                i += 1
            else:
                raise ValueError(f"Unknown character: {char}")
        return tokens

    class Parser:
        def __init__(self, tokens):
            self.tokens = tokens
            self.pos = 0

        def peek(self):
            return self.tokens[self.pos] if self.pos < len(self.tokens) else None

        def consume(self):
            token = self.peek()
            self.pos += 1
            return token

        def parse_expression(self) -> float:
            # expression -> term { ("+" | "-") term }
            node = self.parse_term()
            while True:
                token = self.peek()
                if token and token[0] in ('PLUS', 'MINUS'):
                    op = self.consume()[0]
                    right = self.parse_term()
                    if op == 'PLUS':
                        node += right
                    else:
                        node -= right
                else:
                    break
            return node

        def parse_term(self) -> float:
            # term -> unary { ("*" | "/") unary }
            node = self.parse_unary()
            while True:
                token = self.peek()
                if token and token[0] in ('MUL', 'DIV'):
                    op = self.consume()[0]
                    right = self.parse_unary()
                    if op == 'MUL':
                        node *= right
                    else:
                        if right == 0:
                            raise ZeroDivisionError("division by zero")
                        node /= right
                else:
                    break
            return node

        def parse_unary(self) -> float:
            # unary -> "-" unary | "+" unary | factor
            token = self.peek()
            if token and token[0] == 'MINUS':
                self.consume()
                return -self.parse_unary()
            if token and token[0] == 'PLUS':
                self.consume()
                return self.parse_unary()
            return self.parse_factor()

        def parse_factor(self) -> float:
            # factor -> "(" expression ")" | number
            token = self.peek()
            if not token:
                raise ValueError("Unexpected end of expression")
            
            if token[0] == 'LPAREN':
                self.consume()
                result = self.parse_expression()
                next_token = self.peek()
                if not next_token or next_token[0] != 'RPAREN':
                    raise ValueError("Unbalanced parentheses")
                self.consume()
                return result
            elif token[0] == 'NUMBER':
                return self.consume()[1]
            else:
                raise ValueError("Syntax error")

    tokens = tokenize(expr)
    if not tokens:
        raise ValueError("Empty expression")

    parser = Parser(tokens)
    result = parser.parse_expression()

    if parser.pos < len(tokens):
        # This catches trailing operators, unbalanced parentheses, or two numbers in a row
        raise ValueError("Syntax error or trailing characters")

    return float(result)

```
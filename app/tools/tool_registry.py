import ast
import operator

from pydantic import BaseModel


class ToolResult(BaseModel):
    tool_name: str
    success: bool
    output: str


class ToolRegistry:

    def __init__(self):
        self.tools = {
            "calculator": self.calculate,
        }

    def list_tools(self):
        return list(self.tools.keys())

    def execute(self, tool_name: str, input_text: str) -> ToolResult:

        if tool_name not in self.tools:
            return ToolResult(
                tool_name=tool_name,
                success=False,
                output="Tool is not registered.",
            )

        try:
            result = self.tools[tool_name](input_text)

            return ToolResult(
                tool_name=tool_name,
                success=True,
                output=str(result),
            )

        except (ValueError, ZeroDivisionError, SyntaxError) as error:
            return ToolResult(
                tool_name=tool_name,
                success=False,
                output=str(error),
            )

    @staticmethod
    def calculate(expression: str):
        import math

        MAX_LENGTH = 100
        MAX_NODES = 40
        MAX_DEPTH = 12
        MAX_VALUE = 1_000_000

        if not isinstance(expression, str):
            raise ValueError("Invalid expression.")

        expression = expression.strip()

        if not expression or len(expression) > MAX_LENGTH:
            raise ValueError("Expression length is not allowed.")

        try:
            tree = ast.parse(expression, mode="eval")
        except (SyntaxError, RecursionError, ValueError) as error:
            raise ValueError("Invalid mathematical expression.") from error

        nodes = list(ast.walk(tree))

        if len(nodes) > MAX_NODES:
            raise ValueError("Expression is too complex.")

        operations = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
        }

        def validate_number(value):
            if type(value) not in (int, float):
                raise ValueError("Unsupported number.")

            if not math.isfinite(value) or abs(value) > MAX_VALUE:
                raise ValueError("Number or result is too large.")

            return value

        def evaluate(node, depth=0):
            if depth > MAX_DEPTH:
                raise ValueError("Expression nesting is too deep.")

            if isinstance(node, ast.Constant):
                return validate_number(node.value)

            if isinstance(node, ast.UnaryOp):
                value = evaluate(node.operand, depth + 1)

                if isinstance(node.op, ast.USub):
                    return validate_number(-value)

                if isinstance(node.op, ast.UAdd):
                    return validate_number(value)

                raise ValueError("Unsupported unary operation.")

            if isinstance(node, ast.BinOp):
                operation = operations.get(type(node.op))

                if operation is None:
                    raise ValueError("Unsupported operation.")

                left = evaluate(node.left, depth + 1)
                right = evaluate(node.right, depth + 1)

                if isinstance(node.op, ast.Div) and right == 0:
                    raise ZeroDivisionError("Cannot divide by zero.")

                try:
                    result = operation(left, right)
                except OverflowError as error:
                    raise ValueError("Result is too large.") from error

                return validate_number(result)

            raise ValueError("Unsupported expression.")

        return evaluate(tree.body)

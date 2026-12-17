import ast
import sympy as sp

FUNCTIONS = {
    "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
    "asin": sp.asin, "acos": sp.acos, "atan": sp.atan,
    "sqrt": sp.sqrt, "log": sp.log, "ln": sp.log,
    "exp": sp.exp, "abs": sp.Abs,
}
CONSTANTS = {"pi": sp.pi, "e": sp.E}

def _build(node):
    if isinstance(node, ast.Expression):
        return _build(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return sp.sympify(node.value)
    if isinstance(node, ast.Name) and node.id in CONSTANTS:
        return CONSTANTS[node.id]
    if isinstance(node, ast.BinOp) and type(node.op) in (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod):
        if isinstance(node.op, ast.Pow) and isinstance(node.right, ast.Constant):
            if not isinstance(node.right.value, (int, float)) or abs(node.right.value) > 100:
                raise ValueError("Exponent magnitude is limited to 100.")
        left, right = _build(node.left), _build(node.right)
        operations = {ast.Add: lambda: left + right, ast.Sub: lambda: left - right,
                      ast.Mult: lambda: left * right, ast.Div: lambda: left / right,
                      ast.Pow: lambda: left ** right, ast.Mod: lambda: left % right}
        return operations[type(node.op)]()
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = _build(node.operand)
        return value if isinstance(node.op, ast.UAdd) else -value
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FUNCTIONS and not node.keywords:
        return FUNCTIONS[node.func.id](*[_build(arg) for arg in node.args])
    raise ValueError("Unsupported expression. Use numbers, operators, pi, e and supported scientific functions.")

def evaluate(expression: str, angle_mode: str = "radians") -> str:
    expression = expression.strip().replace("^", "**")
    if not expression or len(expression) > 160:
        raise ValueError("Expression is empty or too long.")
    if angle_mode != "radians":
        raise ValueError("Only radians mode is currently supported.")
    try:
        tree = ast.parse(expression, mode="eval")
        if sum(1 for _ in ast.walk(tree)) > 64:
            raise ValueError("Expression is too complex.")
        result = _build(tree)
        value = sp.N(result, 14)
        if value.is_real is False or value.is_finite is False:
            raise ValueError("Result is not a finite real number.")
        return str(value)
    except (SyntaxError, TypeError, ZeroDivisionError, OverflowError) as exc:
        raise ValueError("Invalid expression. Check the syntax and supported functions.") from exc

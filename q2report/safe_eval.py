"""Formula interpreter for q2report: walks the AST itself, never calls eval()/exec().

Allowed: literals, data fields, + - * / // %, comparisons, and/or/not, x if c else y,
white-listed functions, functions passed by the application in `data`,
dict/list access, rep.d.<dataset>[.r(n)].<field>, rep.params.
"""

import ast
import operator

MAX_LENGTH = 500
MAX_STRING = 10_000
NUMBERS_ONLY = (ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod)

BINARY = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
}
UNARY = {ast.USub: operator.neg, ast.UAdd: operator.pos, ast.Not: operator.not_}
COMPARE = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
}


class UnsafeFormula(Exception):
    pass


def safe_eval(formula, data, functions, rep=None):
    if len(formula) > MAX_LENGTH:
        raise UnsafeFormula("Formula is too long")

    def subscript_value(node):
        slice_node = node.slice
        if isinstance(slice_node, ast.Index):
            slice_node = slice_node.value
        return run(slice_node)

    def rep_chain(node):
        """Return (True, value) if node is a chain starting with `rep`."""
        steps = []
        while isinstance(node, (ast.Attribute, ast.Subscript, ast.Call)):
            if isinstance(node, ast.Attribute):
                steps.append(("attr", node.attr))
                node = node.value
            elif isinstance(node, ast.Subscript):
                steps.append(("key", subscript_value(node)))
                node = node.value
            else:
                if not isinstance(node.func, ast.Attribute) or node.keywords:
                    return False, None
                steps.append(("call", (node.func.attr, [run(a) for a in node.args])))
                node = node.func.value
        if not (isinstance(node, ast.Name) and node.id == "rep" and rep is not None):
            return False, None
        steps.reverse()

        if steps[:1] == [("attr", "params")]:
            value, rest = rep.params, steps[1:]
        elif steps[:1] == [("attr", "d")] and len(steps) > 1 and steps[1][0] == "attr":
            rows = rep.data_sets.get(steps[1][1], [])
            rest = steps[2:]
            number = 0
            if rest and rest[0][0] == "call" and rest[0][1][0] in ("r", "row", "get_row"):
                args = rest[0][1][1]
                number = args[0] if args else 0
                if not (isinstance(number, int) and 0 <= number < len(rows)):
                    number = len(rows) - 1
                rest = rest[1:]
            value = rows[number] if rows else {}
        else:
            raise UnsafeFormula("Only rep.d and rep.params are available")

        for kind, arg in rest:
            if kind == "call":
                name, args = arg
                if name != "get" or not isinstance(value, dict) or not args:
                    raise UnsafeFormula("Method is not allowed")
                value = value.get(*args[:2])
            else:
                value = item(value, arg)
        return True, value

    def item(container, key):
        if isinstance(container, dict):
            return container.get(key, "")
        if isinstance(container, (list, tuple)) and isinstance(key, int):
            return container[key] if -len(container) <= key < len(container) else ""
        raise UnsafeFormula("Attribute or index access is not allowed")

    def run(node):
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Name):
            return data.get(node.id, "")
        if isinstance(node, (ast.Attribute, ast.Subscript, ast.Call)):
            found, value = rep_chain(node)
            if found:
                return value
        if isinstance(node, ast.Attribute):
            return item(run(node.value), node.attr)
        if isinstance(node, ast.Subscript):
            return item(run(node.value), subscript_value(node))
        if isinstance(node, ast.Call):
            if node.keywords:
                raise UnsafeFormula("Keyword arguments are not allowed")
            args = [run(a) for a in node.args]
            if isinstance(node.func, ast.Name):
                func = functions.get(node.func.id) or data.get(node.func.id)
                if not callable(func):
                    raise UnsafeFormula(f"Function '{node.func.id}' is not allowed")
                if func is round and len(args) > 1 and not -20 <= int(args[1]) <= 20:
                    raise UnsafeFormula("round() precision is out of range")
                return func(*args)
            if isinstance(node.func, ast.Attribute) and node.func.attr == "get":
                container = run(node.func.value)
                if isinstance(container, dict) and args:
                    return container.get(*args[:2])
            raise UnsafeFormula("Method calls are not allowed")
        if isinstance(node, ast.BinOp) and type(node.op) in BINARY:
            left, right = run(node.left), run(node.right)
            # blocks "a" * 10**9 and "%0999999999d" % 1
            if isinstance(node.op, NUMBERS_ONLY) and any(
                isinstance(v, (str, bytes, list, tuple)) for v in (left, right)
            ):
                raise UnsafeFormula("Operation is allowed for numbers only")
            result = BINARY[type(node.op)](left, right)
            if isinstance(result, (str, bytes, list, tuple)) and len(result) > MAX_STRING:
                raise UnsafeFormula("Result is too large")
            if isinstance(result, int) and result.bit_length() > 256:
                raise UnsafeFormula("Number is too large")
            return result
        if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY:
            return UNARY[type(node.op)](run(node.operand))
        if isinstance(node, ast.BoolOp):
            for value_node in node.values:
                value = run(value_node)
                if bool(value) == isinstance(node.op, ast.Or):
                    break
            return value
        if isinstance(node, ast.Compare):
            left = run(node.left)
            for op, comparator in zip(node.ops, node.comparators):
                right = run(comparator)
                if type(op) not in COMPARE or not COMPARE[type(op)](left, right):
                    return False
                left = right
            return True
        if isinstance(node, ast.IfExp):
            return run(node.body if run(node.test) else node.orelse)
        raise UnsafeFormula(f"{type(node).__name__} is not allowed")

    return run(ast.parse(formula.strip(), mode="eval").body)

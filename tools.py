import ast
import json
import math
import operator
from datetime import datetime, timedelta, timezone
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "products.json"


BIN_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub,
    ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
}
UNARY_OPS = {ast.USub: operator.neg, ast.UAdd: operator.pos}
FUNCTIONS = {"sqrt": math.sqrt, "abs": abs, "round": round}


def _eval_node(node):
    
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in BIN_OPS:
        left, right = _eval_node(node.left), _eval_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 1000:
            raise ValueError("exponent too large")
        return BIN_OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPS:
        return UNARY_OPS[type(node.op)](_eval_node(node.operand))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
            and node.func.id in FUNCTIONS:
        return FUNCTIONS[node.func.id](*[_eval_node(a) for a in node.args])
    raise ValueError("not allowed in a math expression")


def calculator(expression):
    try:
        tree = ast.parse(expression.replace("^", "**"), mode="eval")
        return {"expression": expression, "result": _eval_node(tree)}
    except ZeroDivisionError:
        return {"error": "division by zero"}
    except (SyntaxError, ValueError, TypeError) as exc:
        return {"error": f"could not calculate: {exc}"}



def lookup_product(query):
    with open(DATA_FILE, encoding="utf-8") as f:
        products = json.load(f)
    q = query.strip().lower()
    for p in products:                     
        if p["id"].lower() == q:
            return {"found": 1, "products": [p]}
    matches = [p for p in products          # بحث بجزء من الاسم أو الفئة
               if q in p["name"].lower() or q in p["category"].lower()]
    return {"found": len(matches), "products": matches}


def get_current_datetime(utc_offset_hours=0):
    
    tz = timezone(timedelta(hours=utc_offset_hours))
    now = datetime.now(tz)
    return {
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "weekday": now.strftime("%A"),
        "utc_offset_hours": utc_offset_hours,
    }
# ====================== وصف الأدوات للموديل (schemas) ======================
TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Evaluate a math expression. Use it for ANY arithmetic "
                           "instead of calculating yourself. Supports + - * / % ** "
                           "and sqrt, abs, round.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "The math expression, e.g. '(250 * 3) * 0.85'",
                    }
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_product",
            "description": "Search the store catalog for products: price, stock, "
                           "category. Search by id (like 'P003') or by part of the "
                           "name or category (like 'laptop').",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Product id, name or category",
                    }
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_datetime",
            "description": "Get the current date, time and weekday. Use it whenever "
                           "the answer depends on today's date or the time.",
            "parameters": {
                "type": "object",
                "properties": {
                    "utc_offset_hours": {
                        "type": "number",
                        "description": "Hours from UTC, e.g. 3 for Istanbul, "
                                       "2 for Cairo. Default 0.",
                    }
                },
                "required": [],
            },
        },
    },
]

# اسم الأداة ← الدالة اللي بتشغّلها
TOOL_FUNCTIONS = {
    "calculator": calculator,
    "lookup_product": lookup_product,
    "get_current_datetime": get_current_datetime,
}


def execute_tool(name, arguments_json):
    """تشغّل الأداة اللي الموديل طلبها وترجّع النتيجة كنص JSON."""
    if name not in TOOL_FUNCTIONS:
        return json.dumps({"error": f"unknown tool '{name}'"})
    try:
        args = json.loads(arguments_json) if arguments_json else {}
        result = TOOL_FUNCTIONS[name](**args)
    except json.JSONDecodeError:
        result = {"error": "arguments were not valid JSON"}
    except TypeError as exc:
        result = {"error": f"bad arguments: {exc}"}
    return json.dumps(result, ensure_ascii=False)
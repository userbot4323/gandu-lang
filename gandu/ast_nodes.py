"""
🐒 Gandu Language — AST Node Definitions
Yeh sab nodes hai jo parser banayega source code se.
"""


class ASTNode:
    """Base class for all AST nodes."""
    pass


# ============== PROGRAM STRUCTURE ==============

class Program(ASTNode):
    """Root node — poora program."""
    def __init__(self, body):
        self.body = body  # list of statements

    def __repr__(self):
        return f"Program(body={self.body})"


class Block(ASTNode):
    """Block of statements { ... }"""
    def __init__(self, statements):
        self.statements = statements

    def __repr__(self):
        return f"Block({len(self.statements)} statements)"


# ============== LITERALS ==============

class NumberLiteral(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return f"Number({self.value})"


class StringLiteral(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return f"String({self.value!r})"


class FStringLiteral(ASTNode):
    """f-string with embedded expressions."""
    def __init__(self, parts):
        self.parts = parts  # list of (str | ASTNode)

    def __repr__(self):
        return f"FString({self.parts})"


class BoolLiteral(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return f"Bool({self.value})"


class NoneLiteral(ASTNode):
    def __repr__(self):
        return "None"


class ArrayLiteral(ASTNode):
    def __init__(self, elements):
        self.elements = elements

    def __repr__(self):
        return f"Array({self.elements})"


class DictLiteral(ASTNode):
    def __init__(self, pairs):
        self.pairs = pairs  # list of (key_expr, value_expr)

    def __repr__(self):
        return f"Dict({len(self.pairs)} pairs)"


# ============== VARIABLES ==============

class Identifier(ASTNode):
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return f"Id({self.name})"


class VarDeclaration(ASTNode):
    """bhai x = 10"""
    def __init__(self, name, value, is_const=False):
        self.name = name
        self.value = value
        self.is_const = is_const

    def __repr__(self):
        prefix = "Const" if self.is_const else "Var"
        return f"{prefix}Decl({self.name} = {self.value})"


class Assignment(ASTNode):
    """x = 20 (reassignment without bhai)"""
    def __init__(self, target, value):
        self.target = target  # Identifier or IndexAccess or PropertyAccess
        self.value = value

    def __repr__(self):
        return f"Assign({self.target} = {self.value})"


class CompoundAssignment(ASTNode):
    """x += 5, x -= 3, etc."""
    def __init__(self, target, op, value):
        self.target = target
        self.op = op  # '+=', '-=', '*=', '/='
        self.value = value

    def __repr__(self):
        return f"CompoundAssign({self.target} {self.op} {self.value})"


# ============== EXPRESSIONS ==============

class BinaryOp(ASTNode):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right

    def __repr__(self):
        return f"BinOp({self.left} {self.op} {self.right})"


class UnaryOp(ASTNode):
    def __init__(self, op, operand):
        self.op = op
        self.operand = operand

    def __repr__(self):
        return f"UnaryOp({self.op}{self.operand})"


class LogicalOp(ASTNode):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op  # 'aur' (and), 'ya' (or)
        self.right = right

    def __repr__(self):
        return f"LogicalOp({self.left} {self.op} {self.right})"


class NotOp(ASTNode):
    def __init__(self, operand):
        self.operand = operand

    def __repr__(self):
        return f"Not({self.operand})"


class Comparison(ASTNode):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op  # ==, !=, <, >, <=, >=
        self.right = right

    def __repr__(self):
        return f"Cmp({self.left} {self.op} {self.right})"


class FunctionCall(ASTNode):
    def __init__(self, callee, args):
        self.callee = callee  # Identifier or PropertyAccess
        self.args = args

    def __repr__(self):
        return f"Call({self.callee}({self.args}))"


class MethodCall(ASTNode):
    """object.method(args)"""
    def __init__(self, obj, method, args):
        self.obj = obj
        self.method = method
        self.args = args

    def __repr__(self):
        return f"MethodCall({self.obj}.{self.method}({self.args}))"


class IndexAccess(ASTNode):
    """array[index] or dict[key]"""
    def __init__(self, obj, index):
        self.obj = obj
        self.index = index

    def __repr__(self):
        return f"Index({self.obj}[{self.index}])"


class PropertyAccess(ASTNode):
    """object.property"""
    def __init__(self, obj, prop):
        self.obj = obj
        self.prop = prop

    def __repr__(self):
        return f"Prop({self.obj}.{self.prop})"


class SliceAccess(ASTNode):
    """array[start:end] or array[start:end:step]"""
    def __init__(self, obj, start, end, step=None):
        self.obj = obj
        self.start = start
        self.end = end
        self.step = step

    def __repr__(self):
        return f"Slice({self.obj}[{self.start}:{self.end}:{self.step}])"


class LambdaExpr(ASTNode):
    """lambda x, y : x + y"""
    def __init__(self, params, body):
        self.params = params
        self.body = body

    def __repr__(self):
        return f"Lambda({self.params} => {self.body})"


class TernaryExpr(ASTNode):
    """value agar condition warna other_value"""
    def __init__(self, condition, true_val, false_val):
        self.condition = condition
        self.true_val = true_val
        self.false_val = false_val

    def __repr__(self):
        return f"Ternary({self.true_val} if {self.condition} else {self.false_val})"


class InExpr(ASTNode):
    """x andar list"""
    def __init__(self, element, collection):
        self.element = element
        self.collection = collection

    def __repr__(self):
        return f"In({self.element} in {self.collection})"


# ============== CONTROL FLOW ==============

class IfStatement(ASTNode):
    def __init__(self, condition, body, elif_clauses=None, else_body=None):
        self.condition = condition
        self.body = body
        self.elif_clauses = elif_clauses or []  # list of (condition, body)
        self.else_body = else_body

    def __repr__(self):
        return f"If({self.condition})"


class WhileLoop(ASTNode):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body

    def __repr__(self):
        return f"While({self.condition})"


class ForLoop(ASTNode):
    """har ek (i andar range(10)) { ... }"""
    def __init__(self, var_name, iterable, body):
        self.var_name = var_name
        self.iterable = iterable
        self.body = body

    def __repr__(self):
        return f"For({self.var_name} in {self.iterable})"


class BreakStatement(ASTNode):
    def __repr__(self):
        return "Break"


class ContinueStatement(ASTNode):
    def __repr__(self):
        return "Continue"


# ============== FUNCTIONS ==============

class FunctionDef(ASTNode):
    def __init__(self, name, params, body, default_values=None):
        self.name = name
        self.params = params
        self.body = body
        self.default_values = default_values or {}

    def __repr__(self):
        return f"FuncDef({self.name}({self.params}))"


class ReturnStatement(ASTNode):
    def __init__(self, value=None):
        self.value = value

    def __repr__(self):
        return f"Return({self.value})"


# ============== CLASSES ==============

class ClassDef(ASTNode):
    def __init__(self, name, parent=None, body=None):
        self.name = name
        self.parent = parent
        self.body = body or []

    def __repr__(self):
        return f"ClassDef({self.name}, parent={self.parent})"


class ConstructorDef(ASTNode):
    """naya (...) { ... }"""
    def __init__(self, params, body):
        self.params = params
        self.body = body

    def __repr__(self):
        return f"Constructor({self.params})"


class SelfAccess(ASTNode):
    """apna.property"""
    def __init__(self, prop):
        self.prop = prop

    def __repr__(self):
        return f"Self.{self.prop}"


class SuperCall(ASTNode):
    """baap.method(args)"""
    def __init__(self, method, args):
        self.method = method
        self.args = args

    def __repr__(self):
        return f"Super.{self.method}({self.args})"


class NewInstance(ASTNode):
    """bhai obj = ClassName(args)"""
    def __init__(self, class_name, args):
        self.class_name = class_name
        self.args = args

    def __repr__(self):
        return f"New({self.class_name}({self.args}))"


# ============== ERROR HANDLING ==============

class TryCatch(ASTNode):
    def __init__(self, try_body, catch_var, catch_body, finally_body=None):
        self.try_body = try_body
        self.catch_var = catch_var
        self.catch_body = catch_body
        self.finally_body = finally_body

    def __repr__(self):
        return f"TryCatch(catch={self.catch_var})"


class RaiseStatement(ASTNode):
    def __init__(self, message):
        self.message = message

    def __repr__(self):
        return f"Raise({self.message})"


# ============== IMPORTS ==============

class ImportStatement(ASTNode):
    """la os"""
    def __init__(self, module_name):
        self.module_name = module_name

    def __repr__(self):
        return f"Import({self.module_name})"


class FromImportStatement(ASTNode):
    """manga json se load"""
    def __init__(self, module_name, names):
        self.module_name = module_name
        self.names = names  # list of names to import

    def __repr__(self):
        return f"FromImport({self.names} from {self.module_name})"


class JugaadImport(ASTNode):
    """jugaad telegram — import from gandu stdlib"""
    def __init__(self, module_name):
        self.module_name = module_name

    def __repr__(self):
        return f"Jugaad({self.module_name})"


# ============== MISC ==============

class ExpressionStatement(ASTNode):
    """Wrapper for standalone expressions used as statements."""
    def __init__(self, expr):
        self.expr = expr

    def __repr__(self):
        return f"ExprStmt({self.expr})"


class CommentNode(ASTNode):
    """Comments — ignored during interpretation."""
    def __init__(self, text):
        self.text = text

    def __repr__(self):
        return f"Comment({self.text})"

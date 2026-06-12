"""
🐒 Gandu Language — Interpreter (Tree-Walking Evaluator)
AST ko traverse karke code execute karta hai.
"""

import importlib
from .ast_nodes import *
from .environment import Environment
from .builtins import GanduCallable, get_builtins
from .errors import (
    GanduError, GanduRuntimeError, GanduTypeError, GanduDivisionError,
    GanduNameError, GanduImportError, GanduIndexError, GanduKeyError,
    GanduReturnSignal, GanduBreakSignal, GanduContinueSignal,
    GanduArgumentError
)


class GanduFunction:
    """User-defined function."""
    def __init__(self, name, params, body, closure, defaults=None):
        self.name = name
        self.params = params
        self.body = body
        self.closure = closure  # the environment where function was defined
        self.defaults = defaults or {}

    def call(self, args, interpreter):
        env = self.closure.create_child(f"fn:{self.name}")

        # Bind parameters
        for i, param in enumerate(self.params):
            if i < len(args):
                env.define(param, args[i])
            elif param in self.defaults:
                default_val = interpreter.evaluate(self.defaults[param], env)
                env.define(param, default_val)
            else:
                raise GanduArgumentError(self.name, len(self.params), len(args))

        try:
            interpreter.execute_block(self.body, env)
        except GanduReturnSignal as ret:
            return ret.value
        return None

    def __repr__(self):
        return f"<kaam {self.name}>"


class GanduLambda:
    """User-defined lambda."""
    def __init__(self, params, body_expr, closure):
        self.params = params
        self.body_expr = body_expr
        self.closure = closure

    def call(self, args, interpreter):
        env = self.closure.create_child("lambda")
        for param, arg in zip(self.params, args):
            env.define(param, arg)
        return interpreter.evaluate(self.body_expr, env)

    def __repr__(self):
        return "<lambda>"


class GanduClass:
    """Class definition."""
    def __init__(self, name, parent_class, methods, constructor, properties):
        self.name = name
        self.parent_class = parent_class
        self.methods = methods  # dict of name -> GanduFunction
        self.constructor = constructor  # ConstructorDef or None
        self.properties = properties

    def __repr__(self):
        return f"<gang {self.name}>"


class GanduInstance:
    """Instance of a class."""
    def __init__(self, klass):
        self.klass = klass
        self.properties = {}

    def get(self, name):
        if name in self.properties:
            return self.properties[name]
        # Check methods
        if name in self.klass.methods:
            return self.klass.methods[name]
        # Check parent class
        if self.klass.parent_class:
            parent = self.klass.parent_class
            if name in parent.methods:
                return parent.methods[name]
        raise GanduNameError(name)

    def set(self, name, value):
        self.properties[name] = value

    def __repr__(self):
        return f"<{self.klass.name} instance>"


class Interpreter:
    def __init__(self):
        self.global_env = Environment(name="global")
        self._setup_builtins()
        self.imported_modules = {}

    def _setup_builtins(self):
        """Load all built-in functions into global scope."""
        for name, func in get_builtins().items():
            self.global_env.define(name, func)

        # Built-in constants
        self.global_env.define('sach', True, is_const=True)
        self.global_env.define('jhooth', False, is_const=True)
        self.global_env.define('kuch_nahi', None, is_const=True)

    def run(self, program):
        """Execute a parsed Program AST."""
        for stmt in program.body:
            self.execute(stmt, self.global_env)

    def execute(self, node, env):
        """Execute a statement node."""
        if node is None:
            return None

        method_name = f'exec_{type(node).__name__}'
        method = getattr(self, method_name, None)
        if method:
            return method(node, env)

        # If it's an expression, evaluate it
        return self.evaluate(node, env)

    def evaluate(self, node, env):
        """Evaluate an expression node and return its value."""
        if node is None:
            return None

        method_name = f'eval_{type(node).__name__}'
        method = getattr(self, method_name, None)
        if method:
            return method(node, env)

        raise GanduRuntimeError(f"Unknown node type: {type(node).__name__}")

    def execute_block(self, statements, env):
        """Execute a list of statements in the given environment."""
        for stmt in statements:
            self.execute(stmt, env)

    # ============== STATEMENT EXECUTORS ==============

    def exec_Block(self, node, env):
        child_env = env.create_child("block")
        self.execute_block(node.statements, child_env)

    def exec_VarDeclaration(self, node, env):
        value = self.evaluate(node.value, env)
        env.define(node.name, value, node.is_const)

    def exec_Assignment(self, node, env):
        value = self.evaluate(node.value, env)
        target = node.target

        if isinstance(target, Identifier):
            env.set(target.name, value)
        elif isinstance(target, IndexAccess):
            obj = self.evaluate(target.obj, env)
            index = self.evaluate(target.index, env)
            try:
                obj[index] = value
            except (IndexError, KeyError) as e:
                raise GanduIndexError()
        elif isinstance(target, PropertyAccess):
            obj = self.evaluate(target.obj, env)
            if isinstance(obj, GanduInstance):
                obj.set(target.prop, value)
            elif isinstance(obj, dict):
                obj[target.prop] = value
            else:
                raise GanduTypeError(f"'{type(obj).__name__}' pe property set nahi kar sakta!")
        elif isinstance(target, SelfAccess):
            # Handle apna.prop = value
            instance = env.get('apna')
            instance.set(target.prop, value)

    def exec_CompoundAssignment(self, node, env):
        target = node.target
        right_val = self.evaluate(node.value, env)

        if isinstance(target, Identifier):
            current = env.get(target.name)
        elif isinstance(target, IndexAccess):
            obj = self.evaluate(target.obj, env)
            idx = self.evaluate(target.index, env)
            current = obj[idx]
        elif isinstance(target, PropertyAccess):
            obj = self.evaluate(target.obj, env)
            if isinstance(obj, GanduInstance):
                current = obj.get(target.prop)
            elif isinstance(obj, dict):
                current = obj[target.prop]
            else:
                current = getattr(obj, target.prop)
        elif isinstance(target, SelfAccess):
            instance = env.get('apna')
            current = instance.get(target.prop)
        else:
            raise GanduRuntimeError("Compound assignment ka target galat hai!")

        op = node.op
        if op == '+=':
            result = current + right_val
        elif op == '-=':
            result = current - right_val
        elif op == '*=':
            result = current * right_val
        elif op == '/=':
            if right_val == 0:
                raise GanduDivisionError()
            result = current / right_val
        else:
            raise GanduRuntimeError(f"Unknown operator: {op}")

        if isinstance(target, Identifier):
            env.set(target.name, result)
        elif isinstance(target, IndexAccess):
            obj = self.evaluate(target.obj, env)
            idx = self.evaluate(target.index, env)
            obj[idx] = result
        elif isinstance(target, PropertyAccess):
            obj = self.evaluate(target.obj, env)
            if isinstance(obj, GanduInstance):
                obj.set(target.prop, result)
            elif isinstance(obj, dict):
                obj[target.prop] = result
            else:
                setattr(obj, target.prop, result)
        elif isinstance(target, SelfAccess):
            instance = env.get('apna')
            instance.set(target.prop, result)

    def exec_IfStatement(self, node, env):
        condition = self.evaluate(node.condition, env)
        if condition:
            child_env = env.create_child("if")
            self.execute_block(node.body, child_env)
            return

        for elif_cond, elif_body in node.elif_clauses:
            if self.evaluate(elif_cond, env):
                child_env = env.create_child("elif")
                self.execute_block(elif_body, child_env)
                return

        if node.else_body:
            child_env = env.create_child("else")
            self.execute_block(node.else_body, child_env)

    def exec_WhileLoop(self, node, env):
        while self.evaluate(node.condition, env):
            child_env = env.create_child("while")
            try:
                self.execute_block(node.body, child_env)
            except GanduBreakSignal:
                break
            except GanduContinueSignal:
                continue

    def exec_ForLoop(self, node, env):
        iterable = self.evaluate(node.iterable, env)
        try:
            iter(iterable)
        except TypeError:
            raise GanduTypeError(f"'{type(iterable).__name__}' pe loop nahi chala sakta!")

        for item in iterable:
            child_env = env.create_child("for")
            child_env.define(node.var_name, item)
            try:
                self.execute_block(node.body, child_env)
            except GanduBreakSignal:
                break
            except GanduContinueSignal:
                continue

    def exec_FunctionDef(self, node, env):
        func = GanduFunction(node.name, node.params, node.body, env, node.default_values)
        env.define(node.name, func)

    def exec_ReturnStatement(self, node, env):
        value = self.evaluate(node.value, env) if node.value else None
        raise GanduReturnSignal(value)

    def exec_BreakStatement(self, node, env):
        raise GanduBreakSignal()

    def exec_ContinueStatement(self, node, env):
        raise GanduContinueSignal()

    def exec_ClassDef(self, node, env):
        parent_class = None
        if node.parent:
            parent_class = env.get(node.parent)
            if not isinstance(parent_class, GanduClass):
                raise GanduTypeError(f"'{node.parent}' ek class nahi hai!")

        methods = {}
        constructor = None
        properties = {}

        class_env = env.create_child(f"gang:{node.name}")

        for stmt in node.body:
            if isinstance(stmt, FunctionDef):
                func = GanduFunction(stmt.name, stmt.params, stmt.body, class_env, stmt.default_values)
                methods[stmt.name] = func
            elif isinstance(stmt, ConstructorDef):
                constructor = stmt
            elif isinstance(stmt, VarDeclaration):
                properties[stmt.name] = self.evaluate(stmt.value, class_env) if stmt.value else None

        klass = GanduClass(node.name, parent_class, methods, constructor, properties)
        env.define(node.name, klass)

    def exec_ConstructorDef(self, node, env):
        # Handled inside class definition
        pass

    def exec_TryCatch(self, node, env):
        try:
            child_env = env.create_child("try")
            self.execute_block(node.try_body, child_env)
        except GanduError as e:
            if node.catch_var:
                catch_env = env.create_child("catch")
                catch_env.define(node.catch_var, str(e))
                self.execute_block(node.catch_body, catch_env)
        except Exception as e:
            if node.catch_var:
                catch_env = env.create_child("catch")
                catch_env.define(node.catch_var, str(e))
                self.execute_block(node.catch_body, catch_env)
        finally:
            if node.finally_body:
                finally_env = env.create_child("finally")
                self.execute_block(node.finally_body, finally_env)

    def exec_RaiseStatement(self, node, env):
        message = self.evaluate(node.message, env)
        raise GanduRuntimeError(str(message))

    def exec_ImportStatement(self, node, env):
        """la module — import a Python module."""
        try:
            mod = importlib.import_module(node.module_name)
            env.define(node.module_name, mod)
            self.imported_modules[node.module_name] = mod
        except ImportError:
            raise GanduImportError(node.module_name)

    def exec_FromImportStatement(self, node, env):
        """manga module se name1, name2"""
        try:
            mod = importlib.import_module(node.module_name)
            for name in node.names:
                if hasattr(mod, name):
                    env.define(name, getattr(mod, name))
                else:
                    raise GanduImportError(f"{node.module_name}.{name}")
        except ImportError:
            raise GanduImportError(node.module_name)

    def exec_JugaadImport(self, node, env):
        """jugaad module — import from gandu stdlib."""
        stdlib_map = {
            'telegram': 'gandu.stdlib.telegram_mod',
            'http': 'gandu.stdlib.http_mod',
            'file': 'gandu.stdlib.file_mod',
            'json': 'gandu.stdlib.json_mod',
            'math': 'gandu.stdlib.math_mod',
        }

        if node.module_name in stdlib_map:
            try:
                mod = importlib.import_module(stdlib_map[node.module_name])
                # Import all exported functions
                if hasattr(mod, 'get_exports'):
                    exports = mod.get_exports()
                    for name, func in exports.items():
                        env.define(name, func)
                else:
                    env.define(node.module_name, mod)
            except ImportError as e:
                raise GanduImportError(node.module_name)
        else:
            # Try as Python module
            try:
                mod = importlib.import_module(node.module_name)
                env.define(node.module_name, mod)
            except ImportError:
                raise GanduImportError(node.module_name)

    def exec_ExpressionStatement(self, node, env):
        self.evaluate(node.expr, env)

    # ============== EXPRESSION EVALUATORS ==============

    def eval_NumberLiteral(self, node, env):
        return node.value

    def eval_StringLiteral(self, node, env):
        return node.value

    def eval_FStringLiteral(self, node, env):
        from .lexer import Lexer
        from .parser import Parser as GanduParser

        result_parts = []
        for part in node.parts:
            if isinstance(part, str):
                result_parts.append(part)
            elif isinstance(part, tuple) and part[0] == 'expr':
                # Parse and evaluate the expression
                expr_source = part[1]
                try:
                    lexer = Lexer(expr_source)
                    tokens = lexer.tokenize()
                    # Remove EOF for expression parsing
                    from .lexer import TokenType as TT
                    tokens = [t for t in tokens if t.type not in (TT.EOF, TT.NEWLINE)]
                    from .lexer import Token
                    tokens.append(Token(TT.EOF, None))
                    parser = GanduParser(tokens)
                    expr = parser.parse_expression()
                    value = self.evaluate(expr, env)
                    if value is None:
                        result_parts.append("kuch_nahi")
                    elif isinstance(value, bool):
                        result_parts.append("sach" if value else "jhooth")
                    else:
                        result_parts.append(str(value))
                except Exception:
                    result_parts.append(f"{{{expr_source}}}")
        return ''.join(result_parts)

    def eval_BoolLiteral(self, node, env):
        return node.value

    def eval_NoneLiteral(self, node, env):
        return None

    def eval_ArrayLiteral(self, node, env):
        return [self.evaluate(elem, env) for elem in node.elements]

    def eval_DictLiteral(self, node, env):
        result = {}
        for key_expr, val_expr in node.pairs:
            key = self.evaluate(key_expr, env)
            val = self.evaluate(val_expr, env)
            result[key] = val
        return result

    def eval_Identifier(self, node, env):
        return env.get(node.name)

    def eval_BinaryOp(self, node, env):
        left = self.evaluate(node.left, env)
        right = self.evaluate(node.right, env)
        op = node.op

        try:
            if op == '+':
                return left + right
            elif op == '-':
                return left - right
            elif op == '*':
                return left * right
            elif op == '/':
                if right == 0:
                    raise GanduDivisionError()
                return left / right
            elif op == '//':
                if right == 0:
                    raise GanduDivisionError()
                return left // right
            elif op == '%':
                if right == 0:
                    raise GanduDivisionError()
                return left % right
            elif op == '**':
                return left ** right
        except TypeError:
            raise GanduTypeError(
                f"'{type(left).__name__}' aur '{type(right).__name__}' pe '{op}' nahi chala sakta!"
            )

        raise GanduRuntimeError(f"Unknown operator: {op}")

    def eval_UnaryOp(self, node, env):
        operand = self.evaluate(node.operand, env)
        if node.op == '-':
            return -operand
        raise GanduRuntimeError(f"Unknown unary op: {node.op}")

    def eval_Comparison(self, node, env):
        left = self.evaluate(node.left, env)
        right = self.evaluate(node.right, env)
        op = node.op

        if op == '==':
            return left == right
        elif op == '!=':
            return left != right
        elif op == '<':
            return left < right
        elif op == '>':
            return left > right
        elif op == '<=':
            return left <= right
        elif op == '>=':
            return left >= right

        raise GanduRuntimeError(f"Unknown comparison: {op}")

    def eval_LogicalOp(self, node, env):
        left = self.evaluate(node.left, env)
        if node.op == 'ya':  # or
            if left:
                return left
            return self.evaluate(node.right, env)
        elif node.op == 'aur':  # and
            if not left:
                return left
            return self.evaluate(node.right, env)
        raise GanduRuntimeError(f"Unknown logical op: {node.op}")

    def eval_NotOp(self, node, env):
        return not self.evaluate(node.operand, env)

    def eval_InExpr(self, node, env):
        element = self.evaluate(node.element, env)
        collection = self.evaluate(node.collection, env)
        return element in collection

    def eval_FunctionCall(self, node, env):
        callee = self.evaluate(node.callee, env)
        args = [self.evaluate(arg, env) for arg in node.args]

        # Built-in function
        if isinstance(callee, GanduCallable):
            try:
                return callee.call(args)
            except Exception as e:
                raise GanduRuntimeError(str(e))

        # User-defined function
        if isinstance(callee, GanduFunction):
            return callee.call(args, self)

        # Lambda
        if isinstance(callee, GanduLambda):
            return callee.call(args, self)

        # Class instantiation
        if isinstance(callee, GanduClass):
            return self._instantiate_class(callee, args, env)

        # Python callable (from imports)
        if callable(callee):
            try:
                return callee(*args)
            except Exception as e:
                raise GanduRuntimeError(str(e))

        raise GanduTypeError(f"'{callee}' ko call nahi kar sakta! Yeh function nahi hai!")

    def _instantiate_class(self, klass, args, env):
        """Create a new instance of a class."""
        instance = GanduInstance(klass)

        # Copy default properties
        for name, value in klass.properties.items():
            instance.set(name, value)

        # Inherit parent properties
        if klass.parent_class:
            for name, value in klass.parent_class.properties.items():
                if name not in instance.properties:
                    instance.set(name, value)

        # Run constructor if exists
        if klass.constructor:
            constructor_env = env.create_child(f"naya:{klass.name}")
            constructor_env.define('apna', instance)

            params = klass.constructor.params
            for i, param in enumerate(params):
                if i < len(args):
                    constructor_env.define(param, args[i])
                else:
                    constructor_env.define(param, None)

            self.execute_block(klass.constructor.body, constructor_env)

        return instance

    def eval_MethodCall(self, node, env):
        obj = self.evaluate(node.obj, env)
        args = [self.evaluate(arg, env) for arg in node.args]

        # GanduInstance method
        if isinstance(obj, GanduInstance):
            method = obj.get(node.method)
            if isinstance(method, GanduFunction):
                method_env = method.closure.create_child(f"method:{node.method}")
                method_env.define('apna', obj)

                # Bind parameters
                for i, param in enumerate(method.params):
                    if i < len(args):
                        method_env.define(param, args[i])

                try:
                    self.execute_block(method.body, method_env)
                except GanduReturnSignal as ret:
                    return ret.value
                return None

        # SelfAccess method call
        if isinstance(obj, SelfAccess):
            instance = env.get('apna')
            method = instance.get(node.method)
            if isinstance(method, GanduFunction):
                method_env = method.closure.create_child(f"method:{node.method}")
                method_env.define('apna', instance)
                for i, param in enumerate(method.params):
                    if i < len(args):
                        method_env.define(param, args[i])
                try:
                    self.execute_block(method.body, method_env)
                except GanduReturnSignal as ret:
                    return ret.value
                return None

        # Python object method
        method = getattr(obj, node.method, None)
        if method is not None and callable(method):
            try:
                return method(*args)
            except Exception as e:
                raise GanduRuntimeError(str(e))

        # List/dict built-in methods
        if isinstance(obj, list):
            list_methods = {
                'append': lambda *a: obj.append(a[0]) if a else None,
                'daal': lambda *a: obj.append(a[0]) if a else None,
                'pop': lambda *a: obj.pop(a[0]) if a else obj.pop(),
                'nikaal': lambda *a: obj.pop(a[0]) if a else obj.pop(),
                'sort': lambda *a: obj.sort(),
                'reverse': lambda *a: obj.reverse(),
                'index': lambda *a: obj.index(a[0]),
                'count': lambda *a: obj.count(a[0]),
                'clear': lambda *a: obj.clear(),
                'copy': lambda *a: obj.copy(),
                'insert': lambda *a: obj.insert(a[0], a[1]),
                'extend': lambda *a: obj.extend(a[0]),
                'remove': lambda *a: obj.remove(a[0]),
            }
            if node.method in list_methods:
                try:
                    return list_methods[node.method](*args)
                except Exception as e:
                    raise GanduRuntimeError(str(e))

        if isinstance(obj, str):
            str_methods = {
                'upper': lambda: obj.upper(),
                'bada': lambda: obj.upper(),
                'lower': lambda: obj.lower(),
                'chhota': lambda: obj.lower(),
                'strip': lambda: obj.strip(),
                'split': lambda *a: obj.split(a[0]) if a else obj.split(),
                'tod': lambda *a: obj.split(a[0]) if a else obj.split(),
                'replace': lambda *a: obj.replace(a[0], a[1]),
                'badal': lambda *a: obj.replace(a[0], a[1]),
                'startswith': lambda *a: obj.startswith(a[0]),
                'endswith': lambda *a: obj.endswith(a[0]),
                'find': lambda *a: obj.find(a[0]),
                'count': lambda *a: obj.count(a[0]),
                'join': lambda *a: obj.join(a[0]),
                'format': lambda *a: obj.format(*a),
                'isdigit': lambda: obj.isdigit(),
                'isalpha': lambda: obj.isalpha(),
            }
            if node.method in str_methods:
                try:
                    return str_methods[node.method](*args)
                except Exception as e:
                    raise GanduRuntimeError(str(e))

        if isinstance(obj, dict):
            dict_methods = {
                'keys': lambda: list(obj.keys()),
                'chabi': lambda: list(obj.keys()),
                'values': lambda: list(obj.values()),
                'cheez': lambda: list(obj.values()),
                'items': lambda: list(obj.items()),
                'get': lambda *a: obj.get(a[0], a[1] if len(a) > 1 else None),
                'pop': lambda *a: obj.pop(a[0], a[1] if len(a) > 1 else None),
                'update': lambda *a: obj.update(a[0]),
                'clear': lambda: obj.clear(),
                'copy': lambda: obj.copy(),
            }
            if node.method in dict_methods:
                try:
                    return dict_methods[node.method](*args)
                except Exception as e:
                    raise GanduRuntimeError(str(e))

        raise GanduNameError(f"{node.method} (method on {type(obj).__name__})")

    def eval_IndexAccess(self, node, env):
        obj = self.evaluate(node.obj, env)
        index = self.evaluate(node.index, env)
        try:
            return obj[index]
        except IndexError:
            raise GanduIndexError()
        except KeyError:
            raise GanduKeyError(index)
        except TypeError:
            raise GanduTypeError(f"'{type(obj).__name__}' pe index nahi laga sakta!")

    def eval_SliceAccess(self, node, env):
        obj = self.evaluate(node.obj, env)
        start = self.evaluate(node.start, env) if node.start else None
        end = self.evaluate(node.end, env) if node.end else None
        step = self.evaluate(node.step, env) if node.step else None
        try:
            return obj[start:end:step]
        except Exception as e:
            raise GanduRuntimeError(str(e))

    def eval_PropertyAccess(self, node, env):
        obj = self.evaluate(node.obj, env)

        if isinstance(obj, GanduInstance):
            return obj.get(node.prop)
        if isinstance(obj, dict):
            if node.prop in obj:
                return obj[node.prop]
            raise GanduKeyError(node.prop)

        # Python object attribute
        if hasattr(obj, node.prop):
            return getattr(obj, node.prop)

        raise GanduNameError(f"{node.prop} (on {type(obj).__name__})")

    def eval_SelfAccess(self, node, env):
        instance = env.get('apna')
        if isinstance(instance, GanduInstance):
            try:
                return instance.get(node.prop)
            except GanduNameError:
                return None
        raise GanduRuntimeError("'apna' sirf class ke andar use hota hai!")

    def eval_SuperCall(self, node, env):
        instance = env.get('apna')
        if isinstance(instance, GanduInstance) and instance.klass.parent_class:
            parent = instance.klass.parent_class
            if node.method in parent.methods:
                method = parent.methods[node.method]
                args = [self.evaluate(arg, env) for arg in node.args]
                method_env = method.closure.create_child(f"super:{node.method}")
                method_env.define('apna', instance)
                for i, param in enumerate(method.params):
                    if i < len(args):
                        method_env.define(param, args[i])
                try:
                    self.execute_block(method.body, method_env)
                except GanduReturnSignal as ret:
                    return ret.value
                return None
        raise GanduRuntimeError("baap call sirf child class mein kar sakta hai!")

    def eval_LambdaExpr(self, node, env):
        return GanduLambda(node.params, node.body, env)

    def eval_TernaryExpr(self, node, env):
        condition = self.evaluate(node.condition, env)
        if condition:
            return self.evaluate(node.true_val, env)
        return self.evaluate(node.false_val, env)

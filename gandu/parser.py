"""
🐒 Gandu Language — Parser
Tokens se AST banata hai. Recursive descent parser.
"""

from .lexer import TokenType
from .ast_nodes import *
from .errors import GanduSyntaxError, GanduSanskarError


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def error(self, msg=""):
        token = self.current()
        raise GanduSyntaxError(msg, token.line, token.col)

    def current(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return self.tokens[-1]  # EOF

    def peek(self, offset=1):
        pos = self.pos + offset
        if pos < len(self.tokens):
            return self.tokens[pos]
        return self.tokens[-1]

    def advance(self):
        token = self.current()
        self.pos += 1
        return token

    def expect(self, token_type, msg=""):
        token = self.current()
        if token.type != token_type:
            expected = token_type.name
            got = token.type.name
            if not msg:
                msg = f"'{expected}' expected tha, '{got}' mila (value: {token.value!r})"
            self.error(msg)
        return self.advance()

    def skip_newlines(self):
        while self.current().type == TokenType.NEWLINE:
            self.advance()

    def match(self, *types):
        if self.current().type in types:
            return self.advance()
        return None

    def check(self, *types):
        return self.current().type in types

    # ============== TOP-LEVEL PARSING ==============

    def parse(self):
        """Parse the entire program."""
        self.skip_newlines()

        # Check for Jai Shree Ram
        if self.current().type != TokenType.JAI_SHREE_RAM:
            raise GanduSanskarError("start", self.current().line)
        self.advance()
        self.skip_newlines()

        # Parse body
        body = []
        while self.current().type not in (TokenType.JAI_HIND, TokenType.EOF):
            stmt = self.parse_statement()
            if stmt is not None:
                body.append(stmt)
            self.skip_newlines()

        # Check for Jai Hind
        if self.current().type != TokenType.JAI_HIND:
            raise GanduSanskarError("end", self.current().line)
        self.advance()

        return Program(body)

    # ============== STATEMENTS ==============

    def parse_statement(self):
        """Parse a single statement."""
        self.skip_newlines()
        token = self.current()

        if token.type == TokenType.EOF:
            return None

        if token.type == TokenType.NEWLINE:
            self.advance()
            return None

        # Main block: shuru kar { ... }
        if token.type == TokenType.SHURU_KAR:
            return self.parse_main_block()

        # Variable declaration: bhai x = 10
        if token.type == TokenType.BHAI:
            return self.parse_var_declaration()

        # Constant declaration: pakka PI = 3.14
        if token.type == TokenType.PAKKA:
            return self.parse_var_declaration(is_const=True)

        # If statement: agar (...) { ... }
        if token.type == TokenType.AGAR:
            return self.parse_if_statement()

        # While loop: jab tak (...) { ... }
        if token.type == TokenType.JAB_TAK:
            return self.parse_while_loop()

        # For loop: har ek (i andar ...) { ... }
        if token.type == TokenType.HAR_EK:
            return self.parse_for_loop()

        # Function definition: kaam func_name(...) { ... }
        if token.type == TokenType.KAAM:
            return self.parse_function_def()

        # Class definition: gang ClassName { ... }
        if token.type == TokenType.GANG:
            return self.parse_class_def()

        # Return: de_de value
        if token.type == TokenType.DE_DE:
            return self.parse_return()

        # Break: tod_de
        if token.type == TokenType.TOD_DE:
            self.advance()
            return BreakStatement()

        # Continue: aage_badh
        if token.type == TokenType.AAGE_BADH:
            self.advance()
            return ContinueStatement()

        # Try-catch: try_kar { ... } pakda (e) { ... }
        if token.type == TokenType.TRY_KAR:
            return self.parse_try_catch()

        # Raise: gaali_de("message")
        if token.type == TokenType.GAALI_DE:
            return self.parse_raise()

        # Import: la module
        if token.type == TokenType.LA:
            return self.parse_import()

        # From import: manga module se name
        if token.type == TokenType.MANGA:
            return self.parse_from_import()

        # Jugaad import: jugaad module
        if token.type == TokenType.JUGAAD:
            return self.parse_jugaad_import()

        # Constructor: naya(...) { ... }
        if token.type == TokenType.NAYA:
            return self.parse_constructor()

        # Expression statement (function calls, assignments, etc.)
        return self.parse_expression_statement()

    def parse_main_block(self):
        """shuru kar { ... }"""
        self.advance()  # skip 'shuru kar'
        self.skip_newlines()
        self.expect(TokenType.LBRACE, "'shuru kar' ke baad '{' lagana bhool gaya!")
        body = self.parse_block_body()
        return Block(body)

    def parse_block_body(self):
        """Parse statements until closing brace }."""
        statements = []
        self.skip_newlines()
        while not self.check(TokenType.RBRACE, TokenType.EOF):
            stmt = self.parse_statement()
            if stmt is not None:
                statements.append(stmt)
            self.skip_newlines()
        self.expect(TokenType.RBRACE, "'}' lagana bhool gaya! Block close kar!")
        return statements

    def parse_var_declaration(self, is_const=False):
        """bhai x = 10 or pakka PI = 3.14"""
        self.advance()  # skip 'bhai' or 'pakka'
        name_token = self.expect(TokenType.IDENTIFIER, "Variable ka naam toh daal!")
        name = name_token.value

        if self.match(TokenType.ASSIGN):
            value = self.parse_expression()
        else:
            value = NoneLiteral()

        return VarDeclaration(name, value, is_const)

    def parse_if_statement(self):
        """agar (condition) { ... } nahi toh (condition) { ... } warna { ... }"""
        self.advance()  # skip 'agar'
        self.expect(TokenType.LPAREN, "'agar' ke baad '(' laga!")
        condition = self.parse_expression()
        self.expect(TokenType.RPAREN, "')' lagana bhool gaya!")
        self.skip_newlines()
        self.expect(TokenType.LBRACE, "'agar' ke baad '{' laga!")
        body = self.parse_block_body()

        elif_clauses = []
        else_body = None

        self.skip_newlines()

        # nahi toh (elif)
        while self.check(TokenType.NAHI_TOH):
            self.advance()  # skip 'nahi toh'
            self.expect(TokenType.LPAREN)
            elif_cond = self.parse_expression()
            self.expect(TokenType.RPAREN)
            self.skip_newlines()
            self.expect(TokenType.LBRACE)
            elif_body = self.parse_block_body()
            elif_clauses.append((elif_cond, elif_body))
            self.skip_newlines()

        # warna (else)
        if self.check(TokenType.WARNA):
            self.advance()
            self.skip_newlines()
            self.expect(TokenType.LBRACE)
            else_body = self.parse_block_body()

        return IfStatement(condition, body, elif_clauses, else_body)

    def parse_while_loop(self):
        """jab tak (condition) { ... }"""
        self.advance()  # skip 'jab tak'
        self.expect(TokenType.LPAREN)
        condition = self.parse_expression()
        self.expect(TokenType.RPAREN)
        self.skip_newlines()
        self.expect(TokenType.LBRACE)
        body = self.parse_block_body()
        return WhileLoop(condition, body)

    def parse_for_loop(self):
        """har ek (i andar iterable) { ... }"""
        self.advance()  # skip 'har ek'
        self.expect(TokenType.LPAREN)
        var_token = self.expect(TokenType.IDENTIFIER, "Loop variable ka naam daal!")
        var_name = var_token.value
        self.expect(TokenType.ANDAR, "'andar' likhna bhool gaya! e.g., har ek (i andar range(10))")
        iterable = self.parse_expression()
        self.expect(TokenType.RPAREN)
        self.skip_newlines()
        self.expect(TokenType.LBRACE)
        body = self.parse_block_body()
        return ForLoop(var_name, iterable, body)

    def parse_function_def(self):
        """kaam func_name(params) { ... }"""
        self.advance()  # skip 'kaam'
        name_token = self.expect(TokenType.IDENTIFIER, "Function ka naam toh daal!")
        name = name_token.value
        self.expect(TokenType.LPAREN)

        params = []
        defaults = {}
        while not self.check(TokenType.RPAREN):
            if params:
                self.expect(TokenType.COMMA)
            param_token = self.expect(TokenType.IDENTIFIER)
            param_name = param_token.value
            if self.match(TokenType.ASSIGN):
                default_val = self.parse_expression()
                defaults[param_name] = default_val
            params.append(param_name)

        self.expect(TokenType.RPAREN)
        self.skip_newlines()
        self.expect(TokenType.LBRACE)
        body = self.parse_block_body()
        return FunctionDef(name, params, body, defaults)

    def parse_class_def(self):
        """gang ClassName { ... } or gang ClassName baap_ka(Parent) { ... }"""
        self.advance()  # skip 'gang'
        name_token = self.expect(TokenType.IDENTIFIER, "Class ka naam toh daal!")
        name = name_token.value
        parent = None

        if self.check(TokenType.BAAP_KA):
            self.advance()  # skip 'baap_ka'
            self.expect(TokenType.LPAREN)
            parent_token = self.expect(TokenType.IDENTIFIER)
            parent = parent_token.value
            self.expect(TokenType.RPAREN)

        self.skip_newlines()
        self.expect(TokenType.LBRACE)
        body = self.parse_block_body()
        return ClassDef(name, parent, body)

    def parse_constructor(self):
        """naya(params) { ... }"""
        self.advance()  # skip 'naya'
        self.expect(TokenType.LPAREN)
        params = []
        while not self.check(TokenType.RPAREN):
            if params:
                self.expect(TokenType.COMMA)
            param_token = self.expect(TokenType.IDENTIFIER)
            params.append(param_token.value)
        self.expect(TokenType.RPAREN)
        self.skip_newlines()
        self.expect(TokenType.LBRACE)
        body = self.parse_block_body()
        return ConstructorDef(params, body)

    def parse_return(self):
        """de_de expression"""
        self.advance()  # skip 'de_de'
        value = None
        if not self.check(TokenType.NEWLINE, TokenType.RBRACE, TokenType.EOF):
            value = self.parse_expression()
        return ReturnStatement(value)

    def parse_try_catch(self):
        """try_kar { ... } pakda (e) { ... } chahe_jo_ho { ... }"""
        self.advance()  # skip 'try_kar'
        self.skip_newlines()
        self.expect(TokenType.LBRACE)
        try_body = self.parse_block_body()

        self.skip_newlines()
        catch_var = None
        catch_body = []

        if self.check(TokenType.PAKDA):
            self.advance()
            self.expect(TokenType.LPAREN)
            catch_var_token = self.expect(TokenType.IDENTIFIER)
            catch_var = catch_var_token.value
            self.expect(TokenType.RPAREN)
            self.skip_newlines()
            self.expect(TokenType.LBRACE)
            catch_body = self.parse_block_body()

        self.skip_newlines()
        finally_body = None

        if self.check(TokenType.CHAHE_JO_HO):
            self.advance()
            self.skip_newlines()
            self.expect(TokenType.LBRACE)
            finally_body = self.parse_block_body()

        return TryCatch(try_body, catch_var, catch_body, finally_body)

    def parse_raise(self):
        """gaali_de("error message")"""
        self.advance()  # skip 'gaali_de'
        self.expect(TokenType.LPAREN)
        message = self.parse_expression()
        self.expect(TokenType.RPAREN)
        return RaiseStatement(message)

    def parse_import(self):
        """la module_name"""
        self.advance()  # skip 'la'
        name_token = self.expect(TokenType.IDENTIFIER, "Module ka naam toh daal!")
        return ImportStatement(name_token.value)

    def parse_from_import(self):
        """manga module se name1, name2"""
        self.advance()  # skip 'manga'
        module_token = self.expect(TokenType.IDENTIFIER, "Module ka naam daal!")
        self.expect(TokenType.SE, "'se' lagana bhool gaya! e.g., manga json se load")
        names = []
        name_token = self.expect(TokenType.IDENTIFIER)
        names.append(name_token.value)
        while self.match(TokenType.COMMA):
            name_token = self.expect(TokenType.IDENTIFIER)
            names.append(name_token.value)
        return FromImportStatement(module_token.value, names)

    def parse_jugaad_import(self):
        """jugaad module_name"""
        self.advance()  # skip 'jugaad'
        name_token = self.expect(TokenType.IDENTIFIER, "Jugaad module ka naam daal!")
        return JugaadImport(name_token.value)

    def parse_expression_statement(self):
        """Parse expression as statement, handling assignments."""
        expr = self.parse_expression()

        # Check for assignment: x = value
        if self.check(TokenType.ASSIGN):
            self.advance()
            value = self.parse_expression()
            if isinstance(expr, (Identifier, IndexAccess, PropertyAccess, SelfAccess)):
                return Assignment(expr, value)
            else:
                self.error("Assignment ka left side galat hai!")

        # Check for compound assignment: x += value
        compound_ops = {
            TokenType.PLUS_ASSIGN: '+=',
            TokenType.MINUS_ASSIGN: '-=',
            TokenType.STAR_ASSIGN: '*=',
            TokenType.SLASH_ASSIGN: '/=',
        }
        for token_type, op in compound_ops.items():
            if self.check(token_type):
                self.advance()
                value = self.parse_expression()
                if not isinstance(expr, (Identifier, IndexAccess, PropertyAccess, SelfAccess)):
                    self.error("Compound assignment ka left side galat hai!")
                return CompoundAssignment(expr, op, value)

        return ExpressionStatement(expr)

    # ============== EXPRESSIONS (Precedence climbing) ==============

    def parse_expression(self):
        """Top-level expression parser."""
        return self.parse_or()

    def parse_or(self):
        """ya (or) — lowest precedence."""
        left = self.parse_and()
        while self.check(TokenType.YA):
            self.advance()
            right = self.parse_and()
            left = LogicalOp(left, 'ya', right)
        return left

    def parse_and(self):
        """aur (and)."""
        left = self.parse_not()
        while self.check(TokenType.AUR):
            self.advance()
            right = self.parse_not()
            left = LogicalOp(left, 'aur', right)
        return left

    def parse_not(self):
        """nahi (not)."""
        if self.check(TokenType.NAHI):
            self.advance()
            operand = self.parse_not()
            return NotOp(operand)
        return self.parse_comparison()

    def parse_comparison(self):
        """==, !=, <, >, <=, >="""
        left = self.parse_in_expr()
        comp_ops = {
            TokenType.EQUAL: '==',
            TokenType.NOT_EQUAL: '!=',
            TokenType.LESS: '<',
            TokenType.GREATER: '>',
            TokenType.LESS_EQUAL: '<=',
            TokenType.GREATER_EQUAL: '>=',
        }
        while self.current().type in comp_ops:
            op_token = self.advance()
            op = comp_ops[op_token.type]
            right = self.parse_in_expr()
            left = Comparison(left, op, right)
        return left

    def parse_in_expr(self):
        """x andar collection"""
        left = self.parse_addition()
        if self.check(TokenType.ANDAR):
            self.advance()
            collection = self.parse_addition()
            return InExpr(left, collection)
        return left

    def parse_addition(self):
        """+, -"""
        left = self.parse_multiplication()
        while self.check(TokenType.PLUS, TokenType.MINUS):
            op = self.advance().value
            right = self.parse_multiplication()
            left = BinaryOp(left, op, right)
        return left

    def parse_multiplication(self):
        """*, /, //, %"""
        left = self.parse_power()
        while self.check(TokenType.STAR, TokenType.SLASH, TokenType.DOUBLE_SLASH, TokenType.PERCENT):
            op = self.advance().value
            right = self.parse_power()
            left = BinaryOp(left, op, right)
        return left

    def parse_power(self):
        """** (right-associative)"""
        base = self.parse_unary()
        if self.check(TokenType.POWER):
            self.advance()
            exp = self.parse_power()  # right-associative recursion
            return BinaryOp(base, '**', exp)
        return base

    def parse_unary(self):
        """-x, +x"""
        if self.check(TokenType.MINUS):
            self.advance()
            operand = self.parse_unary()
            return UnaryOp('-', operand)
        if self.check(TokenType.PLUS):
            self.advance()
            operand = self.parse_unary()
            return operand
        return self.parse_postfix()

    def parse_postfix(self):
        """Function calls, indexing, property access."""
        expr = self.parse_primary()

        while True:
            if self.check(TokenType.LPAREN):
                # Function call: expr(args)
                self.advance()
                args = self.parse_arg_list()
                self.expect(TokenType.RPAREN)
                expr = FunctionCall(expr, args)
            elif self.check(TokenType.LBRACKET):
                # Index access: expr[index]
                self.advance()
                # Check for slice
                if self.check(TokenType.COLON):
                    # [:end] or [:end:step]
                    self.advance()
                    end = None
                    step = None
                    if not self.check(TokenType.RBRACKET, TokenType.COLON):
                        end = self.parse_expression()
                    if self.match(TokenType.COLON):
                        if not self.check(TokenType.RBRACKET):
                            step = self.parse_expression()
                    self.expect(TokenType.RBRACKET)
                    expr = SliceAccess(expr, None, end, step)
                else:
                    index = self.parse_expression()
                    if self.check(TokenType.COLON):
                        # [start:end] or [start:end:step]
                        self.advance()
                        end = None
                        step = None
                        if not self.check(TokenType.RBRACKET, TokenType.COLON):
                            end = self.parse_expression()
                        if self.match(TokenType.COLON):
                            if not self.check(TokenType.RBRACKET):
                                step = self.parse_expression()
                        self.expect(TokenType.RBRACKET)
                        expr = SliceAccess(expr, index, end, step)
                    else:
                        self.expect(TokenType.RBRACKET)
                        expr = IndexAccess(expr, index)
            elif self.check(TokenType.DOT):
                # Property access: expr.prop
                self.advance()
                prop_token = self.expect(TokenType.IDENTIFIER, "Dot ke baad property ka naam daal!")
                prop_name = prop_token.value
                # Check if it's a method call: expr.method(args)
                if self.check(TokenType.LPAREN):
                    self.advance()
                    args = self.parse_arg_list()
                    self.expect(TokenType.RPAREN)
                    expr = MethodCall(expr, prop_name, args)
                else:
                    expr = PropertyAccess(expr, prop_name)
            else:
                break

        return expr

    def parse_arg_list(self):
        """Parse comma-separated argument list."""
        args = []
        if not self.check(TokenType.RPAREN):
            args.append(self.parse_expression())
            while self.match(TokenType.COMMA):
                args.append(self.parse_expression())
        return args

    def parse_primary(self):
        """Parse primary expressions (literals, identifiers, grouped)."""
        token = self.current()

        # Number literal
        if token.type == TokenType.NUMBER:
            self.advance()
            return NumberLiteral(token.value)

        # String literal
        if token.type == TokenType.STRING:
            self.advance()
            return StringLiteral(token.value)

        # F-string literal
        if token.type == TokenType.FSTRING:
            self.advance()
            return FStringLiteral(token.value)

        # Boolean literals
        if token.type == TokenType.SACH:
            self.advance()
            return BoolLiteral(True)
        if token.type == TokenType.JHOOTH:
            self.advance()
            return BoolLiteral(False)

        # None literal
        if token.type == TokenType.KUCH_NAHI:
            self.advance()
            return NoneLiteral()

        # Self access: apna.prop
        if token.type == TokenType.APNA:
            self.advance()
            self.expect(TokenType.DOT, "'apna' ke baad '.' lagana hai!")
            prop_token = self.expect(TokenType.IDENTIFIER)
            prop = prop_token.value
            # Check for method call on self
            if self.check(TokenType.LPAREN):
                self.advance()
                args = self.parse_arg_list()
                self.expect(TokenType.RPAREN)
                return MethodCall(SelfAccess(prop), prop, args)
            # Check for assignment will be handled at statement level
            return SelfAccess(prop)

        # Super call: baap.method(args)
        if token.type == TokenType.BAAP:
            self.advance()
            self.expect(TokenType.DOT)
            method_token = self.expect(TokenType.IDENTIFIER)
            self.expect(TokenType.LPAREN)
            args = self.parse_arg_list()
            self.expect(TokenType.RPAREN)
            return SuperCall(method_token.value, args)

        # Lambda: lambda params : expr
        if token.type == TokenType.LAMBDA:
            self.advance()
            params = []
            while not self.check(TokenType.COLON):
                if params:
                    self.expect(TokenType.COMMA)
                param_token = self.expect(TokenType.IDENTIFIER)
                params.append(param_token.value)
            self.expect(TokenType.COLON)
            body = self.parse_expression()
            return LambdaExpr(params, body)

        # Grouped expression: (expr)
        if token.type == TokenType.LPAREN:
            self.advance()
            expr = self.parse_expression()
            self.expect(TokenType.RPAREN, "')' lagana bhool gaya!")
            return expr

        # Array literal: [1, 2, 3]
        if token.type == TokenType.LBRACKET:
            return self.parse_array_literal()

        # Dictionary literal: {"key": value}
        if token.type == TokenType.LBRACE:
            return self.parse_dict_literal()

        # Identifier
        if token.type == TokenType.IDENTIFIER:
            self.advance()
            return Identifier(token.value)

        self.error(f"Yeh kya hai '{token.value}'? Expression expected tha!")

    def parse_array_literal(self):
        """[1, 2, 3] or []"""
        self.advance()  # skip [
        elements = []
        self.skip_newlines()
        while not self.check(TokenType.RBRACKET):
            if elements:
                self.expect(TokenType.COMMA)
                self.skip_newlines()
            elements.append(self.parse_expression())
            self.skip_newlines()
        self.expect(TokenType.RBRACKET, "']' lagana bhool gaya!")
        return ArrayLiteral(elements)

    def parse_dict_literal(self):
        """{key: value, ...}"""
        self.advance()  # skip {
        pairs = []
        self.skip_newlines()

        # Distinguish between dict literal and block
        # If first content is string/identifier followed by colon, it's a dict
        if self.check(TokenType.RBRACE):
            self.advance()
            return DictLiteral([])

        # Try to parse as dict
        while not self.check(TokenType.RBRACE):
            if pairs:
                self.expect(TokenType.COMMA)
                self.skip_newlines()
            key = self.parse_expression()
            self.expect(TokenType.COLON, "Dictionary mein key ke baad ':' laga!")
            value = self.parse_expression()
            pairs.append((key, value))
            self.skip_newlines()

        self.expect(TokenType.RBRACE)
        return DictLiteral(pairs)

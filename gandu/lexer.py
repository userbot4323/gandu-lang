"""
🐒 Gandu Language — Lexer (Tokenizer)
Source code ko tokens mein todta hai.
"""

from enum import Enum, auto
from .errors import GanduSyntaxError


class TokenType(Enum):
    # Literals
    NUMBER = auto()
    STRING = auto()
    FSTRING = auto()
    IDENTIFIER = auto()

    # Keywords - Program structure
    JAI_SHREE_RAM = auto()   # program start
    JAI_HIND = auto()        # program end
    SHURU_KAR = auto()       # main block

    # Keywords - Variables
    BHAI = auto()            # variable declaration
    PAKKA = auto()           # constant declaration

    # Keywords - Values
    SACH = auto()            # True
    JHOOTH = auto()          # False
    KUCH_NAHI = auto()       # None

    # Keywords - Control flow
    AGAR = auto()            # if
    NAHI_TOH = auto()        # elif
    WARNA = auto()           # else
    JAB_TAK = auto()         # while
    HAR_EK = auto()          # for
    ANDAR = auto()           # in
    TOD_DE = auto()          # break
    AAGE_BADH = auto()       # continue

    # Keywords - Functions
    KAAM = auto()            # def (function)
    DE_DE = auto()           # return
    LAMBDA = auto()          # lambda

    # Keywords - Classes
    GANG = auto()            # class
    APNA = auto()            # self
    NAYA = auto()            # __init__ / constructor
    BAAP = auto()            # super
    BAAP_KA = auto()         # inheritance (extends)

    # Keywords - Error handling
    TRY_KAR = auto()         # try
    PAKDA = auto()           # except/catch
    CHAHE_JO_HO = auto()     # finally
    GAALI_DE = auto()        # raise

    # Keywords - Imports
    LA = auto()              # import
    MANGA = auto()           # from
    SE = auto()              # from ... se (import)
    JUGAAD = auto()          # import from gandu stdlib

    # Keywords - Logical
    AUR = auto()             # and
    YA = auto()              # or
    NAHI = auto()            # not

    # Operators
    PLUS = auto()            # +
    MINUS = auto()           # -
    STAR = auto()            # *
    SLASH = auto()           # /
    DOUBLE_SLASH = auto()    # //
    PERCENT = auto()         # %
    POWER = auto()           # **
    ASSIGN = auto()          # =
    PLUS_ASSIGN = auto()     # +=
    MINUS_ASSIGN = auto()    # -=
    STAR_ASSIGN = auto()     # *=
    SLASH_ASSIGN = auto()    # /=

    # Comparison
    EQUAL = auto()           # ==
    NOT_EQUAL = auto()       # !=
    LESS = auto()            # <
    GREATER = auto()         # >
    LESS_EQUAL = auto()      # <=
    GREATER_EQUAL = auto()   # >=

    # Delimiters
    LPAREN = auto()          # (
    RPAREN = auto()          # )
    LBRACE = auto()          # {
    RBRACE = auto()          # }
    LBRACKET = auto()        # [
    RBRACKET = auto()        # ]
    COMMA = auto()           # ,
    DOT = auto()             # .
    COLON = auto()           # :

    # Special
    NEWLINE = auto()
    EOF = auto()
    COMMENT = auto()


class Token:
    def __init__(self, type, value, line=1, col=1):
        self.type = type
        self.value = value
        self.line = line
        self.col = col

    def __repr__(self):
        return f"Token({self.type.name}, {self.value!r}, L{self.line})"


# Multi-word keywords need special handling (space-separated words)
MULTI_WORD_KEYWORDS = {
    'jai shree ram': TokenType.JAI_SHREE_RAM,
    'jai hind': TokenType.JAI_HIND,
    'shuru kar': TokenType.SHURU_KAR,
    'nahi toh': TokenType.NAHI_TOH,
    'jab tak': TokenType.JAB_TAK,
    'har ek': TokenType.HAR_EK,
}

SINGLE_KEYWORDS = {
    'bhai': TokenType.BHAI,
    'pakka': TokenType.PAKKA,
    'sach': TokenType.SACH,
    'jhooth': TokenType.JHOOTH,
    'kuch_nahi': TokenType.KUCH_NAHI,
    'agar': TokenType.AGAR,
    'warna': TokenType.WARNA,
    'andar': TokenType.ANDAR,
    'tod_de': TokenType.TOD_DE,
    'aage_badh': TokenType.AAGE_BADH,
    'kaam': TokenType.KAAM,
    'de_de': TokenType.DE_DE,
    'lambda': TokenType.LAMBDA,
    'gang': TokenType.GANG,
    'apna': TokenType.APNA,
    'naya': TokenType.NAYA,
    'baap': TokenType.BAAP,
    'baap_ka': TokenType.BAAP_KA,
    'try_kar': TokenType.TRY_KAR,
    'pakda': TokenType.PAKDA,
    'chahe_jo_ho': TokenType.CHAHE_JO_HO,
    'gaali_de': TokenType.GAALI_DE,
    'la': TokenType.LA,
    'manga': TokenType.MANGA,
    'se': TokenType.SE,
    'jugaad': TokenType.JUGAAD,
    'aur': TokenType.AUR,
    'ya': TokenType.YA,
    'nahi': TokenType.NAHI,
}


class Lexer:
    def __init__(self, source, filename="<stdin>"):
        self.source = source
        self.filename = filename
        self.pos = 0
        self.line = 1
        self.col = 1
        self.tokens = []

    def error(self, msg):
        raise GanduSyntaxError(msg, self.line, self.col)

    def peek(self, offset=0):
        pos = self.pos + offset
        if pos < len(self.source):
            return self.source[pos]
        return '\0'

    def advance(self):
        ch = self.source[self.pos]
        self.pos += 1
        if ch == '\n':
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def skip_whitespace(self):
        """Skip spaces and tabs (not newlines)."""
        while self.pos < len(self.source) and self.source[self.pos] in ' \t\r':
            self.advance()

    def read_string(self, quote_char):
        """Read a string literal."""
        start_line = self.line
        start_col = self.col
        self.advance()  # skip opening quote
        result = []

        while self.pos < len(self.source):
            ch = self.source[self.pos]
            if ch == '\\':
                self.advance()
                if self.pos < len(self.source):
                    esc = self.advance()
                    escape_map = {
                        'n': '\n', 't': '\t', 'r': '\r',
                        '\\': '\\', "'": "'", '"': '"'
                    }
                    result.append(escape_map.get(esc, '\\' + esc))
            elif ch == quote_char:
                self.advance()  # skip closing quote
                return Token(TokenType.STRING, ''.join(result), start_line, start_col)
            elif ch == '\n':
                self.error("String khatam nahi hua aur line khatam ho gayi!")
            else:
                result.append(self.advance())

        self.error("String ka end nahi mila! Quote close kar be!")

    def read_fstring(self, quote_char):
        """Read an f-string literal. Returns token with parts list."""
        start_line = self.line
        start_col = self.col
        self.advance()  # skip opening quote
        parts = []
        current_str = []

        while self.pos < len(self.source):
            ch = self.source[self.pos]
            if ch == '\\':
                self.advance()
                if self.pos < len(self.source):
                    esc = self.advance()
                    escape_map = {
                        'n': '\n', 't': '\t', 'r': '\r',
                        '\\': '\\', "'": "'", '"': '"',
                        '{': '{', '}': '}'
                    }
                    current_str.append(escape_map.get(esc, '\\' + esc))
            elif ch == '{':
                if self.peek(1) == '{':
                    # Escaped brace {{ → literal {
                    self.advance()
                    self.advance()
                    current_str.append('{')
                else:
                    # Start of expression
                    if current_str:
                        parts.append(''.join(current_str))
                        current_str = []
                    self.advance()  # skip {
                    expr_chars = []
                    depth = 1
                    while self.pos < len(self.source) and depth > 0:
                        c = self.source[self.pos]
                        if c == '{':
                            depth += 1
                        elif c == '}':
                            depth -= 1
                            if depth == 0:
                                break
                        expr_chars.append(c)
                        self.advance()
                    if depth != 0:
                        self.error("f-string mein } lagana bhool gaya!")
                    self.advance()  # skip }
                    parts.append(('expr', ''.join(expr_chars).strip()))
            elif ch == '}':
                if self.peek(1) == '}':
                    self.advance()
                    self.advance()
                    current_str.append('}')
                else:
                    self.error("Akela } f-string mein nahi aa sakta!")
            elif ch == quote_char:
                self.advance()
                if current_str:
                    parts.append(''.join(current_str))
                return Token(TokenType.FSTRING, parts, start_line, start_col)
            elif ch == '\n':
                self.error("f-string khatam nahi hua!")
            else:
                current_str.append(self.advance())

        self.error("f-string ka end nahi mila!")

    def read_number(self):
        """Read a number literal (int or float)."""
        start_line = self.line
        start_col = self.col
        result = []
        has_dot = False

        while self.pos < len(self.source):
            ch = self.source[self.pos]
            if ch.isdigit():
                result.append(self.advance())
            elif ch == '.' and not has_dot:
                # Check if next char is digit (to distinguish from method calls)
                if self.peek(1).isdigit():
                    has_dot = True
                    result.append(self.advance())
                else:
                    break
            elif ch == '_' and self.pos > 0:
                # Allow underscores in numbers: 1_000_000
                self.advance()
            else:
                break

        value_str = ''.join(result)
        if has_dot:
            return Token(TokenType.NUMBER, float(value_str), start_line, start_col)
        else:
            return Token(TokenType.NUMBER, int(value_str), start_line, start_col)

    def read_identifier_or_keyword(self):
        """Read an identifier or keyword."""
        start_line = self.line
        start_col = self.col
        start_pos = self.pos
        result = []

        while self.pos < len(self.source):
            ch = self.source[self.pos]
            if ch.isalnum() or ch == '_':
                result.append(self.advance())
            else:
                break

        word = ''.join(result)
        word_lower = word.lower()

        # Check for multi-word keywords by lookahead
        remaining = self.source[self.pos:]
        for multi_key, token_type in MULTI_WORD_KEYWORDS.items():
            parts = multi_key.split()
            if word_lower == parts[0] and len(parts) > 1:
                # Try to match remaining parts
                saved_pos = self.pos
                saved_line = self.line
                saved_col = self.col
                matched = True
                consumed_extra = []

                for part in parts[1:]:
                    # Skip whitespace
                    temp_spaces = []
                    while self.pos < len(self.source) and self.source[self.pos] in ' \t':
                        temp_spaces.append(self.advance())

                    # Try matching next word
                    next_word = []
                    while self.pos < len(self.source) and (self.source[self.pos].isalnum() or self.source[self.pos] == '_'):
                        next_word.append(self.advance())

                    next_word_str = ''.join(next_word)
                    if next_word_str.lower() != part:
                        matched = False
                        break
                    consumed_extra.extend(temp_spaces)
                    consumed_extra.extend(next_word)

                if matched:
                    return Token(token_type, multi_key, start_line, start_col)
                else:
                    # Rollback
                    self.pos = saved_pos
                    self.line = saved_line
                    self.col = saved_col

        # Check single keywords
        if word_lower in SINGLE_KEYWORDS:
            return Token(SINGLE_KEYWORDS[word_lower], word, start_line, start_col)

        # It's an identifier
        return Token(TokenType.IDENTIFIER, word, start_line, start_col)

    def skip_comment(self):
        """Skip ## single-line comment."""
        while self.pos < len(self.source) and self.source[self.pos] != '\n':
            self.advance()

    def skip_block_comment(self):
        """Skip ### ... ### block comment."""
        self.advance()  # skip 3rd #
        while self.pos < len(self.source):
            if (self.source[self.pos] == '#' and
                self.pos + 2 < len(self.source) and
                self.source[self.pos + 1] == '#' and
                self.source[self.pos + 2] == '#'):
                self.advance()
                self.advance()
                self.advance()
                return
            self.advance()
        self.error("Block comment (###) khatam nahi hua!")

    def tokenize(self):
        """Convert source to list of tokens."""
        self.tokens = []

        while self.pos < len(self.source):
            ch = self.source[self.pos]

            # Whitespace (not newline)
            if ch in ' \t\r':
                self.skip_whitespace()
                continue

            # Newline
            if ch == '\n':
                self.tokens.append(Token(TokenType.NEWLINE, '\\n', self.line, self.col))
                self.advance()
                continue

            # Comments
            if ch == '#':
                if self.peek(1) == '#' and self.peek(2) == '#':
                    # Block comment ###...###
                    self.advance()
                    self.advance()
                    self.skip_block_comment()
                    continue
                elif self.peek(1) == '#':
                    # Single-line comment ##
                    self.skip_comment()
                    continue

            # f-strings
            if ch == 'f' and self.peek(1) in ('"', "'"):
                self.advance()  # skip 'f'
                token = self.read_fstring(self.source[self.pos])
                self.tokens.append(token)
                continue

            # Strings
            if ch in ('"', "'"):
                token = self.read_string(ch)
                self.tokens.append(token)
                continue

            # Numbers
            if ch.isdigit():
                token = self.read_number()
                self.tokens.append(token)
                continue

            # Identifiers and keywords
            if ch.isalpha() or ch == '_':
                token = self.read_identifier_or_keyword()
                self.tokens.append(token)
                continue

            # Two-character operators
            two_char = ch + self.peek(1) if self.pos + 1 < len(self.source) else ''
            if two_char == '**':
                self.tokens.append(Token(TokenType.POWER, '**', self.line, self.col))
                self.advance(); self.advance()
                continue
            if two_char == '//':
                self.tokens.append(Token(TokenType.DOUBLE_SLASH, '//', self.line, self.col))
                self.advance(); self.advance()
                continue
            if two_char == '==':
                self.tokens.append(Token(TokenType.EQUAL, '==', self.line, self.col))
                self.advance(); self.advance()
                continue
            if two_char == '!=':
                self.tokens.append(Token(TokenType.NOT_EQUAL, '!=', self.line, self.col))
                self.advance(); self.advance()
                continue
            if two_char == '<=':
                self.tokens.append(Token(TokenType.LESS_EQUAL, '<=', self.line, self.col))
                self.advance(); self.advance()
                continue
            if two_char == '>=':
                self.tokens.append(Token(TokenType.GREATER_EQUAL, '>=', self.line, self.col))
                self.advance(); self.advance()
                continue
            if two_char == '+=':
                self.tokens.append(Token(TokenType.PLUS_ASSIGN, '+=', self.line, self.col))
                self.advance(); self.advance()
                continue
            if two_char == '-=':
                self.tokens.append(Token(TokenType.MINUS_ASSIGN, '-=', self.line, self.col))
                self.advance(); self.advance()
                continue
            if two_char == '*=':
                self.tokens.append(Token(TokenType.STAR_ASSIGN, '*=', self.line, self.col))
                self.advance(); self.advance()
                continue
            if two_char == '/=':
                self.tokens.append(Token(TokenType.SLASH_ASSIGN, '/=', self.line, self.col))
                self.advance(); self.advance()
                continue

            # Single-character operators/delimiters
            single_map = {
                '+': TokenType.PLUS,
                '-': TokenType.MINUS,
                '*': TokenType.STAR,
                '/': TokenType.SLASH,
                '%': TokenType.PERCENT,
                '=': TokenType.ASSIGN,
                '<': TokenType.LESS,
                '>': TokenType.GREATER,
                '(': TokenType.LPAREN,
                ')': TokenType.RPAREN,
                '{': TokenType.LBRACE,
                '}': TokenType.RBRACE,
                '[': TokenType.LBRACKET,
                ']': TokenType.RBRACKET,
                ',': TokenType.COMMA,
                '.': TokenType.DOT,
                ':': TokenType.COLON,
            }

            if ch in single_map:
                self.tokens.append(Token(single_map[ch], ch, self.line, self.col))
                self.advance()
                continue

            # Unknown character
            self.error(f"Yeh kya character hai '{ch}'? Samajh nahi aaya!")

        # Add EOF
        self.tokens.append(Token(TokenType.EOF, None, self.line, self.col))
        return self.tokens

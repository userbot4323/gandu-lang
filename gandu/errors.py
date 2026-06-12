"""
🐒 Gandu Language — Error Classes
Medium gaali wale error messages — desi style!
"""

import random


# ============== ROAST MESSAGE POOLS ==============

SANSKAR_ROASTS = [
    "Abe bhai, sanskar bhool gaya kya? Pehle 'Jai Shree Ram' bol!",
    "Oye! Bina 'Jai Shree Ram' ke code kaun likhta hai be?",
    "Ram Ram bol pehle, phir code chalega!",
    "Bhagwan ka naam le pehle, phir code likhio!",
    "Bina aashirwad ke code nahi chalega. 'Jai Shree Ram' likh!",
]

SANSKAR_END_ROASTS = [
    "Abe programme toh khatam kar! 'Jai Hind' likh aakhir mein!",
    "Code likhna aata hai, khatam karna nahi? 'Jai Hind' bol aakhir mein!",
    "Deshbhakti dikha aur 'Jai Hind' likh end mein!",
    "Bina 'Jai Hind' ke code adhura hai be!",
]

MAIN_BLOCK_ROASTS = [
    "Abe 'shuru kar {' toh likh! Logic kahaan daalega warna?",
    "Main block kidhar hai? 'shuru kar {' likh be!",
    "Code mein entry point toh hona chahiye! 'shuru kar {' laga!",
]

SYNTAX_ROASTS = [
    "Syntax seekh le pehle, phir code likh!",
    "Yeh kya likh diya? Hindi mein likhna tha, alien language mein nahi!",
    "Keyboard pe haath rakh ke so gaya tha kya?",
    "Yeh code hai ya puzzle? Syntax theek kar!",
    "Itna galat code toh Maine zindagi mein nahi dekha!",
]

NAME_ROASTS = [
    "Yeh '{name}' kya hai be? Kabhi define toh kiya nahi!",
    "'{name}' kahaan se aaya? Hawa mein se?",
    "'{name}' naam ka variable nahi hai idhar. Pehle bana toh sahi!",
    "Bhai '{name}' exist nahi karta. Sapne mein dekha tha kya?",
]

TYPE_ROASTS = [
    "Type mismatch hai be! {detail}",
    "Yeh operation in types pe nahi hota! {detail}",
    "Abe gadhe, {detail}",
    "Type galat hai! {detail}",
]

RUNTIME_ROASTS = [
    "Runtime mein fat gaya code! {detail}",
    "Abe chal kya raha hai? {detail}",
    "Kuch toh gadbad hai daya! {detail}",
    "Code phata! {detail}",
]

DIVISION_ROASTS = [
    "Zero se divide karega? Maths mein fail tha kya?",
    "0 se bhag dena possible nahi hai be!",
    "Division by zero? Yeh kaunsi duniya mein hota hai?",
]

IMPORT_ROASTS = [
    "Module '{name}' nahi mila! Dhang se naam likh!",
    "'{name}' import nahi ho raha. Check kar module installed hai ya nahi!",
    "Abe '{name}' module kahaan hai? Pehle install kar!",
]

CONST_ROASTS = [
    "Abe '{name}' pakka hai! Usse change nahi kar sakta!",
    "'{name}' constant hai be, overwrite mat kar!",
    "Pakka variable ko change karne ki himmat? '{name}' fix hai!",
]

INDEX_ROASTS = [
    "Index out of range hai be! Itne element nahi hai!",
    "Abe itna bada array nahi hai! Index check kar!",
    "List mein utne items nahi hai, index galat hai!",
]

KEY_ROASTS = [
    "Key '{key}' nahi mili dictionary mein!",
    "Abe '{key}' kaunsi chabi hai? Dictionary mein nahi hai!",
]

ARGUMENT_ROASTS = [
    "Function '{name}' ko {expected} arguments chahiye, tu ne {got} diye!",
    "Abe '{name}' mein {expected} cheezein daalni thi, {got} daal diya!",
]


# ============== ERROR CLASSES ==============

class GanduError(Exception):
    """Base error class for Gandu language."""
    def __init__(self, message, line=None, col=None):
        self.line = line
        self.col = col
        if line is not None:
            prefix = f"[Line {line}]"
            if col is not None:
                prefix = f"[Line {line}, Col {col}]"
            message = f"{prefix} {message}"
        super().__init__(message)


class GanduSanskarError(GanduError):
    """Missing Jai Shree Ram / Jai Hind / shuru kar."""
    def __init__(self, error_type="start", line=None):
        if error_type == "start":
            msg = random.choice(SANSKAR_ROASTS)
        elif error_type == "end":
            msg = random.choice(SANSKAR_END_ROASTS)
        elif error_type == "main":
            msg = random.choice(MAIN_BLOCK_ROASTS)
        else:
            msg = "Sanskar nahi hai tujhme!"
        super().__init__(f"SanskarError: {msg}", line)


class GanduSyntaxError(GanduError):
    """Bad syntax."""
    def __init__(self, detail="", line=None, col=None):
        roast = random.choice(SYNTAX_ROASTS)
        msg = f"SyntaxError: {roast}"
        if detail:
            msg += f"\n  → {detail}"
        super().__init__(msg, line, col)


class GanduNameError(GanduError):
    """Undefined variable/function."""
    def __init__(self, name, line=None):
        roast = random.choice(NAME_ROASTS).format(name=name)
        super().__init__(f"NameError: {roast}", line)


class GanduTypeError(GanduError):
    """Type mismatch."""
    def __init__(self, detail="", line=None):
        roast = random.choice(TYPE_ROASTS).format(detail=detail)
        super().__init__(f"TypeError: {roast}", line)


class GanduRuntimeError(GanduError):
    """General runtime error."""
    def __init__(self, detail="", line=None):
        roast = random.choice(RUNTIME_ROASTS).format(detail=detail)
        super().__init__(f"RuntimeError: {roast}", line)


class GanduDivisionError(GanduError):
    """Division by zero."""
    def __init__(self, line=None):
        roast = random.choice(DIVISION_ROASTS)
        super().__init__(f"MathError: {roast}", line)


class GanduImportError(GanduError):
    """Module not found."""
    def __init__(self, name, line=None):
        roast = random.choice(IMPORT_ROASTS).format(name=name)
        super().__init__(f"ImportError: {roast}", line)


class GanduConstError(GanduError):
    """Trying to reassign a constant."""
    def __init__(self, name, line=None):
        roast = random.choice(CONST_ROASTS).format(name=name)
        super().__init__(f"ConstError: {roast}", line)


class GanduIndexError(GanduError):
    """Index out of range."""
    def __init__(self, line=None):
        roast = random.choice(INDEX_ROASTS)
        super().__init__(f"IndexError: {roast}", line)


class GanduKeyError(GanduError):
    """Dictionary key not found."""
    def __init__(self, key, line=None):
        roast = random.choice(KEY_ROASTS).format(key=key)
        super().__init__(f"KeyError: {roast}", line)


class GanduArgumentError(GanduError):
    """Wrong number of arguments."""
    def __init__(self, name, expected, got, line=None):
        roast = random.choice(ARGUMENT_ROASTS).format(
            name=name, expected=expected, got=got
        )
        super().__init__(f"ArgumentError: {roast}", line)


class GanduReturnSignal(Exception):
    """Internal signal for return statements — not a real error."""
    def __init__(self, value=None):
        self.value = value
        super().__init__("return")


class GanduBreakSignal(Exception):
    """Internal signal for break — not a real error."""
    pass


class GanduContinueSignal(Exception):
    """Internal signal for continue — not a real error."""
    pass

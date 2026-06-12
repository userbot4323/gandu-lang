"""
🐒 Gandu Language — Built-in Functions
Sab built-in functions yahaan define hote hai.
"""

import random
import time
import math


class GanduCallable:
    """Base class for callable objects in Gandu."""
    def __init__(self, name, func, arity=-1):
        self.name = name
        self.func = func
        self.arity = arity  # -1 = variable args

    def call(self, args):
        return self.func(*args)

    def __repr__(self):
        return f"<builtin {self.name}>"


def _bol(*args):
    """Print function — bol()"""
    parts = []
    for a in args:
        if a is None:
            parts.append("kuch_nahi")
        elif isinstance(a, bool):
            parts.append("sach" if a else "jhooth")
        else:
            parts.append(str(a))
    print(' '.join(parts))
    return None


def _sun(*args):
    """Input function — sun()"""
    prompt = args[0] if args else ""
    result = input(str(prompt))
    # Try to convert to number
    try:
        if '.' in result:
            return float(result)
        return int(result)
    except ValueError:
        return result


def _chilla(*args):
    """Print in uppercase — chilla()"""
    text = ' '.join(str(a) for a in args)
    print(text.upper())
    return None


def _naap(*args):
    """Length function — naap()"""
    if len(args) != 1:
        raise ValueError("naap() mein ek cheez daal!")
    return len(args[0])


def _jhund(*args):
    """Create array — jhund()"""
    return list(args)


def _daal(*args):
    """Append to array — daal(arr, value)"""
    if len(args) < 2:
        raise ValueError("daal() mein array aur value dono daal!")
    args[0].append(args[1])
    return args[0]


def _nikaal(*args):
    """Pop from array — nikaal(arr) or nikaal(arr, index)"""
    if len(args) == 1:
        return args[0].pop()
    elif len(args) == 2:
        return args[0].pop(args[1])
    raise ValueError("nikaal() mein array daal!")


def _khazana(*args):
    """Create dict — khazana() (empty dict)"""
    if len(args) == 0:
        return {}
    # If args are pairs, create dict
    if len(args) == 1 and isinstance(args[0], dict):
        return dict(args[0])
    return {}


def _chabi(*args):
    """Get dict keys — chabi(dict)"""
    if len(args) != 1 or not isinstance(args[0], dict):
        raise ValueError("chabi() mein dictionary daal!")
    return list(args[0].keys())


def _cheez(*args):
    """Get dict values — cheez(dict)"""
    if len(args) != 1 or not isinstance(args[0], dict):
        raise ValueError("cheez() mein dictionary daal!")
    return list(args[0].values())


def _jod(*args):
    """String concatenation — jod(s1, s2, ...)"""
    return ''.join(str(a) for a in args)


def _tod(*args):
    """String split — tod(s, separator)"""
    if len(args) == 1:
        return args[0].split()
    elif len(args) == 2:
        return args[0].split(str(args[1]))
    raise ValueError("tod() mein string aur separator daal!")


def _bada(*args):
    """Uppercase — bada(s)"""
    return str(args[0]).upper()


def _chhota(*args):
    """Lowercase — chhota(s)"""
    return str(args[0]).lower()


def _badal(*args):
    """String replace — badal(s, old, new)"""
    if len(args) != 3:
        raise ValueError("badal() mein string, purana, naya — teen cheezein daal!")
    return str(args[0]).replace(str(args[1]), str(args[2]))


def _raand(*args):
    """Random number — raand(min, max) or raand(max)"""
    if len(args) == 0:
        return random.randint(1, 100)
    elif len(args) == 1:
        return random.randint(1, int(args[0]))
    elif len(args) == 2:
        return random.randint(int(args[0]), int(args[1]))
    raise ValueError("raand() mein max ya min, max daal!")


def _rukja(*args):
    """Sleep — rukja(seconds)"""
    if len(args) != 1:
        raise ValueError("rukja() mein seconds daal!")
    time.sleep(float(args[0]))
    return None


def _type_bata(*args):
    """Get type — type_bata(value)"""
    if len(args) != 1:
        raise ValueError("type_bata() mein ek value daal!")
    val = args[0]
    if isinstance(val, bool):
        return "haan_ya_na"
    elif isinstance(val, int):
        return "number"
    elif isinstance(val, float):
        return "dashamlav"
    elif isinstance(val, str):
        return "shabd"
    elif isinstance(val, list):
        return "jhund"
    elif isinstance(val, dict):
        return "khazana"
    elif val is None:
        return "kuch_nahi"
    return type(val).__name__


def _number(*args):
    """Convert to int — number(value)"""
    if len(args) != 1:
        raise ValueError("number() mein ek value daal!")
    return int(args[0])


def _dashamlav(*args):
    """Convert to float — dashamlav(value)"""
    if len(args) != 1:
        raise ValueError("dashamlav() mein ek value daal!")
    return float(args[0])


def _shabd(*args):
    """Convert to string — shabd(value)"""
    if len(args) != 1:
        raise ValueError("shabd() mein ek value daal!")
    val = args[0]
    if val is None:
        return "kuch_nahi"
    if isinstance(val, bool):
        return "sach" if val else "jhooth"
    return str(val)


def _haan_ya_na(*args):
    """Convert to bool — haan_ya_na(value)"""
    if len(args) != 1:
        raise ValueError("haan_ya_na() mein ek value daal!")
    return bool(args[0])


def _range_func(*args):
    """Range function — range(stop) or range(start, stop) or range(start, stop, step)"""
    if len(args) == 1:
        return list(range(int(args[0])))
    elif len(args) == 2:
        return list(range(int(args[0]), int(args[1])))
    elif len(args) == 3:
        return list(range(int(args[0]), int(args[1]), int(args[2])))
    raise ValueError("range() mein arguments galat hai!")


def _sorted_func(*args):
    """Sorted — sorted(list)"""
    if len(args) == 1:
        return sorted(args[0])
    raise ValueError("sorted() mein ek list daal!")


def _reversed_func(*args):
    """Reversed — ulta(list)"""
    if len(args) == 1:
        return list(reversed(args[0]))
    raise ValueError("ulta() mein ek list daal!")


def _abs_func(*args):
    """Absolute value"""
    if len(args) == 1:
        return abs(args[0])
    raise ValueError("abs() mein ek number daal!")


def _round_func(*args):
    """Round — gol(number) or gol(number, digits)"""
    if len(args) == 1:
        return round(args[0])
    elif len(args) == 2:
        return round(args[0], int(args[1]))
    raise ValueError("gol() mein number daal!")


def _jod_sab(*args):
    """Sum of list — jod_sab(list)"""
    if len(args) == 1:
        return sum(args[0])
    raise ValueError("jod_sab() mein ek list daal!")


def _sabse_bada(*args):
    """Max — sabse_bada(list) or sabse_bada(a, b, ...)"""
    if len(args) == 1 and isinstance(args[0], (list, tuple)):
        return max(args[0])
    return max(args)


def _sabse_chhota(*args):
    """Min — sabse_chhota(list) or sabse_chhota(a, b, ...)"""
    if len(args) == 1 and isinstance(args[0], (list, tuple)):
        return min(args[0])
    return min(args)


def _enumerate_func(*args):
    """Enumerate — ginti(list)"""
    if len(args) == 1:
        return list(enumerate(args[0]))
    raise ValueError("ginti() mein ek list daal!")


def _zip_func(*args):
    """Zip — jodi(list1, list2)"""
    return list(zip(*args))


def _map_func(*args):
    """Map — naqsha(func, list)"""
    if len(args) == 2:
        func, lst = args
        if hasattr(func, 'call'):
            return [func.call([item]) for item in lst]
        elif callable(func):
            return [func(item) for item in lst]
    raise ValueError("naqsha() mein function aur list daal!")


def _filter_func(*args):
    """Filter — chhan(func, list)"""
    if len(args) == 2:
        func, lst = args
        if hasattr(func, 'call'):
            return [item for item in lst if func.call([item])]
        elif callable(func):
            return [item for item in lst if func(item)]
    raise ValueError("chhan() mein function aur list daal!")


def get_builtins():
    """Return dict of all built-in functions."""
    return {
        # I/O
        'bol': GanduCallable('bol', _bol, -1),
        'sun': GanduCallable('sun', _sun, -1),
        'chilla': GanduCallable('chilla', _chilla, -1),

        # Arrays
        'jhund': GanduCallable('jhund', _jhund, -1),
        'daal': GanduCallable('daal', _daal, 2),
        'nikaal': GanduCallable('nikaal', _nikaal, -1),
        'naap': GanduCallable('naap', _naap, 1),

        # Dict
        'khazana': GanduCallable('khazana', _khazana, -1),
        'chabi': GanduCallable('chabi', _chabi, 1),
        'cheez': GanduCallable('cheez', _cheez, 1),

        # String
        'jod': GanduCallable('jod', _jod, -1),
        'tod': GanduCallable('tod', _tod, -1),
        'bada': GanduCallable('bada', _bada, 1),
        'chhota': GanduCallable('chhota', _chhota, 1),
        'badal': GanduCallable('badal', _badal, 3),

        # Type conversion
        'number': GanduCallable('number', _number, 1),
        'dashamlav': GanduCallable('dashamlav', _dashamlav, 1),
        'shabd': GanduCallable('shabd', _shabd, 1),
        'haan_ya_na': GanduCallable('haan_ya_na', _haan_ya_na, 1),

        # Type checking
        'type_bata': GanduCallable('type_bata', _type_bata, 1),

        # Utility
        'raand': GanduCallable('raand', _raand, -1),
        'rukja': GanduCallable('rukja', _rukja, 1),
        'range': GanduCallable('range', _range_func, -1),

        # Math
        'jod_sab': GanduCallable('jod_sab', _jod_sab, 1),
        'sabse_bada': GanduCallable('sabse_bada', _sabse_bada, -1),
        'sabse_chhota': GanduCallable('sabse_chhota', _sabse_chhota, -1),
        'abs': GanduCallable('abs', _abs_func, 1),
        'gol': GanduCallable('gol', _round_func, -1),

        # Functional
        'sorted': GanduCallable('sorted', _sorted_func, 1),
        'ulta': GanduCallable('ulta', _reversed_func, 1),
        'ginti': GanduCallable('ginti', _enumerate_func, 1),
        'jodi': GanduCallable('jodi', _zip_func, -1),
        'naqsha': GanduCallable('naqsha', _map_func, 2),
        'chhan': GanduCallable('chhan', _filter_func, 2),
    }

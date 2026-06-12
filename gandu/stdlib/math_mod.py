"""
🐒 Gandu Stdlib — Math Module
Mathematical operations.
"""

import math
import random
from ..builtins import GanduCallable


def _power(*args):
    """Power — power(base, exp)"""
    if len(args) != 2:
        raise ValueError("power() mein base aur exponent daal!")
    return math.pow(args[0], args[1])


def _sqrt(*args):
    """Square root — sqrt(x)"""
    if len(args) != 1:
        raise ValueError("sqrt() mein ek number daal!")
    if args[0] < 0:
        raise ValueError("Negative number ka square root nahi hota be!")
    return math.sqrt(args[0])


def _log(*args):
    """Logarithm — log(x) or log(x, base)"""
    if len(args) == 1:
        return math.log(args[0])
    elif len(args) == 2:
        return math.log(args[0], args[1])
    raise ValueError("log() mein number daal!")


def _sin(*args):
    if len(args) != 1:
        raise ValueError("sin() mein ek number daal!")
    return math.sin(args[0])


def _cos(*args):
    if len(args) != 1:
        raise ValueError("cos() mein ek number daal!")
    return math.cos(args[0])


def _tan(*args):
    if len(args) != 1:
        raise ValueError("tan() mein ek number daal!")
    return math.tan(args[0])


def _floor(*args):
    """Floor — neeche(x)"""
    if len(args) != 1:
        raise ValueError("neeche() mein ek number daal!")
    return math.floor(args[0])


def _ceil(*args):
    """Ceiling — upar(x)"""
    if len(args) != 1:
        raise ValueError("upar() mein ek number daal!")
    return math.ceil(args[0])


def _factorial(*args):
    """Factorial — factorial(n)"""
    if len(args) != 1:
        raise ValueError("factorial() mein ek number daal!")
    return math.factorial(int(args[0]))


def _gcd(*args):
    """GCD — gcd(a, b)"""
    if len(args) != 2:
        raise ValueError("gcd() mein do numbers daal!")
    return math.gcd(int(args[0]), int(args[1]))


def _random_choice(*args):
    """Random choice from list — pick(list)"""
    if len(args) != 1:
        raise ValueError("pick() mein ek list daal!")
    return random.choice(args[0])


def _shuffle(*args):
    """Shuffle list — hilao(list)"""
    if len(args) != 1:
        raise ValueError("hilao() mein ek list daal!")
    lst = list(args[0])
    random.shuffle(lst)
    return lst


def get_exports():
    return {
        'power': GanduCallable('power', _power, 2),
        'sqrt': GanduCallable('sqrt', _sqrt, 1),
        'log': GanduCallable('log', _log, -1),
        'sin': GanduCallable('sin', _sin, 1),
        'cos': GanduCallable('cos', _cos, 1),
        'tan': GanduCallable('tan', _tan, 1),
        'neeche': GanduCallable('neeche', _floor, 1),
        'upar': GanduCallable('upar', _ceil, 1),
        'factorial': GanduCallable('factorial', _factorial, 1),
        'gcd': GanduCallable('gcd', _gcd, 2),
        'pick': GanduCallable('pick', _random_choice, 1),
        'hilao': GanduCallable('hilao', _shuffle, 1),
        'PI': 3.141592653589793,
        'E': 2.718281828459045,
    }

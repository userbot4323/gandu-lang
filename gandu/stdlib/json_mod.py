"""
🐒 Gandu Stdlib — JSON Module
JSON parse aur generate karne ke liye.
"""

import json
from ..builtins import GanduCallable


def _json_padh(*args):
    """Parse JSON string — json_padh(json_string)"""
    if len(args) < 1:
        raise ValueError("json_padh() mein JSON string daal!")
    try:
        return json.loads(str(args[0]))
    except json.JSONDecodeError as e:
        raise RuntimeError(f"JSON parse error: {e}")


def _json_bana(*args):
    """Convert to JSON string — json_bana(object) or json_bana(object, indent)"""
    if len(args) < 1:
        raise ValueError("json_bana() mein object daal!")
    indent = int(args[1]) if len(args) > 1 else None
    try:
        return json.dumps(args[0], indent=indent, ensure_ascii=False)
    except Exception as e:
        raise RuntimeError(f"JSON convert error: {e}")


def _json_file_padh(*args):
    """Read JSON file — json_file_padh(filepath)"""
    if len(args) < 1:
        raise ValueError("json_file_padh() mein file path daal!")
    path = str(args[0])
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        raise RuntimeError(f"JSON file nahi mili: '{path}'")
    except json.JSONDecodeError as e:
        raise RuntimeError(f"JSON file parse error: {e}")


def _json_file_likh(*args):
    """Write JSON file — json_file_likh(filepath, data) or json_file_likh(filepath, data, indent)"""
    if len(args) < 2:
        raise ValueError("json_file_likh() mein filepath aur data daal!")
    path = str(args[0])
    data = args[1]
    indent = int(args[2]) if len(args) > 2 else 2
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=indent, ensure_ascii=False)
        return True
    except Exception as e:
        raise RuntimeError(f"JSON file write error: {e}")


def get_exports():
    return {
        'json_padh': GanduCallable('json_padh', _json_padh, 1),
        'json_bana': GanduCallable('json_bana', _json_bana, -1),
        'json_file_padh': GanduCallable('json_file_padh', _json_file_padh, 1),
        'json_file_likh': GanduCallable('json_file_likh', _json_file_likh, -1),
    }

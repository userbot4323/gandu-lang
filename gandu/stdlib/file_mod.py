"""
🐒 Gandu Stdlib — File I/O Module
File read/write operations.
"""

import os
from ..builtins import GanduCallable


def _file_padh(*args):
    """Read file — file_padh(path)"""
    if len(args) < 1:
        raise ValueError("file_padh() mein file ka path daal!")
    path = str(args[0])
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        raise RuntimeError(f"File nahi mili: '{path}'")
    except Exception as e:
        raise RuntimeError(f"File read error: {e}")


def _file_likh(*args):
    """Write file — file_likh(path, content)"""
    if len(args) < 2:
        raise ValueError("file_likh() mein path aur content daal!")
    path = str(args[0])
    content = str(args[1])
    try:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    except Exception as e:
        raise RuntimeError(f"File write error: {e}")


def _file_jod(*args):
    """Append to file — file_jod(path, content)"""
    if len(args) < 2:
        raise ValueError("file_jod() mein path aur content daal!")
    path = str(args[0])
    content = str(args[1])
    try:
        with open(path, 'a', encoding='utf-8') as f:
            f.write(content)
        return True
    except Exception as e:
        raise RuntimeError(f"File append error: {e}")


def _file_hai(*args):
    """Check if file exists — file_hai(path)"""
    if len(args) < 1:
        raise ValueError("file_hai() mein path daal!")
    return os.path.exists(str(args[0]))


def _file_mita(*args):
    """Delete file — file_mita(path)"""
    if len(args) < 1:
        raise ValueError("file_mita() mein path daal!")
    path = str(args[0])
    try:
        os.remove(path)
        return True
    except Exception as e:
        raise RuntimeError(f"File delete error: {e}")


def _folder_bana(*args):
    """Create directory — folder_bana(path)"""
    if len(args) < 1:
        raise ValueError("folder_bana() mein path daal!")
    path = str(args[0])
    try:
        os.makedirs(path, exist_ok=True)
        return True
    except Exception as e:
        raise RuntimeError(f"Folder create error: {e}")


def _folder_dekh(*args):
    """List directory contents — folder_dekh(path)"""
    if len(args) < 1:
        raise ValueError("folder_dekh() mein path daal!")
    path = str(args[0])
    try:
        return os.listdir(path)
    except Exception as e:
        raise RuntimeError(f"Folder read error: {e}")


def _file_lines(*args):
    """Read file as lines — file_lines(path)"""
    if len(args) < 1:
        raise ValueError("file_lines() mein path daal!")
    path = str(args[0])
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.readlines()
    except Exception as e:
        raise RuntimeError(f"File read error: {e}")


def get_exports():
    return {
        'file_padh': GanduCallable('file_padh', _file_padh, 1),
        'file_likh': GanduCallable('file_likh', _file_likh, 2),
        'file_jod': GanduCallable('file_jod', _file_jod, 2),
        'file_hai': GanduCallable('file_hai', _file_hai, 1),
        'file_mita': GanduCallable('file_mita', _file_mita, 1),
        'folder_bana': GanduCallable('folder_bana', _folder_bana, 1),
        'folder_dekh': GanduCallable('folder_dekh', _folder_dekh, 1),
        'file_lines': GanduCallable('file_lines', _file_lines, 1),
    }

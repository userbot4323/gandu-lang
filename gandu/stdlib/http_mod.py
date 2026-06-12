"""
🐒 Gandu Stdlib — HTTP Module
API calls aur web requests ke liye.
"""

from ..builtins import GanduCallable

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False


def _check_requests():
    if not HAS_REQUESTS:
        raise RuntimeError(
            "HTTP module ke liye 'requests' chahiye! "
            "Install kar: pip install requests"
        )


def _api_maar(*args):
    """GET request — api_maar(url) or api_maar(url, headers)"""
    _check_requests()
    if len(args) < 1:
        raise ValueError("api_maar() mein URL daal!")
    url = str(args[0])
    headers = args[1] if len(args) > 1 and isinstance(args[1], dict) else {}
    try:
        response = requests.get(url, headers=headers, timeout=30)
        return {
            'status': response.status_code,
            'data': response.text,
            'json': response.json() if response.headers.get('content-type', '').startswith('application/json') else None,
            'headers': dict(response.headers),
            'ok': response.ok
        }
    except requests.exceptions.JSONDecodeError:
        return {
            'status': response.status_code,
            'data': response.text,
            'json': None,
            'headers': dict(response.headers),
            'ok': response.ok
        }
    except Exception as e:
        raise RuntimeError(f"API call fail: {e}")


def _api_bhej(*args):
    """POST request — api_bhej(url, data) or api_bhej(url, data, headers)"""
    _check_requests()
    if len(args) < 2:
        raise ValueError("api_bhej() mein URL aur data daal!")
    url = str(args[0])
    data = args[1]
    headers = args[2] if len(args) > 2 and isinstance(args[2], dict) else {'Content-Type': 'application/json'}
    try:
        if isinstance(data, dict):
            import json
            response = requests.post(url, json=data, headers=headers, timeout=30)
        else:
            response = requests.post(url, data=str(data), headers=headers, timeout=30)
        return {
            'status': response.status_code,
            'data': response.text,
            'json': response.json() if 'json' in response.headers.get('content-type', '') else None,
            'headers': dict(response.headers),
            'ok': response.ok
        }
    except Exception as e:
        raise RuntimeError(f"API POST fail: {e}")


def _api_update(*args):
    """PUT request — api_update(url, data)"""
    _check_requests()
    if len(args) < 2:
        raise ValueError("api_update() mein URL aur data daal!")
    url = str(args[0])
    data = args[1]
    try:
        if isinstance(data, dict):
            response = requests.put(url, json=data, timeout=30)
        else:
            response = requests.put(url, data=str(data), timeout=30)
        return {
            'status': response.status_code,
            'data': response.text,
            'ok': response.ok
        }
    except Exception as e:
        raise RuntimeError(f"API PUT fail: {e}")


def _api_mita(*args):
    """DELETE request — api_mita(url)"""
    _check_requests()
    if len(args) < 1:
        raise ValueError("api_mita() mein URL daal!")
    url = str(args[0])
    try:
        response = requests.delete(url, timeout=30)
        return {
            'status': response.status_code,
            'data': response.text,
            'ok': response.ok
        }
    except Exception as e:
        raise RuntimeError(f"API DELETE fail: {e}")


def _download(*args):
    """Download file — download(url, filepath)"""
    _check_requests()
    if len(args) < 2:
        raise ValueError("download() mein URL aur filepath daal!")
    url = str(args[0])
    filepath = str(args[1])
    try:
        response = requests.get(url, stream=True, timeout=60)
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        return True
    except Exception as e:
        raise RuntimeError(f"Download fail: {e}")


def get_exports():
    return {
        'api_maar': GanduCallable('api_maar', _api_maar, -1),
        'api_bhej': GanduCallable('api_bhej', _api_bhej, -1),
        'api_update': GanduCallable('api_update', _api_update, -1),
        'api_mita': GanduCallable('api_mita', _api_mita, -1),
        'download': GanduCallable('download', _download, 2),
    }

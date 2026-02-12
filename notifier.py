import requests


def send_zapier(webhook_url: str, payload: dict) -> bool:
    try:
        r = requests.post(webhook_url, json=payload, timeout=10)
        return r.status_code in (200, 201, 202)
    except Exception:
        return False

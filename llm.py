import os

import requests

REQUEST_TIMEOUT = 120  # ثواني


class LLMError(Exception):
    """خطأ خاص بينا لما الموديل مايردش أو يرجع خطأ."""


def chat_completion(messages, tools=None, temperature=0.7, max_tokens=512, model=None):
    """تبعت لستة الرسايل كلها للموديل وترجع رسالة الرد (dict)."""
    base_url = os.getenv("LLM_BASE_URL").rstrip("/")
    api_key = os.getenv("LLM_API_KEY")
    model = model or os.getenv("LLM_MODEL")

    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if tools:
        payload["tools"] = tools

    try:
        response = requests.post(
            f"{base_url}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json=payload,
            timeout=REQUEST_TIMEOUT,
        )
    except requests.RequestException as exc:
        raise LLMError(f"Could not reach the model server: {exc}") from exc

    if response.status_code != 200:
        raise LLMError(f"HTTP {response.status_code}: {response.text[:500]}")

    return response.json()["choices"][0]["message"]
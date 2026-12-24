"""Client tối giản gọi LLM qua các API tương thích OpenAI (Ollama, OpenRouter, Gemini)."""

from __future__ import annotations

from typing import Any

from openai import OpenAI


def create_client(api_key: str, base_url: str) -> OpenAI:
    """Tạo OpenAI client trỏ tới endpoint tương thích OpenAI."""
    return OpenAI(api_key=api_key, base_url=base_url)


def chat(
    client: OpenAI,
    model: str,
    prompt: str,
    *,
    system: str | None = None,
    history: list[dict[str, str]] | None = None,
    temperature: float | None = None,
    max_tokens: int | None = None,
    top_p: float | None = None,
    top_k: int | None = None,
) -> str:
    """Gọi chat completion và trả về nội dung văn bản."""
    messages: list[dict[str, str]] = []
    if system:
        messages.append({"role": "system", "content": system})
    if history:
        messages.extend(history)
    messages.append({"role": "user", "content": prompt})

    params: dict[str, Any] = {
        "model": model,
        "messages": messages,
    }
    if temperature is not None:
        params["temperature"] = temperature
    if max_tokens is not None:
        params["max_tokens"] = max_tokens
    if top_p is not None:
        params["top_p"] = top_p
    if top_k is not None:
        # top_k không thuộc chuẩn OpenAI Chat Completions, gửi qua extra_body
        params["extra_body"] = {"top_k": top_k}

    response = client.chat.completions.create(**params)
    return response.choices[0].message.content or ""

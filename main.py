"""Chương trình mẫu minh họa cách sử dụng OpenAICompatibleProvider.

Script này trình diễn cả 4 chế độ của provider:
1. Sinh văn bản đồng bộ (generate)
2. Sinh văn bản bất đồng bộ (agenerate)
3. Stream văn bản đồng bộ (stream)
4. Stream văn bản bất đồng bộ (astream)

Nếu không có API key thực được cung cấp qua biến môi trường, script sẽ tự
động sử dụng các client giả lập (mock) để minh họa mà không cần gọi API
bên ngoài.
"""

from __future__ import annotations

import asyncio
import os
from collections.abc import AsyncIterator, Iterator
from typing import Any

from dotenv import load_dotenv


def _use_demo_clients() -> bool:
    """Kiểm tra xem có nên dùng client giả lập hay không."""
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    return not api_key or "REPLACE_WITH" in api_key


def _install_demo_clients() -> None:
    """Cài đặt các client giả lập để main.py có thể chạy mà không cần API key."""

    import src.providers.openai as openai_module

    class FakeOpenAI:
        """Client đồng bộ giả lập trả về phản hồi cố định."""

        def __init__(self, **kwargs: Any) -> None:
            self.kwargs = kwargs

        def close(self) -> None:
            pass

        @property
        def chat(self):
            return self

        @property
        def completions(self):
            return self

        def create(self, **params: Any):
            if params.get("stream"):
                return iter(_fake_stream_chunks())
            return _fake_completion()

    class FakeAsyncOpenAI:
        """Client bất đồng bộ giả lập trả về phản hồi cố định."""

        def __init__(self, **kwargs: Any) -> None:
            self.kwargs = kwargs

        async def close(self) -> None:
            pass

        @property
        def chat(self):
            return self

        @property
        def completions(self):
            return self

        async def create(self, **params: Any):
            if params.get("stream"):
                return _async_fake_stream_chunks()
            return _fake_completion()

    openai_module.OpenAI = FakeOpenAI  # type: ignore[misc]
    openai_module.AsyncOpenAI = FakeAsyncOpenAI  # type: ignore[misc]


def _fake_completion() -> Any:
    """Tạo phản hồi completion giả lập."""
    from unittest.mock import MagicMock

    message = MagicMock()
    message.content = "Đây là phản hồi giả lập từ OpenAI Compatible Provider."

    choice = MagicMock()
    choice.message = message
    choice.finish_reason = "stop"

    completion = MagicMock()
    completion.choices = [choice]
    completion.model = "demo-model"

    usage = MagicMock()
    usage.prompt_tokens = 10
    usage.completion_tokens = 12
    usage.total_tokens = 22
    completion.usage = usage

    return completion


def _fake_stream_chunks() -> Iterator[Any]:
    """Tạo các chunk stream đồng bộ giả lập."""
    from unittest.mock import MagicMock

    for text in ["Xin ", "chào ", "từ ", "OpenAI ", "Compatible ", "Provider!"]:
        delta = MagicMock()
        delta.content = text
        choice = MagicMock()
        choice.delta = delta
        chunk = MagicMock()
        chunk.choices = [choice]
        yield chunk


async def _async_fake_stream_chunks() -> AsyncIterator[Any]:
    """Tạo các chunk stream bất đồng bộ giả lập."""
    for chunk in _fake_stream_chunks():
        yield chunk


def _build_config() -> Any:
    """Xây dựng cấu hình provider từ biến môi trường hoặc giá trị demo."""
    from src.providers.base import ModelConfig

    return ModelConfig(
        api_key=os.environ.get("OPENAI_API_KEY", "demo-key"),
        base_url=os.environ.get(
            "OPENAI_BASE_URL", "https://router.example.com/v1"
        ),
        model_name=os.environ.get("OPENAI_MODEL_NAME", "demo-model"),
        temperature=float(os.environ.get("OPENAI_TEMPERATURE", "0.7")),
        max_tokens=int(os.environ.get("OPENAI_MAX_TOKENS", "256")),
    )


async def _demo_async(provider: Any) -> None:
    """Chạy minh họa các phương thức bất đồng bộ."""
    try:
        print("\n--- Sinh văn bản Bất đồng bộ (agenerate) ---")
        response = await provider.agenerate(
            "Hãy chào hỏi", system="Bạn là trợ lý thân thiện"
        )
        print(f"Text: {response.text}")
        print(f"Usage: {response.usage}")

        print("\n--- Stream Bất đồng bộ (astream) ---")
        chunks: list[str] = []
        async for chunk in provider.astream("Hãy nói xin chào"):
            chunks.append(chunk)
            print(chunk, end="", flush=True)
        print()
        print(f"Tổng chunks: {len(chunks)}")
    finally:
        await provider.aclose()


def main() -> None:
    load_dotenv()

    if _use_demo_clients():
        print(
            "Chưa cấu hình OPENAI_API_KEY thật trong .env. "
            "Sử dụng client giả lập để minh họa.\n"
        )
        _install_demo_clients()

    from src.providers.base import CompletionResponse
    from src.providers.openai import OpenAICompatibleProvider

    config = _build_config()
    provider = OpenAICompatibleProvider(config)

    print("=== OpenAI Compatible Provider Demo ===")
    print(f"Model: {config.model_name}")
    print(f"Base URL: {config.base_url}")

    try:
        # 1. Sinh văn bản đồng bộ
        print("\n--- Sinh văn bản Đồng bộ (generate) ---")
        response: CompletionResponse = provider.generate(
            "Hãy chào hỏi", system="Bạn là trợ lý thân thiện"
        )
        print(f"Text: {response.text}")
        print(f"Model: {response.model}")
        print(f"Usage: {response.usage}")

        # 2. Stream đồng bộ
        print("\n--- Stream Đồng bộ (stream) ---")
        chunks: list[str] = []
        for chunk in provider.stream("Hãy nói xin chào"):
            chunks.append(chunk)
            print(chunk, end="", flush=True)
        print()
        print(f"Tổng chunks: {len(chunks)}")
    finally:
        provider.close()

    # 3. Các phương thức bất đồng bộ (tự đóng trong cùng event loop)
    asyncio.run(_demo_async(provider))

    print("\n=== Demo hoàn tất ===")


if __name__ == "__main__":
    main()

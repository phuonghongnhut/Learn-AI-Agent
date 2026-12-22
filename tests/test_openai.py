"""Kiểm thử đơn vị cho OpenAICompatibleProvider sử dụng mock."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.providers.base import (
    AuthenticationError,
    ModelConfig,
    RateLimitError,
)
from src.providers.openai import OpenAICompatibleProvider


def _make_config() -> ModelConfig:
    return ModelConfig(
        api_key="test-api-key",
        base_url="https://router.example.com/v1",
        model_name="gemini-1.5-flash",
        temperature=0.5,
        max_tokens=256,
    )


def _fake_completion(content: str = "Hello!") -> MagicMock:
    """Tạo đối tượng phản hồi completion giả lập."""
    message = MagicMock()
    message.content = content

    choice = MagicMock()
    choice.message = message
    choice.finish_reason = "stop"

    completion = MagicMock()
    completion.choices = [choice]
    completion.model = "gemini-1.5-flash"

    usage = MagicMock()
    usage.prompt_tokens = 5
    usage.completion_tokens = 2
    usage.total_tokens = 7
    completion.usage = usage

    return completion


def _fake_stream_chunks(contents: list[str]) -> list[MagicMock]:
    """Tạo các chunk giả lập cho stream."""
    chunks = []
    for content in contents:
        delta = MagicMock()
        delta.content = content
        choice = MagicMock()
        choice.delta = delta
        chunk = MagicMock()
        chunk.choices = [choice]
        chunks.append(chunk)
    return chunks


# ---------------------------------------------------------------------------
# Khởi tạo và cấu hình client
# ---------------------------------------------------------------------------


def test_provider_initialization_uses_config():
    """Xác minh provider lưu trữ config và khởi tạo client đúng tham số."""
    config = _make_config()
    provider = OpenAICompatibleProvider(config)
    assert provider.config is config
    assert provider._sync_client is None
    assert provider._async_client is None


@patch("src.providers.openai.OpenAI")
def test_sync_client_lazy_initialization(mock_openai_cls):
    """Xác minh client đồng bộ được khởi tạo lười biếng với đúng tham số."""
    config = _make_config()
    provider = OpenAICompatibleProvider(config)
    _ = provider._client  # trigger lazy init
    mock_openai_cls.assert_called_once_with(
        api_key=config.api_key,
        base_url=config.base_url,
        timeout=config.timeout,
    )


@patch("src.providers.openai.AsyncOpenAI")
def test_async_client_lazy_initialization(mock_async_openai_cls):
    """Xác minh client bất đồng bộ được khởi tạo lười biếng với đúng tham số."""
    config = _make_config()
    provider = OpenAICompatibleProvider(config)
    _ = provider._async_client_instance  # trigger lazy init
    mock_async_openai_cls.assert_called_once_with(
        api_key=config.api_key,
        base_url=config.base_url,
        timeout=config.timeout,
    )


# ---------------------------------------------------------------------------
# Sinh văn bản đồng bộ / bất đồng bộ
# ---------------------------------------------------------------------------


@patch("src.providers.openai.OpenAI")
def test_generate_returns_standardized_response(mock_openai_cls):
    """Xác minh generate trả về CompletionResponse chuẩn hóa."""
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = _fake_completion("Xin chào!")
    mock_openai_cls.return_value = mock_client

    config = _make_config()
    provider = OpenAICompatibleProvider(config)
    response = provider.generate("Chào", system="Bạn là trợ lý")

    assert response.text == "Xin chào!"
    assert response.model == "gemini-1.5-flash"
    assert response.finish_reason == "stop"
    assert response.usage.prompt_tokens == 5
    assert response.usage.completion_tokens == 2
    assert response.usage.total_tokens == 7

    call_kwargs = mock_client.chat.completions.create.call_args.kwargs
    assert call_kwargs["model"] == "gemini-1.5-flash"
    assert call_kwargs["messages"] == [
        {"role": "system", "content": "Bạn là trợ lý"},
        {"role": "user", "content": "Chào"},
    ]
    assert call_kwargs["temperature"] == 0.5
    assert call_kwargs["max_tokens"] == 256


@pytest.mark.asyncio
@patch("src.providers.openai.AsyncOpenAI")
async def test_agenerate_returns_standardized_response(mock_async_openai_cls):
    """Xác minh agenerate trả về CompletionResponse chuẩn hóa."""
    mock_client = MagicMock()
    mock_client.chat.completions.create = AsyncMock(
        return_value=_fake_completion("Chào bạn!")
    )
    mock_async_openai_cls.return_value = mock_client

    config = _make_config()
    provider = OpenAICompatibleProvider(config)
    response = await provider.agenerate("Hello")

    assert response.text == "Chào bạn!"
    assert response.usage.total_tokens == 7

    call_kwargs = mock_client.chat.completions.create.call_args.kwargs
    assert call_kwargs["model"] == "gemini-1.5-flash"
    assert call_kwargs["messages"] == [{"role": "user", "content": "Hello"}]


# ---------------------------------------------------------------------------
# Stream đồng bộ / bất đồng bộ
# ---------------------------------------------------------------------------


@patch("src.providers.openai.OpenAI")
def test_stream_yields_text_chunks(mock_openai_cls):
    """Xác minh stream đồng bộ yield các mảnh văn bản."""
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = iter(
        _fake_stream_chunks(["Xin ", "chào", "!"])
    )
    mock_openai_cls.return_value = mock_client

    config = _make_config()
    provider = OpenAICompatibleProvider(config)
    chunks = list(provider.stream("Chào"))

    assert chunks == ["Xin ", "chào", "!"]
    call_kwargs = mock_client.chat.completions.create.call_args.kwargs
    assert call_kwargs["stream"] is True


@pytest.mark.asyncio
@patch("src.providers.openai.AsyncOpenAI")
async def test_astream_yields_text_chunks(mock_async_openai_cls):
    """Xác minh stream bất đồng bộ yield các mảnh văn bản."""

    async def _async_chunks():
        for chunk in _fake_stream_chunks(["Chào ", "bạn"]):
            yield chunk

    mock_client = MagicMock()
    create_coro = AsyncMock(return_value=_async_chunks())
    mock_client.chat.completions.create = create_coro
    mock_async_openai_cls.return_value = mock_client

    config = _make_config()
    provider = OpenAICompatibleProvider(config)
    chunks = []
    async for chunk in provider.astream("Hello"):
        chunks.append(chunk)

    assert chunks == ["Chào ", "bạn"]
    call_kwargs = create_coro.call_args.kwargs
    assert call_kwargs["stream"] is True


# ---------------------------------------------------------------------------
# Xử lý lỗi chuẩn hóa
# ---------------------------------------------------------------------------


def _fake_response():
    """Tạo một response giả lập để khởi tạo các ngoại lệ của openai SDK."""
    response = MagicMock()
    response.request = MagicMock()
    return response


@patch("src.providers.openai.OpenAI")
def test_generate_wraps_authentication_error(mock_openai_cls):
    """Xác minh lỗi xác thực được bao bọc thành AuthenticationError chuẩn."""
    from openai import AuthenticationError as OpenAIAuthError

    mock_client = MagicMock()
    mock_client.chat.completions.create.side_effect = OpenAIAuthError(
        "Invalid API key", response=_fake_response(), body=None
    )
    mock_openai_cls.return_value = mock_client

    config = _make_config()
    provider = OpenAICompatibleProvider(config)

    with pytest.raises(AuthenticationError):
        provider.generate("prompt")


@patch("src.providers.openai.OpenAI")
def test_generate_wraps_rate_limit_error(mock_openai_cls):
    """Xác minh lỗi giới hạn lượt gọi được bao bọc thành RateLimitError chuẩn."""
    from openai import RateLimitError as OpenAIRateError

    mock_client = MagicMock()
    mock_client.chat.completions.create.side_effect = OpenAIRateError(
        "Rate limit exceeded", response=_fake_response(), body=None
    )
    mock_openai_cls.return_value = mock_client

    config = _make_config()
    provider = OpenAICompatibleProvider(config)

    with pytest.raises(RateLimitError):
        provider.generate("prompt")


# ---------------------------------------------------------------------------
# Đóng tài nguyên
# ---------------------------------------------------------------------------


@patch("src.providers.openai.OpenAI")
def test_close_releases_sync_client(mock_openai_cls):
    """Xác minh close() đóng client đồng bộ."""
    mock_client = MagicMock()
    mock_openai_cls.return_value = mock_client

    config = _make_config()
    provider = OpenAICompatibleProvider(config)
    _ = provider._client

    provider.close()
    mock_client.close.assert_called_once()
    assert provider._sync_client is None


@pytest.mark.asyncio
@patch("src.providers.openai.AsyncOpenAI")
async def test_aclose_releases_async_client(mock_async_openai_cls):
    """Xác minh aclose() đóng client bất đồng bộ."""
    mock_client = MagicMock()
    mock_client.close = AsyncMock()
    mock_async_openai_cls.return_value = mock_client

    config = _make_config()
    provider = OpenAICompatibleProvider(config)
    _ = provider._async_client_instance

    await provider.aclose()
    mock_client.close.assert_awaited_once()
    assert provider._async_client is None

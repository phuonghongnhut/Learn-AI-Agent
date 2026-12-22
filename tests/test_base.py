"""Kiểm thử đơn vị cho các cấu trúc dữ liệu và ngoại lệ trong src/providers/base."""

import pytest

from src.providers.base import (
    APIConnectionError,
    AuthenticationError,
    BaseModelProvider,
    CompletionResponse,
    ModelConfig,
    ProviderAPIError,
    ProviderError,
    RateLimitError,
    TokenUsage,
)


class DummyProvider(BaseModelProvider):
    """Triển khai giả đơn giản để kiểm tra giao diện BaseModelProvider."""

    def generate(self, prompt, system=None, **kwargs):
        return CompletionResponse(text=f"[sync] {prompt}")

    async def agenerate(self, prompt, system=None, **kwargs):
        return CompletionResponse(text=f"[async] {prompt}")

    def stream(self, prompt, system=None, **kwargs):
        yield "chunk"

    async def astream(self, prompt, system=None, **kwargs):
        yield "chunk"

    def close(self):
        pass

    async def aclose(self):
        pass


def test_model_config_creation_and_defaults():
    """Xác minh ModelConfig chấp nhận các tham số bắt buộc và giá trị mặc định."""
    cfg = ModelConfig(
        api_key="test-key",
        base_url="https://example.com/v1",
        model_name="test-model",
    )
    assert cfg.api_key == "test-key"
    assert cfg.base_url == "https://example.com/v1"
    assert cfg.model_name == "test-model"
    assert cfg.temperature == 0.7
    assert cfg.max_tokens == 1000
    assert cfg.timeout == 60.0
    assert cfg.extra_params == {}


def test_model_config_overrides():
    """Xác minh các giá trị mặc định có thể bị ghi đè."""
    cfg = ModelConfig(
        api_key="key",
        base_url="https://router.example.com/v1",
        model_name="gemini-1.5-flash",
        temperature=0.2,
        max_tokens=2048,
        top_p=0.9,
        timeout=30.0,
        extra_params={"some": "value"},
    )
    assert cfg.temperature == 0.2
    assert cfg.max_tokens == 2048
    assert cfg.top_p == 0.9
    assert cfg.timeout == 30.0
    assert cfg.extra_params == {"some": "value"}


def test_token_usage_from_api_usage():
    """Xác minh TokenUsage chuyển đổi đúng từ đối tượng usage thô."""

    class FakeUsage:
        prompt_tokens = 10
        completion_tokens = 20
        total_tokens = 30

    usage = TokenUsage.from_api_usage(FakeUsage())
    assert usage.prompt_tokens == 10
    assert usage.completion_tokens == 20
    assert usage.total_tokens == 30


def test_token_usage_from_none():
    """Xác minh TokenUsage xử lý giá trị None."""
    usage = TokenUsage.from_api_usage(None)
    assert usage.prompt_tokens == 0
    assert usage.completion_tokens == 0
    assert usage.total_tokens == 0


def test_completion_response_defaults():
    """Xác minh CompletionResponse có giá trị mặc định hợp lý."""
    resp = CompletionResponse(text="hello")
    assert resp.text == "hello"
    assert resp.usage == TokenUsage()
    assert resp.model == ""
    assert resp.finish_reason is None


def test_base_model_provider_cannot_be_instantiated_directly():
    """Xác minh BaseModelProvider là lớp trừu tượng."""
    cfg = ModelConfig(
        api_key="k",
        base_url="https://x.com",
        model_name="m",
    )
    with pytest.raises(TypeError):
        BaseModelProvider(cfg)


def test_dummy_provider_implements_all_methods():
    """Xác minh triển khai đầy đủ các phương thức trừu tượng."""
    cfg = ModelConfig(
        api_key="k",
        base_url="https://x.com",
        model_name="m",
    )
    provider = DummyProvider(cfg)
    assert provider.config is cfg

    sync_resp = provider.generate("hi")
    assert sync_resp.text == "[sync] hi"


def test_standardized_exceptions_are_provider_error_subclasses():
    """Xác minh các ngoại lệ chuẩn hóa kế thừa từ ProviderError."""
    assert issubclass(AuthenticationError, ProviderError)
    assert issubclass(RateLimitError, ProviderError)
    assert issubclass(APIConnectionError, ProviderError)
    assert issubclass(ProviderAPIError, ProviderError)


def test_authentication_error_can_be_caught_as_provider_error():
    """Xác minh AuthenticationError được bắt như ProviderError chuẩn hóa."""
    with pytest.raises(ProviderError):
        raise AuthenticationError("bad key")

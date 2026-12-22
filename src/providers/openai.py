"""Triển khai bộ kết nối tương thích giao thức OpenAI.

Lớp `OpenAICompatibleProvider` sử dụng thư viện chính thức `openai` Python SDK
de giao tiếp với bất kỳ endpoint nào tuân thủ đặc tả Chat Completions API của
OpenAI (ví dụ: OpenRouter, Gemini OpenAI endpoint, DeepSeek, Ollama, v.v.).
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Iterator
from typing import Any

from openai import APIConnectionError as OpenAIAPIConnectionError
from openai import APIError as OpenAIAPIError
from openai import (
    AsyncOpenAI,
    OpenAI,
)
from openai import AuthenticationError as OpenAIAuthenticationError
from openai import RateLimitError as OpenAIRateLimitError

from .base import (
    APIConnectionError,
    AuthenticationError,
    BaseModelProvider,
    CompletionResponse,
    ModelConfig,
    ProviderAPIError,
    RateLimitError,
    TokenUsage,
)


class OpenAICompatibleProvider(BaseModelProvider):
    """Provider kết nối các endpoint tuân thủ giao thức API OpenAI.

    Parameters
    ----------
    config
        Cấu hình bao gồm ``api_key``, ``base_url``, ``model_name`` và các tham
        số sinh văn bản khác. Không có giá trị mô hình mặc định nào được áp
        dụng; người dùng phải chỉ định rõ ``model_name``.
    """

    def __init__(self, config: ModelConfig) -> None:
        super().__init__(config)
        self._sync_client: OpenAI | None = None
        self._async_client: AsyncOpenAI | None = None

    # ------------------------------------------------------------------
    # Quản lý client
    # ------------------------------------------------------------------

    @property
    def _client(self) -> OpenAI:
        """Trả về client đồng bộ, khởi tạo lười biếng nếu cần."""
        if self._sync_client is None:
            self._sync_client = OpenAI(
                api_key=self.config.api_key,
                base_url=self.config.base_url,
                timeout=self.config.timeout,
            )
        return self._sync_client

    @property
    def _async_client_instance(self) -> AsyncOpenAI:
        """Trả về client bất đồng bộ, khởi tạo lười biếng nếu cần."""
        if self._async_client is None:
            self._async_client = AsyncOpenAI(
                api_key=self.config.api_key,
                base_url=self.config.base_url,
                timeout=self.config.timeout,
            )
        return self._async_client

    def close(self) -> None:
        """Đóng client đồng bộ và giải phóng tài nguyên."""
        if self._sync_client is not None:
            self._sync_client.close()
            self._sync_client = None

    async def aclose(self) -> None:
        """Đóng client bất đồng bộ và giải phóng tài nguyên."""
        if self._async_client is not None:
            await self._async_client.close()
            self._async_client = None

    # ------------------------------------------------------------------
    # Helpers chung
    # ------------------------------------------------------------------

    def _build_messages(
        self, prompt: str, system: str | None = None
    ) -> list[dict[str, str]]:
        """Xây dựng danh sách messages theo chuẩn OpenAI chat completions."""
        messages: list[dict[str, str]] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        return messages

    def _build_params(self, messages: list[dict[str, str]], **kwargs: Any) -> dict[str, Any]:
        """Xây dựng payload cho API request."""
        params: dict[str, Any] = {
            "model": self.config.model_name,
            "messages": messages,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
        }
        if self.config.top_p is not None:
            params["top_p"] = self.config.top_p
        params.update(self.config.extra_params)
        params.update(kwargs)
        return params

    @staticmethod
    def _wrap_error(exc: OpenAIAPIError) -> None:
        """Ném lỗi OpenAI SDK đã được ánh xạ sang ngoại lệ chuẩn hóa của hệ thống."""
        if isinstance(exc, OpenAIAuthenticationError):
            raise AuthenticationError(str(exc)) from exc
        if isinstance(exc, OpenAIRateLimitError):
            raise RateLimitError(str(exc)) from exc
        if isinstance(exc, OpenAIAPIConnectionError):
            raise APIConnectionError(str(exc)) from exc
        raise ProviderAPIError(str(exc)) from exc

    def _parse_completion(self, completion: Any) -> CompletionResponse:
        """Chuyển đổi phản hồi thô từ SDK thành CompletionResponse chuẩn."""
        choice = completion.choices[0]
        return CompletionResponse(
            text=choice.message.content or "",
            usage=TokenUsage.from_api_usage(getattr(completion, "usage", None)),
            model=getattr(completion, "model", self.config.model_name),
            finish_reason=getattr(choice, "finish_reason", None),
        )

    # ------------------------------------------------------------------
    # Sinh văn bản không stream
    # ------------------------------------------------------------------

    def generate(
        self,
        prompt: str,
        system: str | None = None,
        **kwargs: Any,
    ) -> CompletionResponse:
        """Sinh văn bản đồng bộ.

        Parameters
        ----------
        prompt
            Nội dung yêu cầu từ người dùng.
        system
            Chỉ dẫn hệ thống tùy chọn.
        **kwargs
            Các tham số ghi đè cho lượt gọi cụ thể.

        Returns
        -------
        CompletionResponse
            Kết quả sinh văn bản đã được chuẩn hóa.
        """
        messages = self._build_messages(prompt, system)
        params = self._build_params(messages, **kwargs)
        try:
            completion = self._client.chat.completions.create(**params)
            return self._parse_completion(completion)
        except OpenAIAPIError as exc:
            self._wrap_error(exc)

    async def agenerate(
        self,
        prompt: str,
        system: str | None = None,
        **kwargs: Any,
    ) -> CompletionResponse:
        """Sinh văn bản bất đồng bộ.

        Parameters
        ----------
        prompt
            Nội dung yêu cầu từ người dùng.
        system
            Chỉ dẫn hệ thống tùy chọn.
        **kwargs
            Các tham số ghi đè cho lượt gọi cụ thể.

        Returns
        -------
        CompletionResponse
            Kết quả sinh văn bản đã được chuẩn hóa.
        """
        messages = self._build_messages(prompt, system)
        params = self._build_params(messages, **kwargs)
        try:
            completion = await self._async_client_instance.chat.completions.create(**params)
            return self._parse_completion(completion)
        except OpenAIAPIError as exc:
            self._wrap_error(exc)

    # ------------------------------------------------------------------
    # Stream dữ liệu
    # ------------------------------------------------------------------

    def stream(
        self,
        prompt: str,
        system: str | None = None,
        **kwargs: Any,
    ) -> Iterator[str]:
        """Stream văn bản đồng bộ.

        Yields
        ------
        str
            Các mảnh nội dung (content chunks) khi chúng được nhận từ API.
        """
        messages = self._build_messages(prompt, system)
        params = self._build_params(messages, **kwargs)
        params["stream"] = True
        try:
            for chunk in self._client.chat.completions.create(**params):
                delta = chunk.choices[0].delta.content
                if delta:
                    yield delta
        except OpenAIAPIError as exc:
            self._wrap_error(exc)

    async def astream(
        self,
        prompt: str,
        system: str | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """Stream văn bản bất đồng bộ.

        Yields
        ------
        str
            Các mảnh nội dung (content chunks) khi chúng được nhận từ API.
        """
        messages = self._build_messages(prompt, system)
        params = self._build_params(messages, **kwargs)
        params["stream"] = True
        try:
            async for chunk in await self._async_client_instance.chat.completions.create(**params):
                delta = chunk.choices[0].delta.content
                if delta:
                    yield delta
        except OpenAIAPIError as exc:
            self._wrap_error(exc)

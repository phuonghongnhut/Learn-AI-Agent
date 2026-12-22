"""Interface và các cấu trúc dữ liệu chuẩn cho bộ kết nối mô hình.

Module này định nghĩa giao diện trừu tượng `BaseModelProvider` và các
 dataclasses / exceptions chuẩn hóa, độc lập với bất kỳ nhà cung cấp
mô hình hoặc SDK cụ thể nào.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator, Iterator
from dataclasses import dataclass, field
from typing import Any

# ---------------------------------------------------------------------------
# Cấu trúc dữ liệu chuẩn
# ---------------------------------------------------------------------------

@dataclass
class TokenUsage:
    """Siêu dữ liệu về lượng token tiêu thụ trong một lượt gọi."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0

    @classmethod
    def from_api_usage(cls, usage: Any | None) -> TokenUsage:
        """Xây dựng TokenUsage từ đối tượng usage thô của API.

        Parameters
        ----------
        usage
            Đối tượng usage từ SDK/API, có thể là ``None``.

        Returns
        -------
        TokenUsage
            Đối tượng đã được chuẩn hóa.
        """
        if usage is None:
            return cls()
        return cls(
            prompt_tokens=getattr(usage, "prompt_tokens", 0) or 0,
            completion_tokens=getattr(usage, "completion_tokens", 0) or 0,
            total_tokens=getattr(usage, "total_tokens", 0) or 0,
        )


@dataclass
class ModelConfig:
    """Cấu hình kết nối và tham số sinh văn bản cho một provider.

    Notes
    -----
    Không có giá trị mặc định nào bắt buộc người dùng phải dùng một mô hình
    cụ thể. Tất cả các trường đều có thể tùy biến để hỗ trợ bất kỳ endpoint
    tuân thủ giao thức OpenAI nào.
    """

    api_key: str
    base_url: str
    model_name: str
    temperature: float = 0.7
    max_tokens: int = 1000
    top_p: float | None = None
    timeout: float | None = 60.0
    extra_params: dict[str, Any] = field(default_factory=dict)


@dataclass
class CompletionResponse:
    """Kết quả sinh văn bản đã được chuẩn hóa, độc lập với SDK/API."""

    text: str
    usage: TokenUsage = field(default_factory=TokenUsage)
    model: str = ""
    finish_reason: str | None = None


# ---------------------------------------------------------------------------
# Ngoại lệ chuẩn hóa
# ---------------------------------------------------------------------------

class ProviderError(Exception):
    """Lớp cơ sở cho mọi ngoại lệ do provider ném ra."""



class AuthenticationError(ProviderError):
    """Khóa API không hợp lệ hoặc thiếu thông tin xác thực."""



class RateLimitError(ProviderError):
    """Vượt quá giới hạn lượt gọi API."""



class APIConnectionError(ProviderError):
    """Không thể kết nối tới endpoint API."""



class ProviderAPIError(ProviderError):
    """Các lỗi API khác từ nhà cung cấp."""



# ---------------------------------------------------------------------------
# Giao diện trừu tượng
# ---------------------------------------------------------------------------

class BaseModelProvider(ABC):
    """Giao diện chuẩn cho mọi bộ kết nối mô hình.

    Mọi lớp kế thừa PHẢI triển khai đầy đủ các phương thức sinh văn bản
    đồng bộ, bất đồng bộ, stream đồng bộ và stream bất đồng bộ.
    """

    def __init__(self, config: ModelConfig) -> None:
        self.config = config

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system: str | None = None,
        **kwargs: Any,
    ) -> CompletionResponse:
        """Sinh văn bản theo chế độ đồng bộ."""
        ...

    @abstractmethod
    async def agenerate(
        self,
        prompt: str,
        system: str | None = None,
        **kwargs: Any,
    ) -> CompletionResponse:
        """Sinh văn bản theo chế độ bất đồng bộ."""
        ...

    @abstractmethod
    def stream(
        self,
        prompt: str,
        system: str | None = None,
        **kwargs: Any,
    ) -> Iterator[str]:
        """Stream văn bản theo chế độ đồng bộ.

        Yields
        ------
        str
            Các mảnh văn bản (text chunks) khi chúng được nhận từ API.
        """
        ...

    @abstractmethod
    async def astream(
        self,
        prompt: str,
        system: str | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """Stream văn bản theo chế độ bất đồng bộ.

        Yields
        ------
        str
            Các mảnh văn bản (text chunks) khi chúng được nhận từ API.
        """
        ...

    @abstractmethod
    def close(self) -> None:
        """Đóng tài nguyên đồng bộ (nếu có)."""
        ...

    @abstractmethod
    async def aclose(self) -> None:
        """Đóng tài nguyên bất đồng bộ (nếu có)."""
        ...

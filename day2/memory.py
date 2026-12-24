"""Lưu và tải lịch sử hội thoại đơn giản bằng file JSON."""

from __future__ import annotations

import json
import sys
from pathlib import Path

DEFAULT_MEMORY_FILE = Path(__file__).with_name("memory.json")


def _is_valid_message(item: object) -> bool:
    """Kiểm tra một phần tử có phải dict {'role': str, 'content': str} không."""
    return (
        isinstance(item, dict)
        and isinstance(item.get("role"), str)
        and isinstance(item.get("content"), str)
    )


def load_memory(path: str | Path = DEFAULT_MEMORY_FILE) -> list[dict[str, str]]:
    """Tải lịch sử hội thoại từ file JSON; trả về [] nếu file thiếu hoặc lỗi."""
    memory_path = Path(path)
    if not memory_path.exists():
        return []

    try:
        raw = memory_path.read_text(encoding="utf-8").strip()
        if not raw:
            return []
        data = json.loads(raw)
    except (OSError, json.JSONDecodeError) as exc:
        print(
            f"Cảnh báo: không thể đọc memory tại '{memory_path}' ({exc}). Bắt đầu mới.",
            file=sys.stderr,
        )
        return []

    if not isinstance(data, list):
        print(
            f"Cảnh báo: memory tại '{memory_path}' không phải mảng JSON. Bắt đầu mới.",
            file=sys.stderr,
        )
        return []

    return [
        {"role": item["role"], "content": item["content"]}
        for item in data
        if _is_valid_message(item)
    ]


def save_memory(
    messages: list[dict[str, str]],
    path: str | Path = DEFAULT_MEMORY_FILE,
) -> None:
    """Ghi toàn bộ lịch sử hội thoại ra file JSON UTF-8."""
    memory_path = Path(path)
    memory_path.parent.mkdir(parents=True, exist_ok=True)
    memory_path.write_text(
        json.dumps(messages, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def clear_memory(path: str | Path = DEFAULT_MEMORY_FILE) -> None:
    """Đặt lại file JSON memory về mảng rỗng []."""
    save_memory([], path)

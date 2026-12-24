"""Chạy thử llm_client.py với Ollama, OpenRouter, và Gemini.

Cách dùng:
    uv run python main.py --provider gemini
    uv run python main.py --provider openrouter
    uv run python main.py --provider ollama
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from dotenv import load_dotenv
from llm_client import chat, create_client
from memory import DEFAULT_MEMORY_FILE, clear_memory, load_memory, save_memory

PROVIDER_DEFAULTS = {
    "ollama": {
        "base_url": "http://localhost:11434/v1",
        "api_key_env": "OLLAMA_API_KEY",
        "default_api_key": "ollama",
        "model": "llama3.2",
    },
    "openrouter": {
        "base_url": "https://openrouter.ai/api/v1",
        "api_key_env": "OPENROUTER_API_KEY",
        "default_api_key": "",
        "model": "google/gemini-2.5-flash",
    },
    "gemini": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "api_key_env": "GEMINI_API_KEY",
        "default_api_key": "",
        "model": "gemini-3.5-flash-lite",
    },
}


def _get_provider_config(provider: str) -> tuple[str, str, str]:
    """Trả về (base_url, api_key, model) cho provider đã chọn."""
    cfg = PROVIDER_DEFAULTS[provider]
    prefix = provider.upper()
    base_url = os.getenv(f"{prefix}_BASE_URL", cfg["base_url"])
    api_key = os.getenv(cfg["api_key_env"], cfg["default_api_key"])
    model = os.getenv(f"{prefix}_MODEL_NAME", cfg["model"])
    return base_url, api_key, model


def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(
        description="Chạy thử llm_client với Ollama, OpenRouter, Gemini."
    )
    parser.add_argument(
        "--provider",
        choices=tuple(PROVIDER_DEFAULTS),
        default="gemini",
        help="Chọn nhà cung cấp LLM (mặc định: gemini)",
    )
    parser.add_argument(
        "-q",
        "--question",
        help="Câu hỏi một lần (bỏ trống để vào vòng lặp chat CLI)",
    )
    parser.add_argument("--model", help="Ghi đè tên mô hình")
    parser.add_argument("--system", help="System prompt tùy chọn")
    parser.add_argument(
        "--memory-file",
        type=Path,
        default=DEFAULT_MEMORY_FILE,
        help=f"Đường dẫn file JSON lưu lịch sử chat (mặc định: {DEFAULT_MEMORY_FILE})",
    )
    parser.add_argument(
        "--prompt",
        help="Bạn là một trợ lý AI, hãy trả lời ngắn gọn bằng tiếng Việt. giải thích từng bước một",
    )
    args = parser.parse_args()

    base_url, api_key, default_model = _get_provider_config(args.provider)
    model = args.model or default_model

    if not api_key:
        env_name = PROVIDER_DEFAULTS[args.provider]["api_key_env"]
        raise SystemExit(
            f"Thiếu {env_name} cho provider '{args.provider}'. "
            "Hãy cấu hình trong file .env."
        )

    client = create_client(api_key=api_key, base_url=base_url)
    print(f"Provider: {args.provider} | Model: {model} | Base URL: {base_url}")

    if args.question:
        reply = chat(client, model, args.question, system=args.system)
        print(f"Trả lời: {reply}")
        return

    history = load_memory(args.memory_file)
    print(f"Memory: {args.memory_file} ({len(history)} tin nhắn đã tải)")
    print("Gõ '/clear' để xóa bộ nhớ, '/quit' để thoát.")
    while True:
        try:
            prompt = input("\nYou> ").strip()
        except EOFError, KeyboardInterrupt:
            print()
            break
        if not prompt:
            continue
        if prompt.lower() == "/quit":
            break
        if prompt.lower() == "/clear":
            history.clear()
            clear_memory(args.memory_file)
            print("Đã xóa lịch sử hội thoại.")
            continue
        reply = chat(client, model, prompt, system=args.system, history=history)
        history.append({"role": "user", "content": prompt})
        history.append({"role": "assistant", "content": reply})
        save_memory(history, args.memory_file)
        print(f"Bot: {reply}")

    print("Tạm biệt!")


if __name__ == "__main__":
    main()

# Agent From Scratch

Dự án học và thực hành xây dựng AI Agent từng bước, tổ chức theo từng ngày (`day1/`, `day2/`, ...).

## Cấu trúc thư mục

```text
.
├── .env.example        # Mẫu cấu hình biến môi trường
├── .gitignore
├── pyproject.toml
├── uv.lock
└── day1/               # Bot chat CLI đơn giản (OpenAI-compatible API)
    ├── llm_client.py   # Hàm create_client() và chat()
    └── main.py         # Vòng lặp chat CLI hỗ trợ Gemini, OpenRouter, Ollama
```

## Cài đặt

Dự án dùng [uv](https://docs.astral.sh/uv/) và Python >= 3.14.

```powershell
uv sync
```

Tạo file `.env` ở thư mục gốc và điền API key tương ứng:

```env
GEMINI_API_KEY=your_gemini_api_key
# Tùy chọn nếu dùng OpenRouter hoặc Ollama
# OPENROUTER_API_KEY=your_openrouter_api_key
# OLLAMA_BASE_URL=http://localhost:11434/v1
# OLLAMA_MODEL_NAME=llama3.2
```

## Day 1 — Bot chat CLI đơn giản

Kết nối tới các LLM tương thích OpenAI API (`gemini`, `openrouter`, `ollama`) qua `openai` SDK.

### Chế độ chat tương tác

```powershell
uv run python day1/main.py --provider gemini
uv run python day1/main.py --provider openrouter
uv run python day1/main.py --provider ollama
```

- Nhập câu hỏi và nhấn Enter để trò chuyện.
- Gõ `/quit` (hoặc nhấn `Ctrl+C`) để thoát.

### Hỏi nhanh một câu

```powershell
uv run python day1/main.py --provider gemini -q "Xin chào"
```

### Tùy chọn dòng lệnh

| Tham số | Mô tả |
| --- | --- |
| `--provider` | Chọn nhà cung cấp: `gemini` (mặc định), `openrouter`, `ollama` |
| `-q`, `--question` | Hỏi một lần rồi thoát |
| `--model` | Ghi đè tên model mặc định |
| `--system` | Truyền system prompt tùy chọn |

### Model mặc định

| Provider | Biến môi trường API key | Model mặc định |
| --- | --- | --- |
| `gemini` | `GEMINI_API_KEY` | `gemini-3.5-flash-lite` |
| `openrouter` | `OPENROUTER_API_KEY` | `google/gemini-2.5-flash` |
| `ollama` | `OLLAMA_API_KEY` (mặc định `ollama`) | `llama3.2` |

## Thêm ngày mới

```powershell
Copy-Item -Recurse day1 day2
# chỉnh sửa code trong day2/
git add -A
git commit -m "day2: <mô tả thay đổi>"
git push
```

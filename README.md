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

## Lộ trình 30 ngày (Cơ bản → Senior AI Engineer)

```text
Tuần 1 (Day 1–7)     Tuần 2 (Day 8–14)     Tuần 3 (Day 15–21)    Tuần 4 (Day 22–30)
LLM & Context   ---> Tool Use & ReAct ---> Memory, RAG, State -> Eval & Production
(Core loop)          (Action loop)         (Knowledge & Persist) (Senior-level)
```

### Tuần 1 — Nền tảng LLM, Context & Độ tin cậy (Day 1–7)
- [x] **Day 1:** CLI chat bot kết nối Gemini / OpenRouter / Ollama qua OpenAI-compatible API.
- [x] **Day 2:** Persistent JSON memory (`memory.py`), truyền `history`, lệnh `/clear`.
- [ ] **Day 3:** Streaming output (`stream=True`) + đo TTFT và latency.
- [ ] **Day 4:** Token counting & Sliding Window (giới hạn `N` lượt / budget token).
- [ ] **Day 5:** Structured Outputs với Pydantic `response_format`.
- [ ] **Day 6:** Reliability (retry + exponential backoff, timeout, rate limit, fallback provider).
- [ ] **Day 7:** Refactor mini-framework (`AgentConfig`, `LLMClient`, `ContextManager`) + unit test `pytest` với mock client.

### Tuần 2 — Tool Calling & ReAct Agent Loop (Day 8–14)
- [ ] **Day 8:** Function Calling / Tool Use cơ bản (`get_time`, `calculator`).
- [ ] **Day 9:** Tool Registry (`@tool` tự sinh JSON schema từ type hint & docstring, validate bằng Pydantic).
- [ ] **Day 10:** Agent Loop (ReAct): `Think → Act → Observe → Repeat`, có `max_steps`.
- [ ] **Day 11:** File & Codebase Tools (`read_file`, `list_dir`, `grep_search`, `write_file`).
- [ ] **Day 12:** Shell / Web Tool + Sandboxing (timeout, allowlist, cắt output dài).
- [ ] **Day 13:** Human-in-the-Loop (HITL) xác nhận trước khi chạy tool nguy hiểm.
- [ ] **Day 14:** Self-Correction on Tool Error (trả lỗi về `role: "tool"` để LLM tự sửa).

### Tuần 3 — Memory nâng cao, RAG & State Persistence (Day 15–21)
- [ ] **Day 15:** Conversation Summary Memory (tóm tắt lượt cũ + giữ `K` lượt mới nhất).
- [ ] **Day 16:** Embeddings từ đầu & cosine similarity thuần bằng Python/NumPy.
- [ ] **Day 17:** Minimal RAG (chunking, index, top-k retrieval, citations).
- [ ] **Day 18:** Agentic RAG (biến RAG thành tool `search_docs`).
- [ ] **Day 19:** Long-term Semantic Memory (tách short-term và long-term facts).
- [ ] **Day 20:** SQLite Persistence & Multi-Session (`/new`, `/sessions`, `/resume <id>`).
- [ ] **Day 21:** Checkpointing & State Machine (resume giữa chừng khi crash hoặc chờ HITL).

### Tuần 4 — Kiến trúc Senior, Multi-Agent & Production (Day 22–30)
- [ ] **Day 22:** Planning Pattern (Plan-and-Execute, replan khi gặp lỗi).
- [ ] **Day 23:** Reflection / Critic Pattern (tự kiểm tra / reviewer agent).
- [ ] **Day 24:** Multi-Agent / Sub-agents (Orchestrator → Worker, context cô lập).
- [ ] **Day 25:** MCP (Model Context Protocol) — nạp tool động từ MCP server.
- [ ] **Day 26:** Observability & Cost Tracking (structured JSON log, trace id, tokens, USD, latency).
- [ ] **Day 27:** Evaluation Suite (20–30 task chuẩn, `pytest` + LLM-as-a-Judge).
- [ ] **Day 28:** Security & Guardrails (chống prompt injection cơ bản, redaction secret, `max_cost`).
- [ ] **Day 29:** API / Deployment Layer (FastAPI + SSE streaming).
- [ ] **Day 30:** Capstone Project (full eval report + tài liệu kiến trúc & trade-offs).

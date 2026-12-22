# Thiết kế kỹ thuật

## Ngữ cảnh

Xem `proposal.md` - Tại sao.
Dự án là một hệ thống Python mới hoàn toàn (`agent-from-s`) chưa có bất kỳ tích hợp hoặc thư viện phụ thuộc nào liên quan đến AI. Để thiết lập một nền tảng vững chắc cho các tính năng tác nhân (agent) sau này, chúng ta sẽ xây dựng một bộ kết nối mô hình có cấu trúc mô-đun và chuẩn hóa. Dựa trên các lựa chọn thiết kế, hệ thống sẽ sử dụng thư viện chính thức `openai` Python SDK, hỗ trợ cả hai chế độ đồng bộ và bất đồng bộ, và đặt các tệp nguồn trong thư mục mô-đun `src/`. Quyết định mấu chốt là xây dựng dựa trên giao thức API OpenAI chuẩn hóa chứ không phụ thuộc vào bất kỳ mô hình độc quyền nào của OpenAI.

## Mục tiêu / Phi mục tiêu

**Mục tiêu:**
- Thiết kế một giao diện chuẩn (`BaseModelProvider`) cho việc giao tiếp với mô hình.
- Hiện thực hóa lớp `OpenAICompatibleProvider` để kết nối với bất kỳ API endpoint nào tuân thủ giao thức OpenAI (chẳng hạn như OpenRouter, Gemini OpenAI endpoint, DeepSeek, v.v.).
- Hỗ trợ cả hai luồng thực thi Đồng bộ (Synchronous) và Bất đồng bộ (Asynchronous).
- Hỗ trợ cả sinh văn bản thông thường (non-streaming) và sinh văn bản dạng luồng (streaming - trả về các token ngay khi chúng được sinh ra).
- Đóng gói phản hồi từ LLM vào các dataclasses chuẩn hóa của dự án để tránh để lộ cấu trúc từ điển (dictionary) API thô ra các lớp phía sau.
- Chuẩn hóa cơ chế xử lý lỗi bằng cách ánh xạ các lỗi thô của `openai` SDK thành các ngoại lệ tùy chỉnh, độc lập với thư viện ngoài.

**Phi mục tiêu:**
- Tự triển khai các trình gọi HTTP/REST thủ công (do đã lựa chọn sử dụng chính thức `openai` SDK).
- Hỗ trợ các endpoint cũ không phải dạng chat (ví dụ `/v1/completions`); bộ kết nối này sẽ tập trung hoàn toàn vào giao diện API hiện đại `/v1/chat/completions`.
- Xây dựng logic tác nhân cấp cao, quản lý bộ nhớ hoặc các mẫu prompt trong giai đoạn này.

## Quyết định Thiết kế

### 1. Cấu trúc thư mục nguồn và tính Mô-đun
Chúng ta sẽ áp dụng bố cục thư mục `src/` rõ ràng và dễ mở rộng:
```
src/
├── __init__.py
├── providers/
│   ├── __init__.py
│   ├── base.py       # Định nghĩa BaseModelProvider, ModelConfig, CompletionResponse, exceptions
│   └── openai.py     # Định nghĩa OpenAICompatibleProvider
```
- **Lý do**: Tách biệt hoàn toàn các bộ kết nối mô hình khỏi phần còn lại của ứng dụng trong tương lai, đảm bảo các thành phần khác (như agent hoặc tool) có thể import từ `src.providers` một cách mạch lạc.

### 2. Quản lý Thư viện & Lựa chọn SDK
Chúng ta sẽ sử dụng gói thư viện chính thức `openai`.
- **Lý do**: Thư viện này cung cấp khả năng kết nối mạnh mẽ, xử lý luồng Server-Sent Events (SSE) mượt mà và tương thích trực tiếp với các nhà cung cấp phổ biến hỗ trợ giao thức này (như OpenRouter, endpoint OpenAI của Gemini, DeepSeek, v.v.).
- **Phương án thay thế cân nhắc**: Tự viết các yêu cầu HTTP bằng `httpx`. Đã bị bác bỏ do tăng thêm sự phức tạp không cần thiết trong việc phân tích cú pháp stream SSE, quản lý kết nối và xử lý lỗi HTTP thô.

### 3. Chuẩn hóa Mô hình Dữ liệu (Unified Data Models)
Chúng ta sẽ định nghĩa các Python `dataclasses` đơn giản cho cấu hình đầu vào và kết quả đầu ra:
- `ModelConfig`: Chứa `base_url`, `api_key`, `model_name`, `temperature`, `max_tokens`, v.v. (Hoàn toàn không có giá trị mặc định cho mô hình gpt-* nào để duy trì tính độc lập mô hình).
- `CompletionResponse`: Chứa `text` (nội dung sinh ra) và `usage` (siêu dữ liệu về số lượng token tiêu thụ bao gồm `prompt_tokens`, `completion_tokens`, `total_tokens`).
- **Lý do**: Chuẩn hóa các lược đồ này giúp đảm bảo bất kỳ nhà cung cấp nào không tuân thủ giao thức OpenAI trong tương lai (ví dụ một nhà cung cấp Anthropic thuần túy) cũng có thể kế thừa từ `BaseModelProvider` và trả về đúng lược đồ đầu ra này, giữ cho toàn bộ hệ thống phía sau không bị gắn chặt vào cấu trúc của OpenAI.

### 4. Quản lý Vòng đời Client
Bên trong `OpenAICompatibleProvider`, chúng ta sẽ khởi tạo trì hoãn (lazily instantiate) các client chính thức:
- Các cuộc gọi đồng bộ sẽ sử dụng một client `openai.OpenAI` được lưu trữ cache.
- Các cuộc gọi bất đồng bộ sẽ sử dụng một client `openai.AsyncOpenAI` được lưu trữ cache.
- Cả hai client sẽ được tái sử dụng qua các yêu cầu để tận dụng cơ chế kết nối pool nội bộ.
- Một hàm giải phóng tài nguyên `.close()` / `.aclose()` sẽ được cung cấp để đóng gracefully các connection pool.

### 5. Bao bọc Ngoại lệ Chuẩn (Standard Exception Wrapping)
Chúng ta sẽ bắt các lỗi `openai` SDK thô và ánh xạ chúng sang các lớp ngoại lệ độc lập của dự án:
- `openai.AuthenticationError` -> `AuthenticationError` (Lỗi xác thực khóa API)
- `openai.RateLimitError` -> `RateLimitError` (Lỗi vượt giới hạn lượt gọi)
- `openai.APIConnectionError` -> `APIConnectionError` (Lỗi kết nối mạng)
- Các `openai.APIError` khác -> `ProviderAPIError`
- **Lý do**: Các tầng ứng dụng phía sau không cần phải import hoặc hiểu các ngoại lệ đặc thù từ thư viện `openai` SDK.

## Rủi ro / Đánh đổi

- **[Rủi ro]**: Một vài nhà cung cấp như Gemini có thể có sự dung sai khác nhau về các tham số API (ví dụ như định dạng strict của system instruction).
  - **Giảm thiểu**: Chuẩn hóa việc định dạng thông điệp: đóng gói chỉ dẫn hệ thống thành một thông điệp có `{"role": "system", "content": ...}`. Nếu một số nhà cung cấp không tương thích hoặc yêu cầu cấu trúc khác, chúng ta có thể cung cấp cơ chế ghi đè tham số dạng mô-đun hoặc các adapter kế thừa chuyên biệt.
- **[Rủi ro]**: Quản lý khóa API một cách an sau.
  - **Giảm thiểu**: Provider sẽ chấp nhận truyền khóa trực tiếp hoặc tự động tìm kiếm trong các biến môi trường tiêu chuẩn (`OPENAI_API_KEY`, v.v.) thông qua cơ chế của `ModelConfig`.

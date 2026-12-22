# Đề xuất

## Tại sao

Hiện tại, hệ thống là một mẫu trống và chưa tích hợp bất kỳ Mô hình Ngôn ngữ Lớn (LLM) nào. Để kích hoạt năng lực tác nhân (agent), chúng ta cần một bộ kết nối mô hình (model provider) linh hoạt, chuẩn hóa, có khả năng giao tiếp với bất kỳ API LLM nào tuân thủ đặc tả tương thích với OpenAI (chẳng hạn như endpoint OpenAI của Gemini, OpenRouter, DeepSeek, Ollama, v.v.). Việc triển khai bộ tương thích giao thức (protocol adapter) này giúp tích hợp dễ dàng, chuyển đổi linh hoạt giữa các nhà cung cấp mô hình khác nhau và thực thi các cuộc gọi sinh văn bản đồng bộ cũng như bất đồng bộ một cách mạnh mẽ.

## Những Thay đổi

- Thêm thư viện chính thức `openai` Python SDK vào danh sách phụ thuộc (dependencies) của dự án.
- Tạo cấu trúc nhà cung cấp mô-đun bắt đầu với module `openai-provider` bên trong thư mục `src/providers/`.
- Thiết lập cơ chế cấu hình thông qua đối tượng cấu hình và các biến môi trường linh hoạt (như `api_key`, `base_url`, `model_name`, `temperature`, `max_tokens`, v.v.) hoàn toàn không phụ thuộc vào bất kỳ mô hình mặc định nào.
- Triển khai cả hai luồng thực thi Đồng bộ (Synchronous) và Bất đồng bộ (Asynchronous) để gọi các API tương thích này.
- Hỗ trợ các tính năng cốt lõi bao gồm sinh văn bản thông thường (non-streaming), sinh văn bản dạng luồng (streaming) và truyền chỉ dẫn hệ thống (system instructions).

## Khả năng (Capabilities)

### Khả năng Mới

- `openai-provider`: Bộ kết nối mô hình tiêu chuẩn hóa, hỗ trợ kết nối tới bất kỳ endpoint nào tương thích với giao thức API OpenAI (như OpenRouter, Gemini, và DeepSeek). Khả năng này đặc tả cách các yêu cầu LLM được cấu trúc, thực thi (đồng bộ/bất đồng bộ, stream/non-stream) và cách phản hồi được xử lý thống nhất theo một định dạng chung của hệ thống.

### Khả năng Thay đổi

Không có khả năng hiện tại nào bị thay đổi, do đây là thiết lập dự án mới hoàn toàn.

## Tác động

- **Phụ thuộc**: Thêm gói Python `openai` vào dependencies.
- **Mã nguồn**: Giới thiệu cấu trúc thư mục mới trong `src/` (cụ thể là `src/providers/`) để định nghĩa các interface và adapter kết nối.
- **Tích hợp**: Đóng vai trò là module nền tảng cho mọi năng lực tác nhân (agent) trong tương lai cần suy luận LLM.

# Danh sách Tác vụ (Tasks)

## 1. Thiết lập và Hạ tầng Dự án

- [x] 1.1 Tạo các thư mục nguồn và thư mục chứa bộ kết nối (`src/providers`, `tests`) và xác nhận cấu trúc thư mục được tạo thành công.
- [x] 1.2 Thêm thư viện phụ thuộc `openai`, cùng với `pytest` và `pytest-asyncio` cho việc kiểm thử đơn vị, vào file `pyproject.toml`. Chạy lệnh cài đặt thư viện (`uv sync` hoặc lệnh pip tương ứng) và xác nhận môi trường ảo được cập nhật không có lỗi.

## 2. Thiết lập Interface Nền tảng & Mô hình Dữ liệu Chung

- [x] 2.1 Triển khai interface `BaseModelProvider`, các cấu trúc dữ liệu (`ModelConfig`, `CompletionResponse`), và các lớp ngoại lệ độc lập (`ProviderError`, `AuthenticationError`, `RateLimitError`, `APIConnectionError`) trong tệp `src/providers/base.py`. Xác nhận rằng module có thể import thành công mà không gặp lỗi.
- [x] 2.2 Viết các kiểm thử đơn vị (unit tests) trong `tests/test_base.py` để xác minh việc tạo cấu trúc, cơ chế fallback giá trị mặc định, và ném/bắt các ngoại lệ chuẩn hóa. Chạy lệnh `pytest tests/test_base.py` để đảm bảo tất cả các kiểm thử đều vượt qua.

## 3. Hiện thực hóa OpenAI-Compatible Provider

- [x] 3.1 Triển khai `OpenAICompatibleProvider` trong tệp `src/providers/openai.py` hỗ trợ khởi tạo client và sinh văn bản không stream theo cả chế độ đồng bộ và bất đồng bộ. Xác nhận bằng cách import lớp và kiểm tra các phương thức công khai thông qua python interactive shell.
- [x] 3.2 Bổ sung khả năng stream dữ liệu đồng bộ và bất đồng bộ vào lớp `OpenAICompatibleProvider` trong tệp `src/providers/openai.py`. Xác nhận các phương thức generator trả về đúng định dạng chữ ký hàm.
- [x] 3.3 Viết các bài kiểm thử đơn vị giả lập (mock unit tests) trong `tests/test_openai.py` sử dụng thư viện `unittest.mock` để kiểm chứng tham số kết nối, phản hồi API giả lập, sinh dữ liệu dạng luồng giả lập (cho cả sync và async), và các tình huống bao bọc lỗi. Chạy `pytest tests/test_openai.py` và đảm bảo độ bao phủ kiểm thử (test coverage) đạt mức tối ưu cho module provider.

## 4. Kiểm chứng Hệ thống & Chương trình Mẫu (Showcase)

- [x] 4.1 Cập nhật tệp `main.py` để cung cấp một chương trình mẫu CLI hoàn chỉnh chỉ ra cách sử dụng `OpenAICompatibleProvider` trong các chế độ đồng bộ, bất đồng bộ, stream và non-stream (sử dụng endpoint giả lập hoặc các tham số môi trường thực tế). Xác nhận bằng cách chạy lệnh `python main.py` và kiểm tra đầu ra in ra màn hình khớp với các hành vi đặc tả.

## Theo dõi Quy trình (Workflow follow-up)

- Lưu trữ (Archive) change sau khi các yêu cầu phê duyệt/đánh giá của dự án được thỏa mãn.
- Kiểm chứng lại đặc tả sau khi đã lưu trữ và mã nguồn triển khai thực tế.

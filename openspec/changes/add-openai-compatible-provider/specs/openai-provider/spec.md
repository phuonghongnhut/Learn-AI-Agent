# Đặc tả Delta (Spec Delta)

## Purpose

Khả năng này định nghĩa một giao diện chuẩn hóa và luồng thực thi thống nhất để tương tác với bất kỳ API LLM nào tuân thủ giao thức API OpenAI (chẳng hạn như các endpoint tương thích OpenAI của Gemini, OpenRouter, DeepSeek) cho việc sinh văn bản đồng bộ, bất đồng bộ và dạng luồng.

## ADDED Requirements

### Requirement: Khởi tạo Client cấu hình linh hoạt
Bộ kết nối mô hình PHẢI hỗ trợ khởi tạo bằng các tham số cấu hình tùy biến bao gồm Base URL, API Key, Tên mô hình (Model Name), và các tham số sinh văn bản tùy chọn khác (temperature, max_tokens, v.v.).

#### Scenario: Khởi tạo với thông tin xác thực và endpoint tùy chỉnh
- **GIVEN** một Base URL tùy chỉnh "https://generativelanguage.googleapis.com/v1beta/openai", một API key tùy chỉnh, và tên mô hình "gemini-1.5-flash"
- **WHEN** bộ kết nối mô hình được khởi tạo với các tham số này
- **THEN** nó PHẢI cấu hình client nội bộ để trỏ đến đúng endpoint với thông tin xác thực và mô hình mặc định được cung cấp.

### Requirement: Sinh văn bản Đồng bộ
Bộ kết nối mô hình PHẢI hỗ trợ thực thi đồng bộ để tạo văn bản từ một prompt đầu vào, đi kèm chỉ dẫn hệ thống (system instructions) tùy chọn và các cấu hình ghi đè khi gọi.

#### Scenario: Thực thi đồng bộ với chỉ dẫn hệ thống
- **GIVEN** một prompt "Tell me a joke" và chỉ dẫn hệ thống "You are a stand-up comedian"
- **WHEN** phương thức sinh văn bản đồng bộ được gọi
- **THEN** hệ thống PHẢI trả về một đối tượng kết quả chuẩn hóa chứa nội dung văn bản được sinh ra.

### Requirement: Sinh văn bản Bất đồng bộ
Bộ kết nối mô hình PHẢI hỗ trợ thực thi bất đồng bộ thông qua các coroutine để sinh văn bản.

#### Scenario: Thực thi bất đồng bộ sinh văn bản
- **GIVEN** một prompt "Explain quantum computing in one sentence"
- **WHEN** phương thức sinh văn bản bất đồng bộ được chờ (await)
- **THEN** nó PHẢI trả về một đối tượng kết quả chuẩn hóa chứa nội dung văn bản được sinh ra một cách bất đồng bộ.

### Requirement: Stream dữ liệu Đồng bộ
Bộ kết nối mô hình PHẢI hỗ trợ truyền dữ liệu văn bản dạng luồng (streaming) đồng bộ.

#### Scenario: Tiêu thụ luồng văn bản đồng bộ
- **GIVEN** một prompt "Write a short poem" và yêu cầu truyền dữ liệu dạng luồng
- **WHEN** luồng đồng bộ được yêu cầu và lặp qua
- **THEN** nó PHẢI trả về liên tiếp các mảnh văn bản (text chunks) ngay khi chúng được nhận từ API.

### Requirement: Stream dữ liệu Bất đồng bộ
Bộ kết nối mô hình PHẢI hỗ trợ truyền dữ liệu văn bản dạng luồng bất đồng bộ sử dụng trình tạo bất đồng bộ (async generators).

#### Scenario: Tiêu thụ luồng văn bản bất đồng bộ
- **GIVEN** một prompt "Write a short poem" và yêu cầu truyền dữ liệu dạng luồng bất đồng bộ
- **WHEN** luồng bất đồng bộ được yêu cầu và lặp qua bằng vòng lặp `async for`
- **THEN** nó PHẢI trả về liên tiếp các mảnh văn bản một cách bất đồng bộ.

### Requirement: Xử lý Lỗi Chuẩn hóa
Bộ kết nối mô hình PHẢI bắt các lỗi API thô từ OpenAI SDK và đóng gói chúng thành các lớp ngoại lệ (exception) chuẩn hóa, độc lập với thư viện bên ngoài.

#### Scenario: Xử lý khóa API không hợp lệ
- **GIVEN** một API key không hợp lệ
- **WHEN** một yêu cầu sinh văn bản được thực hiện
- **THEN** bộ kết nối mô hình PHẢI ném ra một ngoại lệ AuthenticationError chuẩn hóa của hệ thống.

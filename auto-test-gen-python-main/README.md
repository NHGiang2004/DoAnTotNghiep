# Auto Test Generator (AST-Based)

Công cụ tự động sinh unit test cho Python dựa trên **phân tích cấu trúc mã nguồn (AST)**. Đây là phiên bản rút gọn tập trung vào các tính năng cốt lõi được mô tả trong Chương 3 và Chương 4 của đồ án tốt nghiệp.

## 1. Mục tiêu và Phạm vi
Hệ thống hoạt động theo mô hình **Static Analysis Pipeline**, thực hiện phân tích mã nguồn tĩnh để tự động suy diễn các kịch bản kiểm thử mà không cần thực thi đoạn mã gốc.

### Phạm vi hỗ trợ hiện tại:
- **Phân tích hàm**: Hỗ trợ hàm đồng bộ (`def`) và bất đồng bộ (`async def`).
- **Kiểu dữ liệu**: Nhận diện Type Hints cơ bản (`int`, `float`, `str`, `bool`, `list`, `dict`).
- **Luồng điều khiển**: Phân tích các nhánh `if/else` để trích xuất giá trị biên.
- **Ngoại lệ**: Nhận diện lệnh `raise` để sinh kịch bản kiểm thử ngoại lệ (Exception Test).

## 2. Cấu trúc dự án
- `core_engine/`: Chứa mã nguồn cốt lõi của công cụ.
  - `ast_parser.py`: Phân tích cây cú pháp AST và trích xuất metadata.
  - `heuristics.py`: Nội suy dữ liệu kiểm thử và giá trị biên.
  - `code_generator.py`: Sinh mã nguồn `pytest` hoàn chỉnh.
  - `cli.py`: Giao diện dòng lệnh (CLI).
- `demo_inputs/`: Tập dữ liệu mẫu (Calibration Data) để kiểm chứng công cụ.
- `tests_output/`: Thư mục lưu trữ các tệp test được sinh tự động.

## 3. Cài đặt và Sử dụng

### Cài đặt
Yêu cầu Python 3.10 trở lên.
```bash
pip install -r requirements.txt
```

### Sử dụng CLI
Công cụ cung cấp giao diện dòng lệnh trực quan trên Terminal:

**Sinh test cho một tệp cụ thể:**
```bash
python -m core_engine.cli demo_inputs/math_utils.py
```

**Sinh test và thực thi ngay với Pytest:**
```bash
python -m core_engine.cli demo_inputs --run
```

**Hiển thị chi tiết quá trình phân tích:**
```bash
python -m core_engine.cli demo_inputs --verbose --run
```

**Kiểm tra với mã nguồn chứa lỗi logic:**
```bash
python -m core_engine.cli demo_input_buggy --run
```
*(Hệ thống sẽ tự động dọn dẹp kết quả cũ và hiển thị các kịch bản kiểm thử bị thất bại tương ứng với lỗi logic trong code).*

## 4. Kết quả thực thi
Khi sử dụng tham số `--run`, công cụ sẽ hiển thị:
1. **Bảng tổng kết (Summary table)**: Thống kê số lượng file, hàm và test case đã sinh.
2. **Kết quả Pytest**: Hiển thị trạng thái Pass/Fail của các test case ngay trên Terminal.
3. **Báo cáo Độ bao phủ (Coverage)**: Thống kê tỷ lệ bao phủ mã nguồn (Statement/Branch Coverage).

---
*Lưu ý: Công cụ này là một phần của đề tài nội quy nghiên cứu, tập trung vào phương pháp phân tích tĩnh và nội suy dữ liệu biên tự động.*

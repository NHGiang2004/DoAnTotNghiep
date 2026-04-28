def check_status(code: int) -> str:
    """
    LỖI ĐỊNH KIỂU: Hàm khai báo trả về str nhưng thực tế trả về int.
    Công cụ dựa trên AST sẽ kỳ vọng str, dẫn đến assert thất bại.
    """
    if code == 200:
        return 200  # Lỗi: đáng lẽ phải là "OK"
    return "Unknown"

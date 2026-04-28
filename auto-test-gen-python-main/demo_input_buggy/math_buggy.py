def add(a: int, b: int) -> int:
    """
    LỖI LOGIC: Hàm khai báo trả về int nhưng thực tế trả về string.
    Công cụ sẽ sinh assert isinstance(result, int) và test sẽ THẤT BẠI.
    """
    return str(a + b)

def divide(a: int, b: int) -> float:
    """
    LỖI CHƯA XỬ LÝ: Không kiểm tra b == 0.
    Khi công cụ sinh test case b=0, test sẽ THẤT BẠI do ZeroDivisionError.
    """
    return a / b

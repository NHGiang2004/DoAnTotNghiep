def uppercase_list(items: list[str]) -> list[str]:
    """
    LỖI LOGIC: Nếu danh sách trống, trả về None thay vì list trống.
    Sẽ vi phạm assert isinstance(result, list).
    """
    if not items:
        return None  # Lỗi: đáng lẽ phải là []
    return [item.upper() for item in items]

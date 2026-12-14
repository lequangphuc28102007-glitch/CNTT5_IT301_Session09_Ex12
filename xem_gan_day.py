"""Mục "Sản phẩm đã xem gần đây" trên ứng dụng Tiki, dùng deque có giới hạn."""


from collections import deque


def _validate_limit(limit):
    if type(limit) is not int or limit < 1:
        raise ValueError("Giới hạn phải là số nguyên dương")


class RecentlyViewed:
    """Giữ tối đa limit sản phẩm đã xem gần nhất, mới nhất trước; xem lại sản phẩm đã có thì đưa nó lên đầu."""

    def __init__(self, limit):
        _validate_limit(limit)
        self._items = deque(maxlen=limit)          # mới nhất ở bên trái

    def view(self, product):
        """Ghi nhận khách vừa xem product (mã đã bỏ khoảng trắng hai đầu và đổi sang chữ in hoa)."""
        code = product.strip().upper()
        if not code:
            return
        # Kiểm tra và xóa phần tử trùng tốn tối đa N phép so sánh (N là giới hạn nhỏ).
        try:
            self._items.remove(code)
        except ValueError:
            pass
        # Thêm vào bên trái tốn O(1); khi đầy, deque tự loại phần tử cũ nhất ở bên phải.
        self._items.appendleft(code)

    def items(self):
        """List mã sản phẩm, mới nhất trước."""
        return list(self._items)

    def set_limit(self, limit):
        """Đổi giới hạn; giới hạn nhỏ hơn thì chỉ giữ các sản phẩm mới nhất."""
        _validate_limit(limit)
        # deque(iterable, maxlen=limit) giữ lại các phần tử cuối nếu iterable dài hơn limit;
        # vì mới nhất nằm bên trái, cần cắt lấy limit phần tử đầu trước khi dựng deque mới.
        self._items = deque(list(self._items)[:limit], maxlen=limit)

    def clear(self):
        """Xóa toàn bộ lịch sử xem."""
        self._items.clear()


if __name__ == "__main__":
    history = RecentlyViewed(3)
    for product in ("SP01", "sp02", " SP03 ", "SP04", "SP02", "   "):
        history.view(product)
        print(f"Xem {product!r:9} -> {history.items()}")
    history.set_limit(2)
    print("Giới hạn 2:", history.items())
    history.set_limit(5)
    history.view("SP09")
    print("Giới hạn 5, xem SP09:", history.items())
# Phân tích và thiết kế: sản phẩm đã xem gần đây

## 1. Input / Output

| Phương thức | Đầu vào | Trả về / tác dụng | Trong các bẫy |
|---|---|---|---|
| `RecentlyViewed(limit)` | `limit`: `int` dương (`>= 1`) | Khởi tạo đối tượng giữ tối đa `limit` mã, mới nhất ở bên trái; không trả về giá trị | Bẫy 3 (`limit = 1`): chỉ giữ 1 mã vừa xem. Bẫy 5 (`0`, `-1`, `2.5`, `"3"`, `bool`): ném `ValueError("Giới hạn phải là số nguyên dương")` |
| `view(product)` | `product`: `str` (mã sản phẩm) | Chuẩn hóa `product.strip().upper()`; bỏ qua nếu rỗng; nếu đã tồn tại thì xóa vị trí cũ rồi đưa lên đầu trái; trả về `None` | Bẫy 1 (đã có): đưa lên đầu, không trùng, độ dài không đổi. Bẫy 2 (`"sp01"`, `" SP01 "`, `"   "`, `""`): gộp về `"SP01"`, bỏ qua chuỗi rỗng/chỉ khoảng trắng. Bẫy 3 (`limit = 1`): phần tử cũ bị đẩy ra. Bẫy 5 (200.000 lượt với `limit = 20`): chạy trong ~0,34 giây trên môi trường thử |
| `items()` | Không có tham số | Trả về `list[str]` gồm các mã đang lưu, thứ tự mới nhất trước | Khi rỗng hoặc ngay sau `clear()` trả về `[]`; không làm thay đổi trạng thái `deque` nội bộ |
| `set_limit(limit)`, `clear()` | `set_limit`: `limit` là `int` dương; `clear`: không có tham số | `set_limit` đổi `maxlen` sang giá trị mới; `clear` xóa sạch lịch sử; đều trả về `None` | Bẫy 4: giảm từ 4 xuống 2 giữ 2 mã mới nhất (bên trái); tăng lên 3 rồi xem thêm thì dài tối đa 3. Bẫy 5: `limit` sai ném `ValueError("Giới hạn phải là số nguyên dương")` và giữ nguyên danh sách cũ |

## 2. Đầu nào là mới nhất; maxlen bỏ phía nào

- Đầu **trái** của `deque` là sản phẩm **mới nhất** (`appendleft(code)`), khớp trực tiếp với thứ tự hiển thị mới nhất trước khi gọi `list(self._items)`.
- Khi `deque` đã đầy `limit` phần tử và gọi `appendleft(code)`, Python tự loại bỏ phần tử ở đầu **phải** (`pop()` ngầm), đúng là sản phẩm cũ nhất. Nếu thêm nhầm bằng `append(code)` ở bên phải khi có `maxlen`, phần tử bị đẩy ra ở bên trái lại là sản phẩm mới hơn.
- So sánh với `list` và `insert(0, ...)`: mỗi lần chèn đầu `list` phải dịch toàn bộ các phần tử sang phải (và khi đầy còn phải `pop()`), chi phí dịch bộ nhớ tăng tuyến tính theo kích thước mảng; trong khi `deque` là danh sách liên kết các khối cố định nên `appendleft` và tự đẩy phần tử ở đầu đối diện đều tốn $O(1)$.

## 3. Các bước của view; chạy tay

Các bước của `view(product)`:

1. Chuẩn hóa `code = product.strip().upper()`. Nếu `code == ""` thì dừng ngay (`return`).
2. Xóa `code` nếu đã có trong `self._items` (`try: self._items.remove(code) except ValueError: pass`). Bước này duyệt tối đa $N$ phần tử (tối đa $N$ phép so sánh, với $N = \text{limit}$).
3. Gọi `self._items.appendleft(code)` để đặt `code` ở đầu trái; nếu `deque` đã đạt `maxlen`, phần tử cũ nhất ở đầu phải tự động bị loại.

Chạy tay ví dụ mục 2.3 với `limit = 3`:

| Lượt xem | Danh sách sau lượt (trái -> phải, mới nhất trước) |
|---|---|
| `view("SP01")` | `['SP01']` |
| `view("sp02")` | `['SP02', 'SP01']` |
| `view(" SP03 ")` | `['SP03', 'SP02', 'SP01']` |
| `view("SP04")` | `['SP04', 'SP03', 'SP02']` (`SP01` ở đầu phải bị đẩy ra) |
| `view("SP02")` | `['SP02', 'SP04', 'SP03']` (xóa `SP02` ở giữa rồi thêm lại đầu trái) |

## 4. set_limit

Thuộc tính `maxlen` của `collections.deque` chỉ đọc sau khi khởi tạo nên `set_limit(limit)` cần:

1. Kiểm tra `type(limit) is not int or limit < 1`; nếu sai thì ném `ValueError("Giới hạn phải là số nguyên dương")` trước khi động vào `self._items` nên dữ liệu cũ được giữ nguyên.
2. Tạo `deque` mới từ `limit` phần tử đầu tiên (mới nhất): `self._items = deque(list(self._items)[:limit], maxlen=limit)`. Lưu ý không truyền thẳng `deque(self._items, maxlen=limit)` vì khi `len(self._items) > limit`, constructor của `deque` sẽ giữ lại `limit` phần tử **cuối** (cũ nhất) thay vì `limit` phần tử **đầu** (mới nhất).

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `RecentlyViewed(3)`, xem `"A", "B", "C", "A"` (Bẫy 1) | `['A', 'C', 'B']` | `['A', 'C', 'B']` |
| `RecentlyViewed(3)`, xem `"sp01", " SP01 ", "   ", ""` (Bẫy 2) | `['SP01']` | `['SP01']` |
| `RecentlyViewed(1)`, xem `"A"`, rồi `"B"` (Bẫy 3) | `['B']` | `['B']` |
| `RecentlyViewed(4)`, xem `"A", "B", "C", "D"`, `set_limit(2)`, `set_limit(3)`, xem `"E", "F"` (Bẫy 4) | `['D', 'C']` rồi `['F', 'E', 'D']` | `['D', 'C']` rồi `['F', 'E', 'D']` |
| `limit` thuộc `(0, -1, 2.5, "3")` và `set_limit(0)` khi đang có `['A']` (Bẫy 5) | Ném `ValueError("Giới hạn phải là số nguyên dương")`; danh sách vẫn là `['A']` | Ném `ValueError("Giới hạn phải là số nguyên dương")`; danh sách vẫn là `['A']` |
| `RecentlyViewed(20)`, 200.000 lượt `f"SP{k % 50}"` (Bẫy 5) | 2 mã đầu là `['SP49', 'SP48']`, chạy dưới 2 giây | `['SP49', 'SP48']` (~0,340 giây) |

## 6. Độ phức tạp

Gọi $N = \text{limit}$ là số sản phẩm tối đa được giữ:

- `view(product)`: $O(N)$ trong trường hợp xấu nhất do `self._items.remove(code)` duyệt tối đa $N$ phần tử để tìm mã trùng, sau đó `appendleft(code)` tốn $O(1)$.
- `items()`: $O(N)$ để sao chép tối đa $N$ phần tử sang `list` mới.
- `set_limit(limit)`: $O(N)$ để lấy tối đa $\min(\text{len}, \text{limit})$ phần tử đầu và dựng `deque` mới.
- `clear()`: $O(N)$ (hoặc $O(1)$ với số phần tử hiện tại rất nhỏ) để giải phóng các phần tử đang lưu.

Với $N$ nhỏ (như mặc định 20 trên điện thoại), mỗi lượt xem chỉ thực hiện tối đa khoảng 20 phép so sánh trong bộ nhớ C của `deque`, nên 200.000 lượt xem vẫn hoàn thành rất nhanh (dưới 2 giây theo yêu cầu kiểm thử).
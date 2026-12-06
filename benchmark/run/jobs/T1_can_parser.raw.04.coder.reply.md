Mình thêm `filter_by_id` vào cuối `can_log.py`. Các phần còn lại của file giữ nguyên, không cần đổi import.

Hàm mới (đặt sau `stats`):

```python
def filter_by_id(
    frames: Iterable[Frame],
    ids: Iterable[int],
    mask: int | None = None,
) -> list[Frame]:
    """Lọc frame theo can_id.

    - mask is None: giữ frame có can_id nằm trong ids.
    - có mask: giữ frame nếu (can_id & mask) == (id & mask) với một id bất kỳ trong ids.
    Giữ nguyên thứ tự, trả về list mới và không sửa đầu vào.
    """
    if mask is None:
        wanted = frozenset(ids)
        return [f for f in frames if f.can_id in wanted]

    # Tính trước (id & mask) một lần, để mỗi frame chỉ cần tra set.
    wanted_masked = frozenset(i & mask for i in ids)
    return [f for f in frames if (f.can_id & mask) in wanted_masked]
```

Ví dụ:

```python
from can_log import parse_file, filter_by_id

frames = parse_file([
    "(1.0) can0 1A0#00",
    "(2.0) can0 1A5#01",
    "(3.0) can0 2B0#02",
    "(4.0) can0 1A0#03",
])

filter_by_id(frames, [0x1A0, 0x2B0])             # frame ở dòng 1, 3, 4 (đúng thứ tự)
filter_by_id(frames, {0x1A0})                    # frame ở dòng 1, 4
filter_by_id(frames, [0x1A0], mask=0x7F0)        # frame ở dòng 1, 2, 4 (0x1A5 & 0x7F0 == 0x1A0)
filter_by_id(frames, [], mask=0x7FF)             # []
```

Ghi chú:

- **Không mask**: so sánh trực tiếp `can_id in ids`. `ids` được chuyển thành `frozenset` nên tra cứu O(1) và `ids` là list, set hay generator đều dùng được. List trùng giá trị cũng không ảnh hưởng kết quả.
- **Có mask**: `(can_id & mask) == (id & mask)` với một id bất kỳ tương đương `(can_id & mask) in {id & mask for id in ids}`. Mình tính trước tập `id & mask` để mỗi frame chỉ cần một phép `&` và một lần tra set, thay vì lặp qua toàn bộ `ids`.
- **`mask=0`**: mọi giá trị sau khi AND đều bằng 0, nên nếu `ids` không rỗng thì giữ tất cả frame. Đây là đúng theo công thức bạn nêu. `mask` khác với `None`, nên `mask=0` không bị coi là "không có mask".
- **`ids` rỗng**: trả về `[]` ở cả hai chế độ.
- **Không sửa đầu vào**: hàm luôn trả về list mới. Các `Frame` bên trong là cùng đối tượng với list gốc (không copy), nên nếu bạn sửa trực tiếp một `Frame` trả về thì frame trong list gốc cũng đổi theo.
- **`frames` là iterator**: `frames` chỉ được duyệt một lần, nên truyền generator hoặc kết quả của `parse_file` đều được.
- **Standard và extended**: hàm so sánh theo giá trị số của `can_id`, không xét `is_extended`, giống `stats`. Vì vậy `0x123` (standard) và `0x00000123` (extended) được coi là cùng ID. Nếu cần phân biệt, bạn có thể thêm một tham số như `extended: bool | None = None` để lọc thêm theo `is_extended`.

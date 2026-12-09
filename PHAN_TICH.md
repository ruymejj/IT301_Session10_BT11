# Phân tích và thiết kế: hàng chờ ưu tiên khách TikiNOW

## 1. Input / Output

| Hàm / phương thức | Đầu vào | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add` | `code: str` (mã khách), `is_vip: bool` (mặc định `False`) | `True`; khách được thêm vào cuối hàng `vip` hoặc `normal` | **Bẫy 4:** mã đã có trong một trong hai hàng (kể cả gọi lại với loại khác) → `False`, hai hàng giữ nguyên. **Bẫy 5:** thêm sau khi hàng đã rỗng → vẫn `True` như bình thường |
| `serve` | không có | `str`: mã khách tiếp theo theo quy tắc 3 VIP rồi 1 khách thường | **Bẫy 1:** chỉ có VIP → luôn trả VIP kế tiếp, không dừng sau 3 khách; chỉ có khách thường → trả khách thường theo thứ tự gọi. **Bẫy 2:** sau khi trả một khách thường, chuỗi VIP đếm lại từ 0. **Bẫy 3:** chuỗi VIP đã ≥ 3 khi chưa có khách thường; khách thường vừa vào → trả ngay khách thường đó. **Bẫy 5:** cả hai hàng rỗng → `None` (chuỗi VIP không đổi) |
| `waiting` | không có | `tuple[int, int]`: `(số VIP đang chờ, số khách thường đang chờ)` | Hàng rỗng → `(0, 0)`. Sau khi thêm trùng (bẫy 4) → số khách không đổi, ví dụ `(1, 1)` |
| `serve_all` | `desk: PriorityDesk` | `list[str]`: mã khách theo thứ tự phục vụ tới khi hết hàng; sau đó hai hàng rỗng | Hàng rỗng → `[]`. Chỉ VIP → `['V0', ..., 'V4']`. Chỉ thường → `['T1', 'T2']`. 8.000 khách → list 8.000 phần tử, chạy dưới 1 giây |

## 2. Thông tin lưu thêm; bảng điều kiện chọn hàng

Ngoài hai hàng `vip` và `normal` (kiểu `deque`), lớp lưu thêm:

- `vip_streak: int`: số khách VIP đã phục vụ liên tiếp kể từ khách thường gần nhất. Đặt lại về 0 mỗi khi phục vụ một khách thường. **Không** bị chặn ở 3: khi chỉ có VIP, nó tiếp tục tăng (4, 5, …). Nhờ vậy khi khách thường đến muộn (bẫy 3), điều kiện `vip_streak >= VIP_STREAK` vẫn đúng và khách thường được phục vụ ngay.
- `waiting_codes: set`: mã của mọi khách đang chờ ở cả hai hàng. Dùng để kiểm tra trùng trong O(1) thay vì duyệt cả hai hàng O(v + t). Thêm mã khi `add`, bỏ mã khi `serve`.

Quy tắc chọn hàng ở mỗi lượt `serve()`:

| VIP đang chờ | Thường đang chờ | Số VIP liên tiếp (`vip_streak`) | Phục vụ | Cập nhật `vip_streak` |
|---|---|---|---|---|
| Rỗng | Rỗng | bất kỳ | không ai, trả `None` | giữ nguyên |
| Không rỗng | Rỗng | bất kỳ | VIP đầu hàng | `+1` |
| Rỗng | Không rỗng | bất kỳ | khách thường đầu hàng | về `0` |
| Không rỗng | Không rỗng | `< VIP_STREAK` (0, 1, 2) | VIP đầu hàng | `+1` |
| Không rỗng | Không rỗng | `>= VIP_STREAK` (≥ 3) | khách thường đầu hàng | về `0` |

Gộp lại thành code: phục vụ khách thường khi `normal` không rỗng **và** (`vip` rỗng **hoặc** `vip_streak >= VIP_STREAK`); nếu không thì phục vụ VIP nếu có; còn lại trả `None`.

## 3. Chạy tay ví dụ và bẫy 3

**Ví dụ mục 2.4:** thường T1, T2; VIP V1…V5.

| Lượt | Hàng VIP (trước lượt) | Hàng thường (trước lượt) | Số VIP liên tiếp (trước → sau) | Phục vụ |
|---|---|---|---|---|
| 1 | V1 V2 V3 V4 V5 | T1 T2 | 0 → 1 | V1 |
| 2 | V2 V3 V4 V5 | T1 T2 | 1 → 2 | V2 |
| 3 | V3 V4 V5 | T1 T2 | 2 → 3 | V3 |
| 4 | V4 V5 | T1 T2 | 3 → 0 (đủ 3, có khách thường) | T1 |
| 5 | V4 V5 | T2 | 0 → 1 | V4 |
| 6 | V5 | T2 | 1 → 2 | V5 |
| 7 | (rỗng) | T2 | 2 → 0 (VIP rỗng) | T2 |
| 8 | (rỗng) | (rỗng) | 0 → 0 | `None`, dừng |

Kết quả: `['V1', 'V2', 'V3', 'T1', 'V4', 'V5', 'T2']`, khớp đề bài.

**Bẫy 3:** ban đầu chỉ có VIP V1…V4; phục vụ 3 lượt, sau đó khách thường T1 gọi vào.

| Lượt | Hàng VIP (trước lượt) | Hàng thường (trước lượt) | Số VIP liên tiếp (trước → sau) | Phục vụ |
|---|---|---|---|---|
| 1 | V1 V2 V3 V4 | (rỗng) | 0 → 1 | V1 |
| 2 | V2 V3 V4 | (rỗng) | 1 → 2 | V2 |
| 3 | V3 V4 | (rỗng) | 2 → 3 | V3 |
| — | `add("T1")` | T1 | 3 (không đổi) | — |
| 4 | V4 | T1 | 3 → 0 (đã ≥ 3, có khách thường) | **T1** (ngay lượt sau) |
| 5 | V4 | (rỗng) | 0 → 1 | V4 |
| 6 | (rỗng) | (rỗng) | 1 → 1 | `None` |

Kết quả: `['V1', 'V2', 'V3']` rồi `['T1', 'V4']`. Nếu đặt lại `vip_streak` khi không có khách thường, T1 sẽ phải chờ thêm 3 VIP nữa, sai với bẫy 3.

## 4. Vì sao dùng deque

Cả hai hàng đều là hàng đợi FIFO: thêm ở cuối, lấy ở đầu.

- `list.pop(0)` phải dời mọi phần tử còn lại sang trái một ô, mất **O(n)**. Phục vụ hết n khách thành **O(n²)**: với 8.000 khách là khoảng 32 triệu phép dời, dễ vượt giới hạn 1 giây khi số khách tăng.
- `deque` là danh sách liên kết các khối, nên `append` và `popleft` đều **O(1)**. Phục vụ hết n khách chỉ mất **O(n)** (đo thật: 8.000 khách khoảng 0,6 ms).
- `len(deque)` cũng O(1), nên `waiting()` luôn trả đúng số khách mà không phải đếm lại.

## 5. Đổi quy tắc thành "5 VIP rồi 2 khách thường"

Code hiện tại chỉ có **một** chỗ chứa con số "3" là hằng số `VIP_STREAK`, nên đổi sang "5 VIP rồi 1 khách thường" chỉ cần sửa `VIP_STREAK = 5`. Nhưng "2 khách thường" là một con số thứ hai đang được ngầm định là 1: phục vụ một khách thường là đặt lại chuỗi VIP ngay. Phải sửa:

1. Thêm hằng số `NORMAL_STREAK = 2` cạnh `VIP_STREAK = 5`.
2. Thêm thuộc tính `normal_streak` (số khách thường đã phục vụ trong lượt "trả nợ" hiện tại).
3. Trong `serve()`: khi phục vụ khách thường thì `normal_streak += 1`, chỉ đặt lại `vip_streak = 0` khi `normal_streak` đạt `NORMAL_STREAK`. Nếu hàng thường hết giữa chừng mà phải phục vụ VIP thì xem như lượt trả nợ kết thúc: đặt lại cả hai bộ đếm trước khi cộng chuỗi VIP.

Để đổi con số mà không phải sửa logic, viết tổng quát "a VIP rồi b khách thường" ngay từ đầu, với hai con số là hằng số (hoặc tham số của hàm khởi tạo):

```python
VIP_STREAK = 3      # số VIP liên tiếp trước khi nhường
NORMAL_STREAK = 1   # số khách thường được phục vụ mỗi lần nhường


class PriorityDesk:
    def __init__(self, vip_streak=VIP_STREAK, normal_streak=NORMAL_STREAK):
        self.vip, self.normal = deque(), deque()
        self.waiting_codes = set()
        self.vip_limit, self.normal_limit = vip_streak, normal_streak
        self.vip_streak = self.normal_streak = 0

    def serve(self):
        if self.normal and (not self.vip or self.vip_streak >= self.vip_limit):
            code = self.normal.popleft()
            self.normal_streak += 1
            if self.normal_streak >= self.normal_limit:   # đã nhường đủ b khách thường
                self.vip_streak = self.normal_streak = 0
        elif self.vip:
            if self.normal_streak:                         # hàng thường hết giữa lượt nhường
                self.vip_streak = self.normal_streak = 0
            code = self.vip.popleft()
            self.vip_streak += 1
        else:
            return None
        self.waiting_codes.discard(code)
        return code
```

Với `NORMAL_STREAK = 1`, đoạn này chạy giống hệt bản đang nộp. Đổi chính sách thì chỉ sửa hai hằng số (hoặc truyền `PriorityDesk(5, 2)`), không đụng vào thân `serve()`.

## 6. Bộ dữ liệu thử

Kết quả mong đợi được tính tay theo bảng ở mục 2. Kết quả chạy thật lấy từ việc chạy bài làm (`python cskh_uu_tien.py`, `pytest -q` và một script gọi đúng các đầu vào dưới đây).

| # | Bẫy | Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | Thường | Thường T1, T2; VIP V1…V5; `serve_all` | `['V1','V2','V3','T1','V4','V5','T2']` | `['V1','V2','V3','T1','V4','V5','T2']` ✅ |
| 2 | 1 | Chỉ VIP V1…V5; `serve_all` | `['V1','V2','V3','V4','V5']` (không dừng sau 3) | `['V1','V2','V3','V4','V5']` ✅ |
| 3 | 1 | Chỉ thường T1, T2, T3; `serve_all` | `['T1','T2','T3']` | `['T1','T2','T3']` ✅ |
| 4 | 2 | Thường T1, T2; VIP V1…V7; `serve_all` | `['V1','V2','V3','T1','V4','V5','V6','T2','V7']` (sau T1 đếm lại đủ 3 VIP) | `['V1','V2','V3','T1','V4','V5','V6','T2','V7']` ✅ |
| 5 | 3 | Chỉ VIP V1…V4; `serve()` ×3; `add("T1")`; `serve_all` | `['V1','V2','V3']` rồi `['T1','V4']` | `['V1','V2','V3']` rồi `['T1','V4']` ✅ |
| 6 | 4 | Thường T1; VIP V1; `add("T1")`, `add("T1", True)`, `add("V1")`; `waiting()` | `False, False, False`; `(1, 1)` | `False, False, False`; `(1, 1)` ✅ |
| 7 | 5 | Hàng rỗng: `serve()`; rồi thêm VIP V1…V4, thường T1; `waiting()`; `serve_all` | `None`; `(4, 1)`; `['V1','V2','V3','T1','V4']` (chuỗi VIP không bị lệch bởi lượt rỗng) | `None`; `(4, 1)`; `['V1','V2','V3','T1','V4']` ✅ |
| 8 | 5 | VIP V1; `serve_all`; `add("T9")`; `serve()` | `'T9'` | `'T9'` ✅ |
| 9 | 5 | 2.000 thường + 6.000 VIP; `serve_all` | 8.000 mã, 5 mã đầu `['V0','V1','V2','T0','V3']`, mã cuối `'T1999'`, dưới 1 giây | 8.000 mã, `['V0','V1','V2','T0','V3']`, `'T1999'`, ≈ 0,0006 s ✅ |
| 10 | Kịch bản | `python cskh_uu_tien.py` | 3 dòng đúng như đề | `Thêm trùng V2: False \| đang chờ (VIP, thường): (5, 2)` / `Thứ tự phục vụ: ['V1', 'V2', 'V3', 'T1', 'V4', 'V5', 'T2']` / `Chỉ có VIP: ['V0', 'V1', 'V2', 'V3', 'V4']` ✅ |

`pytest -q`: `8 passed`.

## 7. Độ phức tạp

Gọi v, t là số khách VIP và khách thường đang chờ.

| Thao tác | Thời gian | Giải thích |
|---|---|---|
| `add` (gồm kiểm tra trùng) | **O(1)** trung bình | `code in set` là O(1) trung bình; `deque.append` O(1). Nếu kiểm tra trùng bằng cách duyệt hai deque thì sẽ là O(v + t) |
| `serve` | **O(1)** | vài phép so sánh, `deque.popleft` O(1), `set.discard` O(1) trung bình |
| `waiting` | **O(1)** | `len(deque)` O(1) |
| `serve_all` | **O(v + t)** | gọi `serve` đúng v + t + 1 lần, mỗi lần O(1) |

Bộ nhớ: O(v + t) cho hai deque và tập `waiting_codes`.

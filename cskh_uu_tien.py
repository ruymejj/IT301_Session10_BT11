"""Hàng chờ chăm sóc khách hàng Tiki có ưu tiên khách TikiNOW (VIP) nhưng không bỏ quên khách thường."""


from collections import deque

VIP_STREAK = 3


class PriorityDesk:
    """Hai hàng chờ: khách VIP (TikiNOW) và khách thường; VIP được phục vụ trước, nhưng sau 3 khách VIP liên tiếp mà có khách thường đang chờ thì phục vụ một khách thường."""

    def __init__(self):
        self.vip = deque()
        self.normal = deque()
        # Tập mã khách đang chờ ở cả hai hàng: kiểm tra trùng O(1)
        # thay vì duyệt cả hai deque O(v + t).
        self.waiting_codes = set()
        # Số khách VIP đã phục vụ liên tiếp kể từ khách thường gần nhất.
        self.vip_streak = 0

    def add(self, code, is_vip=False):
        """Thêm khách vào cuối hàng tương ứng; mã đã có trong một trong hai hàng thì trả False."""
        if code in self.waiting_codes:  # O(1) trung bình nhờ set
            return False
        queue = self.vip if is_vip else self.normal
        queue.append(code)  # O(1)
        self.waiting_codes.add(code)
        return True

    def serve(self):
        """Mã khách được phục vụ tiếp theo theo quy tắc ưu tiên; cả hai hàng rỗng trả None."""
        if self._should_serve_normal():
            code = self.normal.popleft()  # O(1) với deque (list.pop(0) là O(n))
            self.vip_streak = 0
        elif self.vip:
            code = self.vip.popleft()
            self.vip_streak += 1
        else:
            # Cả hai hàng rỗng: không phục vụ ai, không đổi chuỗi VIP.
            return None
        self.waiting_codes.discard(code)
        return code

    def _should_serve_normal(self):
        """True nếu lượt này phải phục vụ khách thường."""
        if not self.normal:
            return False
        # Không có VIP, hoặc đã đủ VIP_STREAK khách VIP liên tiếp.
        return not self.vip or self.vip_streak >= VIP_STREAK

    def waiting(self):
        """Bộ (số khách VIP đang chờ, số khách thường đang chờ)."""
        return (len(self.vip), len(self.normal))  # len(deque) là O(1)


def serve_all(desk):
    """List mã khách theo thứ tự được phục vụ cho tới khi hết hàng."""
    order = []
    code = desk.serve()
    while code is not None:  # mỗi lượt O(1) nên tổng O(v + t)
        order.append(code)
        code = desk.serve()
    return order


if __name__ == "__main__":
    desk = PriorityDesk()
    for code in ("T1", "T2"):
        desk.add(code)
    for code in ("V1", "V2", "V3", "V4", "V5"):
        desk.add(code, is_vip=True)
    print("Thêm trùng V2:", desk.add("V2", is_vip=True), "| đang chờ (VIP, thường):", desk.waiting())
    print("Thứ tự phục vụ:", serve_all(desk))
    only_vip = PriorityDesk()
    for k in range(5):
        only_vip.add(f"V{k}", is_vip=True)
    print("Chỉ có VIP:", serve_all(only_vip))

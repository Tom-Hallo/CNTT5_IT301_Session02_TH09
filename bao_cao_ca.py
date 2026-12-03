"""Nghiệp vụ sổ đơn trong ca và báo cáo cuối ca của cửa hàng The Coffee House Hồ Con Rùa.

Mỗi đơn là một list: [mã đơn, tên món, số ly]. Sổ xếp theo thời gian, cũ trước mới sau.
"""
import timeit

DRINKS = ["Cà phê sữa đá", "Trà đào cam sả",
          "Bạc xỉu", "Trà sữa oolong", "Cold brew"]
SAMPLE_ORDERS = [
    ["TCH0001", "Bạc xỉu", 2], ["TCH0002", "Trà đào cam sả", 1], [
        "TCH0003", "Cà phê sữa đá", 3],
    ["TCH0004", "Bạc xỉu", 1], ["TCH0005", "Trà đào cam sả", 3], [
        "TCH0006", "Cold brew", 1],
]


def make_orders():
    """Có sẵn. Trả về bản sao sổ đơn mẫu."""
    return [o[:] for o in SAMPLE_ORDERS]


def make_big_orders(n):
    """Có sẵn. Sổ giả lập n đơn với 30 món khác nhau."""
    return [[f"TCH{k + 1:04d}", f"Món {(k * 7) % 30}", 1 + k % 4] for k in range(n)]


def report_slow(orders, top):
    """Có sẵn. Bản cũ đang chạy, KHÔNG sửa. Trả về bộ (tổng số ly, số món khác nhau, món bán nhiều ly nhất
    (bằng nhau lấy món xuất hiện trước trong sổ; sổ rỗng là None), số ly của món đó, list mã của top đơn gần nhất, mới nhất trước)."""
    drinks = []
    for order in orders:
        if order[1] not in drinks:
            drinks = drinks + [order[1]]
    best, best_cups = None, 0
    for drink in drinks:
        cups = 0
        for order in orders:
            if order[1] == drink:
                cups += order[2]
        if cups > best_cups:
            best, best_cups = drink, cups
    total = 0
    for order in orders:
        total += order[2]
    recent = []
    for order in orders:
        recent.insert(0, order[0])
    while len(recent) > top:
        recent.pop()
    return total, len(drinks), best, best_cups, recent


def _parse_int_strict(value):
    """Chuyển chuỗi hoặc số nguyên (không nhận bool/float) thành int; lỗi thì ném ValueError."""
    if isinstance(value, bool):
        raise ValueError
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        text = value.strip()
        if not text:
            raise ValueError
        return int(text)
    raise ValueError


def next_code(orders):
    """Sinh mã đơn tiếp theo theo dạng TCHxxxx từ cuối sổ đơn; sổ rỗng trả về TCH0001."""
    if not orders:
        return "TCH0001"

    last_code = orders[-1][0]
    if isinstance(last_code, str) and last_code.startswith("TCH") and last_code[3:].isdigit():
        return f"TCH{int(last_code[3:]) + 1:04d}"

    return f"TCH{len(orders) + 1:04d}"


def add_order(orders, drink_index, qty):
    """Thêm đơn mới [mã đơn, tên món, số ly] vào cuối orders; báo ValueError nếu sai món hoặc số ly."""
    try:
        parsed_drink = _parse_int_strict(drink_index)
    except ValueError:
        raise ValueError("Món phải là số từ 1 đến 5")

    if parsed_drink < 1 or parsed_drink > len(DRINKS):
        raise ValueError("Món phải là số từ 1 đến 5")

    try:
        parsed_qty = _parse_int_strict(qty)
    except ValueError:
        raise ValueError("Số ly phải là số nguyên từ 1 đến 20")

    if parsed_qty < 1 or parsed_qty > 20:
        raise ValueError("Số ly phải là số nguyên từ 1 đến 20")

    code = next_code(orders)
    new_order = [code, DRINKS[parsed_drink - 1], parsed_qty]
    orders.append(new_order)
    return new_order


def find_order(orders, code):
    """Tìm đơn theo mã (không phân biệt hoa thường), trả về đơn hoặc None; không sửa orders."""
    if not isinstance(code, str):
        return None
    target = code.strip().upper()
    if not target:
        return None
    for order in orders:
        if str(order[0]).strip().upper() == target:
            return order
    return None


def report_fast(orders, top=3):
    """Báo cáo nhanh không dùng dict, set, collections, pop(0) hoặc nối list bằng +; không sửa orders."""
    if not orders:
        return (0, 0, None, 0, [])

    total_cups = 0
    for order in orders:
        total_cups += order[2]

    drink_names = []
    drink_cups = []
    drink_first_pos = []

    for idx, order in enumerate(orders):
        name = order[1]
        cups = order[2]
        found_pos = -1
        for i in range(len(drink_names)):
            if drink_names[i] == name:
                found_pos = i
                break

        if found_pos >= 0:
            drink_cups[found_pos] += cups
        else:
            drink_names.append(name)
            drink_cups.append(cups)
            drink_first_pos.append(idx)

    unique_drinks = len(drink_names)

    best_drink = drink_names[0]
    best_cups = drink_cups[0]
    best_first_pos = drink_first_pos[0]

    for i in range(1, unique_drinks):
        if (
            drink_cups[i] > best_cups
            or (drink_cups[i] == best_cups and drink_first_pos[i] < best_first_pos)
        ):
            best_drink = drink_names[i]
            best_cups = drink_cups[i]
            best_first_pos = drink_first_pos[i]

    recent_codes = []
    if top > 0:
        start_idx = len(orders) - 1
        stop_idx = max(-1, len(orders) - 1 - top)
        for i in range(start_idx, stop_idx, -1):
            recent_codes.append(orders[i][0])

    return (total_cups, unique_drinks, best_drink, best_cups, recent_codes)


def benchmark(sizes, number=1):
    """Đo thời gian (ms) của report_slow và report_fast trên make_big_orders(n)."""
    results = []
    for n in sizes:
        sample = make_big_orders(n)
        t_slow = (timeit.timeit(lambda: report_slow(
            [row[:] for row in sample], top=3), number=number) / number) * 1000
        t_fast = (timeit.timeit(lambda: report_fast(
            sample, top=3), number=number) / number) * 1000
        results.append((n, t_slow, t_fast))
    return results

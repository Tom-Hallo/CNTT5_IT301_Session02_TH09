"""Chương trình menu dòng lệnh sổ đơn The Coffee House. Chạy: python main.py"""
from bao_cao_ca import DRINKS, make_orders, report_fast, add_order, find_order, benchmark

SIZES = (5000, 10000, 20000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== THE COFFEE HOUSE HỒ CON RÙA - SỔ ĐƠN =====")
    print("1. Ghi đơn mới")
    print("2. Báo cáo cuối ca")
    print("3. Tra cứu đơn")
    print("4. Đo so sánh bản cũ và bản mới")
    print("5. Thoát")


def add_menu(orders):
    """Chức năng 1: in thực đơn đánh số, hỏi số thứ tự món và số ly; in đơn mới hoặc "Lỗi: <thông báo>"."""
    for idx, drink_name in enumerate(DRINKS, start=1):
        print(f"{idx}. {drink_name}")

    raw_choice = input("Chọn món: ").strip()
    raw_qty = input("Số ly: ").strip()

    try:
        new_order = add_order(orders, raw_choice, raw_qty)
    except ValueError as err:
        print(f"Lỗi: {err}")
        return

    print(f"Đã ghi {new_order[0]}: {new_order[2]} ly {new_order[1]}.")


def report_menu(orders):
    """Chức năng 2: báo cáo bằng report_fast với top = 3."""
    if not orders:
        print("Ca này chưa có đơn nào.")
        return

    total_cups, unique_drinks, best_drink, best_cups, recent_codes = report_fast(
        orders, top=3)
    print(f"Tổng: {total_cups} ly, {unique_drinks} món.")
    print(f"Bán chạy nhất: {best_drink} ({best_cups} ly).")
    print(f"3 đơn gần nhất: {', '.join(recent_codes)}")


def search_menu(orders):
    """Chức năng 3: tra cứu đơn theo mã."""
    code = input("Nhập mã đơn: ").strip()
    found = find_order(orders, code)
    if found is None:
        print("Không tìm thấy đơn.")
    else:
        print(f"{found[0]}: {found[2]} ly {found[1]}.")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian bản cũ và bản mới với n = 5.000, 10.000, 20.000."""
    rows = benchmark(SIZES)
    print("n | bản cũ (ms) | bản mới (ms)")
    prev_old = None
    prev_new = None

    for n, old_ms, new_ms in rows:
        old_ratio = f" (x{old_ms / prev_old:.1f})" if prev_old and prev_old > 0 else ""
        new_ratio = f" (x{new_ms / prev_new:.1f})" if prev_new and prev_new > 0 else ""
        print(f"{n} | {old_ms:.1f}{old_ratio} | {new_ms:.1f}{new_ratio}")
        prev_old = old_ms
        prev_new = new_ms


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    orders = make_orders()

    while True:
        show_menu()
        raw_choice = input("Chọn chức năng (1-5): ").strip()
        try:
            choice = int(raw_choice)
        except ValueError:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
            continue

        match choice:
            case 1:
                add_menu(orders)
            case 2:
                report_menu(orders)
            case 3:
                search_menu(orders)
            case 4:
                benchmark_menu()
            case 5:
                print("Đã chốt ca. Hẹn gặp lại!")
                break
            case _:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()

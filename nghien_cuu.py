"""Nghiên cứu mở rộng: đo thời gian thực thi report_fast đáng tin cậy với 50.000 đơn."""
import statistics
import time
import timeit

from bao_cao_ca import make_big_orders, report_fast


def measure_perf_counter(orders, runs=20, top=3):
    """Đo runs lần riêng lẻ bằng time.perf_counter() và trả về danh sách thời gian (ms)."""
    durations_ms = []
    for _ in range(runs):
        start = time.perf_counter()
        report_fast(orders, top=top)
        elapsed_ms = (time.perf_counter() - start) * 1000
        durations_ms.append(elapsed_ms)
    return durations_ms


def measure_timeit_repeat(orders, repeat=5, number=10, top=3):
    """Đo bằng timeit.repeat(repeat=5, number=10); mỗi phần tử là trung bình 1 lần gọi (ms)."""
    raw_totals = timeit.repeat(
        lambda: report_fast(orders, top=top),
        repeat=repeat,
        number=number,
    )
    return [(total / number) * 1000 for total in raw_totals]


def main():
    orders = make_big_orders(50000)

    perf_ms = measure_perf_counter(orders, runs=20, top=3)
    min_ms = min(perf_ms)
    max_ms = max(perf_ms)
    median_ms = statistics.median(perf_ms)

    print("=== 20 lần đo riêng lẻ với time.perf_counter() (n = 50.000 đơn) ===")
    for idx, val in enumerate(perf_ms, start=1):
        print(f"Lần {idx:2d}: {val:.3f} ms")
    print(f"Nhỏ nhất (min): {min_ms:.3f} ms")
    print(f"Lớn nhất (max): {max_ms:.3f} ms")
    print(f"Trung vị (median): {median_ms:.3f} ms")

    repeat_ms = measure_timeit_repeat(orders, repeat=5, number=10, top=3)
    print("\n=== timeit.repeat(repeat=5, number=10) (n = 50.000 đơn) ===")
    for idx, avg_ms in enumerate(repeat_ms, start=1):
        print(f"Đợt {idx}: {avg_ms:.3f} ms / lần gọi")
    print(f"Nhỏ nhất các đợt: {min(repeat_ms):.3f} ms")
    print(f"Trung vị các đợt: {statistics.median(repeat_ms):.3f} ms")


if __name__ == "__main__":
    main()
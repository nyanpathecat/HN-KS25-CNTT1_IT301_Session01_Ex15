"""Đo thời gian chạy của mã AI (bản gốc), hàm đã sửa và giải pháp thứ hai.

Chạy: python do_thoi_gian.py          -> các kích thước nhỏ để xem tốc độ tăng
      python do_thoi_gian.py --big    -> thêm bộ 50.000 đơn của 25.000 khách
Dữ liệu sinh bằng random.seed cố định nên chạy lại cho cùng một bộ.
"""
import random
import sys
import time

from than_thiet import loyal_customers, loyal_customers_fast


def ai_original(buyers, min_orders):
    """Bản AI gốc, giữ nguyên để đo và đối chiếu."""
    result = []
    for b in buyers:
        if buyers.count(b) > min_orders and b not in result:
            result.append(b)
    return result


def make_data(n_orders, n_customers, seed=2026):
    """Sinh list mã khách theo thứ tự đặt, có lẫn chữ thường và khoảng trắng thừa."""
    rng = random.Random(seed)
    codes = [f"KH{i:05d}" for i in range(n_customers)]
    buyers = [rng.choice(codes) for _ in range(n_orders)]
    for i in range(0, n_orders, 7):
        if i % 3 == 0:
            buyers[i] = " " + buyers[i].lower() + " "
    return buyers


def do(name, fn, buyers, min_orders, repeat=1):
    best = None
    for _ in range(repeat):
        t0 = time.perf_counter()
        out = fn(list(buyers), min_orders)
        dt = time.perf_counter() - t0
        best = dt if best is None else min(best, dt)
    print(f"  {name:<22} {best:9.2f} s   (trả về {len(out)} mã)")
    return best


def main():
    print("Tốc độ tăng của hàm đếm bằng count() (mã AI gốc) và hàm đã sửa:")
    for n in (500, 1000, 2000, 4000):
        buyers = make_data(n, n // 2 if n // 2 > 0 else 1)
        print(f"  n = {n} đơn, {n // 2} khách, ngưỡng 3")
        do("mã AI gốc", ai_original, buyers, 3)
        do("đã sửa (count)", loyal_customers, buyers, 3)
        do("fast (sắp xếp)", loyal_customers_fast, buyers, 3)

    if "--big" in sys.argv:
        n_orders, n_customers, k = 50_000, 25_000, 3
        buyers = make_data(n_orders, n_customers)
        print(f"\nBộ lớn: {n_orders} đơn, {n_customers} khách, ngưỡng {k}")
        do("fast (sắp xếp)", loyal_customers_fast, buyers, k, repeat=3)
        do("đã sửa (count)", loyal_customers, buyers, k)
        do("mã AI gốc", ai_original, buyers, k)


if __name__ == "__main__":
    main()

"""Báo cáo khách hàng thân thiết của gian hàng Shopee.

loyal_customers       : bản đã sửa từ mã AI, vẫn đếm bằng list.count().
loyal_customers_fast  : giải pháp thứ hai (sắp xếp rồi đếm theo cụm), không dùng set/dict/collections.

Cả hai hàm không sửa list đầu vào: mọi phép xử lý chạy trên list sao chép.
"""


def _chuan_hoa(buyers):
    """Trả về list MỚI gồm mã khách đã chuẩn hóa: chữ hoa, bỏ khoảng trắng hai đầu."""
    return [b.strip().upper() for b in buyers]


def loyal_customers(buyers, min_orders):
    """Trả về list mã khách có từ min_orders đơn trở lên, xếp tăng dần theo mã."""
    # Chuẩn hóa trước để "kh03 " và "KH03" được tính là cùng một khách.
    codes = _chuan_hoa(buyers)
    result = []
    for b in codes:
        # ">=" chứ không phải ">": khách có đúng min_orders đơn vẫn được quà.
        if codes.count(b) >= min_orders and b not in result:
            result.append(b)
    # Xếp theo mã để bộ phận kho đóng quà đúng thứ tự.
    result.sort()
    return result


def loyal_customers_fast(buyers, min_orders):
    """Giải pháp thứ hai: cùng kết quả với loyal_customers nhưng nhanh hơn khi danh sách dài."""
    # Sắp xếp list đã chuẩn hóa: mỗi khách nằm thành một cụm liền nhau, tăng dần theo mã.
    codes = sorted(_chuan_hoa(buyers))
    result = []
    n = len(codes)
    i = 0
    while i < n:
        # Tìm hết cụm mã giống nhau bắt đầu từ i.
        j = i + 1
        while j < n and codes[j] == codes[i]:
            j += 1
        # Độ dài cụm chính là số đơn của khách đó.
        if j - i >= min_orders:
            result.append(codes[i])
        i = j
    # codes đã tăng dần nên result cũng đã tăng dần theo mã.
    return result


if __name__ == "__main__":
    # Đoạn chạy thử: chạy lại toàn bộ bộ dữ liệu thử trên cả hai hàm.
    CASES = [
        ("1. Ngưỡng: khách có đúng 2 đơn",
         ["KH01", "KH01", "KH02", "KH02", "KH02"], 2, ["KH01", "KH02"]),
        ("2. Biên: min_orders = 1",
         ["KH05", "KH06", "KH06"], 1, ["KH05", "KH06"]),
        ("3. Chuẩn hóa: viết thường, thừa khoảng trắng",
         ["KH07", " kh07 ", "KH08", "KH08"], 1, ["KH07", "KH08"]),
        ("4. Thứ tự: KH09 đặt trước KH02",
         ["KH09", "KH02", "KH09", "KH02"], 1, ["KH02", "KH09"]),
        ("5. Ví dụ nghiệp vụ trong đề",
         ["KH03", "KH01", "kh03 ", "KH02", " kh01", "KH03"], 2, ["KH01", "KH03"]),
        ("6. Không ai đủ ngưỡng", ["KH01", "KH02", "KH03"], 2, []),
        ("7. Danh sách rỗng", [], 2, []),
    ]

    ok = 0
    for name, buyers, min_orders, expected in CASES:
        goc = list(buyers)
        a = loyal_customers(buyers, min_orders)
        b = loyal_customers_fast(buyers, min_orders)
        khong_doi = buyers == goc
        dat = a == expected and b == expected and khong_doi
        ok += dat
        print(f"{'ĐẠT ' if dat else 'SAI '} | {name}")
        print(f"      dữ liệu   : {buyers}  (ngưỡng {min_orders})")
        print(f"      đúng      : {expected}")
        print(f"      hàm 1     : {a}")
        print(f"      hàm 2     : {b}")
        print(f"      list gốc không đổi: {khong_doi}")
    print(f"Tổng: {ok}/{len(CASES)} bộ dữ liệu đúng trên cả hai hàm")

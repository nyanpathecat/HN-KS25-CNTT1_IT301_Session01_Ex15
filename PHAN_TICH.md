# Phản biện mã do AI viết: báo cáo khách hàng thân thiết

**Kết luận ngắn:** không dùng mã AI như đã giao. Ba mục kiểm tra của AI đều đạt nhưng đều dùng dữ liệu "đẹp" (chữ hoa, không khoảng trắng, mã đã theo thứ tự, ngưỡng không rơi đúng biên), nên không chạm tới lỗi nào. Chạy với dữ liệu nghiệp vụ thật, hàm sai ở **4 điểm**: ngưỡng, chuẩn hóa mã, thứ tự kết quả, và độ phức tạp thật (O(n²) chứ không phải O(n)).

## 1. Các bộ dữ liệu thử

Dự đoán kết quả đúng trước, rồi chạy `ai_original` (bản AI gốc, giữ nguyên văn) và hai hàm trong `than_thiet.py` sau khi sửa.

| Bộ | Dữ liệu (buyers, min_orders) | Kết quả đúng | Kết quả của mã AI | Đúng / Sai | Sau khi sửa (hàm 1 / hàm 2) |
|---|---|---|---|---|---|
| 1 | `["KH01","KH01","KH02","KH02","KH02"], 2` — lộ **lỗi ngưỡng** | `["KH01","KH02"]` | `["KH02"]` — mất KH01 dù có đúng 2 đơn | **Sai** | `["KH01","KH02"]` / `["KH01","KH02"]` — Đạt |
| 2 | `["KH05","KH06","KH06"], 1` — biên `min_orders = 1` | `["KH05","KH06"]` | `["KH06"]` — khách 1 đơn bị loại oan | **Sai** | `["KH05","KH06"]` / `["KH05","KH06"]` — Đạt |
| 3 | `["KH07"," kh07 ","KH08","KH08"], 1` — lộ **lỗi chuẩn hóa** | `["KH07","KH08"]` (KH07 có 2 đơn) | `["KH08"]` — "KH07" và " kh07 " bị coi là hai khách khác nhau, mỗi bên 1 đơn | **Sai** | `["KH07","KH08"]` / `["KH07","KH08"]` — Đạt |
| 4 | `["KH09","KH02","KH09","KH02"], 1` — lộ **lỗi thứ tự** | `["KH02","KH09"]` | `["KH09","KH02"]` — xếp theo thứ tự đơn đầu tiên | **Sai** | `["KH02","KH09"]` / `["KH02","KH09"]` — Đạt |
| 5 | `["KH03","KH01","kh03 ","KH02"," kh01","KH03"], 2` — ví dụ của đề | `["KH01","KH03"]` (KH03: 3 đơn, KH01: 2 đơn) | `[]` — không mã thô nào có quá 2 lần, cộng thêm lỗi `>` | **Sai** | `["KH01","KH03"]` / `["KH01","KH03"]` — Đạt |
| 6 | `["KH01","KH02","KH03"], 2` — không ai đủ ngưỡng (dữ liệu sạch) | `[]` | `[]` | Đúng | `[]` / `[]` — Đạt |
| 7 | `[], 2` — danh sách rỗng (dữ liệu sạch) | `[]` | `[]` | Đúng | `[]` / `[]` — Đạt |
| 8 | 50.000 đơn của 25.000 khách, ngưỡng 3 (sinh bằng `random.seed(2026)`, 1/7 số đơn bị viết thường + thừa khoảng trắng) | 8.137 mã | 3.110 mã | **Sai** | 8.137 / 8.137 mã — Đạt |

Bộ 6 và 7 đúng ở cả mã AI: đó chính là lý do ba mục kiểm tra của AI đạt — lỗi chỉ lộ khi dữ liệu có biên, có mã bẩn, hoặc không theo thứ tự.

## 2. Các lỗi tìm được

| Lỗi | Bộ dữ liệu làm lộ lỗi | Dòng lệnh gây lỗi | Nguyên nhân |
|---|---|---|---|
| 1. Ngưỡng sai | 1, 2, 5, 8 | `if buyers.count(b) > min_orders` | Đề yêu cầu "từ min_orders đơn trở lên" nhưng mã dùng `>` nên khách có **đúng** `min_orders` đơn bị loại. Biên cần `>=`. |
| 2. Không chuẩn hóa mã | 3, 5, 8 | `buyers.count(b)` và `result.append(b)` | So sánh chuỗi y nguyên: `"kh03 "`, `" kh03"`, `"KH03"` là ba giá trị khác nhau, nên một khách bị chia thành nhiều "khách" và kết quả trả về cả mã chưa chuẩn hóa. |
| 3. Không sắp xếp kết quả | 4, 5, 8 | `return result` (không có `sort`) | `result` giữ thứ tự **đơn đầu tiên** của khách, không phải thứ tự mã; bộ phận kho đóng quà sai thứ tự. |
| 4. Phân tích độ phức tạp sai | 8 (đo thời gian) | `buyers.count(b)` nằm trong `for b in buyers` | `count()` quét lại toàn list cho mỗi đơn ⇒ O(n²) thời gian; `result` và list chuẩn hóa có thể lớn tới n ⇒ bộ nhớ phụ O(n), không phải O(1) như lời giải thích. |

### Chạy tay lỗi 1 — ngưỡng (`>` thay vì `>=`)

Dữ liệu bộ 1: `buyers = ["KH01","KH01","KH02","KH02","KH02"]`, `min_orders = 2`.

| Lần | b | `buyers.count(b)` | `count > 2`? | `b not in result`? | result |
|---|---|---|---|---|---|
| 1 | KH01 | 2 | Không (2 > 2 sai) → bỏ | — | `[]` |
| 2 | KH01 | 2 | Không → bỏ | — | `[]` |
| 3 | KH02 | 3 | Đúng | Đúng → append | `["KH02"]` |
| 4 | KH02 | 3 | Đúng | Không (đã có) → bỏ | `["KH02"]` |
| 5 | KH02 | 3 | Đúng | Không → bỏ | `["KH02"]` |

Kết quả `["KH02"]`, đúng phải là `["KH01","KH02"]`. Một đơn hàng quà bị mất cho KH01 — với gian hàng thật là mất uy tín với khách thân thiết.

### Chạy tay lỗi 2 — chuẩn hóa

Dữ liệu bộ 3: `buyers = ["KH07"," kh07 ","KH08","KH08"]`, `min_orders = 1`.

| Lần | b | `buyers.count(b)` (chuỗi y nguyên) | `count > 1`? | result |
|---|---|---|---|---|
| 1 | `"KH07"` | 1 | Không → bỏ | `[]` |
| 2 | `" kh07 "` | 1 | Không → bỏ | `[]` |
| 3 | `"KH08"` | 2 | Đúng → append | `["KH08"]` |
| 4 | `"KH08"` | 2 | Đúng nhưng đã có → bỏ | `["KH08"]` |

KH07 thực tế có **2 đơn** nhưng bị đếm thành 1 + 1 nên không bao giờ đủ ngưỡng: kết quả `["KH08"]`, đúng phải là `["KH07","KH08"]`. Ở bộ 5, toàn bộ khách đều bị chia nhỏ như vậy nên hàm trả về `[]` — sai hoàn toàn so với `["KH01","KH03"]`.

### Chạy tay lỗi 3 — thứ tự

Dữ liệu bộ 4: `buyers = ["KH09","KH02","KH09","KH02"]`, `min_orders = 1`.

| Lần | b | `count` | `count > 1`? | `b not in result`? | result |
|---|---|---|---|---|---|
| 1 | KH09 | 2 | Đúng | Đúng → append | `["KH09"]` |
| 2 | KH02 | 2 | Đúng | Đúng → append | `["KH09","KH02"]` |
| 3 | KH09 | 2 | Đúng | Không → bỏ | `["KH09","KH02"]` |
| 4 | KH02 | 2 | Đúng | Không → bỏ | `["KH09","KH02"]` |

Kết quả `["KH09","KH02"]`, đúng phải là `["KH02","KH09"]`: KH09 đặt trước nên được đóng gói trước, kho lấy quà sai người ở vị trí đó. Kèm theo, mã trả về còn có thể chưa chuẩn hóa (ví dụ `" kh07 "` nếu nó đủ số lần xuất hiện) — cùng một gốc lỗi với mục 2.

## 3. Độ phức tạp thật của mã AI

**Số lần so sánh của `count()`** với n đơn: `count()` được gọi **n lần** (mỗi lần một đơn), mỗi lần quét **toàn bộ** n phần tử của list ⇒ **n × n = n²** phép so sánh chuỗi. Với n = 50.000 là **2,5 × 10⁹** phép so sánh.

**Số lần so sánh của `in result`**: bằng tổng độ dài `result` tại mỗi vòng lặp.

- Trường hợp n đơn của n khách khác nhau (mỗi khách 1 đơn): không khách nào vượt ngưỡng, `result` luôn rỗng ⇒ **0 phép so sánh** (nhưng `count()` vẫn đốt đủ n² = 2,5 × 10⁹ với n = 50.000).
- Trường hợp xấu nhất (mọi khách đều đủ điều kiện): 0 + 1 + 2 + … + (n−1) = **n(n−1)/2 ≈ 0,5 n²**.

| Trường hợp | `count()` | `in result` | Tổng |
|---|---|---|---|
| n đơn, n khách khác nhau | n² | 0 | n² |
| Xấu nhất (mọi khách đủ ngưỡng) | n² | n(n−1)/2 | ≈ 1,5 n² |

**Big-O thời gian: O(n²)** (không phải O(n)). **Bộ nhớ phụ: O(n)** — `result` tới n mã khách, cộng list chuẩn hóa n phần tử trong bản đã sửa; không phải O(1).

Kiểm chứng bằng đo (cùng một bộ sinh dữ liệu, gấp đôi n thì thời gian gấp ~5 lần — dấu hiệu bậc hai, không phải tuyến tính):

| n đơn | Mã AI gốc | Hàm đã sửa (count) | Giải pháp thứ hai |
|---|---|---|---|
| 500 | 0,00 s | 0,01 s | 0,00 s |
| 1.000 | 0,02 s | 0,02 s | 0,00 s |
| 2.000 | 0,07 s | 0,07 s | 0,00 s |
| 4.000 | 0,37 s | 0,38 s | 0,00 s |
| **50.000 (25.000 khách, ngưỡng 3)** | **73,07 s** | **77,95 s** | **0,04 s** |

**Thời gian đo với 50.000 đơn: 73,07 s** cho mã AI gốc (và 77,95 s cho bản sửa vẫn dùng `count()`), so với **0,04 s** của giải pháp thứ hai — nhanh hơn khoảng **2.000 lần**. Môi trường đo: Python 3.15.2, Windows, CPU AMD Ryzen 5 7235HS, chạy `python do_thoi_gian.py --big`.

## 4. Nhật ký giữ – sửa – loại bỏ

| Phần trong mã của AI | Quyết định (giữ / sửa / loại bỏ) | Lý do |
|---|---|---|
| Vòng lặp `for b in buyers` | **Giữ**, đổi thành duyệt list đã chuẩn hóa | Cấu trúc "mỗi đơn một lần" đúng ý tưởng đếm; chỉ cần duyệt trên dữ liệu đã chuẩn hóa để `count()` đếm đúng khách. |
| `buyers.count(b) > min_orders` | **Sửa** thành `codes.count(b) >= min_orders` | `>=` mới đúng câu "từ min_orders đơn trở lên"; phải đếm trên `codes` (mã đã `strip().upper()`) chứ không trên chuỗi thô. |
| `b not in result` và `append` | **Giữ** | Cơ chế chống trùng là đúng và cần thiết (một khách có nhiều đơn). Chỉ khác là `b` bây giờ đã chuẩn hóa nên mọi biến thể của cùng một khách gộp về một mã. |
| Giá trị trả về `result` | **Sửa**: thêm `result.sort()` | Đề yêu cầu "xếp tăng dần theo mã" để kho đóng quà đúng thứ tự; thứ tự đơn đặt không phải thứ tự mã. |
| Lời giải thích "O(n), bộ nhớ phụ O(1)" | **Loại bỏ** | Sai: `count()` quét lại cả list trong vòng lặp ⇒ O(n²) thời gian; `result` có thể chứa tới n mã ⇒ O(n) bộ nhớ phụ. Đo thực tế 73 s cho 50.000 đơn xác nhận điều này. |
| Docstring và tên hàm | **Giữ** | Mô tả đúng hợp đồng của hàm sau khi sửa; không cần đổi. |

Không giữ lại gì khác của AI: không có xử lý `None`/ô trống, không kiểm tra `min_orders` âm — nhưng đề không yêu cầu nên không thêm vào.

## 5. Giải pháp thứ hai

**Ý tưởng:** sắp xếp bản sao đã chuẩn hóa của list đơn. Khi đã sắp xếp, mọi đơn của cùng một khách nằm **liền nhau thành một cụm**, nên chỉ cần một lượt quét: đếm độ dài từng cụm, cụm nào dài ≥ `min_orders` thì lấy mã đại diện. Vì list đã sắp xếp nên kết quả tự động tăng dần theo mã. Không cần `set`/`dict`/`collections` — chỉ dùng `sort` và hai chỉ số.

**Mã giả:**

```
codes  ← [b.strip().upper() for b in buyers]     # bản sao, không sửa list gốc
sort(codes)                                       # cùng khách ⇒ các đơn liền nhau
result ← []; i ← 0
while i < len(codes):
    j ← i + 1
    while j < len(codes) and codes[j] == codes[i]:  # mở rộng cụm
        j ← j + 1
    if j - i >= min_orders:                        # độ dài cụm = số đơn
        append(result, codes[i])
    i ← j
return result
```

| Tiêu chí | Mã AI đã sửa | Giải pháp thứ hai |
|---|---|---|
| Thời gian (Big-O) | O(n²) — `count()` gọi n lần, mỗi lần O(n), cộng `in result` tới 0,5n² | O(n log n) — sắp xếp chi phối, phần quét cụm là O(n) |
| Bộ nhớ phụ (Big-O) | O(n) — list chuẩn hóa + `result` | O(n) — list đã sắp xếp + `result` |
| Thời gian đo với 50.000 đơn | 77,95 s | **0,04 s** (~2.000× nhanh hơn) |
| Dễ đọc | Dễ đọc hơn: 6 dòng, ai đọc cũng hiểu ngay ý "đếm số đơn" | Trung bình: cần hiểu kỹ thuật "đếm theo cụm liền nhau" và hai chỉ số i, j |
| Phù hợp với 100 đơn | Rất phù hợp (cỡ vài ms, không đáng bận tâm) | Phù hợp (cũng cỡ ms) |
| Phù hợp với 50.000 đơn | **Không dùng được**: gần 80 giây mỗi lần chạy báo cáo quý | **Phù hợp**: vài phần trăm giây, chạy lại nhiều lần cũng được |

**Giải pháp chọn cho báo cáo quý: `loyal_customers_fast`.** Gian hàng có 50.000 đơn/quý nên bản O(n²) mất gần 80 giây và tốn 2,5 tỉ phép so sánh — không chấp nhận được cho một báo cáo chạy định kỳ, và sẽ sập nếu số đơn tăng. Bản sắp xếp cho cùng kết quả (đã đối chiếu trùng khớp trên 8.137 mã ở bộ 50.000 đơn và trên các bộ nhỏ) trong 0,04 s, bộ nhớ phụ cùng bậc O(n). `loyal_customers` (bản sửa, vẫn dùng `count()`) được giữ lại làm **bản đối chiếu** trong `than_thiet.py` và trong bộ kiểm tra: hai hàm độc lập cùng ra một kết quả là một lớp kiểm chứng chéo, đúng tinh thần "người duyệt tự chạy thử và chịu trách nhiệm".

## 6. Kiểm chứng sau khi sửa

- `python than_thiet.py`: **7/7** bộ dữ liệu đúng trên **cả hai** hàm, và list đầu vào không bị sửa ở cả 7 bộ.
- Đối chiếu ở quy mô lớn: với 20.000 đơn/10.000 khách, hai hàm trả về list **giống hệt nhau**, đã tăng dần theo mã, không còn mã lẻ (chưa chuẩn hóa).
- `python kiem_tra.py`: vẫn **3/3 mục đạt** — ba kiểm tra của AI vẫn qua, tức là bản sửa không phá các trường hợp cũ.

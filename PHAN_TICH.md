# Phân tích và thiết kế: sổ đơn và báo cáo cuối ca The Coffee House

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Ghi đơn mới** (`add_menu`, `next_code`, `add_order`) | `orders`: `list[list]` (`[mã, món, số_ly]`)<br>Món: số nguyên `1..5`<br>Số ly: số nguyên `1..20` | Sinh mã `TCHxxxx` tiếp theo (`next_code`), nối đơn vào cuối `orders` và in `Đã ghi <mã>: <số_ly> ly <món>.` | - Món ngoài `1..5` hoặc không phải số: `Lỗi: Món phải là số từ 1 đến 5`<br>- Số ly ngoài `1..20` hoặc không phải số: `Lỗi: Số ly phải là số nguyên từ 1 đến 20`<br>- Sổ giữ nguyên khi có lỗi. |
| **2. Báo cáo cuối ca** (`report_menu`, `report_fast`) | `orders`: `list[list]`<br>`top`: `int` (mặc định `3`) | Trả về `(tổng_ly, số_món, món_nhất, ly_món_nhất, ds_mã_top)` và in:<br>`Tổng: <a> ly, <b> món.`<br>`Bán chạy nhất: <món> (<k> ly).`<br>`3 đơn gần nhất: <mã>, ...` | - Sổ rỗng: `report_fast([], top)` trả `(0, 0, None, 0, [])`; menu in `Ca này chưa có đơn nào.`<br>- `top = 0` hoặc `top > len(orders)`: xử lý biên an toàn, không lỗi.<br>- Bằng số ly: lấy món xuất hiện trước trong sổ. |
| **3. Tra cứu đơn** (`search_menu`, `find_order`) | `orders`: `list[list]`<br>`code`: `str` | Tìm khớp không phân biệt hoa/thường và in `<mã>: <số_ly> ly <món>.` | - Không tìm thấy hoặc mã rỗng: `find_order` trả `None`, menu in `Không tìm thấy đơn.`<br>- Không làm đổi `orders`. |
| **4. Đo so sánh bản cũ và bản mới** (`benchmark_menu`, `benchmark`) | `sizes`: `(5000, 10000, 20000)`<br>`number`: `int` (mặc định `1`) | Chạy `report_slow` và `report_fast` trên bản sao `make_big_orders(n)`, in bảng `n \| bản cũ (ms) \| bản mới (ms)`. | - Đo trên sổ giả lập riêng nên không làm đổi sổ đơn đang làm việc; 200.000 đơn chạy nhanh ở `report_fast`. |
| **5. Thoát** (`main` - nhánh `5`) | Phím `5` | In `Đã chốt ca. Hẹn gặp lại!` và thoát vòng lặp. | - Nhập sai lựa chọn 1–5 hoặc nhập chữ: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo `orders = make_orders()` trước vòng lặp `while True` trong `main()`.
2. Gọi `show_menu()` và đọc lựa chọn từ `input()`. Nếu lỗi ép kiểu hoặc giá trị không thuộc `1..5`, in `"Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."` và hỏi lại.
3. **Nhánh `1` (`add_menu`):** In danh sách `DRINKS` đánh số `1..5`, nhận lựa chọn món và số ly, gọi `add_order(orders, choice, qty)` (dùng `next_code(orders)` để sinh mã). Bắt `ValueError` để in `Lỗi: <thông báo>`.
4. **Nhánh `2` (`report_menu`):** Nếu `orders` rỗng thì in `"Ca này chưa có đơn nào."`; ngược lại gọi `report_fast(orders, top=3)` và in 3 dòng báo cáo.
5. **Nhánh `3` (`search_menu`):** Đọc mã đơn, gọi `find_order(orders, code)`, in thông tin đơn nếu tìm thấy hoặc `"Không tìm thấy đơn."` nếu không có.
6. **Nhánh `4` (`benchmark_menu`):** Gọi `benchmark(SIZES)` và in bảng so sánh thời gian tính theo `ms`.
7. **Nhánh `5`:** In `"Đã chốt ca. Hẹn gặp lại!"` và dừng vòng lặp.

## 3. Phân tích `report_slow` và thiết kế `report_fast`

### Bảng các đoạn của `report_slow` (`n` là số đơn, `d` là số món khác nhau)

| Đoạn trong `report_slow` | Việc làm | Thao tác list | Số bước ước lượng theo `n`, `d` | Big-O |
|---|---|---|---|---|
| **1. Lọc danh sách món** | Duyệt từng đơn, nếu tên món chưa có trong `drinks` thì nối thêm | `not in drinks`, `drinks + [order[1]]` (cấp phát list mới mỗi lần nối) | Tối đa `n * d` phép so sánh + `O(d^2)` copy khi nối list | $O(n \cdot d + d^2)$ |
| **2. Tính tổng ly từng món & tìm món bán chạy nhất** | Với mỗi món trong `drinks`, duyệt lại toàn bộ `orders` để cộng ly | Vòng lặp lồng nhau duyệt `orders` theo từng món | `d * n` bước so sánh và cộng dồn | $O(n \cdot d)$ |
| **3. Tính tổng số ly toàn sổ** | Duyệt toàn bộ `orders` cộng `order[2]` | Duyệt tuyến tính `for order in orders` | `n` bước cộng | $O(n)$ |
| **4. Lấy `top` đơn gần nhất** | Duyệt hết `orders`, chèn đầu vào `recent`, rồi `pop()` cuối cho đến khi còn `top` phần tử | `recent.insert(0, order[0])`, `recent.pop()` | `n` lần chèn đầu (mỗi lần dịch phần tử tốn `O(k)`), `(n - top)` lần `pop()` | $O(n \cdot \min(n, \text{top}))$ |

**Đoạn làm bản cũ chậm nhất khi `n` lớn:** Khi `n` lớn và số món `d` cũng tăng (ví dụ `make_big_orders(n)` có `d = 30`, hoặc trường hợp xấu nhất `d` tăng theo `n`), **đoạn 2** (vòng lặp lồng `d` lần qua `n` đơn) và **đoạn 1** (kiểm tra `not in drinks` và nối list `drinks + [...]` tạo list mới liên tục) chiếm chi phối lớn nhất vì số phép toán tăng theo tích $n \cdot d$.

### Thiết kế `report_fast`

* **Không dùng cấm kỵ:** Không gọi `report_slow`, không dùng `dict`, `set`, `collections`, `insert(0)`, `pop(0)`, hay nối list bằng `+` trong vòng lặp; không sửa `orders`.
* **Thay thế từng đoạn:**
  * Tính `total_cups` ngay trong một vòng duyệt `O(n)`.
  * Gom món, cộng số ly và lưu chỉ số lần xuất hiện đầu tiên (`drink_first_pos`) bằng các list song song + `.append()` và cập nhật tại chỗ (`drink_cups[pos] += cups`), sau đó tìm món bán chạy nhất trong một lượt qua `unique_drinks` món (ưu tiên chỉ số xuất hiện đầu nhỏ hơn khi bằng số ly).
  * Lấy `top` mã đơn gần nhất bằng vòng lặp ngược từ cuối `orders` (`range(len(orders) - 1, ..., -1)`) và `.append()` vào `recent_codes`, tránh hoàn toàn `insert(0)` và `pop()`.

## 4. So sánh hai bản và số đo thực nghiệm

| Tiêu chí | `report_slow` (Bản cũ) | `report_fast` (Bản mới) |
|---|---|---|
| **Tốc độ (Big-O)** | $O(n \cdot d + d^2 + n \cdot \min(n, \text{top}))$ | $O(n \cdot d)$ với `d` món; tuyến tính $O(n)$ khi `d` cố định nhỏ |
| **Bộ nhớ phụ** | $O(d + \text{top})$, tạo nhiều list tạm qua `drinks + [...]` | $O(d + \text{top})$, dùng list song song và `.append()` |
| **Độ dễ đọc** | Ngắn gọn nhưng chia nhiều vòng lặp rời rạc | Rõ từng bước: tổng ly, gom món, chọn món nhất, lấy top đơn gần nhất |
| **Dễ bảo trì** | Dễ đọc nhanh nhưng dễ phát sinh bottleneck khi mở rộng | Tách bạch từng phần tính toán, dễ kiểm soát ràng buộc |
| **Phù hợp lô 200.000 đơn** | Không phù hợp (chậm rõ rệt khi `n` lớn) | Phù hợp (hoàn thành dưới 2 giây và giữ nguyên sổ gốc) |

**Phiên bản Python, máy đo:**
* **Phiên bản Python:** `[Điền kết quả python --version]`
* **Máy đo:** `[Điền cấu hình máy đo]`

| n | bản cũ (ms) | bản mới (ms) |
|---|---|---|
| 5.000 | `[Điền số đo]` | `[Điền số đo]` |
| 10.000 | `[Điền số đo]` | `[Điền số đo]` |
| 20.000 | `[Điền số đo]` | `[Điền số đo]` |

**Lựa chọn và lý do:** Sử dụng `report_fast` cho báo cáo cuối ca và xử lý sổ lớn vì loại bỏ thao tác chèn đầu `insert(0)` và nối list `+` gây cấp phát lại bộ nhớ, cho kết quả giống hệt `report_slow` (kể cả quy tắc phá hòa theo thứ tự xuất hiện trước) nhưng tốc độ nhanh hơn nhiều khi số lượng đơn tăng cao.

## 5. Nghiên cứu mở rộng: Đo thời gian đáng tin cậy trong Python

### Các khái niệm và cách đo
* **`time.perf_counter()`:** Đồng hồ hiệu năng cao có độ phân giải nhỏ nhất khả dụng trên hệ điều hành (bao gồm thời gian ngủ/nhường CPU của tiến trình), phù hợp đo khoảng thời gian ngắn của một đoạn mã. Tuy nhiên, một lần đo đơn lẻ dễ bị nhiễu bởi tác vụ nền của hệ điều hành hoặc trạng thái cache/GC.
* **`timeit.repeat(stmt, repeat=5, number=10)`:** Chạy lặp `repeat` đợt, mỗi đợt thực thi hàm `number` lần liên tiếp để giảm sai số đồng hồ và làm mượt biến động ngắn hạn, trả về tổng thời gian của từng đợt (chia cho `number` để ra thời gian trung bình mỗi lần gọi).
* **Vì sao lấy giá trị nhỏ nhất (min) hoặc trung vị (median) thay vì 1 lần đo:**
  * Một lần đo duy nhất có thể gặp trễ đột biến (context switch của OS, thu gom rác, cold cache) làm số đo vọt lên bất thường.
  * **Giá trị nhỏ nhất (`min`)** phản ánh thời gian gần với thực thi thuần túy nhất khi ít bị nhiễu bên ngoài nhất (thường dùng khi so sánh tốc độ thuật toán/tối ưu).
  * **Trung vị (`median`)** đại diện tốt cho hiệu năng điển hình qua nhiều lần chạy vì không bị kéo lệch bởi vài lần nhiễu cao bất thường (outlier) như giá trị trung bình.

### Kết quả đo thực nghiệm (`nghien_cuu.py` trên 50.000 đơn)
* `time.perf_counter()` (20 lần riêng lẻ): `min = [Điền ms] ms`, `max = [Điền ms] ms`, `median = [Điền ms] ms`.
* `timeit.repeat(repeat=5, number=10)`: các đợt `[Điền các giá trị ms]`, `min = [Điền ms] ms`, `median = [Điền ms] ms`.

### Vì sao các lần đo chênh nhau?
1. **Lập lịch tiến trình của hệ điều hành:** CPU phải chia sẻ thời gian cho nhiều tiến trình nền; một số lần đo bị ngắt nhịp hoặc nhường CPU lâu hơn.
2. **Trạng thái bộ nhớ đệm (CPU cache) và cấp phát bộ nhớ:** Lần đầu hoặc một số lượt có thể gặp cache miss hoặc kích hoạt cơ chế quản lý bộ nhớ / garbage collection của Python.
3. **Độ phân giải đồng hồ và độ dài phép đo:** Với hàm chạy nhanh cỡ vài mili-giây, độ chênh nhỏ ở mức micro-giây/mili-giây cũng tạo ra tỷ lệ chênh lệch giữa `min` và `max` khi đo từng lần riêng lẻ.

### Nguồn tham khảo
* Tài liệu chuẩn Python `time` — `time.perf_counter()` (`https://docs.python.org/3/library/time.html#time.perf_counter`)
* Tài liệu chuẩn Python `timeit` — `timeit.repeat()` (`https://docs.python.org/3/library/timeit.html#timeit.repeat`)
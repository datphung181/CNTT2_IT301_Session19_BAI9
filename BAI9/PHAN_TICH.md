# Phân tích và thiết kế: bộ sắp xếp kết quả tìm chuyến

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `merge_sort_by` | `items`: `list` (hoặc sequence bất kỳ); `key`: hàm `Callable[[T], Comparable]` | `list` mới gồm các phần tử của `items` xếp tăng theo `key(phần tử)`, giữ nguyên thứ tự gốc nếu `key` bằng nhau. | - **Bẫy 2 (bằng nhau):** giữ thứ tự xuất hiện ban đầu.<br>- **Bẫy 3 (không sửa gốc):** `items` giữ nguyên, trả về `list` mới.<br>- **Bẫy 4 (rỗng / 1 phần tử):** `[]` trả về `[]`; `[x]` trả về `[x]` (list mới).<br>- **Bẫy 5 (20.000 phần tử):** chạy trong $O(n \log n)$, dưới 2 giây. |
| `sort_trips` | `trips`: `list[tuple[str, str, int, float]]`; `criterion`: `str` | `list` mới gồm các tuple chuyến đã sắp xếp theo tiêu chí (`giá tăng`, `giờ sớm` tăng dần; `đánh giá cao` giảm dần). | - **Bẫy 1 (tiêu chí khác kiểu / sai):** `"  Giờ Sớm "` vẫn xếp theo `giờ sớm`; `" Rẻ "` trả về `"Tiêu chí không hợp lệ: rẻ"`.<br>- **Bẫy 2 (bằng nhau):** giữ thứ tự mở bán (kể cả chiều giảm của `đánh giá cao`).<br>- **Bẫy 3:** `trips` không bị thay đổi.<br>- **Bẫy 4:** `[]` trả về `[]`; `[t]` trả về `[t]`.<br>- **Bẫy 5:** 20.000 chuyến xong trong < 2s. |
| `summary` | `trips`: `list[tuple[str, str, int, float]]`; `criterion`: `str` | Chuỗi `"<tiêu chí đã chuẩn hóa>: <mã1>, <mã2>, ..."` | - **Bẫy 1:** `"  GIÁ TĂNG "` in `"giá tăng: ..."`; `"mới nhất"` trả về `"Tiêu chí không hợp lệ: mới nhất"`.<br>- **Bẫy 2 & 3:** thứ tự mã chuyến đúng ổn định, `trips` giữ nguyên.<br>- **Bẫy 4:** `[]` trả về `"Không có chuyến"` (nếu tiêu chí hợp lệ); 1 chuyến trả về `"<tiêu chí>: <mã>"`. |

## 2. Giải thuật merge_sort_by và lưu đồ

### Các bước giải thuật `merge_sort_by(items, key)`
- **B1 (Điều kiện dừng):** Nếu `len(items) <= 1`, trả về `list(items)` (tạo list mới, không sửa `items`).
- **B2 (Chia):** Tính chỉ số giữa `mid = len(items) // 2`. Chia `items` thành hai nửa `items[:mid]` và `items[mid:]`.
- **B3 (Trị - đệ quy):** Gọi đệ quy `left = merge_sort_by(items[:mid], key)` và `right = merge_sort_by(items[mid:], key)`.
- **B4 (Trộn - `_merge(left, right, key)`):**
  - Khởi tạo `result = []`, `i = 0`, `j = 0`.
  - Khi `i < len(left)` và `j < len(right)`:
    - Nếu `key(left[i]) <= key(right[j])`: thêm `left[i]` vào `result`, tăng `i += 1`.
    - Ngược lại: thêm `right[j]` vào `result`, tăng `j += 1`.
  - Nối phần còn dư của `left[i:]` hoặc `right[j:]` vào `result`.
- **B5:** Trả về `result`.

**Dòng bảo đảm tính ổn định:** Trong hàm `_merge`, điều kiện so sánh `if key(left[i]) <= key(right[j]):` (dùng dấu `<=` thay vì `<`). Khi hai phần tử có khóa bằng nhau, phần tử thuộc nửa trái `left` (vốn xuất hiện trước trong danh sách gốc) luôn được chọn đưa vào `result` trước.

### Lưu đồ

```mermaid
flowchart TD
    A["Bắt đầu merge_sort_by(items, key)"] --> B{"len(items) <= 1?"}
    B -- Đúng --> C["Trả về list(items)"]
    B -- Sai --> D["mid = len(items) // 2"]
    D --> E["left = merge_sort_by(items[:mid], key)"]
    E --> F["right = merge_sort_by(items[mid:], key)"]
    F --> G["Trộn left và right bằng _merge (dùng <= để ổn định)"]
    G --> H["Trả về result"]
```

## 3. Chiều giảm mà vẫn ổn định

Để xếp `đánh giá cao` theo thứ tự điểm **giảm dần** mà vẫn giữ thứ tự mở bán cho các chuyến bằng điểm:
- **Cách 1 (Đổi dấu khóa - đang dùng):** Truyền hàm khóa `lambda t: -t[3]` vào `merge_sort_by`. Vì `merge_sort_by` xếp tăng theo `-điểm` (tức là giảm theo `điểm`) và dùng `<=` khi trộn, các chuyến có `-điểm` bằng nhau vẫn giữ nguyên thứ tự xuất hiện ban đầu.
- **Cách 2 (Xếp tăng rồi đảo ngược):** Xếp tăng theo `t[3]` rồi đảo ngược list kết quả. Cách này **phá vỡ tính ổn định** vì khi đảo ngược toàn bộ list, thứ tự tương đối của các phần tử bằng nhau cũng bị đảo ngược theo.

**Chạy tay trên 3 chuyến cùng 4.6 điểm** (thứ tự mở bán: `FT105`, `FT103`, `FT110`):
- **Đổi dấu khóa (`-t[3]`):** Khóa lần lượt là `-4.6, -4.6, -4.6`. Vì bằng nhau và `_merge` dùng `<=`, thứ tự giữ nguyên: `FT105, FT103, FT110` (đúng).
- **Xếp tăng rồi đảo ngược:** Xếp tăng cho ra `FT105, FT103, FT110`; sau khi đảo ngược thành `FT110, FT103, FT105` (sai thứ tự mở bán).

## 4. Cây chia và các lần trộn (giá tăng)

Danh sách gốc (6 chuyến, khóa là `giá`):
`[FT105(290), FT101(250), FT108(290), FT103(250), FT102(310), FT110(275)]`

**Quá trình chia (Divide):**
- `[FT105(290), FT101(250), FT108(290), FT103(250), FT102(310), FT110(275)]`
  - Trái: `[FT105(290), FT101(250), FT108(290)]`
    - `[FT105(290)]`
    - `[FT101(250), FT108(290)]` → `[FT101(250)]` và `[FT108(290)]`
  - Phải: `[FT103(250), FT102(310), FT110(275)]`
    - `[FT103(250)]`
    - `[FT102(310), FT110(275)]` → `[FT102(310)]` và `[FT110(275)]`

**Quá trình trộn (Merge):**
1. Trộn `[FT101(250)]` và `[FT108(290)]` → `[FT101(250), FT108(290)]`
2. Trộn `[FT105(290)]` và `[FT101(250), FT108(290)]`:
   - `250 < 290` → chọn `FT101`
   - `290 <= 290` (bằng nhau, chọn bên trái) → chọn `FT105`, rồi `FT108`
   - Kết quả nhánh trái: `[FT101(250), FT105(290), FT108(290)]`
3. Trộn `[FT102(310)]` và `[FT110(275)]` → `[FT110(275), FT102(310)]`
4. Trộn `[FT103(250)]` và `[FT110(275), FT102(310)]` → `[FT103(250), FT110(275), FT102(310)]`
5. Trộn hai nửa cuối: `[FT101(250), FT105(290), FT108(290)]` và `[FT103(250), FT110(275), FT102(310)]`:
   - `250 <= 250` → chọn `FT101`
   - `250 < 290` → chọn `FT103`
   - `275 < 290` → chọn `FT110`
   - `290 < 310` → chọn `FT105`
   - `290 < 310` → chọn `FT108`
   - Còn lại `FT102`
   - Kết quả cuối: `[FT101, FT103, FT110, FT105, FT108, FT102]`

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `summary(TRIPS, "  GIÁ TĂNG ")` (Bẫy 1) | `"giá tăng: FT101, FT103, FT110, FT105, FT108, FT102"` | `"giá tăng: FT101, FT103, FT110, FT105, FT108, FT102"` |
| `sort_trips(TRIPS, " Rẻ ")` (Bẫy 1) | `"Tiêu chí không hợp lệ: rẻ"` | `"Tiêu chí không hợp lệ: rẻ"` |
| `summary(TRIPS, "đánh giá cao")` (Bẫy 2) | `"đánh giá cao: FT108, FT101, FT102, FT105, FT103, FT110"` | `"đánh giá cao: FT108, FT101, FT102, FT105, FT103, FT110"` |
| `sort_trips(TRIPS, "giá tăng")` kiểm tra `TRIPS` (Bẫy 3) | `TRIPS` giữ nguyên thứ tự gốc; kết quả là list mới | `TRIPS` giữ nguyên; `ranked is not TRIPS` |
| `summary([], "giờ sớm")` (Bẫy 4) | `"Không có chuyến"` | `"Không có chuyến"` |
| `sort_trips([TRIPS[0]], "đánh giá cao")` (Bẫy 4) | `[("FT105", "13:00", 290, 4.6)]` | `[("FT105", "13:00", 290, 4.6)]` |
| `sort_trips(20000_chuyen, "giá tăng")` (Bẫy 5) | Đúng thứ tự tăng theo giá, thời gian < 2s | Đạt (toàn bộ 5 test `pytest -q` xong trong 0.15s) |

## 6. Độ phức tạp

- **Thời gian:** $O(n \log n)$ trong mọi trường hợp (tốt nhất, trung bình, xấu nhất), vì mảng luôn được chia đôi qua $\lceil \log_2 n \rceil$ tầng và mỗi tầng trộn tốn $O(n)$.
- **Bộ nhớ phụ:** $O(n)$ cho các mảng tạm khi chia và trộn (`left`, `right`, `result`) cùng $O(\log n)$ cho ngăn xếp đệ quy, tổng cộng $O(n)$.
- **Ước lượng với $n = 20.000$:**
  - **Merge sort:** Khoảng $n \log_2 n \approx 20.000 \times 14,29 \approx 285.800$ phép so sánh.
  - **Insertion sort (trường hợp xấu nhất):** Khoảng $\frac{n(n - 1)}{2} \approx 200.000.000$ phép so sánh — nhiều hơn Merge sort khoảng **700 lần**, giải thích vì sao Insertion sort gây treo màn hình khi dữ liệu lớn.

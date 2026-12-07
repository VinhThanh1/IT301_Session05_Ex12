# Phân tích và thiết kế: dọn danh sách đơn tại chỗ

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `remove_cancelled(orders)` | `orders`: list các tuple `(mã: str, trạng thái: str)` | Số đơn đã hủy; list được sửa tại chỗ, giữ thứ tự đơn còn lại | Không có đơn hủy: trả `0`, list không đổi. Tất cả bị hủy: trả số phần tử ban đầu, list rỗng. Đơn hủy liền nhau vẫn bị xóa đủ. |
| `keep_last(orders, k)` | `orders`: list; `k`: số nguyên | Số đơn bị bỏ; list còn đúng `k` phần tử cuối theo thứ tự | `k >= len(orders)`: trả `0`, list không đổi. `k <= 0`: trả độ dài ban đầu, list rỗng. List rỗng: trả `0`. |
| `cleanup_message(orders, k)` | `orders`: list đơn; `k`: số nguyên | Chuỗi thông báo theo số đơn hủy, số đơn cũ bị bỏ và số đơn còn lại | Áp dụng đúng các trường hợp biên của hai hàm trên; luôn sửa chính list đầu vào. |

## 2. Bản cũ: vì sao bỏ sót, số tham chiếu phải dịch

Giả sử bản cũ dùng `for order in orders:` rồi gọi `orders.remove(order)` khi gặp đơn hủy.

Với dữ liệu `GF1, GF2(hủy), GF3(hủy), GF4, GF5, GF6(hủy), GF7`:

1. Duyệt đến `GF2` ở chỉ số 1 và xóa nó. Các phần tử phía sau dịch trái; `GF3` chuyển từ chỉ số 2 sang 1.
2. Iterator của vòng `for` vẫn tăng sang chỉ số 2, nên gặp `GF4`. Vì vậy `GF3` bị bỏ qua.
3. Đến `GF6`, xóa nó. `GF7` dịch trái một vị trí; iterator đã ở cuối nên kết thúc.

Kết quả bản cũ chỉ xóa `GF2` và `GF6`, bỏ sót `GF3`. Với chính lần chạy này, lần xóa `GF2` làm dịch 5 tham chiếu (`GF3` đến `GF7`); lần xóa `GF6` làm dịch 1 tham chiếu (`GF7`): tổng cộng **6 lượt dịch tham chiếu**. Mỗi lần `remove` còn phải tìm phần tử cần xóa, nên nhiều lần xóa có thể khiến thời gian tăng lên bậc hai.

## 3. Cách dọn một lượt; chạy tay ví dụ

Dùng hai chỉ số:

- `read_index`: vị trí đang đọc, tăng đều từ `0` đến `n - 1`.
- `write_index`: vị trí tiếp theo để ghi một đơn không bị hủy, chỉ tăng khi giữ lại đơn.

Nếu đơn đang đọc không bị hủy, ghi nó vào `orders[write_index]`, sau đó tăng `write_index`. Nếu bị hủy thì không ghi. Vì `write_index` không bao giờ lớn hơn `read_index`, việc ghi không phá hủy phần tử chưa đọc. Cuối lượt, xóa phần đuôi bằng `del orders[write_index:]`.

Chạy tay với ví dụ:

| Bước | Chỉ số đọc | Chỉ số ghi | List (phần có ý nghĩa sau bước) |
|---|---:|---:|---|
| Ban đầu | – | 0 | GF1, GF2*, GF3*, GF4, GF5, GF6*, GF7 |
| Đọc GF1 | 0 | 1 | GF1, GF2*, GF3*, GF4, GF5, GF6*, GF7 |
| Đọc GF2 (hủy) | 1 | 1 | Không ghi |
| Đọc GF3 (hủy) | 2 | 1 | Không ghi |
| Đọc GF4 | 3 | 2 | GF1, GF4, GF3*, GF4, GF5, GF6*, GF7 |
| Đọc GF5 | 4 | 3 | GF1, GF4, GF5, GF4, GF5, GF6*, GF7 |
| Đọc GF6 (hủy) | 5 | 3 | Không ghi |
| Đọc GF7 | 6 | 4 | GF1, GF4, GF5, GF7, GF5, GF6*, GF7 |
| Cắt đuôi | – | 4 | GF1, GF4, GF5, GF7 |

Dấu `*` chỉ đơn đã hủy; các giá trị ở phần đuôi trước khi cắt không còn được sử dụng.

## 4. `keep_last` có ghi đè không

Không ghi đè lên phần tử nguồn chưa kịp dời. Đặt `start_index = n - k`, sau đó lần lượt chép `orders[start_index + i]` sang `orders[i]` từ trái qua phải. Với `k < n`, luôn có `start_index > 0`, nên chỉ số nguồn luôn lớn hơn chỉ số đích. Mỗi phần tử nguồn được đọc trước khi một lần ghi sau đó có thể chạm tới vị trí đó. Sau khi chép xong, `del orders[k:]` bỏ phần đuôi.

Ví dụ `[A, B, C, D, E]`, `k = 3`: chép `C` vào vị trí 0, `D` vào vị trí 1, `E` vào vị trí 2, rồi cắt đuôi; kết quả `[C, D, E]`.

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `GF1 DONE, GF2 CANCELLED, GF3 cancelled, GF4 DONE, GF5 PENDING, GF6 Cancelled, GF7 DONE`; giữ 3 | Xóa 3 đơn hủy; còn `GF1, GF4, GF5, GF7`; bỏ 1; còn `GF4, GF5, GF7` | Đạt: đúng kết quả mong đợi |
| `[A DONE]` (không có đơn hủy) | `remove_cancelled` trả 0; list vẫn `[A]` | Đạt: đúng kết quả mong đợi |
| `[A CANCELLED, B cancelled]` (tất cả bị hủy) | Trả 2; list `[]` | Đạt: đúng kết quả mong đợi |
| `[1, 2, 3]`, `k = 5` và `k = 3` | Mỗi lần trả 0; list không đổi | Đạt: đúng kết quả mong đợi |
| `[1, 2, 3]`, `k = 1`; `[1, 2]`, `k = 0` hoặc `k = -4` | Lần lượt còn `[3]`, `[]`, `[]`; số bỏ lần lượt 2, 2, 2 | Đạt: đúng kết quả mong đợi |
| Giữ biến `same = orders`, sau đó gọi hai hàm dọn | `same is orders` là `True` | Đạt: `True` |
| 200.000 đơn, trạng thái hủy khi `i % 3 == 0`, giữ 1.000 | Xóa 66.667; bỏ 132.333; còn 1.000; đầu `GF198500`, cuối `GF199999` | Đạt: đúng thông báo và hai mã đầu/cuối |

**Lệnh cắt đuôi:** `del orders[write_index:]` hoặc `del orders[k:]` loại bỏ phần đuôi dư. Việc giải phóng `r` tham chiếu ở đuôi cần tối đa `O(r)` thao tác quản lý tham chiếu; trong trường hợp xấu nhất là `O(n)`. Vì vậy nó không làm đổi độ phức tạp tuyến tính `O(n)` của mỗi hàm. Cắt lát ở đây là xóa trực tiếp trên list, không tạo list mới.

## 6. Độ phức tạp

Gọi `n` là số đơn ban đầu, `k` là số đơn cần giữ.

| Cách | Thời gian | Bộ nhớ phụ |
|---|---|---|
| Bản cũ: duyệt và `remove` | Tệ nhất `O(n²)` do tìm kiếm và dịch phần tử sau mỗi lần xóa | `O(1)` |
| `remove_cancelled` | `O(n)`: đọc mỗi đơn một lần, ghi tối đa một lần, cắt đuôi tối đa tuyến tính | `O(1)` |
| `keep_last` | `O(k + n - k) = O(n)` khi cần chép và xóa; `O(1)` nếu `k >= n` | `O(1)` |

Hai hàm mới đều sửa list tại chỗ, không tạo list kết quả và không dùng `remove`, `pop`, `insert`.

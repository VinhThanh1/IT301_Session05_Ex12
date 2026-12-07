"""Dọn danh sách đơn GrabFood của nhà hàng tại chỗ."""


def is_cancelled(status):
    """Có sẵn. True nếu trạng thái là đã hủy (không phân biệt hoa thường, bỏ khoảng trắng hai đầu)."""
    return status.strip().upper() == "CANCELLED"


def remove_cancelled(orders):
    """Xóa tại chỗ mọi đơn đã hủy, giữ thứ tự đơn còn lại; trả về số đơn đã xóa."""
    read_index = 0
    write_index = 0
    original_length = len(orders)

    # Đọc từng đơn đúng một lần; chỉ ghi đè lên vị trí đã đọc hoặc vị trí trước đó.
    while read_index < original_length:
        order = orders[read_index]
        if not is_cancelled(order[1]):
            orders[write_index] = order
            write_index += 1
        read_index += 1

    # Xóa gọn phần đuôi không còn dùng; không tạo list mới.
    deleted_count = original_length - write_index
    del orders[write_index:]
    return deleted_count


def keep_last(orders, k):
    """Chỉ giữ k đơn mới nhất (cuối list) tại chỗ, theo đúng thứ tự; trả về số đơn đã bỏ."""
    original_length = len(orders)

    if k <= 0:
        del orders[:]
        return original_length

    if k >= original_length:
        return 0

    start_index = original_length - k

    # Sao chép từ trái sang phải: mỗi nguồn luôn nằm sau đích nên không ghi
    # đè lên phần tử nguồn chưa kịp đọc, kể cả khi hai vùng chồng lấp.
    for index in range(k):
        orders[index] = orders[start_index + index]

    removed_count = original_length - k
    del orders[k:]
    return removed_count


def cleanup_message(orders, k):
    """Dọn đơn đã hủy rồi giữ k đơn mới nhất; trả về dòng thông báo."""
    cancelled_count = remove_cancelled(orders)
    old_count = keep_last(orders, k)
    return (
        f"Đã xóa {cancelled_count} đơn hủy, "
        f"bỏ {old_count} đơn cũ, còn {len(orders)} đơn."
    )


if __name__ == "__main__":
    orders = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", " cancelled "), ("GF4", "DONE"),
              ("GF5", "PENDING"), ("GF6", "Cancelled"), ("GF7", "DONE")]
    same = orders
    print("Xóa đơn hủy:", remove_cancelled(orders), "|", orders)
    print("Giữ 3 đơn mới nhất:", keep_last(orders, 3), "|", orders)
    print("Vẫn là cùng một list:", same is orders)
    big = [(f"GF{k}", "CANCELLED" if k % 3 == 0 else "DONE") for k in range(200000)]
    print(cleanup_message(big, 1000), "| đơn đầu:", big[0][0])

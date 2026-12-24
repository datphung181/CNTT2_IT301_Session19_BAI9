"""Bộ sắp xếp kết quả tìm chuyến của FUTA: Merge sort ổn định tự viết."""

CRITERIA = {"giá tăng": 2, "giờ sớm": 1, "đánh giá cao": 3}


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ thường."""
    return text.strip().lower()


def _merge(left, right, key):
    """Trộn hai list đã xếp tăng theo key; giữ tính ổn định."""
    result = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        # Dùng <= để khi bằng khóa, phần tử bên trái (xuất hiện trước) được chọn trước -> ổn định
        if key(left[i]) <= key(right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    if i < len(left):
        result.extend(left[i:])
    if j < len(right):
        result.extend(right[j:])
    return result


def merge_sort_by(items, key):
    """Trả list mới gồm các phần tử của items xếp tăng theo key(phần tử); ổn định; không sửa items."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort_by(items[:mid], key)
    right = merge_sort_by(items[mid:], key)
    return _merge(left, right, key)


def sort_trips(trips, criterion):
    """Xếp list chuyến (mã, giờ, giá, đánh giá) theo tiêu chí; trả list mới hoặc chuỗi thông báo lỗi."""
    norm = normalize(criterion)
    if norm not in CRITERIA:
        return f"Tiêu chí không hợp lệ: {norm}"
    col = CRITERIA[norm]
    if norm == "đánh giá cao":
        return merge_sort_by(trips, lambda t: -t[col])
    return merge_sort_by(trips, lambda t: t[col])


def summary(trips, criterion):
    """Dòng hiển thị: "giá tăng: FT101, FT103, ..." hoặc thông báo lỗi; list rỗng in "Không có chuyến"."""
    norm = normalize(criterion)
    if norm not in CRITERIA:
        return f"Tiêu chí không hợp lệ: {norm}"
    if not trips:
        return "Không có chuyến"
    ranked = sort_trips(trips, norm)
    codes = ", ".join(t[0] for t in ranked)
    return f"{norm}: {codes}"


if __name__ == "__main__":
    trips = [("FT105", "13:00", 290, 4.6), ("FT101", "05:30", 250, 4.8), ("FT108", "06:30", 290, 4.9),
             ("FT103", "09:15", 250, 4.6), ("FT102", "07:00", 310, 4.8), ("FT110", "10:00", 275, 4.6)]
    for criterion in ("giá tăng", "  Giờ Sớm ", "đánh giá cao", "mới nhất"):
        print(summary(trips, criterion))
    print(summary([], "giá tăng"))
    print("List gốc:", ", ".join(t[0] for t in trips))

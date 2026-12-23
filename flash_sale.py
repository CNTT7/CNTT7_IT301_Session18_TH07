"""Hợp nhất đơn flash sale từ hai máy chủ của Shopee: hai giải pháp cùng kết quả, đổi giải pháp, đo so sánh."""
import random
import timeit


def make_servers():
    """Có sẵn. Dữ liệu mẫu: hai máy chủ, mỗi máy chủ là list (thời điểm, mã đơn, số lượng) đã xếp theo thời điểm."""
    server_a = [("10:00:01", "SP10001", 2), ("10:00:03", "SP10004", 1), ("10:00:03", "SP10005", 3), ("10:00:07", "SP10008", 1)]
    server_b = [("10:00:02", "SP10002", 1), ("10:00:03", "SP10003", 2), ("10:00:05", "SP10006", 2), ("10:00:06", "SP10007", 1)]
    return server_a, server_b


def merge_v1(server_a, server_b):
    """Giải pháp 1: nối hai máy chủ (A trước) rồi Merge sort tự viết theo thời điểm; trả (list MỚI, số phép so sánh).

    Cùng thời điểm thì đơn của máy chủ A trước; không sửa hai máy chủ.
    """
    combined = list(server_a) + list(server_b)
    comparison_count = [0]

    def merge_sort(rows):
        if len(rows) <= 1:
            return list(rows)
        middle = len(rows) // 2
        left = merge_sort(rows[:middle])
        right = merge_sort(rows[middle:])
        merged = []
        i = j = 0
        while i < len(left) and j < len(right):
            comparison_count[0] += 1
            if left[i][0] <= right[j][0]:
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
        merged.extend(left[i:])
        merged.extend(right[j:])
        return merged

    return merge_sort(combined), comparison_count[0]


def merge_v2(server_a, server_b):
    """Giải pháp 2: cùng kết quả với merge_v1 nhưng chỉ đi qua hai máy chủ một lần (không xếp lại); trả (list MỚI, số phép so sánh)."""
    result = []
    i = j = comparison_count = 0
    while i < len(server_a) and j < len(server_b):
        comparison_count += 1
        if server_a[i][0] <= server_b[j][0]:
            result.append(server_a[i])
            i += 1
        else:
            result.append(server_b[j])
            j += 1
    result.extend(server_a[i:])
    result.extend(server_b[j:])
    return result, comparison_count


def choose(which):
    """Trả hàm hợp nhất của giải pháp which ("1" hoặc "2")."""
    normalized = str(which).strip()
    if normalized == "1":
        return merge_v1
    if normalized == "2":
        return merge_v2
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def allocate(merged, stock_text):
    """Phân bổ stock sản phẩm theo thứ tự đơn: mỗi đơn nhận min(số lượng, hàng còn lại); trả list (mã đơn, số nhận) của các đơn được giao."""
    text = stock_text.strip()
    if not text.isdigit() or not 1 <= int(text) <= 100000:
        raise ValueError("Số hàng phải là số nguyên từ 1 đến 100000")
    stock = int(text)
    allocations = []
    delivered_orders = 0
    for _, code, quantity in merged:
        if stock == 0:
            break
        received = min(quantity, stock)
        allocations.append((code, received))
        delivered_orders += 1
        stock -= received
    return allocations


def benchmark(sizes=(2000, 4000, 8000)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2, so sánh giải pháp 1, so sánh giải pháp 2); hai máy chủ n/2 đơn, hạt giống 18."""
    rows = []
    for n in sizes:
        rng = random.Random(18)
        server_a = make_fake_server(rng, n // 2, "A")
        server_b = make_fake_server(rng, n - n // 2, "B")
        result1, comparisons1 = merge_v1(server_a, server_b)
        result2, comparisons2 = merge_v2(server_a, server_b)
        ms1 = timeit.timeit(lambda: merge_v1(server_a, server_b), number=3) / 3 * 1000
        ms2 = timeit.timeit(lambda: merge_v2(server_a, server_b), number=3) / 3 * 1000
        del result1, result2
        rows.append((n, ms1, ms2, comparisons1, comparisons2))
    return rows


def make_fake_server(rng, count, prefix):
    """Có sẵn. Máy chủ giả: count đơn, thời điểm tăng dần (mỗi đơn cách đơn trước 0 đến 2 giây)."""
    second, out = 36000, []
    for k in range(count):
        second += rng.randint(0, 2)
        out.append(("%02d:%02d:%02d" % (second // 3600, second // 60 % 60, second % 60), prefix + "%06d" % k, rng.randint(1, 3)))
    return out

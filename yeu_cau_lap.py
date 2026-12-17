"""Phát hiện yêu cầu đặt xe bị gửi lặp trên ứng dụng Xanh SM."""


def normalize(request):
    """Có sẵn. Yêu cầu chuẩn: bỏ khoảng trắng hai đầu, chữ in hoa."""
    return request.strip().upper()


def first_repeat_v1(requests):
    """Giải pháp 1: cặp (vị trí lần đầu, vị trí lặp) của yêu cầu lặp sớm nhất (vị trí đếm từ 1), không có thì None."""
    # Ý tưởng: so từng yêu cầu với mọi yêu cầu đứng trước nó, không dùng cấu trúc phụ.
    # Thời gian O(n²), bộ nhớ phụ O(1).
    for repeat_index in range(1, len(requests)):
        current = normalize(requests[repeat_index])
        for first_index in range(repeat_index):
            if normalize(requests[first_index]) == current:
                return first_index + 1, repeat_index + 1
    return None


def first_repeat_v2(requests):
    """Giải pháp 2: cùng kết quả với giải pháp 1."""
    # Ý tưởng: dict ghi vị trí lần đầu của mỗi yêu cầu đã gặp, gặp lại là dừng.
    # Thời gian O(n) trung bình, bộ nhớ phụ O(n).
    first_positions = {}
    for position, request in enumerate(requests, start=1):
        key = normalize(request)
        if key in first_positions:  # tra cứu trung bình O(1)
            return first_positions[key], position
        first_positions[key] = position
    return None


def repeat_message(requests):
    """Dòng thông báo cho nhóm hỗ trợ."""
    # Ý tưởng: dùng giải pháp 2 để kịp giới hạn thời gian với dữ liệu lớn.
    # Thời gian O(n) trung bình, bộ nhớ phụ O(n).
    result = first_repeat_v2(requests)
    if result is None:
        return f"Không có yêu cầu lặp trong {len(requests)} yêu cầu."
    first_position, repeat_position = result
    request = normalize(requests[repeat_position - 1])
    return f"Yêu cầu thứ {repeat_position} ({request}) lặp lại yêu cầu thứ {first_position}."


if __name__ == "__main__":
    requests = ["KH001>NOIBAI", "KH002>HOANKIEM", "KH003>MYDINH", "kh002>hoankiem ", "KH001>NOIBAI"]
    print(first_repeat_v1(requests), first_repeat_v2(requests))
    print(repeat_message(requests))
    print(repeat_message(["KH001>NOIBAI", "KH001>MYDINH", "KH002>NOIBAI"]))
    print(repeat_message([]))
    big = ["KH%06d>Q1" % i for i in range(200000)] + ["kh000123>q1"]
    print(repeat_message(big))

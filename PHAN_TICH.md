# Phân tích và thiết kế: yêu cầu đặt xe lặp

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `first_repeat_v1` | `requests`: `list[str]`, mỗi chuỗi dạng `"mã khách>điểm đến"` | `tuple[int, int]` (vị trí lần đầu, vị trí lặp), đếm từ 1, của yêu cầu lặp có vị trí lặp nhỏ nhất | Bẫy 1: không lặp (kể cả cùng khách khác điểm đến) trả `None`. Bẫy 2: `[]`, `["A"]` trả `None`. Bẫy 3: `["A","B","B","A"]` trả `(2, 3)`. Bẫy 4: so sánh sau `normalize`. Bẫy 5: vẫn đúng nhưng quá chậm với 200.000 yêu cầu |
| `first_repeat_v2` | như trên | như trên | Bẫy 1 đến 4 như trên. Bẫy 5: O(n) trung bình, chạy kịp dưới 1 giây |
| `repeat_message` | như trên | `str`: `"Yêu cầu thứ j (YÊU CẦU) lặp lại yêu cầu thứ i."` | Bẫy 1, 2: `"Không có yêu cầu lặp trong n yêu cầu."` với n là số yêu cầu. Bẫy 3: báo cặp có vị trí lặp nhỏ nhất. Bẫy 4: in dạng đã chuẩn hóa. Bẫy 5: trả lời trong 1 giây |

Cả ba hàm không sửa list đầu vào.

## 2. Giải pháp 1

Ý tưởng: duyệt từng yêu cầu theo thời gian, so nó với tất cả yêu cầu đứng trước. Gặp cặp giống nhau đầu tiên thì dừng, đó là yêu cầu lặp sớm nhất. Không dùng cấu trúc phụ.

Minh họa trên ví dụ ở mục 1: yêu cầu 2 khác yêu cầu 1; yêu cầu 3 khác yêu cầu 1, 2; yêu cầu 4 khác yêu cầu 1 nhưng giống yêu cầu 2, trả `(2, 4)`.

Mã giả:

```text
với j từ 2 đến n:
    hiện_tại = chuẩn_hóa(requests[j])
    với i từ 1 đến j - 1:
        nếu chuẩn_hóa(requests[i]) == hiện_tại:
            trả (i, j)
trả None
```

## 3. Giải pháp 2

Ý tưởng: dùng `dict` ghi lại vị trí lần đầu của mỗi yêu cầu đã gặp. Với mỗi yêu cầu mới, tra `dict` một lần; nếu đã có thì dừng ngay.

Minh họa trên ví dụ ở mục 1: ghi ba yêu cầu đầu vào `dict` với vị trí 1, 2, 3; yêu cầu 4 sau chuẩn hóa là `KH002>HOANKIEM` đã có ở vị trí 2, trả `(2, 4)`.

Mã giả:

```text
vị_trí_đầu = dict rỗng
với j từ 1 đến n:
    khóa = chuẩn_hóa(requests[j])
    nếu khóa có trong vị_trí_đầu:
        trả (vị_trí_đầu[khóa], j)
    vị_trí_đầu[khóa] = j
trả None
```

`dict` chỉ coi hai khóa là một khi chuỗi thật sự bằng nhau (băm trùng vẫn phải so sánh chuỗi), nên không báo nhầm yêu cầu thật là lặp.

## 4. Đo thời gian và số thao tác

Dữ liệu: `["KH%06d>Q1" % i for i in range(n)]` (không lặp, trường hợp xấu nhất). Thời gian là giá trị nhỏ nhất trong 5 lần đo bằng `timeit.repeat`; giải pháp 1 chạy `number=1`, giải pháp 2 chạy `number=100` rồi chia trung bình.

Số thao tác: giải pháp 1 đếm số phép so sánh `==` giữa hai yêu cầu; giải pháp 2 đếm số lần tra `dict`.

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 | Số thao tác GP2 |
|---|---|---|---|---|
| 2.000 | 0,155 | 0,00026 | 1.999.000 | 2.000 |
| 4.000 | 0,566 | 0,00056 | 7.998.000 | 4.000 |
| 8.000 | 2,033 | 0,00114 | 31.996.000 | 8.000 |

Cách đếm (hàm phụ chỉ dùng khi đo):

```python
def count_v1(requests):
    count = 0
    for j in range(1, len(requests)):
        current = normalize(requests[j])
        for i in range(j):
            count += 1
            if normalize(requests[i]) == current:
                return count
    return count


def count_v2(requests):
    count, seen = 0, {}
    for position, request in enumerate(requests, 1):
        key = normalize(request)
        count += 1
        if key in seen:
            return count
        seen[key] = position
    return count
```

Phiên bản Python và máy đo: Python 3.13.18; máy ảo Linux x86_64, Intel Xeon 2.10 GHz, 2 nhân, RAM 7,8 GB.

Khi n tăng gấp đôi, thời gian giải pháp 1 tăng khoảng 3,6 đến 3,7 lần (gần 4 lần, đúng với O(n²)), giải pháp 2 tăng khoảng 2 lần (đúng với O(n)).

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | O(n²) | O(n) trung bình |
| Bộ nhớ phụ (Big-O) | O(1) | O(n) |
| Kết quả đo | 2,03 giây với n = 8.000 | 0,0011 giây với n = 8.000 |
| Dễ đọc, dễ bảo trì | Dễ hiểu, hai vòng lặp lồng nhau | Dễ hiểu, một vòng lặp, ngắn gọn |
| Phù hợp với bối cảnh | Không: 200.000 yêu cầu cần khoảng 2 × 10¹⁰ phép so sánh, ước tính hơn 20 phút | Có: xử lý 200.000 yêu cầu trong dưới 1 giây |

Giải pháp được chọn và lý do: **giải pháp 2**. Kiểm tra phải chạy sau mỗi phút với khoảng 200.000 yêu cầu. Giải pháp 1 cần khoảng 2 × 10¹⁰ phép so sánh nên không kịp, còn giải pháp 2 chỉ cần khoảng 200.000 lần tra `dict`. Đổi lại phải tốn O(n) bộ nhớ cho tối đa 200.000 khóa, mức này máy chủ đáp ứng được. Cả hai cho kết quả đúng như nhau.

## 6. Chạy tay

| Yêu cầu | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| 1: `KH001>NOIBAI` | Không có yêu cầu trước; 0 phép so sánh (tổng 0) | Chưa có, ghi vào: `{KH001>NOIBAI: 1}`; 1 lần tra (tổng 1) |
| 2: `KH002>HOANKIEM` | So với #1: khác; 1 phép (tổng 1) | `{KH001>NOIBAI: 1, KH002>HOANKIEM: 2}`; 1 lần tra (tổng 2) |
| 3: `KH003>MYDINH` | So với #1, #2: khác; 2 phép (tổng 3) | `{KH001>NOIBAI: 1, KH002>HOANKIEM: 2, KH003>MYDINH: 3}`; 1 lần tra (tổng 3) |
| 4: `kh002>hoankiem ` | So với #1: khác; so với #2: giống; 2 phép (tổng 5). Trả `(2, 4)` | Khóa `KH002>HOANKIEM` đã có ở vị trí 2; 1 lần tra (tổng 4). Trả `(2, 4)` |
| 5: `KH001>NOIBAI` | Không duyệt tới | Không duyệt tới |

Số phép so sánh: giải pháp 1 là 5, giải pháp 2 là 4 (số lần tra `dict`).

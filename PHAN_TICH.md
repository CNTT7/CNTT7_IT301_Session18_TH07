# Phân tích và thiết kế: hợp nhất đơn flash sale Shopee

## 1. Input / Output
| Chức năng | Dữ liệu nhập | Kết quả khi hợp lệ | Các bẫy và lỗi |
|---|---|---|---|
| 1. Xem hai máy chủ | Chọn 1 | In từng đơn của A và B theo đúng thứ tự | Không có lỗi dữ liệu |
| 2. Chọn giải pháp | Chuỗi 1 hoặc 2 | `Đang dùng giải pháp <g>` | Khác 1/2: `Lỗi: Giải pháp phải là 1 hoặc 2` |
| 3. Xem hợp nhất | Chọn 3 | Danh sách đánh số và dòng `Giải pháp <g>: <n> đơn, <c> phép so sánh` | Hàng rỗng vẫn in 0 đơn |
| 4. Phân bổ hàng | Chuỗi số hàng | Từng dòng `<mã> nhận <k> sp`, rồi `Giao cho <n> đơn` | 0, >100000, số thập phân/rỗng/chữ: `Lỗi: Số hàng phải là số nguyên từ 1 đến 100000` |
| 5. Đo | Chọn 5 | Bảng n, thời gian hai giải pháp và số phép so sánh | Không sửa dữ liệu máy chủ |
| 6. Thoát | Chọn 6 | `Tạm biệt!` | Chọn không hợp lệ: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình
1. Tạo dữ liệu mẫu bằng `make_servers()` và đặt giải pháp mặc định là 2.
2. In menu; đọc chuỗi lựa chọn.
3. Gọi đúng chức năng hoặc in thông báo menu sai.
4. Với chức năng 2, kiểm tra giá trị trước khi đổi giải pháp.
5. Với chức năng 4, chuẩn hóa và kiểm tra số hàng trước rồi phân bổ theo thứ tự hợp nhất.
6. Chọn 6 thì kết thúc.
## 3. Hai giải pháp: ý tưởng, hình, mã giả
**Giải pháp 1:** nối list A trước list B, sau đó tự viết Merge sort ổn định theo trường thời điểm. Xử lý đệ quy hai nửa, trộn hai nửa bằng hai chỉ số. Ví dụ 8 đơn:
`SP10001(A), SP10002(B), SP10004(A), SP10005(A), SP10003(B), SP10006(B), SP10007(B), SP10008(A)`.

Mã giả:
```text
hop = sao_chep(A) + sao_chep(B)
ham merge_sort(d):
  neu <=1: tra ve ban_sao(d)
  chia doi; sap_xep_tung_nua
  neu thoi_gian_trai <= thoi_gian_phai: lay trai
  nguoc lai lay phai
  dem moi lan so thoi_gian cua hai dau
tra ve merge_sort(hop), dem
```

**Giải pháp 2:** đi song song trên hai list đã xếp bằng hai chỉ số. Gặp thời điểm bằng nhau, lấy A trước. Không nối và không xếp lại.

Mã giả:
```text
i = j = dem = 0
neu A[i].time <= B[j].time: lay A[i], i++
nguoc lai lay B[j], j++
noi phan con lai
```
## 4. Số phép so sánh; tính ổn định của giải pháp 1
Trên dữ liệu mẫu: giải pháp 1 có 15 phép so sánh, giải pháp 2 có 7. Với n = 2000/4000/8000, kết quả đo được ghi ở mục 5. Giải pháp 1 đếm cả phép so sánh trong đệ quy, tăng theo `n log n`; giải pháp 2 đếm chỉ khi còn phần tử ở cả hai máy, xấp xỉ `n-1`.

Giải pháp 1 nối A trước B rồi dùng Merge sort ổn định. Khi hai thời điểm bằng nhau, phần tử trái (A) không bị thay thế bởi phần tử phải (B), nên thứ tự A trước được bảo toàn. Hai máy chủ nguồn không thay đổi; kết quả luôn là list mới.
## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | Chậm hơn, O(n log n) | Nhanh hơn, O(n) |
| Bộ nhớ | Phải copy/nhiều mảng tạm | O(n) cho kết quả, ít mảng tạm |
| Độ dễ đọc | Rõ quy trình chia-trộn nhưng dài | Rõ và ngắn |
| Dễ bảo trì | Nhiều logic đệ quy | Logic hai chỉ số đơn giản |
| Phù hợp bối cảnh | Khi dữ liệu hai máy chưa xếp | Khi hai máy đã xếp theo thời điểm |

Phiên bản Python, máy đo: Python 3.14.5, Windows 64-bit.
| n | giải pháp 1 (ms) | giải pháp 2 (ms) | so sánh 1 | so sánh 2 |
|---|---:|---:|---:|---:|
| 2000 | 2.8 | 0.3 | 11795 | 1931 |
| 4000 | 7.4 | 0.6 | 25699 | 3971 |
| 8000 | 13.8 | 2.1 | 55451 | 7995 |

## 6. Lựa chọn
Chọn giải pháp 2 làm mặc định vì hai máy chủ luôn đã xếp; nó nhanh hơn, ít trộn lại và thực hiện đúng ý nghĩa hợp nhất tuyến tính. Giải pháp 1 vẫn cần nếu dữ liệu nguồn chưa xếp hoặc yêu cầu nhận một danh sách duy nhất chưa có thứ tự trước khi trộn.

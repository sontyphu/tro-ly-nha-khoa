# Phân tích chiến lược

Trả lời chủ phòng khám 1 câu: **từ số liệu hiện tại, nên dồn sức vào việc gì trước**.

Đọc `../cong-cu/LUAT-CHUNG.md` trước khi làm.

## 1. Lấy số

Đã chạy `suc-khoe-tai-chinh` và `khach-hang-dieu-tri` cùng kỳ trong phiên này thì dùng lại số đó. Chưa chạy thì gọi cho kỳ báo cáo và tháng liền trước: `get_revenue_report`, `get_revenue_collected_report`, `get_outstanding_by_patient_report`, `get_patient_report`, `get_appointment_report`, `get_sales_report`, `get_treatment_report`.

## 2. Xếp ý vào bốn ô

Mỗi ô 2 đến 3 ý. **Ý nào không có số chứng minh thì không viết.** Một con số chỉ nằm ở một ô. `so` tối đa 8 ký tự, tiền viết "27,6 tr". `y` tối đa 34 ký tự, chỉ nói ý chính, không kèm số kỳ trước.

| Ô | Là gì | Tìm ở đâu |
|---|---|---|
| Điểm mạnh | Phòng khám đang làm tốt | tỉ lệ thu từ 80%, tỉ lệ chốt từ 60%, tiền thu tăng, nguồn khách mang nhiều tiền, khách cũ quay lại |
| Điểm yếu | Vận hành bên trong chưa tốt | không đến, huỷ lịch, xoá nợ, ca dở, huỷ không ghi lý do |
| Cơ hội | Có sẵn mà chưa khai thác | khách bỏ hẹn chưa đặt lại, ca lên kế hoạch chưa làm (`by_status` mã 0, không dùng `by_progress` vì số đó cộng dồn cả các tháng cũ), nguồn khách tốt còn ít khách |
| Rủi ro | Có thể gây mất tiền, mất khách | nợ trên 60 ngày, tiền dồn vào một khách hoặc một dịch vụ, một nhân viên giữ phần lớn doanh thu |

Không gắn nhận định app không có số, ví dụ "khách chưa khai thác", "chăm sóc chưa tốt". Số mẫu nhỏ thì không kết luận mạnh: tỉ lệ chốt 100% trên 6 ca ghi "6/6" chứ không ghi "100%".

## 3. Dựng trang

`tieu_de` "Phân tích chiến lược", `hinh` `chien-luoc`.

- **4 ô chỉ số**: Tiền đã thu, Khách còn nợ, Khách mới, Đặt lịch không đến (`no_show_rate`, phần trăm). Cách lấy và so kỳ trước như hai skill kia.
- **Hàng 1**: `bon_o`.
- **Hàng 2**: `rui_ro` "Rủi ro nào cần lo trước", 3 đến 5 rủi ro, tên tối đa 24 ký tự và không kèm số, lấy từ ô Rủi ro và Điểm yếu.
  - Ảnh hưởng: `cao` khi số tiền từ 30% tiền đã thu trong kỳ trở lên, `vua` từ 10%, còn lại `thap`. Không quy ra tiền được thì xét số khách so với tổng khách theo cùng mốc.
  - Khả năng: `cao` khi đang xảy ra và chưa dừng, `vua` khi đã có dấu hiệu, `thap` khi mới có thể xảy ra.

## 4. Ba việc ưu tiên

Việc 1 xử lý rủi ro nằm cao nhất trên bản đồ. Việc 2 sửa điểm yếu lớn nhất. Việc 3 khai thác cơ hội dễ nhất. Hạn trong 30 ngày.

# Khách hàng và điều trị

Trả lời chủ phòng khám 3 câu: **khách rơi ở bước nào, ca nào đang kẹt, gọi ai trước**.

Đọc `../cong-cu/LUAT-CHUNG.md` trước khi làm.

## 1. Lấy số

Gọi cho kỳ báo cáo và tháng liền trước:

| Công cụ Kare AI | Lấy |
|---|---|
| `get_patient_report` | `summary.total_new_patients`, `by_lead_source` |
| `get_appointment_report` | `summary`, `by_time_slot`, `unrebooked.patients`, `frequent_no_show_patients` |
| `get_sales_report` | `summary.proposed_count`, `sold_count`, `conversion_rate` |
| `get_treatment_report` | `summary`, `by_status`, `paid_not_started` |

## 2. Dựng trang

`tieu_de` "Khách hàng và điều trị", `hinh` `khach-hang`.

**4 ô**

| Ô | Số | Tăng là |
|---|---|---|
| Khách mới | `total_new_patients`, đơn vị "khách" | tốt |
| Chốt dịch vụ | `conversion_rate`, bỏ ô khi `proposed_count` bằng 0 | tốt |
| Đặt lịch không đến | `no_show_rate` | xấu |
| Khách huỷ lịch | `cancellation_rate` | xấu |

Chỉ so kỳ trước khi kỳ trước có mẫu số khác 0. Ví dụ tháng trước không có ca tư vấn nào thì ô Chốt dịch vụ không ghi so sánh.

**3 hàng**

1. `pheu`, `nang` 1.1: "Khách rơi ở bước nào": Đặt lịch `total`, Đến khám `checked_in_count`, Khám xong `completed`. Khám xong lớn hơn Đến khám (do lễ tân quên bấm khách đến) thì bỏ bước Đến khám.
2. Hai khối:
   - `thanh` màu `cam` "Giờ nào khách hay bỏ hẹn": `cancelled` cộng `no_show` theo `by_time_slot`, nhãn dạng "08:00-10:00", lấy 6 khung cao nhất, xếp theo giờ. Không ai bỏ hẹn thì thay bằng "Khách mới đến từ đâu".
   - `thanh` "Ca điều trị đang tới đâu": `by_status`, `tong` bằng `total_treatments`. Đã lên kế hoạch `xam`, Đang thực hiện `xanh`, Đã hoàn thành `tot`.
3. `bang` "Khách cần gọi lại trước", cột Mã khách, Vấn đề, Mức độ, Phụ trách, tối đa 5 dòng, mỗi khách 1 dòng:
   - `unrebooked.patients`: "Bỏ hẹn 17 ngày, chưa đặt lại". Trên 7 ngày là `gap`, còn lại `nhac`.
   - `frequent_no_show_patients`: "Huỷ 2 trên 7 lịch hẹn", mức `nhac`. Ghi đúng số huỷ và số không đến app trả về.
   - Không có ai thì bỏ hàng này.

## 3. Ba việc cần làm

Xét theo thứ tự, lấy 3 việc đầu đúng với số:

1. Đến khám dưới 50% lịch đặt: ghi số lịch chưa rõ kết quả = `total` trừ `checked_in_count`, `cancelled`, `no_show`; kiểm tra khách không đến thật hay lễ tân quên bấm khách đến.
2. Có khách bỏ hẹn chưa đặt lại: gọi lại, ghi số khách.
3. Có ca đã trả tiền mà chưa làm (`paid_not_started`): xếp lịch, ghi số ca.
4. Không đến cộng huỷ trên 15%: nhắc lịch trước 1 ngày, tập trung khung giờ bỏ hẹn nhiều nhất.
5. Huỷ lịch phần lớn "Không ghi rõ" lý do: yêu cầu lễ tân ghi lý do khi huỷ.
6. Tỉ lệ chốt dưới 50%: nghe lại các ca chưa chốt.

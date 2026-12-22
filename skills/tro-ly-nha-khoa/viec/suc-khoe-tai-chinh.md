# Sức khoẻ tài chính

Trả lời chủ phòng khám 3 câu: **thu về bao nhiêu, còn kẹt ở khách bao nhiêu, tiền mất ở đâu**.

Đọc `../cong-cu/LUAT-CHUNG.md` trước khi làm.

## 1. Lấy số

| Công cụ Kare AI | Kỳ | Lấy |
|---|---|---|
| `get_revenue_report` | kỳ báo cáo và 5 tháng trước | `summary.total_revenue`, `bridge` |
| `get_revenue_collected_report` | kỳ báo cáo và 5 tháng trước | `summary.total_collected_in_period`, `refunded_amount`, `by_service_group` |
| `get_outstanding_by_patient_report` | kỳ báo cáo và tháng trước | `summary.total_outstanding`, `debtor_count`, `aging` |

## 2. Dựng trang

`tieu_de` "Sức khoẻ tài chính", `hinh` `tai-chinh`.

**4 ô**

| Ô | Số | Tăng là |
|---|---|---|
| Doanh thu | `total_revenue` | tốt |
| Tiền đã thu | `total_collected_in_period` | tốt |
| Tỉ lệ thu được | Tiền đã thu chia Doanh thu, nhân 100 | tốt |
| Khách còn nợ | `total_outstanding` | xấu |

Tỉ lệ trên 100% là do thu nợ cũ, vẫn in bình thường. Doanh thu bằng 0 thì bỏ ô này.

**3 hàng**

1. `cot`, `nang` 1.2: "Doanh thu và tiền đã thu 6 tháng". Đang chạy "tháng này" thì cột cuối ghi "T12 (tới 20/12)".
2. Hai khối:
   - `thanh` "Tiền thu từ dịch vụ nào": `by_service_group` của báo cáo tiền đã thu, `tong` bằng tiền đã thu. Dùng số đã thu, không dùng `by_service_group` của báo cáo doanh thu, vì số đó tính trước khi trừ xoá nợ nên không khớp ô Doanh thu.
   - `thanh` màu `cam` "Tiền mất đi vì đâu": Giảm giá = `line_discount_amount` + `general_discount_amount` + `settlement_discount_amount`; Xoá nợ = `written_off_amount`; Hoàn tiền = `refunded_amount`. Cả ba bằng 0 thì thay bằng `thanh` "Tiền thu theo hình thức" từ `by_payment_method`.
3. `chong` một dòng: "Khách nợ bao lâu rồi", `tong` bằng công nợ. Phần: Chưa tới hạn `xam`, Dưới 30 ngày `tot`, 31-60 ngày `nhac`, 61-90 ngày `nang`, Trên 90 ngày `gap`.

## 3. Ba việc cần làm

Xét theo thứ tự, lấy 3 việc đầu đúng với số:

1. Có nợ trên 90 ngày: gọi đúng số khách đó, ghi số tiền.
2. Xoá nợ hoặc giảm giá trên 5% doanh thu: xem lại ai duyệt, lý do gì.
3. Tỉ lệ thu dưới 80%: rà các ca đã tính tiền mà chưa thu đủ.
4. Nợ 61-90 ngày: gọi trước khi quá 90 ngày.
5. Một dịch vụ chiếm trên 50% tiền thu: lên kế hoạch đẩy thêm dịch vụ khác.
6. Tiền đã thu giảm so với tháng trước: kiểm tra số lịch hẹn và số ca chốt.

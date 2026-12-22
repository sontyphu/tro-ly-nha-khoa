# Trợ lý nha khoa

Chủ phòng khám hỏi một câu bằng lời thường, nhận ngay con số, báo cáo 1 trang hoặc phiếu gọi khách nợ từ dữ liệu Kare AI của phòng khám.

## Trợ lý làm được gì

| Nói với trợ lý | Nhận được |
|---|---|
| "Hôm nay có mấy lịch hẹn?" | Câu trả lời ngay |
| "Tiền nong tháng 11 sao rồi?" | Báo cáo tài chính 1 trang: doanh thu, tiền đã thu, công nợ, 3 việc cần làm |
| "Sao khách đặt lịch mà ít người đến?" | Báo cáo khách hàng 1 trang: khách rơi ở bước nào, ai cần gọi lại |
| "Phòng khám mạnh yếu chỗ nào?" | Phân tích 1 trang: mạnh, yếu, cơ hội, rủi ro, việc ưu tiên |
| "Xử lý mấy khách nợ giúp tôi" | Phiếu gọi khách nợ: gọi ai trước, nợ bao nhiêu, cách nói |
| "Chị Hương hẹn trả ngày 05/01" | Ghi ngày hẹn vào Kare AI sau khi chủ đồng ý |

## Cài đặt

### Bước 1. Kết nối Kare AI

Thêm Kare AI vào ứng dụng AI bằng địa chỉ kết nối do Kare AI cung cấp, đăng nhập tài khoản của phòng khám và chọn chi nhánh. Trợ lý chỉ thấy những gì tài khoản đó được xem.

### Bước 2. Cài trợ lý

Máy cần có Git, tải ở https://git-scm.com

**Claude Code** - mở PowerShell (Windows) hoặc Terminal (Mac), dán dòng này rồi nhấn Enter:

```
claude plugin marketplace add sontyphu/tro-ly-nha-khoa; claude plugin install tro-ly-nha-khoa@winnet-nha-khoa
```

Thấy dòng "Successfully installed plugin" là đã cài xong.

**Codex** - gửi cho Codex câu này, Codex hỏi quyền thì bấm đồng ý:

> Tải repo https://github.com/sontyphu/tro-ly-nha-khoa về bằng git clone, rồi chép nguyên thư mục skills/tro-ly-nha-khoa vào thư mục skill của bạn.

Cài xong, mở phiên mới và hỏi thử: "Hôm nay phòng khám có mấy lịch hẹn?"

**AI không có mục Skills** - đưa nội dung tệp [tro-ly-nha-khoa-mot-tep.md](tro-ly-nha-khoa-mot-tep.md) vào cuộc trò chuyện, viết "Làm theo tệp này". Kết quả là bảng ngay trong hội thoại, không có PDF.

### Cần có trên máy để ra PDF

Python 3.12 trở lên và Chrome hoặc Edge. Thiếu trình duyệt thì trợ lý đưa tệp HTML để tự in ra PDF.

## An toàn

- Trợ lý luôn hỏi trước khi ghi vào Kare AI.
- Không thu tiền, không xoá nợ, không nhắn khách, không chẩn đoán hay kê đơn.
- Phiếu gọi khách nợ có tên khách, chỉ dùng trong phòng khám. Repo này không chứa dữ liệu của phòng khám nào.

## Trong repo có gì

```
skills/tro-ly-nha-khoa/
  SKILL.md      nghe yêu cầu, chọn việc, giữ luật xin phép
  viec/         hướng dẫn từng việc: tài chính, khách hàng, chiến lược, công nợ
  cong-cu/      luật trình bày và công cụ in báo cáo
tro-ly-nha-khoa-mot-tep.md   bản gộp cho AI không có mục Skills
```

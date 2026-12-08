## 9 group parameter của config.py

| Group | Gồm những value nào |
|---|---|
| **Directory path** | Folder gốc dự án, folder `data`, `backup`, folder chứa báo cáo xuất ra |
| **Tên file data JSON** | File path của từng file: bệnh nhân, bác sĩ, chuyên khoa, dịch vụ, lịch hẹn, phiếu khám, tài khoản, địa chỉ |
| **Configure API địa chỉ** | URL gốc, version API đã chọn, thời gian chờ tối đa (timeout), số lần thử lại khi lỗi mạng |
| **Quy tắc nghiệp vụ phòng khám** | Duration một lần khám mặc định, giờ mở và đóng cửa, bước chia ca khám, list trạng thái lịch hẹn (đã đặt, đã khám, đã hủy), lựa chọn giới tính |
| **Tài khoản và bảo mật** | Tên các role (admin, lễ tân), password length tối thiểu, hash algorithm, salt length |
| **Định dạng và mã hóa** | Định dạng display date và ngày lưu trong JSON, định dạng giờ, bảng mã file (`utf-8`), indent level khi write JSON |
| **Sao lưu** | Số bản sao lưu giữ lại tối đa, định dạng tên file sao lưu (kèm thời gian) |
| **Data mẫu** | Số bệnh nhân và bác sĩ cần sinh, value khởi tạo cho `random` (để ai chạy cũng ra cùng dữ liệu) |
| **Giao diện** | Tên ứng dụng, kích thước cửa sổ, font, bảng màu, tiêu đề các tab, kích thước vùng vẽ Canvas |

<!-- ## Không nên đưa vào config.py

- **Biểu thức Regex** (số điện thoại, BHYT): để trong `validators.py` của A, vì chúng thuộc logic kiểm tra dữ liệu. Nếu group muốn gom hết vào một chỗ thì vẫn được, nhưng cần thống nhất trước.
- **Dữ liệu thay đổi lúc chạy**: list bệnh nhân đang tải lên, người đang đăng nhập... Đó là trạng thái của chương trình, không phải cấu hình.
- **Mật khẩu thật hay khóa bí mật**: không ghi trong code vì file này được đẩy lên GitHub. API địa chỉ không cần khóa nên group này không áp dụng, nhưng nên giữ thói quen đó.
- **Hàm và lớp**: `config.py` chỉ chứa value, không chứa xử lý.

## Quy ước khi chỉnh sửa config.py

Quy ước đặt tên: viết IN HOA, nối bằng dấu gạch dưới, và đặt tên theo ý nghĩa (ví dụ gắn "FILE_" cho đường dẫn file, "VAI_TRO_" cho role) để cả group đọc là hiểu. Cuối cùng, chia file thành các khối có dòng tiêu đề rõ ràng theo 9 group trên, để A và B chỉ thêm vào khối của mình. -->
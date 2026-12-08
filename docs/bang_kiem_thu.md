# Bảng kiểm thử – Hệ thống quản lý lịch khám phòng khám nhỏ

## Điều kiện chung

- Run ứng dụng từ `main.py` ở folder gốc project.
- Data ban đầu được tạo bằng `python -m services.tao_du_lieu_mau` (có sẵn bệnh nhân, bác sĩ, tài khoản).
- Trừ khi ghi khác, các test thực hiện sau khi đăng nhập bằng tài khoản quản trị viên.
- Cột **Kết quả thực tế** và **Trạng thái** điền sau khi chạy test (Pass/Fail).

## Bảng test case

| ID | Feature | Data type | Input/Action | Kết quả mong đợi | Deliverable | Status |
|----|-----------|:------------:|------------------|------------------|-----------------|:----------:|
| TC01 | Login | Unvalid | Nhập username của một account có sẵn và password sai (`sai_mat_khau`), bấm Đăng nhập | Hiện thông báo lỗi rõ ràng, không vào cửa sổ chính, ô password không display text, ứng dụng không dừng đột ngột | Ngay tại window login sẽ hiện line "Sai tên đăng nhập hoặc mật khẩu" | Pass |
| TC02 | Add bệnh nhân (Create, ghi file) | Valid | Nhập đủ trường: họ tên `Trần Minh Tuấn`, giới tính Nam, ngày sinh `2000-05-20`, SĐT `0935123456`, số BHYT `4019988776655`, chọn tỉnh và phường/xã trong danh sách, rồi bấm Thêm | Có thông báo Thêm thành công, line mới hiện trên Treeview, `data/benh_nhan.json` có bản ghi mới, mã định danh gồm 14 số (ngày đăng ký `ddmmyyyy` + 6 số thứ tự) | Hiện lên một box thông báo như sau: Thêm bệnh nhân 'Trần Minh Tuấn' thành công (Mã: 03122026000001), hiển trị ở dưới cùng Treeview và có ghi vào cuối benh_nhan.json | Pass |
| TC03 | Check SĐT bằng Regex | Biên | Như TC02 nhưng SĐT là `091234567` (9 số, thiếu 1 số so với 10 số) | Báo lỗi sai định dạng SĐT, không add dòng vào Treeview, không ghi vào file JSON | Display box thông báo "SĐT phải gồm 10 chữ số và bắt đầu bằng số 0." và không benh_nhan.json không thay đổi | Pass |
| TC04 | Check trùng mã khi add bệnh nhân | Unvalid | Như TC02 nhưng nhập số BHYT trùng với một bệnh nhân đã có trong `benh_nhan.json` | Báo số BHYT existed, không add bản ghi, data cũ giữ nguyên | Khi tạo hồ sơ bệnh nhân mới với mã BHYT đã tồn tại, hệ thống vẫn ghi nhận và add vào Treeview, benh_nhan.json | Failed |
| TC05 | Tìm kiếm bệnh nhân | Valid | Chọn tiêu chí "SĐT", nhập đầy đủ SĐT của một bệnh nhân có sẵn, bấm Tìm; sau đó xóa ô tìm kiếm | Treeview chỉ hiện đúng 1 bệnh nhân đó; xóa ô tìm kiếm thì hiện lại toàn bộ danh sách | Kết quả thực tế hoạt động đúng như kết quả kì vọng | Pass |
| TC06 | Cập nhật bệnh nhân (Update) | Valid | Chọn một bệnh nhân trên Treeview, đổi tiền sử bệnh thành `Hen suyễn`, bấm Lưu, sau đó thoát và mở lại ứng dụng | Treeview hiện giá trị mới, `benh_nhan.json` được ghi lại với giá trị mới, các trường khác của bệnh nhân không đổi, mở lại vẫn thấy giá trị mới | Một box hiện lên kèm text "Cập nhật thông tin bệnh nhân "<tên bệnh nhân>" thành công!", benh_nhan.json ghi nhận giá trị mới và Treeview khi chạy lại ứng dụng vẫn lưu tiền sử bệnh "Hen suyễn" | Pass |
| TC07 | Xóa bệnh nhân (Delete) | Valid | Chọn một bệnh nhân chưa có lịch hẹn, bấm Xóa; lần đầu chọn "Không", lần hai chọn "Có" trong hộp thoại xác nhận | Hộp thoại confirm xuất hiện; chọn "Không" thì không xóa; chọn "Có" thì bệnh nhân biến mất khỏi Treeview và khỏi `benh_nhan.json` | Kết quả thực tế hoạt động đúng như kết quả kì vọng | Pass |
| TC08 | Check trùng lịch bác sĩ | Unvalid | Đã có lịch hẹn của bác sĩ A ngày D lúc 08:00 (thời lượng mặc định 30 phút). Đặt lịch khác cho cùng bác sĩ A, cùng ngày D, lúc 08:15 | Báo trùng lịch bác sĩ, không tạo lịch hẹn mới, `lich_hen.json` không đổi | Hiện frame kèm label thông báo trùng lịch (cụ thể: Bác sĩ đã có lịch hẹn khác vào lúc 8:00) và dù bấm Đặt lịch thì cũng không ghi nhận bất kì thay đổi | Pass |
| TC09 | Đọc file JSON bị lỗi | Unvalid | Sao lưu `data/benh_nhan.json`, sau đó sửa file thành nội dung sai (xóa dấu `]` cuối hoặc để file rỗng), rồi mở ứng dụng | Ứng dụng không dừng đột ngột (không hiện traceback), có thông báo rõ file data bị lỗi, file gốc không bị ghi đè mất; có thể khôi phục bằng bản sao lưu hoặc `tao_du_lieu_mau` | Ứng dụng vẫn chạy bình thường nhưng Treeview bệnh nhân trống và không có thông báo rõ benh_nhan.json bị lỗi | Failed |
| TC10 | Thống kê khi chưa có data | Biên | Dùng data chưa có phiếu khám nào, mở tab Thống kê | Hiện lượt khám = 0 và doanh thu = 0, biểu đồ Canvas trống hoặc có thông báo chưa có data, không phát sinh lỗi chia cho 0 | 4 Canvas đều chỉ display text "Chưa có dữ liệu" bất chấp việc dùng filter để xem các năm và khoảng ngày khác | Pass |

<!-- ## Ghi chú

- Quy ước data dùng trong table theo data mẫu của nhóm: SĐT 10 số bắt đầu bằng `0`, số BHYT 13 số. Nếu Regex của nhóm khác thì sửa lại Input ở TC02, TC03 cho khớp.
- Nếu thông báo lỗi cụ thể đã được chốt trong code, ghi nguyên văn thông báo đó vào cột Kết quả mong đợi.
- TC09 làm hỏng data: luôn sao lưu `data/benh_nhan.json` trước và khôi phục sau khi test. 
xoá mớ ghi chú này khi làm xong bảng testcase-->
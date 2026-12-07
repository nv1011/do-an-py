# Hệ thống quản lý lịch khám phòng khám nhỏ

Đồ án Python – Đề tài 13. Ứng dụng Tkinter theo hướng đối tượng, lưu dữ liệu bằng file JSON.
Quản lý bệnh nhân, bác sĩ, lịch hẹn, phiếu khám, thanh toán và thống kê lượt khám, doanh thu.

## Thành viên nhóm

| Thành viên | MSSV | Vai trò | Phần việc chính | File/Thư mục chính |
|--------|------|------|-----------------|---------|
| Hoàng Thiên Khải (Nhóm trưởng) | 2001250224 | Dữ liệu và backend | Thiết kế lớp và JSON, đọc/ghi JSON an toàn, các lớp quản lý, kiểm tra trùng lịch, đăng nhập/băm mật khẩu/phân quyền, Regex | `models/`, `services/quan_ly_*.py`, `services/json_store.py`, `utils/validators.py` |
| Lê Khải Phàm | 2001250399 | Giao diện Tkinter | Cửa sổ chính, menu, các tab (Treeview, form), DateEntry, AppointmentCard, biểu đồ Canvas, hộp thoại xác nhận, đăng nhập | `views/`, `config.py` (phần giao diện) |
| Vũ Phương Nam | 2001250342 | Tích hợp, dữ liệu, kiểm thử, tài liệu | Gọi API địa chỉ, sinh dữ liệu mẫu, thống kê và xuất báo cáo CSV/JSON, bảng kiểm thử, quản lý Git, đóng gói PyInstaller, báo cáo và slide | `services/api_dia_chi.py`, `services/thong_ke.py`, `services/tao_du_lieu_mau.py`, `tests/`, `docs/` |

Bảng phân công và tỷ lệ đóng góp chi tiết nằm trong báo cáo.

## Yêu cầu

- Windows 10/11.
- Python 3.10 trở lên (mã nguồn dùng cú pháp kiểu `str | None`). Nhóm phát triển và kiểm thử trên Python 3.14. Tkinter đi kèm bộ cài Python từ python.org.
- Các thư viện phụ thuộc nằm trong `requirements.txt`.
- Chỉ cần kết nối Internet khi tải lại danh mục tỉnh/thành, phường/xã từ API (xem mục "Khởi tạo lại dữ liệu mẫu").

## Cách 1: chạy bản đóng gói (không cần cài Python)

1. Giải nén toàn bộ file `PhongKham_vX.zip` vào một thư mục bất kỳ.
2. Chạy `PhongKham\PhongKham.exe`.

- Không tách riêng file `.exe` ra khỏi thư mục: nó cần thư mục `_internal` và `data` nằm cạnh.
- Dữ liệu được đọc và ghi trong thư mục `data` cạnh file `.exe`.
- Nếu Windows SmartScreen cảnh báo (file chưa được ký số): chọn **More info** rồi **Run anyway**.

## Cách 2: chạy từ mã nguồn

Mở terminal tại thư mục gốc dự án (nơi có `main.py`).

**PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Nếu PowerShell chặn script kích hoạt, chạy `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` rồi kích hoạt lại.

**CMD:** dùng `.venv\Scripts\activate.bat` thay cho dòng kích hoạt. **Git Bash:** `source .venv/Scripts/activate`.

## Tài khoản dùng thử

| Vai trò | Tên đăng nhập | Mật khẩu |
|---------|---------------|----------|
| Quản trị viên (`admin`) | admin | admin123 |
| Lễ tân (`le_tan`) | letan | letan123 |

Mật khẩu trong `data/tai_khoan.json` được lưu dạng băm, không lưu nguyên văn.

| Chức năng | Quản trị viên | Lễ tân |
|-----------|:-------------:|:------:|
| Xem bệnh nhân, bác sĩ | ✓ | ✓ |
| Thêm bệnh nhân, đặt/sửa/hủy lịch hẹn | ✓ | ✓ |
| Sửa, xóa hồ sơ bệnh nhân; quản lý bác sĩ và tài khoản | ✓ | ✗ |
| Tạo phiếu khám, thêm dịch vụ | ✓ | ✓ |
| Hoàn tất khám, kê đơn | ✓ | ✗ |
| Thu tiền thanh toán | ✓ | ✓ |
| Thống kê và xuất báo cáo CSV | ✓ | ✗ |

## Khởi tạo lại dữ liệu mẫu

Thư mục `data/` đã có dữ liệu mẫu để chạy ngay. Khi file bị xóa hoặc hỏng:

| Cần làm gì | Lệnh (chạy ở thư mục gốc) |
|------------|---------------------------|
| Lấy lại toàn bộ dữ liệu mẫu từ Git | `git checkout -- data` |
| Sinh lại bác sĩ và bệnh nhân ngẫu nhiên (`bac_si.json`, `benh_nhan.json`) | `python -m services.tao_du_lieu_mau` |
| Tải lại danh mục tỉnh/thành, phường/xã từ API (`tinh_thanh.json`) | `python -m services.quan_ly_dia_chi` |

- Lệnh `tao_du_lieu_mau` sao lưu file cũ vào `backup/` trước khi ghi đè.
- Khi một file JSON bị hỏng, ứng dụng không dừng đột ngột: bản sao file hỏng được lưu vào `backup/` và danh sách tạm để trống.

## Cấu trúc thư mục

| Thư mục / file | Nội dung |
|----------------|----------|
| `main.py` | Điểm khởi động ứng dụng |
| `config.py` | Đường dẫn, hằng số, màu sắc, font, quy ước ca trực |
| `models/` | Lớp dữ liệu (bệnh nhân, bác sĩ, lịch hẹn, phiếu khám, tài khoản...) |
| `services/` | Lớp quản lý nghiệp vụ, đọc/ghi JSON (`json_store.py`), gọi API (`api_dia_chi.py`), thống kê (`thong_ke.py`), sinh dữ liệu mẫu |
| `views/` | Giao diện Tkinter, các tab và widget tùy biến (`views/widgets/`) |
| `utils/` | Hàm kiểm tra dữ liệu (Regex) và hàm dùng chung |
| `data/` | Dữ liệu JSON của ứng dụng |
| `backup/` | Bản sao lưu tự động (không đưa lên Git) |
| `tests/` | Kiểm thử tự động |
| `docs/` | Tài liệu thiết kế, hợp đồng hàm, bảng kiểm thử, hướng dẫn build |
| `PhongKham.spec` | Cấu hình đóng gói PyInstaller |

## Kiểm thử

```powershell
python -m unittest discover -s tests
```

Bảng các trường hợp kiểm thử (đầu vào, kết quả mong đợi, kết quả thực tế, trạng thái) nằm ở `docs/bang_kiem_thu.md`.

## Đóng gói lại file .exe

Xem `docs/huong_dan_build_exe.md`. Tóm tắt: chạy `.\build.ps1` tại thư mục gốc; kết quả nằm ở `dist\PhongKham`.

## Nguồn dữ liệu, thư viện và công cụ tham khảo

- Danh mục tỉnh/thành, phường/xã: API công khai `https://tinhthanhpho.com/api/v1`, lưu vào `data/tinh_thanh.json`.
- Thư viện bên thứ ba: xem `requirements.txt` (ví dụ `requests` để gọi API).
- Công cụ AI đã dùng trong quá trình làm: Claude, Gemini, ChatGPT. Chi tiết trong báo cáo (mục "Công cụ AI").
- Nhóm đã đọc, kiểm tra và chịu trách nhiệm về toàn bộ mã nguồn nộp.
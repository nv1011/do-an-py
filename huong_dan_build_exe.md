# Building file .exe instruction (PyInstaller, `--onedir` mode)

Markdown này mô tả khi nào phải build lại ứng dụng và các bước build từ đầu đến khi đóng gói bản phát hành.
Mọi lệnh chạy trong **PowerShell**, tại **folder gốc** (nơi có `main.py` và `config.py`).

## 1. Nguyên tắc cần nhớ

1. File `.exe` **không đọc lại** các file `.py` trong repo. Toàn bộ code được đóng băng vào `PhongKham.exe` và thư mục `_internal` lúc build. Sửa code xong mà không build lại thì exe vẫn chạy code cũ.
2. Thư mục `data` thì ngược lại: ứng dụng đọc và ghi trực tiếp ở `data\` nằm **cạnh file exe**, không cần build lại khi đổi dữ liệu.
3. `dist\` là thư mục dùng một lần. Lệnh build có cờ `--noconfirm` sẽ **xóa toàn bộ `dist\PhongKham` cũ** (kể cả `data` và `backup` đã chép vào đó). Dữ liệu thật luôn nằm trong `data\` của dự án, và phải chép lại sau mỗi lần build.

## 2. Các loại thay đổi trong repo và việc cần làm

| Type of change | Example | Cần build lại? | Việc cần làm |
|---------------|-------|:--------------:|--------------|
| Code Python | Mọi file `.py` trong `services/`, `models/`, `views/`, `utils/`, `main.py` | Có | Chạy test, rồi build lại |
| Configure | `config.py` (color, font, hằng số, file path) | Có | Build lại (đây cũng là code) |
| Thư viện | Sửa `requirements.txt`, thêm thư viện mới | Có | `python -m pip install -r requirements.txt`, build lại; nếu thiếu module thì thêm `--hidden-import` |
| Tài nguyên đóng gói | Icon, ảnh khai báo trong `datas` của file `.spec` | Có | Sửa `PhongKham.spec`, build lại bằng spec |
| Cấu hình build | Sửa `PhongKham.spec`, `build.ps1` | Có | Build lại |
| Dữ liệu | File `.json` trong `data/` | Không | Chép vào `data\` cạnh exe (xem mục 7) |
| Cấu trúc dữ liệu | Thêm hoặc đổi tên khóa JSON (ví dụ thêm trường vào `PhieuKham`) | Có (vì đổi code) | Build lại và tạo lại dữ liệu mẫu hoặc chuyển đổi dữ liệu cũ |
| Tài liệu | `.md`, `docs/`, bảng kiểm thử, README | Không | Không làm gì, các file này không nằm trong exe |
| Kiểm thử | Mọi file trong `tests/` | Không | Chạy test, không cần build |
| Thư mục hệ thống | `.gitignore`, `.gitkeep`, `backup/` | Không | Không làm gì |

## 3. Chuẩn bị mã nguồn (làm một lần)

Ứng dụng chỉ đọc đúng `data\` cạnh exe khi mọi đường dẫn đều dựa vào `config.py`.

- [ ] `config.py` tính `BASE_DIR` theo kiểu nhận biết bản đóng gói:

```python
import sys

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent
```

- [ ] `services/json_store.py` lấy thư mục từ config, không tự tính từ `__file__`:

```python
from config import DATA_DIR, BACKUP_DIR

DATA_MAC_DINH = DATA_DIR
BACKUP_MAC_DINH = BACKUP_DIR
```

- [ ] `services/quan_ly_dia_chi.py` dùng `FILE_TINH_THANH` từ config (file thật là `tinh_thanh.json`, gạch dưới).
- [ ] Không còn đường dẫn tính từ `__file__` trong code chạy thật (trừ `config.py`). Kiểm tra bằng:

```powershell
git grep -n "__file__"
```

Kết quả chỉ được còn `config.py` và các file trong `tests/`.

## 4. Chuẩn bị môi trường (làm một lần trên mỗi máy)

```powershell
python -m pip install -r requirement.txt
python -m pip install -U pyinstaller
python -m PyInstaller --version
```

- Nếu dùng môi trường ảo, kích hoạt trước (`.\.venv\Scripts\Activate.ps1`) và cài, build trong cùng một môi trường.
- Gọi bằng `python -m PyInstaller` (chữ P và I viết hoa) để không phụ thuộc biến môi trường PATH.

## 5. File `build.ps1` (đặt ở thư mục gốc)

```powershell
param([switch]$Console)

$ten = "PhongKham"
$tuyChon = @("--noconfirm", "--clean", "--onedir", "--name", $ten)
if (-not $Console) { $tuyChon += "--windowed" }

python -m PyInstaller @tuyChon main.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "Build loi, dung lai."
    exit 1
}

Remove-Item "dist\$ten\data" -Recurse -Force -ErrorAction SilentlyContinue
Copy-Item data -Destination "dist\$ten" -Recurse
Write-Host "Xong: dist\$ten\$ten.exe"
```

- `.\build.ps1 -Console`: bản thử, **có** cửa sổ console để đọc thông báo lỗi.
- `.\build.ps1`: bản cuối, ẩn console (cờ `--windowed`).
- Nếu PowerShell chặn script: `powershell -ExecutionPolicy Bypass -File .\build.ps1`.
- Script tự chép lại `data` sau khi build nên không còn lo mất dữ liệu do `--noconfirm`.

## 6. Quy trình build từng bước

### Bước 1. Kiểm tra mã nguồn
```powershell
python -m unittest discover -s tests
python main.py
```
Mọi test đạt và ứng dụng chạy bình thường từ mã nguồn thì mới build.

### Bước 2. Tạo dữ liệu mẫu sạch (chỉ khi làm bản phát hành hoặc bản nộp)
```powershell
python -m services.tao_du_lieu_mau
```
Bản nộp phải chứa bộ dữ liệu mẫu sạch, không chứa dữ liệu nhập thử. Lệnh này ghi đè `bac_si.json` và `benh_nhan.json`, bản cũ được chép vào `backup/`.

### Bước 3. Build thử có console
```powershell
.\build.ps1 -Console
```
Kết quả nằm ở `dist\PhongKham\` gồm `PhongKham.exe`, thư mục `_internal` và `data`. Thư mục `build\` và file `PhongKham.spec` cũng được tạo ra.

### Bước 4. Chạy thử exe đúng như người dùng
Mở exe **từ một thư mục khác** để chắc nó không đọc nhầm dữ liệu trong dự án:

```powershell
cd \
D:\hk3\python\do-an-py\dist\PhongKham\PhongKham.exe
```

Kiểm tra:
- [ ] Đăng nhập được, các tab hiển thị đủ.
- [ ] Danh sách bệnh nhân, bác sĩ hiện ra (đọc được `data` cạnh exe).
- [ ] Thêm một bệnh nhân, tắt rồi mở lại vẫn còn, file `dist\PhongKham\data\benh_nhan.json` đã thay đổi (không phải file trong thư mục dự án).
- [ ] Tab Thống kê và xuất báo cáo CSV hoạt động.

Dữ liệu nhập thử ở bước này nằm trong `dist\` và sẽ bị xóa ở lần build sau. Muốn thử nhiều thì chép cả thư mục `dist\PhongKham` sang nơi khác (ví dụ `D:\thu_nghiem`) rồi chạy bản sao.

### Bước 5. Build bản cuối
```powershell
.\build.ps1
```

### Bước 6. Thử lại bản cuối
Chạy lại các mục kiểm tra ở bước 4. Nếu exe mở lên rồi tắt ngay, build lại bằng `-Console` để đọc lỗi.

### Bước 7. Đóng gói để phát hành
```powershell
Compress-Archive -Path dist\PhongKham -DestinationPath PhongKham_v1.0.zip
```
Nén **cả thư mục** (có `.exe`, `_internal`, `data`), không gửi riêng file `.exe`. Đặt số phiên bản trong tên file để phân biệt các lần nộp.

### Bước 8. Lưu vào Git
- Thêm `build/` và `dist/` vào `.gitignore`; giữ `PhongKham.spec` và `build.ps1` trong repo.
- Không commit file `.zip` phát hành vào repo (nộp riêng theo yêu cầu của môn).

## 7. Cập nhật bản đang chạy mà vẫn giữ dữ liệu

Chỉ thay phần code, giữ nguyên `data\` và `backup\`. Đóng ứng dụng trước, rồi (thay `$dich` bằng thư mục đang dùng):

```powershell
$dich = "D:\PhongKham_dang_dung"
Remove-Item "$dich\_internal" -Recurse -Force
Copy-Item dist\PhongKham\_internal -Destination $dich -Recurse
Copy-Item dist\PhongKham\PhongKham.exe -Destination $dich -Force
```

- Phải thay **cả `_internal` lẫn file `.exe`** từ cùng một lần build, và xóa `_internal` cũ trước để không lẫn file hai phiên bản.
- Chỉ đổi file JSON trong `data\`: chép đúng file đó vào `data\` của bản đang chạy, **không** chép đè cả thư mục nếu đã có dữ liệu người dùng nhập.

## 8. Lỗi thường gặp

| Hiện tượng | Nguyên nhân | Cách xử lý |
|------------|-------------|------------|
| `pyinstaller` không được nhận ra | Chưa cài hoặc thư mục `Scripts` không có trong PATH | Dùng `python -m pip install -U pyinstaller` và `python -m PyInstaller ...` |
| Sửa `.py` nhưng exe vẫn như cũ | Chưa build lại, hoặc mở nhầm bản exe cũ | Chạy `.\build.ps1` rồi mở đúng `dist\PhongKham\PhongKham.exe` |
| Build xong mà `data` trống hoặc mất | Build có `--noconfirm` xóa `dist\PhongKham`, quên chép lại `data` | Dùng `build.ps1`; chép lại `data` từ thư mục dự án |
| Dữ liệu ghi vào chỗ khác, hoặc đọc từ `_internal` | Còn đường dẫn tính từ `__file__` | Làm đủ mục 3, chạy lại `git grep -n "__file__"` |
| Exe mở lên rồi tắt ngay | Lỗi lúc khởi động bị ẩn bởi `--windowed` | Build bằng `.\build.ps1 -Console` để đọc lỗi |
| `ModuleNotFoundError` khi chạy exe | PyInstaller không tự tìm thấy module | Thêm `--hidden-import tên_module` hoặc khai báo `hiddenimports` trong spec |
| Exe chạy trên máy khác thì lỗi | Chép riêng file `.exe`, thiếu `_internal` hoặc `data` | Gửi cả thư mục `PhongKham` (hoặc file zip) |
| Cờ `--windowed` không có tác dụng khi build từ spec | Khi build bằng `.spec`, các cờ dòng lệnh không còn tác dụng | Đặt `console=False` trong `EXE(...)` của file spec |
| Diệt virus hoặc SmartScreen cảnh báo | File build bằng PyInstaller hay bị báo nhầm | Ghi chú trong báo cáo; thử thêm ngoại lệ khi demo |

## 9. Checklist trước khi nộp

- [ ] Test đạt: `python -m unittest discover -s tests`.
- [ ] Đã tạo dữ liệu mẫu sạch (bước 2) trước khi build bản cuối.
- [ ] Build bằng `.\build.ps1` (không phải `-Console`) và đã thử lại exe.
- [ ] `dist\PhongKham` có đủ `PhongKham.exe`, `_internal`, `data`.
- [ ] File zip có số phiên bản, đã giải nén thử ở thư mục khác và chạy được.
- [ ] `build/` và `dist/` nằm trong `.gitignore`.
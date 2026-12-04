"""Kiểm thử ThongKe (services/thong_ke.py) bằng manager giả, không đọc hay ghi dữ liệu thật trong data/.

Chạy từ thư mục gốc dự án (một trong hai cách):
    python -m unittest tests.test_thong_ke -v
    python -m pytest tests/test_thong_ke.py -v
"""

import csv
import shutil
import sys
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from services.thong_ke import ThongKe  # noqa: E402

HOAN_THANH, DANG_KHAM = "Hoan_thanh", "Dang_kham"
DA_THANH_TOAN, CHUA_THANH_TOAN = "Da_thanh_toan", "Chua_thanh_toan"

# Mã bác sĩ: HH CC YY SSS (HH học vị, CC chuyên khoa)
BS_AN = "010120001"  # chuyên khoa 01
BS_MAI = "020220001"  # chuyên khoa 02
BS_AN_2 = "030120002"  # trùng họ tên với BS_AN, khác học vị
BS_DA_XOA = "010499999"  # không còn trong danh sách bác sĩ, chuyên khoa 04 không có trong danh mục


class BacSiGia:
    """Có đúng các thuộc tính ThongKe dùng của models.bac_si.BacSi."""

    def __init__(self, ma, ho_ten, hoc_vi):
        self.ma_dinh_danh = ma
        self.ho_ten = ho_ten
        self.hoc_vi = hoc_vi
        self.ma_chuyen_khoa = ma[2:4]


class PhieuKhamGia:
    """Có đúng các thuộc tính ThongKe dùng của models.phieu_kham.PhieuKham."""

    def __init__(
        self, ma, ngay, ma_bs, trang_thai_kham, trang_thai_thanh_toan, dich_vu
    ):
        self.ma_phieu_kham = ma
        self.ngay_kham = ngay
        self.ma_bac_si = ma_bs
        self.ma_benh_nhan = "12102026000001"
        self.trang_thai_kham = trang_thai_kham
        self.trang_thai_thanh_toan = trang_thai_thanh_toan
        self.danh_sach_dich_vu = dich_vu

    @property
    def tong_tien(self):
        return sum(
            float(d["don_gia"]) * int(d["so_luong"]) for d in self.danh_sach_dich_vu
        )


class QuanLyGia:
    """Giả lập manager chỉ có lay_tat_ca()."""

    def __init__(self, danh_sach):
        self._ds = danh_sach

    def lay_tat_ca(self):
        return list(self._ds)


class KhoGia:
    """Giả lập JsonStore: doc_file(tên file) trả về list đã cho sẵn."""

    def __init__(self, du_lieu):
        self._du_lieu = du_lieu

    def doc_file(self, duong_dan):
        return list(self._du_lieu.get(Path(str(duong_dan)).name, []))


def dv(don_gia, so_luong=1):
    return [{"don_gia": don_gia, "so_luong": so_luong}]


def tao_phieu():
    return [
        PhieuKhamGia(
            "PK001", date(2026, 1, 10), BS_AN, HOAN_THANH, DA_THANH_TOAN, dv(150000)
        ),
        PhieuKhamGia(
            "PK002", date(2026, 1, 20), BS_AN, HOAN_THANH, CHUA_THANH_TOAN, dv(300000)
        ),
        PhieuKhamGia(
            "PK003", date(2026, 2, 5), BS_MAI, DANG_KHAM, CHUA_THANH_TOAN, dv(100000)
        ),
        PhieuKhamGia(
            "PK004", date(2026, 2, 15), BS_MAI, HOAN_THANH, DA_THANH_TOAN, dv(200000, 2)
        ),
        PhieuKhamGia(
            "PK005", date(2025, 12, 31), BS_AN, HOAN_THANH, DA_THANH_TOAN, dv(999000)
        ),  # ngoài năm 2026
        PhieuKhamGia(
            "PK006", date(2026, 12, 31), BS_MAI, HOAN_THANH, DA_THANH_TOAN, dv(100000)
        ),  # biên cuối năm
        PhieuKhamGia(
            "PK007", date(2026, 3, 1), BS_DA_XOA, HOAN_THANH, CHUA_THANH_TOAN, dv(50000)
        ),
        PhieuKhamGia(
            "PK008", date(2026, 3, 2), BS_AN_2, HOAN_THANH, DA_THANH_TOAN, []
        ),  # đã thanh toán, 0 dịch vụ
    ]


def tao_bac_si():
    return [
        BacSiGia(BS_AN, "Nguyễn Văn An", "TS"),
        BacSiGia(BS_MAI, "Lê Thị Mai", "ThS"),
        BacSiGia(BS_AN_2, "Nguyễn Văn An", "BS"),
    ]


DANH_MUC_KHOA = [
    {"ma_chuyen_khoa": "01", "ten_chuyen_khoa": "Nội khoa"},
    {"ma_chuyen_khoa": "02", "ten_chuyen_khoa": "Ngoại khoa"},
    {"ma_chuyen_khoa": "03"},  # thiếu tên -> bị bỏ qua
    {"ten_chuyen_khoa": "Thiếu mã"},  # thiếu mã -> bị bỏ qua
]


class ThongKeTestCase(unittest.TestCase):
    def setUp(self):
        self.tk = self.tao_thong_ke()

    @staticmethod
    def tao_thong_ke(ds_phieu=None, ds_bac_si=None, danh_muc=None):
        kho = KhoGia(
            {"chuyen_khoa.json": DANH_MUC_KHOA if danh_muc is None else danh_muc}
        )
        return ThongKe(
            QuanLyGia(tao_phieu() if ds_phieu is None else ds_phieu),
            QuanLyGia(tao_bac_si() if ds_bac_si is None else ds_bac_si),
            kho,
            ten_file_chuyen_khoa="chuyen_khoa.json",
        )


class TestKhoiTao(ThongKeTestCase):
    def test_danh_muc_chuyen_khoa_bo_qua_ban_ghi_thieu_khoa(self):
        self.assertEqual(self.tk._ten_khoa, {"01": "Nội khoa", "02": "Ngoại khoa"})

    def test_khong_co_du_lieu_van_khoi_tao_duoc(self):
        tk = self.tao_thong_ke(ds_phieu=[], ds_bac_si=[], danh_muc=[])
        self.assertEqual(
            tk.thong_ke_theo_thang(2026)[1], {"luot_kham": 0, "doanh_thu": 0.0}
        )


class TestTheoThang(ThongKeTestCase):
    def test_du_12_thang(self):
        self.assertEqual(list(self.tk.thong_ke_theo_thang(2026)), list(range(1, 13)))

    def test_phieu_chua_thanh_toan_khong_tinh_doanh_thu(self):
        self.assertEqual(
            self.tk.thong_ke_theo_thang(2026)[1],
            {"luot_kham": 2, "doanh_thu": 150000.0},
        )

    def test_phieu_dang_kham_khong_tinh_luot_kham(self):
        self.assertEqual(
            self.tk.thong_ke_theo_thang(2026)[2],
            {"luot_kham": 1, "doanh_thu": 400000.0},
        )

    def test_phieu_da_thanh_toan_khong_co_dich_vu_doanh_thu_bang_0(self):
        self.assertEqual(
            self.tk.thong_ke_theo_thang(2026)[3], {"luot_kham": 2, "doanh_thu": 0.0}
        )

    def test_ngay_bien_31_12_tinh_vao_nam_do(self):
        self.assertEqual(
            self.tk.thong_ke_theo_thang(2026)[12],
            {"luot_kham": 1, "doanh_thu": 100000.0},
        )

    def test_phieu_nam_khac_khong_lan_sang(self):
        tong = sum(v["luot_kham"] for v in self.tk.thong_ke_theo_thang(2026).values())
        self.assertEqual(tong, 6)

    def test_nam_khong_co_du_lieu_tat_ca_bang_0(self):
        for v in self.tk.thong_ke_theo_thang(2024).values():
            self.assertEqual(v, {"luot_kham": 0, "doanh_thu": 0.0})

    def test_doanh_thu_la_float(self):
        self.assertIsInstance(self.tk.thong_ke_theo_thang(2026)[1]["doanh_thu"], float)

    def test_doanh_thu_theo_thang(self):
        ket_qua = self.tk.thong_ke_doanh_thu_theo_thang(2026)
        self.assertEqual(list(ket_qua), list(range(1, 13)))
        self.assertEqual(ket_qua[2], 400000.0)


class TestTheoNgay(ThongKeTestCase):
    def test_so_ngay_cua_thang(self):
        self.assertEqual(len(self.tk.thong_ke_theo_ngay(2026, 1)), 31)
        self.assertEqual(len(self.tk.thong_ke_theo_ngay(2026, 2)), 28)
        self.assertEqual(len(self.tk.thong_ke_theo_ngay(2028, 2)), 29)  # năm nhuận

    def test_ngay_co_du_lieu_va_ngay_trong(self):
        ket_qua = self.tk.thong_ke_theo_ngay(2026, 1)
        self.assertEqual(ket_qua[10], {"luot_kham": 1, "doanh_thu": 150000.0})
        self.assertEqual(ket_qua[11], {"luot_kham": 0, "doanh_thu": 0.0})


class TestTheoBacSi(ThongKeTestCase):
    TU, DEN = date(2026, 1, 1), date(2026, 12, 31)

    def test_cung_ho_ten_khac_hoc_vi_la_hai_bac_si_rieng(self):
        ket_qua = self.tk.thong_ke_luot_kham_theo_bac_si(self.TU, self.DEN)
        self.assertEqual(ket_qua["TS. Nguyễn Văn An"], 2)
        self.assertEqual(ket_qua["BS. Nguyễn Văn An"], 1)

    def test_tong_luot_chi_tinh_phieu_hoan_thanh_trong_khoang(self):
        ket_qua = self.tk.thong_ke_luot_kham_theo_bac_si(self.TU, self.DEN)
        self.assertEqual(sum(ket_qua.values()), 6)

    def test_trung_hoan_toan_hoc_vi_va_ho_ten_van_khong_bi_gop(self):
        ds_bs = [
            BacSiGia(BS_AN, "Nguyễn Văn An", "TS"),
            BacSiGia(BS_AN_2, "Nguyễn Văn An", "TS"),
        ]
        ds_pk = [
            PhieuKhamGia(
                "PK001", date(2026, 1, 1), BS_AN, HOAN_THANH, CHUA_THANH_TOAN, dv(1)
            ),
            PhieuKhamGia(
                "PK002", date(2026, 1, 2), BS_AN_2, HOAN_THANH, CHUA_THANH_TOAN, dv(1)
            ),
            PhieuKhamGia(
                "PK003", date(2026, 1, 3), BS_AN_2, HOAN_THANH, CHUA_THANH_TOAN, dv(1)
            ),
        ]
        ket_qua = self.tao_thong_ke(ds_pk, ds_bs).thong_ke_luot_kham_theo_bac_si(
            self.TU, self.DEN
        )
        self.assertEqual(
            ket_qua, {f"TS. Nguyễn Văn An ({BS_AN_2})": 2, "TS. Nguyễn Văn An": 1}
        )

    def test_sap_giam_dan_dung_ca_khi_thu_tu_ban_dau_la_tang_dan(self):
        ds_bs = [
            BacSiGia(BS_AN, "An", "TS"),
            BacSiGia(BS_MAI, "Mai", "ThS"),
        ]  # An 0 ca, Mai 2 ca
        ds_pk = [
            PhieuKhamGia(
                f"PK00{i}", date(2026, 1, i), BS_MAI, HOAN_THANH, CHUA_THANH_TOAN, dv(1)
            )
            for i in (1, 2)
        ]
        ket_qua = self.tao_thong_ke(ds_pk, ds_bs).thong_ke_luot_kham_theo_bac_si(
            self.TU, self.DEN
        )
        self.assertEqual(list(ket_qua.items()), [("ThS. Mai", 2), ("TS. An", 0)])

    def test_bac_si_da_xoa_hien_ma(self):
        self.assertEqual(
            self.tk.thong_ke_luot_kham_theo_bac_si(self.TU, self.DEN)[BS_DA_XOA], 1
        )

    def test_sap_giam_dan(self):
        gia_tri = list(
            self.tk.thong_ke_luot_kham_theo_bac_si(self.TU, self.DEN).values()
        )
        self.assertEqual(gia_tri, sorted(gia_tri, reverse=True))

    def test_khoang_mot_ngay_la_truong_hop_bien(self):
        ket_qua = self.tk.thong_ke_luot_kham_theo_bac_si(
            date(2026, 1, 10), date(2026, 1, 10)
        )
        self.assertEqual(sum(ket_qua.values()), 1)
        self.assertEqual(ket_qua["ThS. Lê Thị Mai"], 0)  # bác sĩ không có ca vẫn hiện

    def test_tu_ngay_lon_hon_den_ngay_khong_loi_ket_qua_bang_0(self):
        ket_qua = self.tk.thong_ke_luot_kham_theo_bac_si(
            date(2026, 5, 1), date(2026, 1, 1)
        )
        self.assertEqual(set(ket_qua.values()), {0})

    def test_nhan_datetime(self):
        ket_qua = self.tk.thong_ke_luot_kham_theo_bac_si(
            datetime(2026, 1, 1), datetime(2026, 12, 31)
        )
        self.assertEqual(sum(ket_qua.values()), 6)

    def test_khong_co_du_lieu_van_liet_ke_bac_si_voi_so_0(self):
        tk = self.tao_thong_ke(ds_phieu=[])
        ket_qua = tk.thong_ke_luot_kham_theo_bac_si(self.TU, self.DEN)
        self.assertEqual(len(ket_qua), 3)
        self.assertEqual(set(ket_qua.values()), {0})


class TestCoCauChuyenKhoa(ThongKeTestCase):
    def test_gom_theo_ten_chuyen_khoa(self):
        ket_qua = self.tk.thong_ke_co_cau_chuyen_khoa(
            date(2026, 1, 1), date(2026, 12, 31)
        )
        # Nội khoa: PK001, PK002 (BS_AN) + PK008 (BS_AN_2, cùng mã khoa 01) = 3
        # Ngoại khoa: PK004, PK006 (BS_MAI) = 2; Khác: PK007 (bác sĩ đã xóa, khoa 04 không có danh mục) = 1
        self.assertEqual(ket_qua, {"Nội khoa": 3, "Ngoại khoa": 2, "Khác": 1})

    def test_sap_giam_dan(self):
        gia_tri = list(
            self.tk.thong_ke_co_cau_chuyen_khoa(
                date(2026, 1, 1), date(2026, 12, 31)
            ).values()
        )
        self.assertEqual(gia_tri, sorted(gia_tri, reverse=True))

    def test_sap_giam_dan_dung_ca_khi_thu_tu_ban_dau_la_tang_dan(self):
        ds_pk = [
            PhieuKhamGia(
                "PK001", date(2026, 1, 1), BS_AN, HOAN_THANH, CHUA_THANH_TOAN, dv(1)
            ),  # Nội khoa 1
            PhieuKhamGia(
                "PK002", date(2026, 1, 2), BS_MAI, HOAN_THANH, CHUA_THANH_TOAN, dv(1)
            ),  # Ngoại khoa 2
            PhieuKhamGia(
                "PK003", date(2026, 1, 3), BS_MAI, HOAN_THANH, CHUA_THANH_TOAN, dv(1)
            ),
        ]
        ket_qua = self.tao_thong_ke(ds_pk).thong_ke_co_cau_chuyen_khoa(
            date(2026, 1, 1), date(2026, 12, 31)
        )
        self.assertEqual(list(ket_qua.items()), [("Ngoại khoa", 2), ("Nội khoa", 1)])

    def test_khoang_ngay_khong_co_phieu_tra_ve_rong(self):
        self.assertEqual(
            self.tk.thong_ke_co_cau_chuyen_khoa(date(2020, 1, 1), date(2020, 1, 2)), {}
        )


class TestThamSoSai(ThongKeTestCase):
    def test_nam_hoac_thang_sai_nem_value_error(self):
        truong_hop = {
            "nam None": lambda: self.tk.thong_ke_theo_thang(None),
            "nam 0": lambda: self.tk.thong_ke_theo_thang(0),
            "nam True": lambda: self.tk.thong_ke_theo_thang(True),
            "nam chuoi": lambda: self.tk.thong_ke_theo_thang("2026"),
            "thang 13": lambda: self.tk.thong_ke_theo_ngay(2026, 13),
            "thang 0": lambda: self.tk.thong_ke_theo_ngay(2026, 0),
        }
        for ten, ham in truong_hop.items():
            with self.subTest(ten):
                with self.assertRaises(ValueError):
                    ham()

    def test_ngay_khong_phai_date_nem_value_error(self):
        with self.assertRaises(ValueError):
            self.tk.thong_ke_luot_kham_theo_bac_si(None, date.today())
        with self.assertRaises(ValueError):
            self.tk.thong_ke_co_cau_chuyen_khoa(date.today(), "2026-01-01")


class TestXuatCsv(ThongKeTestCase):
    def setUp(self):
        super().setUp()
        patcher = patch("services.thong_ke.THEM_DONG_SEP_CHO_EXCEL", True)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.thu_muc = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.thu_muc, ignore_errors=True)
        self.file_csv = self.thu_muc / "bao_cao.csv"

    def doc_dong(self):
        with open(self.file_csv, encoding="utf-8-sig", newline="") as f:
            return list(csv.reader(f))

    def xuat_thang_1_2(self):
        return self.tk.xuat_bao_cao_csv(
            str(self.file_csv), date(2026, 1, 1), date(2026, 2, 28)
        )

    def test_xuat_thanh_cong(self):
        ok, thong_diep = self.xuat_thang_1_2()
        self.assertTrue(ok)
        self.assertIn("4 phiếu khám", thong_diep)

    def test_file_co_bom_va_dong_sep_cho_excel(self):
        self.xuat_thang_1_2()
        self.assertEqual(self.file_csv.read_bytes()[:3], b"\xef\xbb\xbf")
        with open(self.file_csv, encoding="utf-8-sig") as f:
            self.assertEqual(f.readline().strip(), "sep=,")

    def test_co_the_tat_dong_sep(self):
        with patch("services.thong_ke.THEM_DONG_SEP_CHO_EXCEL", False):
            self.xuat_thang_1_2()
        self.assertEqual(self.doc_dong()[0][0], "Mã phiếu")

    def test_noi_dung_cac_dong(self):
        self.xuat_thang_1_2()
        dong = self.doc_dong()  # dong[0] là "sep=,", dong[1] là tiêu đề
        self.assertEqual(len(dong[1]), 8)
        self.assertEqual(
            [r[0] for r in dong[2:6]], ["PK001", "PK002", "PK003", "PK004"]
        )  # sắp theo ngày
        self.assertEqual(
            dong[5],
            [
                "PK004",
                "15/02/2026",
                "12102026000001",
                "ThS. Lê Thị Mai",
                "Ngoại khoa",
                "Hoàn thành",
                "Đã thanh toán",
                "400000",
            ],
        )
        self.assertEqual(dong[4][5:7], ["Đang khám", "Chưa thanh toán"])

    def test_dong_tong_cuoi_file(self):
        self.xuat_thang_1_2()
        self.assertEqual(
            self.doc_dong()[-4:],
            [
                ["Từ ngày", "01/01/2026"],
                ["Đến ngày", "28/02/2026"],
                ["Tổng lượt khám", "3"],
                ["Tổng doanh thu", "550000"],
            ],
        )

    def test_khoang_ngay_khong_co_phieu_van_xuat_duoc(self):
        ok, _ = self.tk.xuat_bao_cao_csv(
            str(self.file_csv), date(2020, 1, 1), date(2020, 1, 2)
        )
        self.assertTrue(ok)
        self.assertEqual(
            self.doc_dong()[-2:], [["Tổng lượt khám", "0"], ["Tổng doanh thu", "0"]]
        )

    def test_tu_ngay_lon_hon_den_ngay(self):
        self.assertEqual(
            self.tk.xuat_bao_cao_csv(
                str(self.file_csv), date(2026, 5, 1), date(2026, 1, 1)
            ),
            (False, "Khoảng ngày không hợp lệ!"),
        )
        self.assertFalse(self.file_csv.exists())

    def test_duong_dan_rong(self):
        self.assertEqual(
            self.tk.xuat_bao_cao_csv("", date(2026, 1, 1), date(2026, 1, 2)),
            (False, "Chưa chọn đường dẫn file xuất!"),
        )

    def test_ngay_khong_hop_le_tra_ve_false_khong_nem_loi(self):
        self.assertEqual(
            self.tk.xuat_bao_cao_csv(str(self.file_csv), None, date(2026, 1, 2)),
            (False, "Từ ngày phải là kiểu date!"),
        )

    def test_thu_muc_khong_ton_tai_tra_ve_false(self):
        duong_dan = self.thu_muc / "khong_ton_tai" / "x.csv"
        ok, thong_diep = self.tk.xuat_bao_cao_csv(
            str(duong_dan), date(2026, 1, 1), date(2026, 1, 2)
        )
        self.assertFalse(ok)
        self.assertTrue(thong_diep.startswith("Không ghi được file"))


if __name__ == "__main__":
    unittest.main()

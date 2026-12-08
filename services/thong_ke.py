"""thong ke luot kham va doanh thu (admin-only, an tab thong ke voi cac role khac).

quy chuan tinh toan (docs/hop_dong_ham.md, mục 2.6):
- luot kham: so phieu trang_thai_kham == "Hoan_thanh", tinh theo ngay_kham.
- doanh thu: tong tien cac phieu trang_thai_thanh_toan == "Da_thanh_toan", tinh theo ngay_kham.
"""

import calendar
import csv
from datetime import date, datetime

from config import DINH_DANG_NGAY, FILE_CHUYEN_KHOA
from services.json_store import JsonStore
from services.quan_ly_bac_si import QuanLyBacSi
from services.quan_ly_phieu_kham import QuanLyPhieuKham

HOAN_THANH = "Hoan_thanh"
DANG_KHAM = "Dang_kham"
DA_THANH_TOAN = "Da_thanh_toan"
CHUA_THANH_TOAN = "Chua_thanh_toan"

NHAN_TRANG_THAI_KHAM = {DANG_KHAM: "Đang khám", HOAN_THANH: "Hoàn thành"}
NHAN_TRANG_THAI_THANH_TOAN = {
    CHUA_THANH_TOAN: "Chưa thanh toán",
    DA_THANH_TOAN: "Đã thanh toán",
}

TEN_KHOA_KHAC = "Khác"
# BacSi.hoc_vi return "khac" khi ma hoc vi ko co trong config.HOC_VI
HOC_VI_KHONG_RO = "Không rõ"

# neu excel dung ';' lam seperator se gop moi column vao 1 o
# neu file CSV dung ','. line "sep=," o dau file buoc excel dung ','.
THEM_DONG_SEP_CHO_EXCEL = True


class ThongKe:
    """thong ke luot kham, doanh thu, co cau chuyen khoa và xuat CSV từ data phieu kham."""

    def __init__(
        self,
        ql_phieu_kham=None,
        ql_bac_si=None,
        json_store=None,
        ten_file_chuyen_khoa=FILE_CHUYEN_KHOA,
    ):
        """claim created managers de dung chung data voi cac other tabs.

        none params se dc tao moi tu json_store (or default JsonStore).
        ten_file_chuyen_khoa file category chuyen khoa (default lay tu config).
        """
        self.store = json_store or JsonStore()
        self.ten_file_chuyen_khoa = ten_file_chuyen_khoa
        self.ql_phieu_kham = (
            ql_phieu_kham if ql_phieu_kham is not None else QuanLyPhieuKham(self.store)
        )
        self.ql_bac_si = ql_bac_si if ql_bac_si is not None else QuanLyBacSi(self.store)
        self._ten_khoa = {}
        self.nap_danh_muc_chuyen_khoa()

    def nap_danh_muc_chuyen_khoa(self):
        """load chuyen_khoa.json va lap tablr {ma chuyen khoa: ten chuyen khoa}; ban ghi thieu key dc skip"""
        self._ten_khoa = {}
        for d in self.store.doc_file(self.ten_file_chuyen_khoa):
            ma = str(d.get("ma_chuyen_khoa") or "").strip()
            ten = str(d.get("ten_chuyen_khoa") or "").strip()
            if ma and ten:
                self._ten_khoa[ma] = ten

    # noi bo
    @staticmethod
    def _chuan_ngay(gia_tri, ten_tham_so):
        """dua param ve format date; throw ValueError if not date/datetime."""
        if isinstance(gia_tri, datetime):
            return gia_tri.date()
        if isinstance(gia_tri, date):
            return gia_tri
        raise ValueError(f"{ten_tham_so} phải là kiểu date!")

    @staticmethod
    def _kiem_tra_nam(nam):
        """throw ValueError if nam int not in [1, 9999]."""
        if isinstance(nam, bool) or not isinstance(nam, int) or not 1 <= nam <= 9999:
            raise ValueError("Năm không hợp lệ!")

    def _loc(self, tu_ngay, den_ngay, trang_thai_kham=None, trang_thai_thanh_toan=None):
        """lay cac phieu o ngay_kham trong [tu_ngay, den_ngay], filter them 1 trong 2 status."""
        ket_qua = []
        for pk in self.ql_phieu_kham.lay_tat_ca():
            if not tu_ngay <= pk.ngay_kham <= den_ngay:
                continue
            if trang_thai_kham and pk.trang_thai_kham != trang_thai_kham:
                continue
            if (
                trang_thai_thanh_toan
                and pk.trang_thai_thanh_toan != trang_thai_thanh_toan
            ):
                continue
            ket_qua.append(pk)
        return ket_qua

    def _bang_ten_bac_si(self):
        """lap bang {ma bac si: display name}. ten trung nhau se dc + ma de ko bi gop khi count."""
        bang, da_dung = {}, set()
        for bs in self.ql_bac_si.lay_tat_ca():
            ten = (
                bs.ho_ten
                if bs.hoc_vi == HOC_VI_KHONG_RO
                else f"{bs.hoc_vi}. {bs.ho_ten}"
            )
            if ten in da_dung:
                ten = f"{ten} ({bs.ma_dinh_danh})"
            da_dung.add(ten)
            bang[bs.ma_dinh_danh] = ten
        return bang

    @staticmethod
    def _sap_giam_dan(dem):
        """sap xep dict {ten: so luong} descending theo quantity, if = thi sap xep theo name."""
        return dict(sorted(dem.items(), key=lambda kv: (-kv[1], kv[0])))

    # thong ke theo thoi gian
    def thong_ke_theo_thang(self, nam):
        """return {thang: {"luot_kham": n, "doanh_thu": x}} enough 12 m of y (m without data = 0)."""
        self._kiem_tra_nam(nam)
        ket_qua = {t: {"luot_kham": 0, "doanh_thu": 0.0} for t in range(1, 13)}
        for pk in self._loc(date(nam, 1, 1), date(nam, 12, 31)):
            thang = pk.ngay_kham.month
            if pk.trang_thai_kham == HOAN_THANH:
                ket_qua[thang]["luot_kham"] += 1
            if pk.trang_thai_thanh_toan == DA_THANH_TOAN:
                ket_qua[thang]["doanh_thu"] += float(pk.tong_tien)
        return ket_qua

    def thong_ke_theo_ngay(self, nam, thang):
        """return {ngay: {"luot_kham": n, "doanh_thu": x}} cho moi d of m (even d without data)."""
        self._kiem_tra_nam(nam)
        if (
            isinstance(thang, bool)
            or not isinstance(thang, int)
            or not 1 <= thang <= 12
        ):
            raise ValueError("Tháng phải là số nguyên từ 1 đến 12!")
        so_ngay = calendar.monthrange(nam, thang)[1]
        """
        calendar.monthrage(y, m) return tuple 2 int (firstweekday, num_days)
        firstweekday = thu trong tuan cua day = 1
        num_days = tong so ngay trong thang do
        """
        ket_qua = {n: {"luot_kham": 0, "doanh_thu": 0.0} for n in range(1, so_ngay + 1)}
        for pk in self._loc(date(nam, thang, 1), date(nam, thang, so_ngay)):
            ngay = pk.ngay_kham.day
            if pk.trang_thai_kham == HOAN_THANH:
                ket_qua[ngay]["luot_kham"] += 1
            if pk.trang_thai_thanh_toan == DA_THANH_TOAN:
                ket_qua[ngay]["doanh_thu"] += float(pk.tong_tien)
        return ket_qua

    def thong_ke_doanh_thu_theo_thang(self, nam):
        """return {thang: tong tien} cua cac phieu da thanh toan trong nam (du 12 m)."""
        return {t: v["doanh_thu"] for t, v in self.thong_ke_theo_thang(nam).items()}

    # thong ke theo khoang ngay
    def thong_ke_luot_kham_theo_bac_si(self, tu_ngay, den_ngay):
        """return {ten bac si: so ca kham} trong khoang ngay, descending; bs ko co ca van co mat (0).

        tu_ngay > den_ngay not error: moi bs cung co 0 ca.
        """
        tu_ngay = self._chuan_ngay(tu_ngay, "Từ ngày")
        den_ngay = self._chuan_ngay(den_ngay, "Đến ngày")
        bang_ten = self._bang_ten_bac_si()
        dem = {ten: 0 for ten in bang_ten.values()}
        for pk in self._loc(tu_ngay, den_ngay, trang_thai_kham=HOAN_THANH):
            ten = bang_ten.get(pk.ma_bac_si, pk.ma_bac_si)  # del bs: display ma
            dem[ten] = dem.get(ten, 0) + 1
        return self._sap_giam_dan(dem)

    def thong_ke_co_cau_chuyen_khoa(self, tu_ngay, den_ngay):
        """return {ten chuyen khoa: so luot kham} trong khoang ngay, descending.

        chuyen khoa lay tu BacSi.ma_chuyen_khoa; ma ko co trong chuyen_khoa.json dc gop vao "khac".
        """
        tu_ngay = self._chuan_ngay(tu_ngay, "Từ ngày")
        den_ngay = self._chuan_ngay(den_ngay, "Đến ngày")
        bang_khoa = {
            bs.ma_dinh_danh: bs.ma_chuyen_khoa for bs in self.ql_bac_si.lay_tat_ca()
        }
        dem = {}
        for pk in self._loc(tu_ngay, den_ngay, trang_thai_kham=HOAN_THANH):
            ma_khoa = bang_khoa.get(pk.ma_bac_si, pk.ma_bac_si[2:4])
            ten = self._ten_khoa.get(ma_khoa, TEN_KHOA_KHAC)
            dem[ten] = dem.get(ten, 0) + 1
        return self._sap_giam_dan(dem)

    # xuat bao cao
    def xuat_bao_cao_csv(self, duong_dan, tu_ngay, den_ngay):
        """xuat moi phieu kham trong khoang ngay ra file CSV (UTF-8, can open with Excel).

        return (True, thong bao) if success, (False, reason) khi param false or couldnt read file.
        """
        try:
            tu_ngay = self._chuan_ngay(tu_ngay, "Từ ngày")
            den_ngay = self._chuan_ngay(den_ngay, "Đến ngày")
        except ValueError as loi:
            return False, str(loi)
        if tu_ngay > den_ngay:
            return False, "Khoảng ngày không hợp lệ!"
        if not str(duong_dan or "").strip():
            return False, "Chưa chọn đường dẫn file xuất!"

        ds = sorted(
            self._loc(tu_ngay, den_ngay),
            key=lambda pk: (pk.ngay_kham, pk.ma_phieu_kham),
        )
        bang_ten = self._bang_ten_bac_si()
        bang_khoa = {
            bs.ma_dinh_danh: bs.ma_chuyen_khoa for bs in self.ql_bac_si.lay_tat_ca()
        }
        tong_luot = sum(1 for pk in ds if pk.trang_thai_kham == HOAN_THANH)
        tong_thu = sum(
            float(pk.tong_tien)
            for pk in ds
            if pk.trang_thai_thanh_toan == DA_THANH_TOAN
        )

        try:
            with open(duong_dan, "w", newline="", encoding="utf-8-sig") as f:
                if THEM_DONG_SEP_CHO_EXCEL:
                    f.write("sep=,\n")
                w = csv.writer(f)
                # writer() return obj writer to convert python data to csv lines and write into csvfile
                w.writerow(
                    [
                        "Mã phiếu",
                        "Ngày khám",
                        "Mã bệnh nhân",
                        "Bác sĩ",
                        "Chuyên khoa",
                        "Trạng thái khám",
                        "Thanh toán",
                        "Tổng tiền",
                    ]
                    # ghi 1 row duy nhat tu iterable
                )
                for pk in ds:
                    ma_khoa = bang_khoa.get(pk.ma_bac_si, pk.ma_bac_si[2:4])
                    w.writerow(
                        [
                            pk.ma_phieu_kham,
                            pk.ngay_kham.strftime(DINH_DANG_NGAY),
                            pk.ma_benh_nhan,
                            bang_ten.get(pk.ma_bac_si, pk.ma_bac_si),
                            self._ten_khoa.get(ma_khoa, TEN_KHOA_KHAC),
                            NHAN_TRANG_THAI_KHAM.get(
                                pk.trang_thai_kham, pk.trang_thai_kham
                            ),
                            NHAN_TRANG_THAI_THANH_TOAN.get(
                                pk.trang_thai_thanh_toan, pk.trang_thai_thanh_toan
                            ),
                            int(round(pk.tong_tien)),
                        ]
                    )
                w.writerow([])
                w.writerow(["Từ ngày", tu_ngay.strftime(DINH_DANG_NGAY)])
                w.writerow(["Đến ngày", den_ngay.strftime(DINH_DANG_NGAY)])
                w.writerow(["Tổng lượt khám", tong_luot])
                w.writerow(["Tổng doanh thu", int(round(tong_thu))])
        except OSError as loi:
            return False, f"Không ghi được file: {loi}"
        return True, f"Đã xuất {len(ds)} phiếu khám ra file {duong_dan}"

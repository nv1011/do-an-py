import json
from datetime import datetime

with open("data/phieu_kham.json", encoding="utf-8") as f:
    ds_phieu = json.load(f)

nam = 2026
luot_kham = 0
doanh_thu = 0.0

for pk in ds_phieu:
    ngay_str = str(pk["ngay_kham"])
    ngay = (
        datetime.strptime(ngay_str, "%d/%m/%Y").date()
        # strptime(date_string, format) phan tich date_string (dd/mm) dua theo format va return obj datetime.datetime
        if "/" in ngay_str
        else datetime.fromisoformat(ngay_str).date()
        # fromisoformat(date_string) convert iso 8601 str (vd: 2026-12-08 or 2026-12-08T21:59:00+07:00) to obj datetime without callout fromat like strptime()
    )
    if ngay.year == nam:
        if pk.get("trang_thai_kham") == "Hoan_thanh":
            luot_kham += 1
        if pk.get("trang_thai_thanh_toan") == "Da_thanh_toan":
            doanh_thu += float(pk.get("tong_tien", 0))

print(f"JSON thực tế năm {nam}: {luot_kham} lượt | {doanh_thu:,.0f} đ")

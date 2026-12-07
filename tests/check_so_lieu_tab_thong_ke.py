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
        if "/" in ngay_str
        else datetime.fromisoformat(ngay_str).date()
    )
    if ngay.year == nam:
        if pk.get("trang_thai_kham") == "Hoan_thanh":
            luot_kham += 1
        if pk.get("trang_thai_thanh_toan") == "Da_thanh_toan":
            doanh_thu += float(pk.get("tong_tien", 0))

print(f"JSON thực tế năm {nam}: {luot_kham} lượt | {doanh_thu:,.0f} đ")

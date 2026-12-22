"""In phieu goi khach no, dung 1 trang A4, va in tom tat de tra loi chu phong kham.
Dung: python phieu.py <no.json> [thu-muc-ra]
Can tep ve.py nam cung thu muc."""
import json, re, subprocess, sys, tempfile
from datetime import date
from pathlib import Path
from ve import Loi, co_them, e, luu_html, so, tien, trinh_duyet

TOI_DA = 15
NHOM = ["Gọi hôm nay", "Gọi trong tuần", "Nhắc nhẹ khi khách tới"]
dong = lambda x: so(x) + " đ"
trieu = lambda x: " ".join(tien(x)) if x >= 1e6 else dong(x)
ngay = lambda s: date.fromisoformat(s)
vn = lambda s: ngay(s).strftime("%d/%m/%Y")

def tinh(d):
    nay = ngay(d["hom_nay"]); ds = []; tat = 0; ma = set()
    for k in d["khach"]:
        if k["ma"] in ma: raise Loi(f'khach {k["ma"]} bi ghi 2 lan')
        ma.add(k["ma"]); tat += sum(x["con_no"] for x in k["khoan"])
        qua = [x for x in k["khoan"] if x["qua_han"] > 0]
        if not qua: continue
        no = sum(x["con_no"] for x in qua); lau = max(x["qua_han"] for x in qua)
        hen = [x["han"] for x in qua if x.get("han")]; luu = []
        if hen: luu.append(f"Đã hẹn {vn(min(hen))}")
        if k.get("ngay_sinh"):
            s = ngay(k["ngay_sinh"])
            if nay.year - s.year - ((nay.month, nay.day) < (s.month, s.day)) < 18: luu.append("Gọi phụ huynh")
        if not k["co_sdt"]: luu.append("Chưa có số điện thoại")
        tra = sum(x.get("da_tra", 0) for x in qua)
        if tra: luu.append(f"Đã trả {trieu(tra)}")
        nhom = 0 if no >= d.get("nguong", 5_000_000) or hen else 1 if lau > 30 else 2
        dv = list(dict.fromkeys(x["dich_vu"] for x in qua))
        ds.append(dict(ten=k["ten"], ma=k["ma"], no=no, lau=lau, luu=luu, nhom=nhom, dv=dv))
    if abs(tat - d["tong_no"]) > 1: raise Loi(f'cong cac khoan ra {so(tat)}, khac tong no trong app {so(d["tong_no"])}: thieu hoac chep sai khoan')
    if not ds: raise Loi("khong co khach nao qua han, khong can in phieu")
    ds.sort(key=lambda k: (k["nhom"], -k["no"]))
    return ds

CSS = """@page{size:A4;margin:0}*{box-sizing:border-box;margin:0;padding:0}body{font-family:"Segoe UI",Arial,sans-serif;color:#191919;-webkit-print-color-adjust:exact}
.pg{width:793px;height:1120px;padding:40px 45px 36px;display:flex;flex-direction:column;gap:14px;overflow:hidden}
h1{font-size:29px}.o{display:grid;grid-template-columns:repeat(3,1fr);gap:11px}.o div{background:#f3f6fa;border-radius:11px;padding:10px 14px}.o p{font-size:13px;color:#5f6570}.o b{font-size:25px}
table{width:100%;border-collapse:collapse;font-size:12.5px;table-layout:fixed}th{text-align:left;color:#5f6570;font-weight:600;padding:3px 5px;border-bottom:1px solid #c9ced6}
td{padding:5px;border-bottom:1px solid #e1e4e9;vertical-align:middle;line-height:1.3}td small{display:block;color:#5f6570;font-size:11px}td.t{font-weight:700;white-space:nowrap}td.g{background:#eaf3fd;font-weight:700;padding:4px 8px}td.k{border-left:1px solid #c9ced6}
.n{background:#191919;color:#fff;border-radius:11px;padding:13px 19px;margin-top:auto;font-size:13px;line-height:1.45}.n h2{font-size:15px;margin-bottom:5px}.n p{margin-top:4px}.n b{color:#84b9f3}"""

def trang(ds):
    in_ = ds[:TOI_DA]; con = ds[TOI_DA:]; b = ""; cu = None
    for k in in_:
        if k["nhom"] != cu: cu = k["nhom"]; b += f'<tr><td class="g" colspan="6">{NHOM[cu]}</td></tr>'
        dv = k["dv"][0] + (f' và {len(k["dv"])-1} dịch vụ khác' if len(k["dv"]) > 1 else "")
        b += f'<tr><td><b>{e(k["ten"])}</b><small>{e(k["ma"])}</small></td><td class="t">{dong(k["no"])}</td><td>{e(dv)}</td><td>{k["lau"]} ngày</td><td>{"<br>".join(map(e, k["luu"]))}</td><td class="k"></td></tr>'
    if con: b += f'<tr><td class="g" colspan="6">Còn {len(con)} khách, tổng {dong(sum(k["no"] for k in con))}, gọi đợt sau</td></tr>'
    o = [("Tiền cần thu", trieu(sum(k["no"] for k in ds))), ("Số khách", len(ds)), ("Riêng nhóm gọi hôm nay", trieu(sum(k["no"] for k in ds if k["nhom"] == 0)))]
    noi = [("Mở đầu", "Dạ em gọi từ phòng khám. Phần [dịch vụ] của mình còn [số tiền], em gọi để hỏi mình tiện thanh toán ngày nào ạ?"),
           ("Khách đã lỡ hẹn", "Hôm trước mình có hẹn ngày [ngày hẹn]. Mình cho em xin lại ngày phù hợp hơn nhé?"),
           ("Khách nói đã trả rồi", "Dạ mình cho em xin ngày và hình thức thanh toán, em kiểm tra rồi báo lại mình ạ."),
           ("Khách chưa hài lòng", "Dạ em ghi nhận, em chuyển quản lý gọi lại cho mình ạ. (Dừng nói chuyện tiền)")]
    js = "<script>document.body.dataset.tran=(p=>p.scrollHeight>p.clientHeight+1||p.scrollWidth>p.clientWidth+1?'co':'khong')(document.querySelector('.pg'))</script>"
    return f'<!DOCTYPE html><html lang="vi"><meta charset="utf-8"><title>Phiếu gọi khách nợ</title><style>{CSS}</style><body><div class="pg"><h1>Phiếu gọi khách nợ</h1><div class="o">{"".join(f"<div><p>{a}</p><b>{c}</b></div>" for a, c in o)}</div><table><colgroup><col style="width:22%"><col style="width:15%"><col style="width:21%"><col style="width:10%"><col style="width:17%"><col style="width:15%"></colgroup><tr><th>Khách</th><th>Còn nợ</th><th>Dịch vụ</th><th>Đã nợ</th><th>Lưu ý</th><th class="k">Khách hẹn ngày</th></tr>{b}</table><div class="n"><h2>Cách nói</h2>{"".join(f"<p><b>{a}:</b> {c}</p>" for a, c in noi)}</div></div>{js}</body></html>'

def main():
    d = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")); ds = tinh(d)
    ra = Path(sys.argv[2] if len(sys.argv) > 2 else Path.home() / "Downloads" / "Bao-cao-nha-khoa").resolve()
    if any((p / ".obsidian").exists() for p in (ra, *ra.parents)): raise Loi("khong ghi PDF vao trong vault, chon thu muc khac")
    ra.mkdir(parents=True, exist_ok=True); pdf = ra / f'Phiếu gọi khách nợ - {ngay(d["hom_nay"]):%d-%m-%Y}.pdf'
    png = Path(tempfile.gettempdir()) / "soi-bao-cao-nha-khoa" / "phieu-goi-no.png"; png.parent.mkdir(exist_ok=True)
    if not trinh_duyet(): luu_html(pdf, trang(ds)); return tom_tat(ds)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tam:
        f = Path(tam) / "a.html"; f.write_text(trang(ds), encoding="utf-8")
        chay = lambda *a: subprocess.run([trinh_duyet(), "--headless=new", "--disable-gpu", *co_them(), f"--user-data-dir={tam}/h", *a, f.as_uri()], capture_output=True, timeout=90).stdout.decode("utf-8", "replace")
        dom = chay("--dump-dom")
        if "data-tran=" not in dom: luu_html(pdf, trang(ds)); return tom_tat(ds)
        if 'data-tran="khong"' not in dom: raise Loi("chu bi tran trang")
        pdf.unlink(missing_ok=True)
        chay("--no-pdf-header-footer", f"--print-to-pdf={pdf}"); chay("--window-size=793,1120", "--hide-scrollbars", f"--screenshot={png}")
    n = len(re.findall(rb"/Type\s*/Page(?!s)", pdf.read_bytes()))
    if n != 1: raise Loi(f"PDF ra {n} trang")
    print(f"XONG 1 trang\nPDF: {pdf}\nANH SOI: {png}")
    tom_tat(ds)

def tom_tat(ds):
    print(f"TONG QUA HAN: {dong(sum(k['no'] for k in ds))}, {len(ds)} khach")
    for i, t in enumerate(NHOM):
        nh = [k for k in ds if k["nhom"] == i]
        if nh: print(f"{t}: {len(nh)} khach, {dong(sum(k['no'] for k in nh))}: " + "; ".join(f"{k['ten']} ({k['ma']}) {dong(k['no'])}, {k['lau']} ngày" for k in nh[:TOI_DA]))

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
    try: main()
    except Loi as x: sys.exit(f"LOI: {x}")
    except KeyError as x: sys.exit(f"LOI: JSON thieu truong {x}")

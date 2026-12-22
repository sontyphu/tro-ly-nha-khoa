"""Ve bao cao phong kham nha thanh dung 1 trang PDF A4.
Dung: python ve.py <du-lieu.json> [thu-muc-ra]
Chi can Python va Chrome hoac Edge. Huong dan viet JSON: LUAT-CHUNG.md"""
import html, json, os, re, shutil, subprocess, sys, tempfile
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

XANH, CAM, XAM = "#257de0", "#f47230", "#c9ced6"
TOT, NHAC, NANG, GAP = "#0aac23", "#fbb315", "#f18a59", "#dc3c3d"
DEN, PHU = "#191919", "#5f6570"
MAU = {"xanh": XANH, "cam": CAM, "xam": XAM, "tot": TOT, "nhac": NHAC, "nang": NANG, "gap": GAP}
BAC = ["#84b9f3", "#519ced", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
NHAN = {"gap": ("#fde8e8", "#a51d1e"), "nhac": ("#fff3d1", "#7a5200"), "tot": ("#dff5e3", "#006c10")}
RONG = 703
HINH = {
 "tai-chinh": '<path d="M3 20h18M6 20V11M12 20V5M18 20v-6"/>',
 "khach-hang": '<path d="M7 3c-3 0-4 3-3 6s1 4 2 8 1 4 2 4 1-6 4-6 3 6 4 6 1 0 2-4 1-5 2-8-0-6-3-6c-2 0-3 1-5 1s-3-1-5-1z"/>',
 "chien-luoc": '<path d="M12 3a9 9 0 100 18 9 9 0 000-18zM12 8a4 4 0 100 8 4 4 0 000-8z"/>'}

class Loi(Exception): pass
e = lambda s: html.escape(str(s))

def so(x, le=0):
    s = f"{Decimal(str(x)).quantize(Decimal(1).scaleb(-le), ROUND_HALF_UP):,}"
    if le and "." in s: s = s.rstrip("0").rstrip(".")
    return s.replace(",", "_").replace(".", ",").replace("_", ".")

def tien(x):
    if abs(x) >= 1e9: return so(x / 1e9, 2), "tỷ"
    return so(x / 1e6, 0 if abs(x) >= 1e8 else 1), "triệu"

def gon(x, kieu):
    if kieu == "tien": return so(x / 1e6, 0 if abs(x) >= 1e8 else 1)
    if kieu == "phan_tram": return so(x, 1) + "%"
    return so(x, 1)

def chu(x, y, s, c=12.5, neo="start", dam=400, mau=DEN):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{c}" text-anchor="{neo}" font-weight="{dam}" fill="{mau}">{e(s)}</text>'

def ngat(s, toida):
    """Nhan dai thi xuong toi da 2 dong, khong cat chu."""
    dong = [""]
    for t in str(s).split():
        if dong[-1] and len(dong[-1]) + 1 + len(t) > toida: dong.append(t)
        else: dong[-1] = (dong[-1] + " " + t).strip()
    return dong if len(dong) <= 2 else [dong[0], " ".join(dong[1:])]

def nhan_trai(x, yg, s, toida):
    d = ngat(s, toida)
    return "".join(chu(x, yg + 4.5 + (i - (len(d) - 1) / 2) * 14, t, 12.5, "end") for i, t in enumerate(d))

def rong_nhan(ten): return min(max(len(max(ngat(t, 20), key=len)) for t in ten) * 7.1 + 10, 168)
def khung(w, h, b): return f'<svg width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}">{b}</svg>'
def chu_giai(ds): return '<div class="leg">' + "".join(f'<span><i style="background:{m}"></i>{e(t)}</span>' for t, m in ds) + "</div>"

def moc(tran):
    """Vach chia tron so cho truc dung."""
    if tran <= 0: raise Loi("bieu do toan so 0")
    k = 10 ** (len(str(int(tran))) - 1) if tran >= 1 else 0.1
    for b in (k / 5, k / 4, k / 2, k, 2 * k, 5 * k):
        if tran / b <= 5: break
    n = int(-(-tran // b))
    return [b * i for i in range(n + 1)]

# ---- cac kieu khoi: nhan (khoi, rong, cao) tra ve html ----
def k_cot(k, w, h):
    kieu, ten, ch = k.get("kieu", "so"), k["nhan"], k["chuoi"]
    if any(len(c["so"]) != len(ten) for c in ch): raise Loi(f'"{k["ten"]}": so cot va so nhan lech nhau')
    g = ""
    if len(ch) > 1:
        g = chu_giai([(c["ten"], MAU[c.get("mau", ["xanh", "cam", "xam"][i])]) for i, c in enumerate(ch)]); h -= 24
    chia = 1e6 if kieu == "tien" else 1
    v = moc(max(max(c["so"]) for c in ch) / chia); tran = v[-1]
    trai, day = 40, h - 24; y = lambda q: day - (day - 20) * q / tran
    b = "".join(f'<line x1="{trai}" x2="{w}" y1="{y(t):.1f}" y2="{y(t):.1f}" stroke="#e7e9ed"/>' + chu(trai - 7, y(t) + 4, so(t, 1), 11, "end", 400, PHU) for t in v)
    o = (w - trai) / len(ten); bw = 24; nhom = len(ch) * bw + (len(ch) - 1) * 2
    for i, t in enumerate(ten):
        cuoi = i == len(ten) - 1; x0 = trai + o * i + (o - nhom) / 2
        for j, c in enumerate(ch):
            q = c["so"][i] / chia; X = x0 + j * (bw + 2); Y = y(q); m = MAU[c.get("mau", ["xanh", "cam", "xam"][j])]
            if q > 0:
                r = min(4, day - Y)
                b += f'<path d="M{X:.1f} {day:.1f}V{Y+r:.1f}q0-{r:.1f} {r:.1f}-{r:.1f}h{bw-2*r:.1f}q{r:.1f} 0 {r:.1f} {r:.1f}V{day:.1f}z" fill="{m}"/>'
            if len(ch) == 1: b += chu(X + bw / 2, Y - 6, gon(c["so"][i], kieu), 12, "middle", 700)
            elif cuoi: b += chu(X + (bw + 3 if j else -3), Y + 4, gon(c["so"][i], kieu), 12, "start" if j else "end", 700)
        b += chu(trai + o * i + o / 2, h - 6, t, 12, "middle", 700 if cuoi else 400, DEN if cuoi else PHU)
    return g + khung(w, h, b)

def k_thanh(k, w, h):
    kieu = k.get("kieu", "so"); ds = [d for d in k["dong"] if d["so"] > 0]
    if not ds: raise Loi(f'"{k["ten"]}": khong co so, bo khoi nay')
    lab = rong_nhan([d["nhan"] for d in ds]); buoc = min(h / len(ds), 50); day = min(buoc * .56, 26)
    y0 = (h - buoc * len(ds)) / 2; mx = max(d["so"] for d in ds); b = ""
    for i, d in enumerate(ds):
        y = y0 + i * buoc + (buoc - day) / 2; L = max((w - lab - 62) * d["so"] / mx, 4); m = MAU[d.get("mau", k.get("mau", "xanh"))]
        b += nhan_trai(lab - 8, y + day / 2, d["nhan"], 20)
        b += f'<path d="M{lab:.1f} {y:.1f}h{L-3:.1f}q3 0 3 3v{day-6:.1f}q0 3-3 3h-{L-3:.1f}z" fill="{m}"/>' + chu(lab + L + 7, y + day / 2 + 4.5, gon(d["so"], kieu), 13, "start", 700)
    return khung(w, h, b)

def k_chong(k, w, h):
    kieu = k.get("kieu", "so"); mau = [MAU[m] for _, m in k["phan"]]; g = chu_giai([(t, MAU[m]) for i, (t, m) in enumerate(k["phan"]) if any(d["so"][i] for d in k["dong"])]); h -= 24
    ds = k["dong"]; mot = len(ds) == 1; lab = 0 if mot else rong_nhan([d["nhan"] for d in ds])
    buoc = min(h / len(ds), 44); day = min(buoc * .68, 26); y0 = (h - buoc * len(ds)) / 2; mx = max(sum(d["so"]) for d in ds); b = ""
    for i, d in enumerate(ds):
        x = lab; y = y0 + i * buoc + (buoc - day) / 2
        if not mot: b += nhan_trai(lab - 8, y + day / 2, d["nhan"], 20)
        for q, m in zip(d["so"], mau):
            if q <= 0: continue
            L = (w - lab) * q / mx; t = gon(q, kieu)
            b += f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(L-2, 2):.1f}" height="{day:.1f}" rx="{min(3, L/3):.1f}" fill="{m}"/>'
            if L > len(t) * 7 + 4: b += chu(x + L / 2 - 1, y + day / 2 + 4.5, t, 12, "middle", 700, "#fff" if m in (XANH, GAP) else DEN)
            x += L
    return g + khung(w, h, b)

def k_pheu(k, w, h):
    ds = k["dong"]
    for a, c in zip(ds, ds[1:]):
        if c["so"] > a["so"]: raise Loi(f'Pheu sai: "{c["nhan"]}" {c["so"]} lon hon "{a["nhan"]}" {a["so"]}')
    lab = rong_nhan([d["nhan"] for d in ds]); phai = 100; W = w - lab - phai - 20; buoc = min(h / len(ds), 54); day = buoc * .8; y0 = (h - buoc * len(ds)) / 2
    ti = [c["so"] / a["so"] if a["so"] else 0 for a, c in zip(ds, ds[1:])]; b = ""
    for i, d in enumerate(ds):
        y = y0 + i * buoc; L = max(W * d["so"] / ds[0]["so"], 3); dam = i > 1; trong = L > 46
        b += nhan_trai(lab - 8, y + day / 2, d["nhan"], 20)
        b += f'<rect x="{lab+(W-L)/2:.1f}" y="{y:.1f}" width="{L:.1f}" height="{day:.1f}" rx="{min(4, L/3):.1f}" fill="{BAC[min(i, 5)]}"/>'
        b += chu(lab + W / 2 if trong else lab + (W + L) / 2 + 8, y + day / 2 + 5, so(d["so"]), 14, "middle" if trong else "start", 700, "#fff" if dam and trong else DEN)
        if i:
            xau = ti[i - 1] == min(ti); b += chu(w - 4, y + day / 2 + 4.5, f"giữ lại {so(ti[i-1]*100)}%", 12.5, "end", 700 if xau else 400, "#b62526" if xau else PHU)
    return khung(w, h, b)

def o_bang(c):
    if isinstance(c, dict): n, t = NHAN[c["muc"]]; return f'<mark style="background:{n};color:{t}">{e(c["chu"])}</mark>'
    return e(c)

def k_bang(k, w, h):
    return "<table><tr>" + "".join(f"<th>{e(x)}</th>" for x in k["cot"]) + "</tr>" + "".join("<tr>" + "".join(f"<td>{o_bang(c)}</td>" for c in d) + "</tr>" for d in k["dong"]) + "</table>"

def k_rui_ro(k, w, h):
    M = [["#fff3d1", "#fbd9c6", "#f7c4c4"], ["#e7f6ea", "#fff3d1", "#fbd9c6"], ["#e7f6ea", "#e7f6ea", "#fff3d1"]]
    bac = {"cao": 0, "vua": 1, "thap": 2}; cot = {"thap": 0, "vua": 1, "cao": 2}; x0 = 50; W = (w - x0 - 6) / 3; H = (h - 24) / 3 - 3; o = {}
    for d in k["dong"]: o.setdefault((bac[d["anh_huong"]], cot[d["kha_nang"]]), []).append(d["ten"])
    b = ""
    for i, t in enumerate(("Cao", "Vừa", "Thấp")):
        b += chu(x0 - 8, i * (H + 3) + H / 2 + 4, t, 12, "end", 400, PHU)
        for j in range(3):
            b += f'<rect x="{x0+j*(W+3):.1f}" y="{i*(H+3):.1f}" width="{W:.1f}" height="{H:.1f}" rx="4" fill="{M[i][j]}"/>'
            ds = o.get((i, j), [])
            if len(ds) * 17 > H: raise Loi("ban do rui ro: qua nhieu rui ro chung mot o")
            for n, t2 in enumerate(ds): b += chu(x0 + j * (W + 3) + W / 2, i * (H + 3) + H / 2 + 4.5 + (n - (len(ds) - 1) / 2) * 17, t2, 13, "middle", 700)
    for j, t in enumerate(("Khả năng thấp", "Khả năng vừa", "Khả năng cao")): b += chu(x0 + j * (W + 3) + W / 2, h - 7, t, 12, "middle", 400, PHU)
    return khung(w, h, b)

def k_bon_o(k, w, h):
    r = '<div class="sw">'
    for ma, t, m, n in (("manh", "Điểm mạnh", TOT, "#f0faf2"), ("yeu", "Điểm yếu", GAP, "#fdf2f2"), ("co_hoi", "Cơ hội", XANH, "#f0f6fd"), ("rui_ro", "Rủi ro", CAM, "#fef5ef")):
        if len(k[ma]) > 3: raise Loi(f"{t}: toi da 3 y")
        r += f'<section style="border-color:{m};background:{n}"><h2>{t}</h2>' + "".join(f'<p><b>{e(x["so"])}</b><span>{e(x["y"])}</span></p>' for x in k[ma]) + "</section>"
    return r + "</div>"

KHOI = {"cot": k_cot, "thanh": k_thanh, "chong": k_chong, "pheu": k_pheu, "bang": k_bang, "rui_ro": k_rui_ro, "bon_o": k_bon_o}

def o_so(o):
    v, kieu = o["so"], o.get("kieu", "so")
    if kieu == "tien": s, dv = tien(v)
    elif kieu == "phan_tram": s, dv = so(v, 1), "%"
    elif kieu == "chu": s, dv = str(v), o.get("don_vi", "")
    else: s, dv = so(v, 1), o.get("don_vi", "")
    d, c = "", PHU
    if o.get("truoc") is not None and (kieu == "phan_tram" or o["truoc"]):
        lech = round(v - o["truoc"], 1) if kieu == "phan_tram" else round((v / o["truoc"] - 1) * 100)
        if lech == 0: d = f'Bằng {e(o["so_voi"])}'
        else:
            tot = (lech > 0) == (o.get("tang_la", "tot") == "tot"); c = "#006c10" if tot else "#b62526"
            d = f'{"▲" if lech > 0 else "▼"} {so(abs(lech), 1)}{" điểm" if kieu == "phan_tram" else "%"} so với {e(o["so_voi"])}'
    return f'<div class="tile"><p>{e(o["nhan"])}</p><b>{s}<small>{e(dv)}</small></b><em style="color:{c}">{d or "&nbsp;"}</em></div>'

CSS = """@page{size:A4;margin:0}*{box-sizing:border-box;margin:0;padding:0}body{font-family:"Segoe UI",Arial,sans-serif;color:#191919;-webkit-print-color-adjust:exact}
.pg{width:793px;height:1120px;padding:40px 45px 36px;display:flex;flex-direction:column;gap:14px;overflow:hidden}
header{display:flex;align-items:center;gap:15px;height:46px;flex:none}header svg{width:46px;height:46px;padding:8px;background:#257de0;border-radius:11px;fill:none;stroke:#fff;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}h1{font-size:29px;line-height:1.1}
.tiles{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;gap:11px;height:100px;flex:none}.tile{background:#f3f6fa;border-radius:11px;padding:10px 13px;overflow:hidden}.tile p{font-size:13px;color:#5f6570;white-space:nowrap}.tile b{font-size:28px;line-height:1.25;display:block;white-space:nowrap}.tile small{font-size:13.5px;font-weight:600;margin-left:4px}.tile em{font-style:normal;font-size:12px;font-weight:600;white-space:nowrap}
.row{display:flex;gap:14px;flex:none}.card{flex:1 1 0;min-width:0;border:1px solid #e1e4e9;border-radius:11px;padding:12px 15px;overflow:hidden}.card>svg{display:block}
h2{font-size:15px;line-height:20px;margin-bottom:8px}.leg{display:flex;gap:18px;font-size:12px;height:24px}.leg i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px}svg text{font-family:"Segoe UI",Arial}
.act{background:#191919;color:#fff;border-radius:11px;padding:12px 19px;flex:none}.act div{display:grid;grid-template-columns:24px 1fr 125px 70px;font-size:13.3px;line-height:27px}.act i{font-style:normal;font-weight:700;color:#84b9f3}.act b{font-weight:600}.act span{color:#d5d9df}
table{width:100%;border-collapse:collapse;font-size:12.700px}th{text-align:left;color:#5f6570;font-weight:600;border-bottom:1px solid #c9ced6;padding:3px 4px}td{padding:5.500px 4px;border-bottom:1px solid #edeff2}mark{border-radius:8px;padding:1px 8px;font-weight:600;font-size:11.500px;white-space:nowrap}tr:last-child td{border-bottom:0}
.sw{display:grid;grid-template-columns:1fr 1fr;gap:14px;flex:1}.sw section{border-radius:11px;padding:11px 17px;border-top:4px solid;height:182px;overflow:hidden}.sw p{display:grid;grid-template-columns:86px 1fr;align-items:center;font-size:13.3px;height:43px}.sw b{font-size:19px;white-space:nowrap}"""

def soat(d):
    s = json.dumps(d, ensure_ascii=False)
    if re.search(r"(?<!\d)(0|\+84)\d{8,9}(?!\d)", re.sub(r"[.\s](?=\d)", "", s)) and re.search(r"\"[^\"]*(0|\+84)[\d .]{8,12}[^\"]*\"", s): raise Loi("co so dien thoai khach, chi dung ma khach")
    if re.search(r"[\w.]+@[\w.]+\.\w+", s): raise Loi("co email, bo di")
    if re.search("[\u2013\u2014\u2460-\u2473\U0001F300-\U0001FAFF]", s): raise Loi("co gach dai, so tron hoac emoji")
    chu_trang = json.dumps([d["hang"], d["viec"]], ensure_ascii=False)
    if re.search(r"\d,\d{2,}", chu_trang): raise Loi("so trong chu chi lay 1 so le, vi du 19,4% hoac 23,8 triệu")
    for k in (k for h in d["hang"] for k in h["khoi"]):
        ds = [x["y"] for m in ("manh", "yeu", "co_hoi", "rui_ro") for x in k[m]] if k["loai"] == "bon_o" else [x["ten"] for x in k["dong"]] if k["loai"] == "rui_ro" else []
        for y in ds:
            if re.search(r"\bT\d|\btháng \d", y) or (k["loai"] == "rui_ro" and re.search(r"\d{2},|%|triệu|\dtr", y)): raise Loi(f'"{y}": bo ky va so thua, chi noi y chinh')
    if not 3 <= len(d["o"]) <= 4: raise Loi("can 3 hoac 4 o chi so")
    if not 1 <= len(d["viec"]) <= 3: raise Loi("can 1 den 3 viec can lam")
    for k in (k for h in d["hang"] for k in h["khoi"]):
        if "tong" in k:
            t = sum(sum(x["so"]) if isinstance(x["so"], list) else x["so"] for x in k["dong"])
            if abs(t - k["tong"]) > max(abs(k["tong"]) * .001, .01): raise Loi(f'"{k["ten"]}": cong cac dong ra {t}, khac tong {k["tong"]}')

def trang(d):
    soat(d); viec = d["viec"]; hang = d["hang"]
    con = 1120 - 76 - 46 - 100 - (52 + 27 * len(viec)) - 14 * (len(hang) + 2)
    cung = {}
    for i, h in enumerate(hang):
        loai = [k["loai"] for k in h["khoi"]]
        if "bon_o" in loai: cung[i] = 378
        elif all(x == "bang" for x in loai): cung[i] = 56 + 23 + 30 * max(len(k["dong"]) for k in h["khoi"])
        elif len(loai) == 1 and loai[0] == "chong" and len(h["khoi"][0]["dong"]) == 1: cung[i] = 106
    mem = [i for i in range(len(hang)) if i not in cung]; thua = con - sum(cung.values())
    if mem and thua / len(mem) < 150: raise Loi("qua nhieu khoi cho 1 trang, bo bot khoi it quan trong")
    if thua < 0: raise Loi("qua nhieu khoi cho 1 trang, bo bot khoi it quan trong")
    nang = sum(hang[i].get("nang", 1) for i in mem); b = ""
    for i, h in enumerate(hang):
        H = cung.get(i) or thua * h.get("nang", 1) / nang; n = len(h["khoi"]); w = (RONG - 14 * (n - 1)) / n - 32
        b += f'<div class="row" style="height:{H:.0f}px">'
        for k in h["khoi"]:
            r = KHOI[k["loai"]](k, w, H - 54)
            t = k.get("ten", "") + (" (triệu đồng)" if k.get("kieu") == "tien" else "")
            b += r if k["loai"] == "bon_o" else f'<section class="card"><h2>{e(t)}</h2>{r}</section>'
        b += "</div>"
    v = '<section class="act"><h2>Việc cần làm</h2>' + "".join(f'<div><i>{i+1}</i><b>{e(x["viec"])}</b><span>{e(x["ai"])}</span><span>{e(x["han"])}</span></div>' for i, x in enumerate(viec)) + "</section>"
    js = """<script>document.fonts.ready.then(()=>{const l=[];document.querySelectorAll('.pg,.tile,.card,.sw section,.act').forEach(x=>{if(x.scrollHeight>x.clientHeight+1||x.scrollWidth>x.clientWidth+1)l.push((x.querySelector('h2,p')||x).textContent.slice(0,40))});document.querySelectorAll('svg').forEach(s=>{const r=s.getBoundingClientRect();s.querySelectorAll('text').forEach(t=>{const q=t.getBoundingClientRect();if(q.left<r.left-2||q.right>r.right+2)l.push(t.textContent)})});document.body.dataset.tran=l.join(' | ')||'khong'})</script>"""
    return f'<!DOCTYPE html><html lang="vi"><meta charset="utf-8"><title>{e(d["tieu_de"])}</title><style>{CSS}</style><body><div class="pg"><header><svg viewBox="0 0 24 24">{HINH[d["hinh"]]}</svg><h1>{e(d["tieu_de"])}</h1></header><div class="tiles">{"".join(map(o_so, d["o"]))}</div>{b}{v}</div>{js}</body></html>'

def trinh_duyet():
    for goc in (os.environ.get("ProgramFiles", ""), os.environ.get("ProgramFiles(x86)", ""), os.environ.get("LOCALAPPDATA", "")):
        for p in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"):
            if goc and (Path(goc) / p).exists(): return str(Path(goc) / p)
    for p in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome", "/usr/bin/chromium"):
        if Path(p).exists(): return p
    for t in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"):
        if shutil.which(t): return shutil.which(t)
    return None

def co_them(): return ["--no-sandbox"] if hasattr(os, "geteuid") and os.geteuid() == 0 else []

def luu_html(pdf, noi_dung):
    """May khong co trinh duyet: luu trang HTML de nguoi dung tu mo va in ra PDF."""
    f = pdf.with_suffix(".html"); f.write_text(noi_dung, encoding="utf-8")
    print(f"XONG HTML, khong mo duoc Chrome hoac Edge nen chua ra PDF\nHTML: {f}\nBao nguoi dung mo tep bang trinh duyet, bam Ctrl+P, chon Luu thanh PDF")

def main():
    d = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    ra = Path(sys.argv[2] if len(sys.argv) > 2 else Path.home() / "Downloads" / "Bao-cao-nha-khoa").resolve()
    if any((p / ".obsidian").exists() for p in (ra, *ra.parents)): raise Loi("khong ghi PDF vao trong vault, chon thu muc khac")
    ra.mkdir(parents=True, exist_ok=True); ten = re.sub(r'[\\/:*?"<>|]', "-", f'{d["tieu_de"]} - {d["ky"]}'); pdf = ra / f"{ten}.pdf"
    if not trinh_duyet(): return luu_html(pdf, trang(d))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tam:
        f = Path(tam) / "a.html"; f.write_text(trang(d), encoding="utf-8"); png = Path(tempfile.gettempdir()) / "soi-bao-cao-nha-khoa" / f"{d['hinh']}.png"; png.parent.mkdir(exist_ok=True)
        chay = lambda *a: subprocess.run([trinh_duyet(), "--headless=new", "--disable-gpu", *co_them(), f"--user-data-dir={tam}/h", *a, f.as_uri()], capture_output=True, timeout=90).stdout.decode("utf-8", "replace")
        m = re.search(r'data-tran="([^"]*)"', chay("--dump-dom", "--virtual-time-budget=2000"))
        if not m: return luu_html(pdf, trang(d))
        if m[1] != "khong": raise Loi(f"chu bi tran khung: {html.unescape(m[1])}")
        pdf.unlink(missing_ok=True)
        chay("--no-pdf-header-footer", f"--print-to-pdf={pdf}"); chay("--window-size=793,1120", "--hide-scrollbars", f"--screenshot={png}")
    so_trang = len(re.findall(rb"/Type\s*/Page(?!s)", pdf.read_bytes()))
    if so_trang != 1: raise Loi(f"PDF ra {so_trang} trang")
    print(f"XONG 1 trang\nPDF: {pdf}\nANH SOI: {png}")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
    try: main()
    except Loi as x: sys.exit(f"LOI: {x}")
    except KeyError as x: sys.exit(f"LOI: JSON thieu truong {x}")

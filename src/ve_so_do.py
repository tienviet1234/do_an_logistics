"""Ve so do cho do an theo kieu draw.io: nen trang, net den, ky hieu luu do chuan (khong to mau, in trang den van doc duoc).
Moi so do xuat 3 tep: .svg, .png (chen Word, xuat bang Edge/Chrome headless o ti le 3x) va .drawio (mo bang draw.io de sua tiep).
  So do tong quan (ve tay vi tri): luong du lieu tong the, luong nguoi dung, use case, ERD.
  So do tung chuc nang (luu do tu xep): khai bao trong src/so_do_chuc_nang.py.
Kiem tra de so do khong lech du an: moi duong dan tep / chuong trinh ghi tren so do phai ton tai; ten 5 man doc tu app/dashboard.py;
nguong luat chon doc tu src/nang_cap_du_bao_v4.py; ERD doc truc tiep database/schema.sql (co test doi chieu voi SQLite).
Chay: python src/ve_so_do.py [tu khoa ...]   -> reports/so_do/do_an/<ma>_<ten>.svg / .png / .drawio + danh_sach_hinh.md
"""
import glob
import html
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RA = os.path.join(GOC, "reports", "so_do", "do_an")      # rieng thu muc: reports/so_do/ da co hinh khac
FONT = "Times New Roman"
MONO = "Consolas"
FS = 14                       # co chu chinh (px)
DONG = 18                     # chieu cao 1 dong chu
THIEU = []                    # duong dan ghi tren so do ma khong ton tai


# ------------------------------------------------------------------ kiem tra voi du an
def co_that(p):
    if any(c in p for c in "*?"):
        return bool(glob.glob(os.path.join(GOC, p)))
    return os.path.exists(os.path.join(GOC, p))


def kiem(*duong_dan):
    for p in duong_dan:
        if not co_that(p):
            THIEU.append(p)


def kiem_ma(tep, *doan):
    """Con so / quy tac ghi tren so do phai con dung trong ma nguon (doan ma phai co trong tep)."""
    kiem(tep)
    if co_that(tep):
        s = open(os.path.join(GOC, tep), encoding="utf-8").read()
        THIEU.extend(f"{tep}: khong con doan '{d}'" for d in doan if d not in s)


def ten_man():
    """Ten cac man dashboard theo dung thu tu trong app/dashboard.py."""
    s = open(os.path.join(GOC, "app", "dashboard.py"), encoding="utf-8").read()
    return re.findall(r'st\.Page\("trang/(\w+)\.py", title="([^"]+)"', s)


def nguong_luat():
    s = open(os.path.join(GOC, "src", "nang_cap_du_bao_v4.py"), encoding="utf-8").read()
    w, b = re.search(r"NGUONG_WMAPE, NGUONG_BIAS = ([\d.]+), ([\d.]+)", s).groups()
    return float(w), float(b)


def doc_schema():
    """{bang: {"cot": [(ten, kieu)], "pk": set, "fk": {cot: bang_cha}}} tu database/schema.sql."""
    s = open(os.path.join(GOC, "database", "schema.sql"), encoding="utf-8").read()
    s = re.sub(r"--[^\n]*", "", s)
    bang = {}
    for ten, than in re.findall(r"CREATE TABLE(?: IF NOT EXISTS)? (\w+) \((.*?)\n\);", s, re.S):
        cot, pk, fk = [], set(), {}
        for dong in re.split(r",\s*\n|\n", than):
            for phan in [p.strip() for p in re.split(r",\s+(?=[a-z_0-9]+ (?:TEXT|REAL|INTEGER))", dong.strip())]:
                if not phan:
                    continue
                m = re.match(r"PRIMARY KEY \(([^)]*)\)", phan)
                if m:
                    pk |= {c.strip() for c in m.group(1).split(",")}
                    continue
                m = re.match(r"([a-z_0-9]+)\s+(TEXT|REAL|INTEGER)\b(.*)", phan)
                if not m:
                    continue
                c, k, du = m.groups()
                cot.append((c, k))
                if "PRIMARY KEY" in du:
                    pk.add(c)
                r = re.search(r"REFERENCES (\w+)\(", du)
                if r:
                    fk[c] = r.group(1)
        bang[ten] = {"cot": cot, "pk": pk, "fk": fk}
    return bang


# ------------------------------------------------------------------ chu
def esc(t):
    return html.escape(t, quote=True)


def rong_chu(t, fs, mono=False):
    """Uoc luong be rong dong chu (px), Times New Roman."""
    if mono:
        return len(t) * fs * 0.55
    hep = sum(1 for c in t if c in "iljtfr.,:;'()|/ ·")
    rat_rong = sum(1 for c in t if c in "mwMW")
    hoa = sum(1 for c in t if c.isupper() and c not in "MW") + sum(1 for c in t if c in "=+−<>≤≥√×%σ²")
    thuong = len(t) - hep - rat_rong - hoa
    return fs * (0.5 * thuong + 0.3 * hep + 0.8 * rat_rong + 0.7 * hoa)


def kieu_dong(d):
    """Tien to dong: ** dam, _ nghieng nho, ` chu may (ten tep). Tra ve (chu, dam, nghieng, mono)."""
    return d.lstrip("`*_"), d.startswith("**"), d.startswith("_"), d.startswith("`")


def boc(van_ban, rong, fs=FS):
    """Ngat dong theo be rong; '\\n' la xuong dong bat buoc; tien to (**, _, `) giu cho moi dong cua doan."""
    out = []
    for doan in van_ban.split("\n"):
        tien_to = re.match(r"^(\*\*|_|`)?", doan).group(0)
        chu = doan[len(tien_to):]
        mono, f = tien_to == "`", fs * (0.86 if tien_to in ("`", "_") else 1)
        dong = ""
        for tu in chu.split(" "):
            thu = (dong + " " + tu).strip()
            if dong and rong_chu(thu, f, mono) > rong:
                out.append(tien_to + dong)
                dong = tu
            else:
                dong = thu
        out.append(tien_to + dong)
    return out


def boc_can(van_ban, rong, fs=FS):
    """Ngat dong can doi: giu so dong toi thieu nhung thu hep be rong de dong cuoi khong con tro troi 1-2 chu."""
    goc = boc(van_ban, rong, fs)
    tot, w = goc, rong
    while w > rong * 0.55:
        w -= 6
        thu = boc(van_ban, w, fs)
        if len(thu) > len(goc):
            break
        tot = thu
    return tot


# ------------------------------------------------------------------ mo hinh so do: nut, canh, chu tu do -> SVG + draw.io
class So:
    def __init__(self, ten, w=0, h=0):
        self.ten, self.w, self.h = ten, w, h
        self.nut = {}          # id -> dict(x, y, w, h, kieu, dong, fs, canh_chu)
        self.canh = []         # dict(diem, net, mui, hai_dau, mui_dau, src, dst, er)
        self.chu = []          # dict(x, y, dong, fs, canh, nen)

    # ---- them
    def them(self, id, x, y, w, h, dong, kieu="xu_ly", fs=FS, net="solid", canh_chu="middle"):
        """x, y: tam."""
        self.nut[id] = dict(x=x, y=y, w=w, h=h, kieu=kieu, dong=[d for d in dong if d is not None], fs=fs, net=net, canh_chu=canh_chu)
        if kieu not in ("nhom", "bang", "nguoi"):
            self.kiem_tran(id)

    def kiem_tran(self, id):
        n = self.nut[id]
        rong = n["w"] - (16 if n["kieu"] not in ("du_lieu", "con") else 40)
        if n["kieu"] == "quyet_dinh":
            rong = n["w"] * 0.66
        if n["kieu"] == "uc":
            rong = n["w"] - 22
        for d in n["dong"]:
            t, _, nho, mono = kieu_dong(d)
            if rong_chu(t, n["fs"] * (0.86 if mono or nho else 1), mono) > rong + 1:
                print(f"  CANH BAO [{self.ten}] chu tran khoi '{id}': {t}")
        cao = len(n["dong"]) * DONG * n["fs"] / FS
        if n["kieu"] in ("xu_ly", "du_lieu", "con", "tai_lieu", "dau_cuoi", "csdl", "uc") and cao > n["h"] - 4:
            print(f"  CANH BAO [{self.ten}] chu cao hon khoi '{id}'")

    def nhan(self, x, y, dong, fs=FS * 0.9, canh="middle", nen=True):
        self.chu.append(dict(x=x, y=y, dong=dong if isinstance(dong, list) else [dong], fs=fs, canh=canh, nen=nen))

    def neo(self, id, canh, lech=0.0):
        n = self.nut[id]
        x, y, w, h = n["x"], n["y"], n["w"], n["h"]
        return {"t": (x + lech, y - h / 2), "b": (x + lech, y + h / 2), "l": (x - w / 2, y + lech), "r": (x + w / 2, y + lech)}[canh]

    def duong(self, diem, nhan=None, vt_nhan=None, net="solid", mui=True, hai_dau=False, mui_dau="ten", src=None, dst=None, er=None):
        self.canh.append(dict(diem=[tuple(map(float, p)) for p in diem], net=net, mui=mui, hai_dau=hai_dau, mui_dau=mui_dau,
                              src=src, dst=dst, er=er))
        if nhan:
            if vt_nhan is None:
                dai = max(range(len(diem) - 1), key=lambda i: math.dist(diem[i], diem[i + 1]))
                vt_nhan = ((diem[dai][0] + diem[dai + 1][0]) / 2, (diem[dai][1] + diem[dai + 1][1]) / 2)
            self.nhan(*vt_nhan, nhan if isinstance(nhan, list) else [nhan])

    def noi(self, a, ca, b, cb, nhan=None, qua=None, lech_a=0.0, lech_b=0.0, **kw):
        """Duong gap khuc vuong goc tu canh ca cua a toi canh cb cua b."""
        p, q = self.neo(a, ca, lech_a), self.neo(b, cb, lech_b)
        if qua is not None:
            diem = [p, *qua, q]
        elif abs(p[0] - q[0]) < 0.5 or abs(p[1] - q[1]) < 0.5:
            diem = [p, q]
        elif ca in "tb" and cb in "tb":
            ym = (p[1] + q[1]) / 2
            diem = [p, (p[0], ym), (q[0], ym), q]
        elif ca in "lr" and cb in "lr":
            xm = (p[0] + q[0]) / 2
            diem = [p, (xm, p[1]), (xm, q[1]), q]
        elif ca in "tb":
            diem = [p, (p[0], q[1]), q]
        else:
            diem = [p, (q[0], p[1]), q]
        self.duong(diem, nhan, src=a, dst=b, **kw)

    def doi(self, dx, dy):
        for n in self.nut.values():
            n["x"] += dx
            n["y"] += dy
        for c in self.canh:
            c["diem"] = [(x + dx, y + dy) for x, y in c["diem"]]
        for c in self.chu:
            c["x"] += dx
            c["y"] += dy

    def vua_khung(self, le=22, them_duoi=0):
        """Dich so do vao khung, tinh lai kich thuoc theo moi thanh phan."""
        xs, ys = [], []
        for n in self.nut.values():
            xs += [n["x"] - n["w"] / 2, n["x"] + n["w"] / 2]
            ys += [n["y"] - n["h"] / 2, n["y"] + n["h"] / 2 + (50 if n["kieu"] == "nguoi" else 0)]
        for c in self.canh:
            xs += [p[0] for p in c["diem"]]
            ys += [p[1] for p in c["diem"]]
        for c in self.chu:
            w = max(rong_chu(kieu_dong(d)[0], c["fs"]) for d in c["dong"])
            x0 = c["x"] - w / 2 if c["canh"] == "middle" else (c["x"] if c["canh"] == "start" else c["x"] - w)
            xs += [x0, x0 + w]
            ys += [c["y"] - len(c["dong"]) * DONG / 2, c["y"] + len(c["dong"]) * DONG / 2]
        self.doi(le - min(xs), le - min(ys))
        self.w = math.ceil(max(xs) - min(xs) + 2 * le)
        self.h = math.ceil(max(ys) - min(ys) + 2 * le + them_duoi)

    # ---- SVG
    def _chu_svg(self, x, y, dong, fs, canh="middle"):
        cao = [DONG * fs / FS for _ in dong]
        y0 = y - sum(cao) / 2
        out = []
        for d, c in zip(dong, cao):
            t, dam, nho, mono = kieu_dong(d)
            f = fs * (0.86 if mono or nho else 1)
            y0 += c
            lui = f * 0.62 if t.startswith("~") and canh == "start" else 0      # dong noi tiep y truoc ("~"): thut bang dau cham
            t = t[1:] if t.startswith("~") else t
            kieu = (f' font-family="{MONO}"' if mono else "") + (' font-weight="bold"' if dam else "") + \
                   (' font-style="italic"' if nho else "")
            out.append(f'<text x="{x + lui:.1f}" y="{y0 - c * 0.27:.1f}" font-size="{f:.1f}" text-anchor="{canh}"{kieu}>{esc(t)}</text>')
        return out

    def _nut_svg(self, n):
        x, y, w, h, k = n["x"], n["y"], n["w"], n["h"], n["kieu"]
        l, t = x - w / 2, y - h / 2
        net = ' stroke-dasharray="6 4"' if n["net"] == "dashed" else ""
        sw = 1.3
        ve, dy = [], 0
        if k == "dau_cuoi":
            ve.append(f'<rect x="{l}" y="{t}" width="{w}" height="{h}" rx="{min(h / 2, 22)}" fill="#fff" stroke="#000" stroke-width="{sw}"/>')
        elif k == "quyet_dinh":
            ve.append(f'<polygon points="{x},{t} {x + w / 2},{y} {x},{t + h} {l},{y}" fill="#fff" stroke="#000" stroke-width="{sw}"/>')
        elif k == "du_lieu":
            g = 16
            ve.append(f'<polygon points="{l + g},{t} {l + w},{t} {l + w - g},{t + h} {l},{t + h}" fill="#fff" stroke="#000" stroke-width="{sw}"/>')
        elif k == "tai_lieu":
            s = 9
            ve.append(f'<path d="M{l},{t} H{l + w} V{t + h - s} C{l + w * 0.75},{t + h - 2.6 * s} {l + w * 0.25},{t + h + 1.4 * s} {l},{t + h - s} Z" '
                      f'fill="#fff" stroke="#000" stroke-width="{sw}"/>')
            dy = -4
        elif k == "csdl":
            e = 11
            ve.append(f'<path d="M{l},{t + e} A{w / 2},{e} 0 0 1 {l + w},{t + e} V{t + h - e} A{w / 2},{e} 0 0 1 {l},{t + h - e} Z" '
                      f'fill="#fff" stroke="#000" stroke-width="{sw}"/>')
            ve.append(f'<path d="M{l},{t + e} A{w / 2},{e} 0 0 0 {l + w},{t + e}" fill="none" stroke="#000" stroke-width="{sw}"/>')
            dy = 6
        elif k == "con":
            ve.append(f'<rect x="{l}" y="{t}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="{sw}"/>'
                      f'<path d="M{l + 12},{t} V{t + h} M{l + w - 12},{t} V{t + h}" stroke="#000" stroke-width="{sw}"/>')
        elif k == "ghi_chu":
            ve.append(f'<rect x="{l}" y="{t}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="1" stroke-dasharray="4 3"/>')
        elif k == "nhom":
            ve.append(f'<rect x="{l}" y="{t}" width="{w}" height="{h}" fill="none" stroke="#000" stroke-width="1.2"{net}/>')
            return ve
        elif k == "uc":
            ve.append(f'<ellipse cx="{x}" cy="{y}" rx="{w / 2}" ry="{h / 2}" fill="#fff" stroke="#000" stroke-width="{sw}"/>')
        elif k == "nguoi":
            ve.append(f'<circle cx="{x}" cy="{y - 18}" r="11" fill="#fff" stroke="#000" stroke-width="1.4"/>'
                      f'<path d="M{x},{y - 7} V{y + 22} M{x - 18},{y + 4} H{x + 18} M{x},{y + 22} L{x - 14},{y + 46} M{x},{y + 22} L{x + 14},{y + 46}" '
                      f'stroke="#000" stroke-width="1.4" fill="none"/>')
            return ve + self._chu_svg(x, y + 46 + 10 + DONG * len(n["dong"]) / 2, n["dong"], n["fs"])
        elif k == "bang":
            return self._bang_svg(n)
        else:
            ve.append(f'<rect x="{l}" y="{t}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="{sw}"{net}/>')
        if n["canh_chu"] == "start":
            return ve + self._chu_svg(l + 10, y + dy, n["dong"], n["fs"], "start")
        return ve + self._chu_svg(x, y + dy, n["dong"], n["fs"])

    def _bang_svg(self, n):
        x, y, w, h = n["x"] - n["w"] / 2, n["y"] - n["h"] / 2, n["w"], n["h"]
        b = n["bang"]
        out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="1.3"/>',
               f'<line x1="{x}" y1="{y + 30}" x2="{x + w}" y2="{y + 30}" stroke="#000" stroke-width="1.3"/>',
               f'<text x="{x + 8}" y="{y + 20}" font-size="14" font-weight="bold" font-family="{MONO}">{esc(b["ten"])}</text>',
               f'<text x="{x + w - 8}" y="{y + 20}" font-size="12" text-anchor="end" font-style="italic">{esc(b["vi"])}</text>']
        for i, (k, c, la_pk) in enumerate(b["cot"]):
            yy = y + 30 + 19 * (i + 1) - 4
            dam = ' font-weight="bold" text-decoration="underline"' if la_pk else ""
            out.append(f'<text x="{x + 8}" y="{yy}" font-size="12" font-family="{MONO}">{k}</text>')
            out.append(f'<text x="{x + 52}" y="{yy}" font-size="13" font-family="{MONO}"{dam}>{esc(c)}</text>')
        if b["an"]:
            out.append(f'<text x="{x + 52}" y="{y + 30 + 19 * (len(b["cot"]) + 1) - 4}" font-size="12" font-style="italic">… và {b["an"]} cột khác</text>')
        return out

    def _canh_svg(self, c):
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in c["diem"])
        dash = ' stroke-dasharray="6 4"' if c["net"] == "dashed" else ""
        mk = f' marker-end="url(#{c["mui_dau"]})"' if c["mui"] and not c["er"] else ""
        mk += ' marker-start="url(#ten)"' if c["hai_dau"] else ""
        out = [f'<path d="{d}" fill="none" stroke="#000" stroke-width="1.2"{dash}{mk}/>']
        if c["er"]:
            p = c["diem"]
            out += _chan_ga(p[0], p[1], c["er"][0]) + _chan_ga(p[-1], p[-2], c["er"][1])
        return out

    def svg(self):
        defs = ('<defs><marker id="ten" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
                '<path d="M0,0 L10,5 L0,10 z" fill="#000"/></marker>'
                '<marker id="ten_rong" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="11" markerHeight="11" orient="auto-start-reverse">'
                '<path d="M0,0 L11,6 L0,12" fill="none" stroke="#000" stroke-width="1.3"/></marker></defs>')
        duoi, tren = [], []
        for n in self.nut.values():
            (duoi if n["kieu"] == "nhom" else tren).extend(self._nut_svg(n))
        canh = [x for c in self.canh for x in self._canh_svg(c)]
        chu = []
        for c in self.chu:
            if c["nen"]:
                w = max(rong_chu(kieu_dong(d)[0], c["fs"], kieu_dong(d)[3]) for d in c["dong"]) + 8
                h = len(c["dong"]) * DONG * c["fs"] / FS + 2
                l = c["x"] - w / 2 if c["canh"] == "middle" else (c["x"] - 4 if c["canh"] == "start" else c["x"] - w + 4)
                chu.append(f'<rect x="{l:.1f}" y="{c["y"] - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#fff"/>')
            chu += self._chu_svg(c["x"], c["y"], c["dong"], c["fs"], c["canh"])
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" '
                f'font-family="{FONT}" fill="#000">{defs}<rect width="100%" height="100%" fill="#fff"/>'
                + "\n".join(duoi + canh + tren + chu) + "</svg>")

    # ---- draw.io
    def drawio(self):
        nen = "fillColor=#ffffff;strokeColor=#000000;fontColor=#000000;fontFamily=Times New Roman;"
        kieu = {"xu_ly": "rounded=0;whiteSpace=wrap;html=1;", "dau_cuoi": "rounded=1;arcSize=50;whiteSpace=wrap;html=1;",
                "quyet_dinh": "rhombus;whiteSpace=wrap;html=1;",
                "du_lieu": "shape=parallelogram;perimeter=parallelogramPerimeter;fixedSize=1;size=16;whiteSpace=wrap;html=1;",
                "tai_lieu": "shape=document;size=0.18;boundedLbl=1;whiteSpace=wrap;html=1;",
                "csdl": "shape=cylinder3;size=11;boundedLbl=1;backgroundOutline=1;whiteSpace=wrap;html=1;",
                "con": "shape=process;size=12;fixedSize=1;backgroundOutline=1;whiteSpace=wrap;html=1;",
                "ghi_chu": "rounded=0;dashed=1;whiteSpace=wrap;html=1;", "nhom": "rounded=0;fillColor=none;html=1;",
                "uc": "ellipse;whiteSpace=wrap;html=1;",
                "nguoi": "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;outlineConnect=0;html=1;",
                "bang": "rounded=0;whiteSpace=wrap;html=1;align=left;verticalAlign=top;spacingLeft=6;spacingTop=2;"}
        cells, so = [], [0]

        def ma():
            so[0] += 1
            return f"c{so[0]}"
        ids = {}
        for k, n in self.nut.items():
            ids[k] = ma()
            l, t = n["x"] - n["w"] / 2, n["y"] - n["h"] / 2
            st = kieu.get(n["kieu"], kieu["xu_ly"]) + nen + f"fontSize={n['fs']};"
            if n["net"] == "dashed":
                st += "dashed=1;"
            if n["kieu"] == "nhom":
                st = kieu["nhom"] + "strokeColor=#000000;"
            if n["canh_chu"] == "start":
                st += "align=left;spacingLeft=8;"
            if n["kieu"] == "nguoi":
                l, t, w_, h_ = n["x"] - 18, n["y"] - 29, 36, 75
            else:
                w_, h_ = n["w"], n["h"]
            gia_tri = _html_bang(n["bang"]) if n["kieu"] == "bang" else _html(n["dong"])
            cells.append(f'<mxCell id="{ids[k]}" value="{esc(gia_tri)}" style="{st}" vertex="1" parent="1">'
                         f'<mxGeometry x="{l:.1f}" y="{t:.1f}" width="{w_:.1f}" height="{h_:.1f}" as="geometry"/></mxCell>')
        for c in self.canh:
            st = "edgeStyle=none;rounded=0;html=1;strokeColor=#000000;"
            if c["er"]:
                dau = {"nhieu": "ERoneToMany", "mot": "ERmandOne", "khong_mot": "ERzeroToOne"}
                st += f"startArrow={dau[c['er'][0]]};endArrow={dau[c['er'][1]]};startFill=0;endFill=0;"
            else:
                st += ("endArrow=open;endFill=0;" if c["mui_dau"] == "ten_rong" else "endArrow=block;endFill=1;") if c["mui"] else "endArrow=none;"
                if c["hai_dau"]:
                    st += "startArrow=block;startFill=1;"
            if c["net"] == "dashed":
                st += "dashed=1;"
            p = c["diem"]
            noi_dau = ""
            for vai, id_, q in (("source", c["src"], p[0]), ("target", c["dst"], p[-1])):
                n = self.nut.get(id_) if id_ else None
                if n and n["kieu"] != "nguoi":
                    rx = (q[0] - (n["x"] - n["w"] / 2)) / n["w"]
                    ry = (q[1] - (n["y"] - n["h"] / 2)) / n["h"]
                    if -0.01 <= rx <= 1.01 and -0.01 <= ry <= 1.01:
                        tien = "exit" if vai == "source" else "entry"
                        st += f"{tien}X={rx:.4f};{tien}Y={ry:.4f};{tien}Dx=0;{tien}Dy=0;{tien}Perimeter=0;"
                        noi_dau += f' {vai}="{ids[id_]}"'
            diem = "".join(f'<mxPoint x="{x:.1f}" y="{y:.1f}"/>' for x, y in p[1:-1])
            cells.append(f'<mxCell id="{ma()}" value="" style="{st}" edge="1" parent="1"{noi_dau}>'
                         f'<mxGeometry relative="1" as="geometry"><mxPoint x="{p[0][0]:.1f}" y="{p[0][1]:.1f}" as="sourcePoint"/>'
                         f'<mxPoint x="{p[-1][0]:.1f}" y="{p[-1][1]:.1f}" as="targetPoint"/>'
                         + (f'<Array as="points">{diem}</Array>' if diem else "") + "</mxGeometry></mxCell>")
        for c in self.chu:
            w = max(rong_chu(kieu_dong(d)[0], c["fs"], kieu_dong(d)[3]) for d in c["dong"]) + 10
            h = len(c["dong"]) * DONG * c["fs"] / FS + 4
            l = c["x"] - w / 2 if c["canh"] == "middle" else (c["x"] - 4 if c["canh"] == "start" else c["x"] - w + 4)
            al = {"middle": "center", "start": "left", "end": "right"}[c["canh"]]
            st = f"text;html=1;align={al};verticalAlign=middle;whiteSpace=wrap;fontFamily=Times New Roman;fontSize={c['fs']:.0f};fontColor=#000000;"
            st += "labelBackgroundColor=#ffffff;" if c["nen"] else ""
            cells.append(f'<mxCell id="{ma()}" value="{esc(_html(c["dong"]))}" style="{st}" vertex="1" parent="1">'
                         f'<mxGeometry x="{l:.1f}" y="{c["y"] - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" as="geometry"/></mxCell>')
        return (f'<mxfile host="app.diagrams.net"><diagram name="{esc(self.ten)}" id="{esc(self.ten)}">'
                f'<mxGraphModel dx="{self.w}" dy="{self.h}" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" '
                f'page="1" pageScale="1" pageWidth="{self.w}" pageHeight="{self.h}" math="0" shadow="0"><root><mxCell id="0"/>'
                f'<mxCell id="1" parent="0"/>' + "".join(cells) + "</root></mxGraphModel></diagram></mxfile>")


def _html(dong):
    out = []
    for d in dong:
        t, dam, nho, mono = kieu_dong(d)
        t = ("&nbsp;&nbsp;&nbsp;" + html.escape(t[1:], quote=False)) if t.startswith("~") else html.escape(t, quote=False)
        if mono:
            t = f'<font face="Consolas">{t}</font>'
        if nho:
            t = f"<i>{t}</i>"
        if dam:
            t = f"<b>{t}</b>"
        out.append(t)
    return "<br>".join(out)


def _html_bang(b):
    dong = [f'<b><font face="Consolas">{b["ten"]}</font></b> &nbsp;<i>{html.escape(b["vi"])}</i><hr>']
    for k, c, la_pk in b["cot"]:
        ten = f"<u><b>{c}</b></u>" if la_pk else c
        dong.append(f'<font face="Consolas">{k or "&nbsp;&nbsp;"}&nbsp;&nbsp;{ten}</font>')
    if b["an"]:
        dong.append(f"<i>… và {b['an']} cột khác</i>")
    return "<br>".join(dong)


def _chan_ga(p, ke, loai):
    """Ky hieu dau quan he ERD tai diem p (huong vao duong noi: p -> ke). loai: nhieu / mot / khong_mot."""
    d = math.dist(p, ke) or 1
    dx, dy = (ke[0] - p[0]) / d, (ke[1] - p[1]) / d
    nx, ny = -dy, dx
    x, y = p
    out = []
    vach = lambda k: f'<path d="M{x + dx * k + nx * 7:.1f},{y + dy * k + ny * 7:.1f} L{x + dx * k - nx * 7:.1f},{y + dy * k - ny * 7:.1f}" stroke="#000" stroke-width="1.3"/>'
    if loai == "nhieu":
        a = (x + dx * 14, y + dy * 14)
        out.append(f'<path d="M{a[0]:.1f},{a[1]:.1f} L{x + nx * 8:.1f},{y + ny * 8:.1f} M{a[0]:.1f},{a[1]:.1f} L{x:.1f},{y:.1f} '
                   f'M{a[0]:.1f},{a[1]:.1f} L{x - nx * 8:.1f},{y - ny * 8:.1f}" stroke="#000" stroke-width="1.3" fill="none"/>')
        out.append(vach(19))
    elif loai == "mot":
        out += [vach(7), vach(13)]
    else:
        out.append(vach(9))
        out.append(f'<circle cx="{x + dx * 18:.1f}" cy="{y + dy * 18:.1f}" r="4.5" fill="#fff" stroke="#000" stroke-width="1.3"/>')
    return out


# ------------------------------------------------------------------ luu do tu xep (so do tung chuc nang)
KIEU = {"bd": "dau_cuoi", "kt": "dau_cuoi", "xl": "xu_ly", "vao": "du_lieu", "tl": "tai_lieu", "db": "csdl", "con": "con",
        "qd": "quyet_dinh", "lap": "quyet_dinh"}
W_CHINH, W_NHANH, W_DAU, W_QD = 330, 250, 250, 250
KHE = 32


def kich_thuoc(loai, van_ban, w_cot):
    """(rong, cao, dong) cua 1 nut theo loai."""
    k = KIEU[loai]
    if k == "quyet_dinh":
        w = W_QD
        dong = boc_can(van_ban, w * 0.6)
        if len(dong) > 3:
            w = 300
            dong = boc_can(van_ban, w * 0.62)
        return w, max(86, 50 + DONG * len(dong)), dong
    if k == "dau_cuoi":
        w = min(w_cot, W_DAU)
        dong = boc_can(van_ban, w - 30)
        return w, max(38, 14 + DONG * len(dong)), dong
    if k == "csdl":
        w = w_cot * 0.82
        dong = boc_can(van_ban, w - 24)
        return w, 40 + DONG * len(dong), dong
    w = w_cot
    dong = boc_can(van_ban, w - (48 if k in ("du_lieu", "con") else 28))
    return w, max(40, 16 + DONG * len(dong)) + (12 if k == "tai_lieu" else 0), dong


def luu_do(ten, buoc, ghi_chu=None):
    """buoc: danh sach
         (loai, van_ban)                                 loai: bd kt xl vao tl db con; 'xl@id' dat ten nut
         ('qd', cau_hoi, nhan_chinh, nhan_nhanh, [buoc nhanh], sau)   nhanh sang phai; sau: None | 'tiep' | 'toi:id'
         ('lap', cau_hoi, 'id_quay_ve', nhan_lap, nhan_tiep)         lap: quay ve nut id ben trai
    Luong chinh di doc; nhanh 'Khong' sang phai roi nhap lai luong chinh ngay tren nut dich."""
    s = So(ten)
    XM = 0.0
    XS = XM + W_CHINH / 2 + 80 + W_NHANH / 2

    def tach(b):
        loai, _, id_ = b[0].partition("@")
        return loai, id_
    ids = [tach(b)[1] or f"n{i}" for i, b in enumerate(buoc)]
    dich = {}                                  # id nut dich -> so nhanh nhap vao
    for i, b in enumerate(buoc):
        if tach(b)[0] == "qd" and b[5]:
            d = ids[i + 1] if b[5] == "tiep" else b[5][4:]
            if d not in ids:
                sys.exit(f"[{ten}] nhanh nhap vao nut khong co: {d}")
            dich[d] = dich.get(d, 0) + 1
    y, bien_nhanh = 0.0, -1e9
    truoc, nhan_cho, nhap, lap = None, None, [], []
    for i, b in enumerate(buoc):
        loai, _ = tach(b)
        id_ = ids[i]
        w, h, dong = kich_thuoc(loai, b[1], W_CHINH)
        top = y
        if id_ in dich:
            top = max(top, bien_nhanh + 22 + 9 * dich[id_])
        s.them(id_, XM, top + h / 2, w, h, dong, KIEU[loai])
        if truoc is not None:
            s.noi(truoc, "b", id_, "t")
            if nhan_cho:
                s.nhan(XM + 8, s.neo(truoc, "b")[1] + 12, [nhan_cho], canh="start")
        nhan_cho = None
        truoc = None if loai == "kt" else id_
        y = top + h + KHE
        if loai == "qd":
            _, _, nhan_chinh, nhan_nhanh, nhanh, sau = b
            nhan_cho = nhan_chinh
            if nhan_chinh:
                y += 6
            yq = top + h / 2
            truoc_n = None
            yn = None
            for j, bn in enumerate(nhanh):
                ln, idn = tach(bn)
                idn = idn or f"{id_}s{j}"
                wn, hn, dn = kich_thuoc(ln, bn[1], W_NHANH)
                if yn is None:
                    yn = max(yq - hn / 2, bien_nhanh + KHE)
                s.them(idn, XS, yn + hn / 2, wn, hn, dn, KIEU[ln])
                if truoc_n is None:
                    p = s.neo(id_, "r")
                    if abs(yn + hn / 2 - yq) < 0.5:
                        s.duong([p, s.neo(idn, "l")], src=id_, dst=idn)
                    else:
                        s.duong([p, (XS, yq), s.neo(idn, "t")], src=id_, dst=idn)
                    s.nhan(p[0] + 8, yq - 11, [nhan_nhanh], canh="start")
                else:
                    s.noi(truoc_n, "b", idn, "t")
                truoc_n = idn
                yn += hn + KHE
                bien_nhanh = yn - KHE
            if sau:
                nhap.append((truoc_n, ids[i + 1] if sau == "tiep" else sau[4:]))
        if loai == "lap":
            _, _, ve, nhan_lap, nhan_tiep = b
            lap.append((id_, ve, nhan_lap))
            nhan_cho = nhan_tiep
            y += 6
    # nhanh nhap lai luong chinh: lan ben phai, nhanh bat dau thap hon thi lan gan hon va nhap cao hon
    phai = max(n["x"] + n["w"] / 2 for n in s.nut.values())
    nhap.sort(key=lambda t: -s.nut[t[0]]["y"])
    theo_dich = {}
    for k, (tu, d) in enumerate(nhap):
        theo_dich.setdefault(d, []).append(k)
    for k, (tu, d) in enumerate(nhap):
        lan = phai + 22 + 12 * k
        thu = theo_dich[d].index(k)
        yj = s.neo(d, "t")[1] - 12 - 9 * (len(theo_dich[d]) - 1 - thu)     # lan xa hon nhap thap hon: khong cat nhau
        n = s.nut[tu]
        s.duong([(n["x"] + n["w"] / 2, n["y"]), (lan, n["y"]), (lan, yj), (XM, yj)], src=tu)
    # vong lap: lan ben trai, vong dong truoc thi lan gan hon
    trai = min(n["x"] - n["w"] / 2 for i_, n in s.nut.items() if abs(n["x"] - XM) < 1)
    for k, (tu, ve, nhan_lap) in enumerate(lap):
        lan = trai - 24 - 12 * k
        p, q = s.neo(tu, "l"), s.neo(ve, "l")
        s.duong([p, (lan, p[1]), (lan, q[1]), q], src=tu, dst=ve)
        s.nhan(p[0] - 8, p[1] - 11, [nhan_lap], canh="end")
    if ghi_chu:
        day = max(n["y"] + n["h"] / 2 for n in s.nut.values())
        rong = max(n["x"] + n["w"] / 2 for n in s.nut.values()) + 40 - (trai - 40)
        dong = [x for g in ghi_chu for x in boc("_" + g, rong, FS)]
        s.nhan((trai - 40 + rong / 2) - 20, day + 22 + DONG * len(dong) / 2, dong, fs=FS * 0.95, nen=False)
    s.vua_khung()
    return s


# ------------------------------------------------------------------ so do "buoc lon" (gop y GVHD 26/11: so do to, it o, duong di ro, ket o "Dat duoc")
# Chen Word rong 16 cm: so do rong ~950 px, chu 21 px -> ~10 pt (so do cu ~6-7 pt). Moi o: tieu de dam, cac y ngan, dong cuoi "→ dau ra".
CHU_LON, O_RONG, KHE_NGANG, KHE_DOC = 21, 282, 36, 74
LE_CHU = 26


def _dong_o(tieu_de, y_chinh, ra):
    dong = ["**" + d for d in boc(tieu_de, O_RONG - LE_CHU, CHU_LON * 1.06)]
    for y in y_chinh:                                   # y bat dau "~": dong noi tiep y truoc, thut le, khong cham dau dong
        tach = boc(y if y.startswith("~") else ("• " + y), O_RONG - LE_CHU, CHU_LON)      # "~" giu qua boc (khong phai khoang trang)
        if len(tach) > 1 and len(tach[-1].split()) == 1:
            print(f"  CANH BAO chu le 1 tu cuoi y: '{y}'")
        dong += tach
    if ra:
        dong += ["_" + d for d in boc("→ " + ra, O_RONG - LE_CHU, CHU_LON * 0.9)]
    return dong


def so_do_lon(ten, buoc, dat_duoc, vong=(), ghi_chu=None, nhan_xuong=None):
    """buoc: [(tieu de, [y chinh], dau ra)]; dat_duoc: (tieu de, [y]) -> o cuoi bo tron.
    Xep chu U: hang 1 trai -> phai, hang 2 phai -> trai, ... (3 cot). vong: [(i, j, nhan)] mui ten net dut tu o i ve o j
    (cung hang, j <= i; i == j: tu lap), ve duoi hang. nhan_xuong: {i: nhan} cho mui ten xuong hang tu o i."""
    s = So(ten)
    o = [(t, y, r, "xu_ly") for t, y, r in buoc] + [(dat_duoc[0], dat_duoc[1], None, "dau_cuoi")]
    n, cot = len(o), 3
    hang = [list(range(k, min(k + cot, n))) for k in range(0, n, cot)]
    x_cot = [O_RONG / 2 + c * (O_RONG + KHE_NGANG) for c in range(cot)]
    vi_tri = {}
    y = 0.0
    for h, ds in enumerate(hang):
        dong = {i: _dong_o(*o[i][:3]) for i in ds}
        cao = 24 + DONG * CHU_LON / FS * max(len(d) for d in dong.values())
        for k, i in enumerate(ds):
            c = k if h % 2 == 0 else cot - 1 - k
            s.nut[f"o{i}"] = dict(x=x_cot[c], y=y + cao / 2, w=O_RONG, h=cao, kieu=o[i][3], dong=dong[i], fs=CHU_LON, net="solid", canh_chu="start")
            vi_tri[i] = h
        co_vong = any(vi_tri.get(a) == h for a, _, _ in vong if a in ds)
        y += cao + KHE_DOC + (40 if co_vong else 0)
    for i in range(n - 1):
        a, b = f"o{i}", f"o{i + 1}"
        if vi_tri[i] == vi_tri[i + 1]:
            trai_sang_phai = vi_tri[i] % 2 == 0
            s.noi(a, "r" if trai_sang_phai else "l", b, "l" if trai_sang_phai else "r")
        else:
            s.noi(a, "b", b, "t")
            if nhan_xuong and i in nhan_xuong:
                s.nhan(s.nut[a]["x"] + O_RONG / 2 - 4, (s.neo(a, "b")[1] + s.neo(b, "t")[1]) / 2, ["_" + nhan_xuong[i]], fs=21, canh="end")
    xuong = {i for i in range(n - 1) if vi_tri[i] != vi_tri[i + 1]}     # o co mui ten xuong hang: vong lap tranh giua day o
    for k, (i, j, nhan) in enumerate(vong):
        a, b = s.nut[f"o{i}"], s.nut[f"o{j}"]
        yv = a["y"] + a["h"] / 2 + 34
        if i == j:
            l1, l2 = (-30, -110) if i in xuong else (60, -60)
            p, q = s.neo(f"o{i}", "b", l1), s.neo(f"o{i}", "b", l2)
            s.duong([p, (p[0], yv), (q[0], yv), q], src=f"o{i}", dst=f"o{j}")
            s.nhan(a["x"] + (l1 + l2) / 2, yv + 20, [nhan], fs=19, nen=False)
        else:
            p, q = s.neo(f"o{i}", "b", -70 if i in xuong else 0), s.neo(f"o{j}", "b")
            s.duong([p, (p[0], yv), (q[0], yv), q], net="dashed", src=f"o{i}", dst=f"o{j}")
            s.nhan((p[0] + q[0]) / 2, yv + 20, [nhan], fs=19, nen=False)
    if ghi_chu:
        day = max(v["y"] + v["h"] / 2 for v in s.nut.values()) + (60 if any(vi_tri[i] == len(hang) - 1 for i, _, _ in vong) else 0)
        rong = cot * O_RONG + (cot - 1) * KHE_NGANG
        dong = [x for g in ghi_chu for x in boc("_" + g, rong * 0.86, 20)]     # vua_khung do chu nghieng theo co 20 (khong nhan 0,86)
        s.nhan(rong / 2, day + 24 + DONG * 20 / FS * len(dong) / 2, dong, fs=20, nen=False)
    s.vua_khung(le=14)
    return s


# ------------------------------------------------------------------ so do tong quan 1: luong du lieu tong the
def so_luong_du_lieu():
    kiem("data/raw/giao_dich_nhap_xuat_ton_THO.csv", "data/reference/sku_master.csv", "data/reference/lich_ngay_nghi_kho.csv",
         "data/reference/lich_su_kien_prophet.csv", "data/reference/lich_khuyen_mai.csv", "src/lam_sach.py", "src/dac_trung.py",
         "src/mo_hinh_baseline.py", "src/mo_hinh_prophet.py", "src/mo_hinh_lightgbm.py", "src/nang_cap_du_bao_v4.py", "src/mo_hinh_dl.py",
         "src/mo_hinh_nf.py", "src/nap_database.py", "src/du_bao_tuong_lai.py", "src/ton_kho.py", "src/do_nhay.py", "src/gom_don.py",
         "src/cham_diem_ncc.py", "src/chi_so_kho.py", "app/dashboard.py", "src/xuat_power_bi.py",
         "src/so_lieu_do_an.py", "src/chay_lai_toan_bo.py", "database/schema.sql")
    s = So("1_luong_du_lieu")
    s.them("in1", 180, 55, 310, 62, ["Giao dịch nhập – xuất – tồn (thô)", "`data/raw/giao_dich_nhap_xuat_ton_THO.csv"], "du_lieu")
    s.them("in2", 500, 55, 300, 62, ["Danh mục mã hàng, giá, nhà cung cấp", "`data/reference/sku_master.csv"], "du_lieu")
    s.them("in3", 820, 55, 300, 62, ["Lịch lễ, khuyến mãi, ngày kho nghỉ", "`data/reference/lich_*.csv"], "du_lieu")
    s.them("ls", 500, 170, 470, 74, ["**1. Làm sạch", "bỏ dòng trùng, sửa dòng lỗi, đánh dấu ngày hết hàng, ngày kho nghỉ",
                                     "`src/lam_sach.py  →  data/clean/giao_dich_sach.csv"])
    s.them("dt", 500, 285, 470, 74, ["**2. Đặc trưng", "biến lịch, lễ, khuyến mãi, giá trị trễ; phân nhóm ABC × XYZ",
                                     "`src/dac_trung.py  →  data/features/dac_trung.csv"])
    s.them("mh", 500, 415, 470, 104, ["**3. Mô hình dự báo", "mốc, Prophet, LightGBM, kết hợp, LSTM/RNN, TiDE/N-HiTS/TFT",
                                      "kiểm định cuốn chiếu, chọn theo luật ghi trước",
                                      "`src/mo_hinh_*.py, src/nang_cap_du_bao*.py", "`→  reports/du_bao/*.csv, reports/ket_qua_mo_hinh.csv"])
    s.them("nap", 500, 540, 470, 62, ["**4. Nạp cơ sở dữ liệu + kiểm tra toàn vẹn", "`src/nap_database.py  (theo database/schema.sql)"])
    s.them("db", 500, 662, 230, 104, ["**Cơ sở dữ liệu", "SQLite", "`data/kho_hang.db"], "csdl")
    s.them("tl", 160, 660, 250, 84, ["**5. Dự báo 28 ngày tới", "ngày chưa xảy ra", "`src/du_bao_tuong_lai.py"])
    s.them("tk", 840, 660, 250, 104, ["**6. Tồn kho, nghiệp vụ kho", "SS, ROP, lượng đặt;", "mô phỏng 12 tháng, 4 chính sách;",
                                      "độ nhạy, gom đơn, chấm điểm NCC", "`src/ton_kho.py, do_nhay.py, ..."])
    s.them("ds", 185, 850, 290, 84, ["**Dashboard kế hoạch đặt hàng", "5 màn, chỉ đọc CSDL", "`app/dashboard.py"])
    s.them("pbi", 500, 850, 290, 84, ["**Power BI", "mô hình hình sao 3 dim + 3 fact", "`src/xuat_power_bi.py → reports/power_bi"])
    s.them("bc", 815, 852, 290, 92, ["**Báo cáo, sổ số liệu đồ án", "mọi số đọc từ CSDL và tệp kết quả", "`src/so_lieu_do_an.py → reports/*.md"],
           "tai_lieu")
    s.noi("in1", "b", "ls", "t", lech_b=-150)
    s.noi("in2", "b", "ls", "t")
    s.noi("in3", "b", "ls", "t", lech_a=-40, lech_b=150)
    s.noi("in3", "b", "dt", "r", qua=[(880, 285)], lech_a=60)
    s.noi("ls", "b", "dt", "t")
    s.noi("dt", "b", "mh", "t")
    s.noi("mh", "b", "nap", "t")
    s.noi("nap", "b", "db", "t")
    s.noi("dt", "l", "nap", "l", qua=[(40, 285), (40, 540)], nhan=["danh mục,", "giao dịch sạch"], vt_nhan=(40, 420))
    s.noi("db", "l", "tl", "r", hai_dau=True, nhan=["đọc / ghi"], vt_nhan=(330, 645))
    s.noi("db", "r", "tk", "l", hai_dau=True, nhan=["đọc / ghi"], vt_nhan=(670, 645))
    for k in ("ds", "pbi", "bc"):
        s.noi("db", "b", k, "t", qua=[(500, 760), (s.nut[k]["x"], 760)])
    s.nhan(500, 940, ["_Cùng luồng chạy lại cho số bán thật M5 (du_lieu_nguon/m5, du_lieu_nguon/m5_kho). "
                      "Chạy lại toàn bộ từ đầu: python src/chay_lai_toan_bo.py"], fs=13, nen=False)
    s.vua_khung()
    return s


# ------------------------------------------------------------------ so do tong quan 2: luong nguoi dung tren dashboard
def so_nguoi_dung():
    man = ten_man()
    ten = dict(man)
    can = {"hom_nay": "Hôm nay", "du_bao": "Dự báo", "mat_hang": "Mặt hàng", "ket_qua": "Kịch bản & kết quả", "thu_nghiem": "Thử nghiệm mô hình",
           "du_lieu": "Dữ liệu & phương pháp"}
    if ten != can:
        sys.exit(f"Man dashboard khac so do: {ten}")
    kiem(*[f"app/trang/{k}.py" for k in ten], "app/chung.py")
    s = So("2_nguoi_dung")
    cot = [130 + 245 * i for i in range(len(man))]
    gx = (cot[0] + cot[-1]) / 2                                       # giua cac cot
    s.them("mo", gx, 36, 360, 44, ["Người lập kế hoạch mở dashboard"], "dau_cuoi")
    s.them("dp", gx, 125, 760, 76, ["**Đầu phiếu: bộ lọc chung, áp cho mọi màn",
                                     "ngày lập phiếu (giả lập “hôm nay”) · chính sách đặt hàng · nhóm ABC · nhóm XYZ",
                                     "_chuyển màn bằng " + str(len(man)) + " thẻ ngay dưới đầu phiếu"])
    s.noi("mo", "b", "dp", "t")
    noi_dung = {
        "hom_nay": [["**4 ô tình trạng cuối ngày", "hết hàng · đặt hôm nay ·", "dưới ROP · đủ hàng", "_bấm ô để lọc"],
                    ["**Đơn cần duyệt", "Duyệt / Sửa số lượng /", "Bỏ qua từng dòng"],
                    ["**Tải phiếu đặt hàng", "theo nhà cung cấp"],
                    ["**Lịch 12 tháng", "bấm một ngày để", "lập phiếu ngày đó", "_→ đổi ngày ở đầu phiếu"],
                    ["**Danh sách theo dõi", "mã cần chú ý", "_→ bấm một dòng: mở", "_màn Mặt hàng của mã đó"]],
        "du_bao": [["**Dự báo 28 ngày tới", "toàn kho, ngày chưa", "xảy ra"],
                   ["**Chọn một mặt hàng", "dự báo và khoảng", "80% / 95%"],
                   ["**Chạy mô hình ngay", "học lại, tính dự báo", "từng bước"],
                   ["**Vì sao ra con số này", "chọn một ngày, xem", "phần đóng góp"],
                   ["**Thử nếu: khuyến mãi", "kéo khoảng ngày;", "so sánh toàn kho"]],
        "mat_hang": [["**Tồn kho 12 tháng", "của mã đang xem", "_→ bấm dải trạng thái:", "_đổi ngày ở đầu phiếu"],
                     ["**Dự báo và thực tế", "WMAPE, Bias của mã"],
                     ["**Thử nếu…", "mức phục vụ,", "hàng về chậm thêm"],
                     ["**Kết quả cả năm", "của mã này"],
                     ["**Trữ hàng livestream", "phát lại phiên", "từng giờ"]],
        "ket_qua": [["**Trước – sau", "AI + hiệu chỉnh so với", "dự báo mốc"],
                    ["**Bốn chỉ số chính", "Fill Rate, tồn, chi phí", "_→ bấm một chính sách:", "_đổi chính sách ở đầu phiếu"],
                    ["**Theo nhóm XYZ", "tồn kho đổi lấy", "mức đáp ứng"],
                    ["**Chỉ số kho, gom đơn,", "chấm điểm NCC,", "hạn dùng, sức chứa"],
                    ["**Thử độ nhạy", "chọn kịch bản: hàng", "về trễ, chi phí tăng"]],
        "thu_nghiem": [["**Bước 1 · Dữ liệu", "dự báo cái gì, mã nào,", "mốc, tầm dự báo"],
                       ["**Bước 2 · Thuật toán", "ARIMA, ETS, Prophet,", "LightGBM, hồi quy,", "RNN, LSTM…"],
                       ["**Bước 3 · Tham số", "chỉnh từng con số;", "hiệu chỉnh lệch (bias)"],
                       ["**Thực thi", "WMAPE, Bias, MAE,", "RMSE, biểu đồ"],
                       ["**So sánh các lần chạy", "đổi thuật toán / tham số", "rồi chạy lại"]],
        "du_lieu": [["**Dữ liệu này là gì", "đọc trước khi", "xem kết quả"],
                    ["**Hệ thống chạy", "thế nào", "_các bước trong src/"],
                    ["**Mùa vụ, thứ trong", "tuần, khuyến mãi"],
                    ["**Mô hình nào", "chính xác nhất", "WMAPE năm kiểm tra"],
                    ["**Công thức", "đặt hàng"]],
    }
    for i, (k, t) in enumerate(man):
        x = cot[i]
        s.them(f"m_{k}", x, 235, 220, 46, [f"**Màn {t}"], "dau_cuoi")
        s.noi("dp", "b", f"m_{k}", "t", qua=[(gx, 178), (x, 178)] if x != gx else None)
        y = 300
        truoc = f"m_{k}"
        for j, d in enumerate(noi_dung[k]):
            h = 22 + 19 * len(d)
            s.them(f"{k}{j}", x, y + h / 2, 220, h, d, fs=14)
            s.noi(truoc, "b", f"{k}{j}", "t")
            truoc = f"{k}{j}"
            y += h + 22
    s.nhan(gx, 880, ["_Dòng “→”: thao tác đổi bộ lọc chung hoặc chuyển màn. Mọi màn chỉ đọc CSDL; quyết định duyệt đơn chỉ giữ trong phiên làm việc."],
           fs=13, nen=False)
    s.vua_khung()
    return s


# ------------------------------------------------------------------ so do tong quan 3: use case
def so_use_case():
    kiem("app/dashboard.py", "src/xuat_power_bi.py", "src/chay_lai_toan_bo.py", "src/so_sanh_chay_lai.py", "src/nap_database.py")
    s = So("3_use_case")
    s.them("ht", 595, 530, 790, 1020, [], "nhom")
    s.nhan(595, 42, ["**Hệ thống hỗ trợ dự báo và kế hoạch đặt hàng"], fs=FS + 2, nen=False)
    xl, xr = 440, 840
    uc = {
        "loc": (xl, 95, ["Lọc theo ngày, chính sách,", "nhóm ABC / XYZ"]),
        "tt": (xl, 175, ["Xem tình trạng tồn kho", "cuối ngày"]),
        "duyet": (xl, 255, ["Duyệt / sửa / bỏ qua", "đơn đề xuất"]),
        "phieu": (xl, 335, ["Tải phiếu đặt hàng", "theo nhà cung cấp"]),
        "db": (xl, 415, ["Xem dự báo 28 ngày tới"]),
        "chay": (xl, 495, ["Chạy mô hình và xem", "giải thích một mã"]),
        "mh": (xl, 575, ["Xem chi tiết một mặt hàng"]),
        "live": (xl, 655, ["Lập kế hoạch trữ hàng", "livestream"]),
        "ss": (xr, 175, ["So sánh chính sách", "trước – sau"]),
        "cs": (xr, 255, ["Xem chỉ số kho,", "chấm điểm nhà cung cấp"]),
        "pbi": (xr, 335, ["Xem báo cáo Power BI"]),
        "pp": (xr, 415, ["Xem dữ liệu và", "phương pháp"]),
        "km": (xr, 495, ["Thử nếu: bật", "khuyến mãi"]),
        "thu": (xr, 575, ["Thử nếu: mức phục vụ,", "hàng về chậm"]),
        "tn": (xr, 655, ["Thử nghiệm mô hình: chọn", "thuật toán, tham số, thực thi"]),
        "nap": (xl, 760, ["Chạy luồng dữ liệu,", "nạp cơ sở dữ liệu"]),
        "hl": (xl, 838, ["Huấn luyện, chọn mô hình", "theo luật ghi trước"]),
        "cl": (xl, 916, ["Chạy lại toàn bộ,", "đối chiếu kết quả"]),
        "tl": (xl, 994, ["Tải lại dữ liệu", "trên dashboard"]),
    }
    for k, (x, y, d) in uc.items():
        s.them(k, x, y, 236, 64, d, "uc")
    s.them("kh", 95, 390, 40, 60, ["**Người lập kế hoạch", "**đặt hàng"], "nguoi")
    s.them("ql", 1105, 310, 40, 60, ["**Quản lý kho /", "**ban giám đốc"], "nguoi")
    s.them("cv", 95, 890, 40, 60, ["**Chuyên viên", "**phân tích dữ liệu"], "nguoi")

    def ke(a, b):
        xa, ya = s.nut[a]["x"], s.nut[a]["y"]
        nb = s.nut[b]
        xe = nb["x"] - nb["w"] / 2 if nb["x"] > xa else nb["x"] + nb["w"] / 2
        s.duong([(xa + (22 if nb["x"] > xa else -22), ya), (xe, nb["y"])], mui=False, src=a, dst=b)

    for u in ("loc", "tt", "duyet", "phieu", "db", "chay", "mh", "live"):
        ke("kh", u)
    for u in ("ss", "cs", "pbi", "pp", "tn"):
        ke("ql", u)
    for u in ("nap", "hl", "cl", "tl"):
        ke("cv", u)
    for a, b in (("km", "chay"), ("thu", "mh")):           # a <<extend>> b
        ya = s.nut[a]["y"]
        x1, x2 = s.nut[a]["x"] - 118, s.nut[b]["x"] + 118
        s.duong([(x1, ya), (x2, ya)], net="dashed", mui_dau="ten_rong", src=a, dst=b)
        s.nhan((x1 + x2) / 2, ya - 13, ["«extend»"], fs=12.5)
    s.vua_khung()
    return s


# ------------------------------------------------------------------ so do tong quan 4: ERD
VI = {"dm_nha_cung_cap": "Nhà cung cấp", "dm_sku": "Danh mục mã hàng", "phan_loai_sku": "Phân loại ABC/XYZ",
      "lich_su_kien": "Lịch sự kiện, lễ", "lich_ngay_nghi": "Ngày kho nghỉ", "lich_khuyen_mai": "Lịch khuyến mãi",
      "su_kien_dot_bien": "Sự kiện đột biến", "giao_dich_tho": "Giao dịch thô", "giao_dich_sach": "Giao dịch sạch",
      "nhat_ky_sua_loi": "Nhật ký sửa lỗi", "mo_hinh": "Mô hình dự báo", "ket_qua_mo_hinh": "Kết quả mô hình",
      "du_bao": "Dự báo (mọi mốc)", "nhat_ky_chay": "Nhật ký chạy", "nhu_cau_that": "Nhu cầu thật (chấm)",
      "chinh_sach": "Chính sách đặt hàng", "tham_so_ton_kho": "Tham số tồn kho", "ket_qua_ton_kho": "Kết quả tồn kho",
      "mo_phong_ngay": "Mô phỏng ngày", "kich_ban_do_nhay": "Kịch bản độ nhạy", "ket_qua_do_nhay": "Kết quả độ nhạy"}
THEM = {   # thuoc tinh chinh hien them (ngoai khoa); phai co trong schema
    "dm_sku": ["ten_sku", "nhom_hang", "gia_von", "lead_time_tb", "moq", "chi_phi_dat_hang"],
    "phan_loai_sku": ["abc_train", "xyz_train"], "lich_su_kien": ["ten_su_kien", "ngay", "biet_truoc_28_ngay"],
    "lich_ngay_nghi": ["ly_do"], "lich_khuyen_mai": ["tu_ngay", "den_ngay"], "su_kien_dot_bien": ["su_kien", "tu_ngay", "den_ngay"],
    "giao_dich_tho": ["ngay", "ma_sku", "qty_out"], "giao_dich_sach": ["qty_in", "qty_out", "ton_cuoi_ngay", "het_hang"],
    "nhat_ky_sua_loi": ["qty_out_da_sua", "loai_loi"], "mo_hinh": ["mo_ta", "duoc_chon"],
    "ket_qua_mo_hinh": ["wmape", "bias_pct"], "du_bao": ["du_bao", "thuc_te", "thap_80", "cao_80"],
    "nhat_ky_chay": ["buoc", "trang_thai"], "nhu_cau_that": ["nhu_cau"],
    "chinh_sach": ["mo_hinh_du_bao", "quy_tac_luong_dat", "hieu_chinh_lech"],
    "tham_so_ton_kho": ["he_so_hieu_chinh", "ss_tb", "rop_tb", "eoq_tb"],
    "ket_qua_ton_kho": ["da_dap_ung", "ton_tb", "chi_phi_dat", "loi_nhuan_mat"],
    "mo_phong_ngay": ["ton_cuoi", "dat_hang", "rop"], "kich_ban_do_nhay": ["nhom", "tham_so"],
    "ket_qua_do_nhay": ["da_dap_ung", "ton_tb"],
}
VI_TRI = {   # bang: (x trai, y tren, rong); duong noi ve theo toa do o so_erd (chinh vi tri thi chinh ca duong)
    "phan_loai_sku": (30, 40, 230), "lich_khuyen_mai": (30, 190, 230), "giao_dich_sach": (30, 360, 230),
    "nhat_ky_sua_loi": (30, 590, 230), "nhu_cau_that": (30, 760, 230),
    "dm_nha_cung_cap": (380, 40, 210), "dm_sku": (360, 180, 250),
    "du_bao": (680, 150, 220), "mo_hinh": (980, 40, 240), "ket_qua_mo_hinh": (980, 200, 240),
    "chinh_sach": (720, 470, 240), "tham_so_ton_kho": (360, 700, 230), "ket_qua_ton_kho": (610, 700, 230),
    "mo_phong_ngay": (860, 700, 210), "ket_qua_do_nhay": (1090, 700, 230), "kich_ban_do_nhay": (1090, 900, 230),
    "lich_su_kien": (30, 1060, 240), "lich_ngay_nghi": (290, 1060, 230), "su_kien_dot_bien": (540, 1060, 240),
    "giao_dich_tho": (800, 1060, 230), "nhat_ky_chay": (1050, 1060, 260),
}


def cot_erd(b, t):
    """Cac cot cua bang b hien tren ERD: khoa (PK, FK) roi cac cot chinh trong THEM (dung chung voi chu giai o src/chu_giai_csdl.py)."""
    cot = [c for c, _ in t["cot"] if c in t["pk"] or c in t["fk"]]
    return cot + [c for c in THEM.get(b, []) if c not in cot]


def so_erd():
    sch = doc_schema()
    thieu_bang = set(sch) ^ set(VI_TRI)
    if thieu_bang:
        sys.exit(f"ERD lech schema: {sorted(thieu_bang)}")
    for b, cs in THEM.items():
        ten_cot = {c for c, _ in sch[b]["cot"]}
        if not set(cs) <= ten_cot:
            sys.exit(f"ERD: cot khong co trong {b}: {set(cs) - ten_cot}")
    s = So("4_erd")
    o = {}
    for b, (x, y, w) in VI_TRI.items():
        t = sch[b]
        cot = cot_erd(b, t)
        an = len(t["cot"]) - len(cot)
        h = 30 + 19 * (len(cot) + (1 if an > 0 else 0)) + 8
        o[b] = (x, y, w, h)
        khoa = lambda c: ("PK" if c in t["pk"] else "") + (",FK" if c in t["pk"] and c in t["fk"] else ("FK" if c in t["fk"] else ""))
        s.them(b, x + w / 2, y + h / 2, w, h, [], "bang")
        s.nut[b]["bang"] = dict(ten=b, vi=VI[b], cot=[(khoa(c), c, c in t["pk"]) for c in cot], an=an)
        if rong_chu(b, 14, True) + rong_chu(VI[b], 12) + 22 > w:
            print(f"  CANH BAO [erd] tieu de tran: {b}")
    ve = set()

    def r(con, cha, *diem):
        """Quan he con (bang co khoa ngoai) -> cha; diem: duong gap khuc tu canh bang con toi canh bang cha."""
        ve.add((con, cha))
        tren_canh = lambda b, q: (abs(q[0] - o[b][0]) < .5 or abs(q[0] - o[b][0] - o[b][2]) < .5 or
                                  abs(q[1] - o[b][1]) < .5 or abs(q[1] - o[b][1] - o[b][3]) < .5)
        if not (tren_canh(con, diem[0]) and tren_canh(cha, diem[-1])):
            sys.exit(f"ERD: duong {con} -> {cha} khong bat dau / ket thuc o canh bang")
        mot_mot = set(sch[con]["pk"]) <= set(sch[con]["fk"]) and len(sch[con]["pk"]) == 1
        s.duong(list(diem), mui=False, src=con, dst=cha, er=("khong_mot" if mot_mot else "nhieu", "mot"))

    sku = "dm_sku"
    giua = lambda b: o[b][1] + o[b][3] / 2
    day = lambda b: o[b][1] + o[b][3]
    r(sku, "dm_nha_cung_cap", (485, 180), (485, day("dm_nha_cung_cap")))
    for i, (b, lan) in enumerate([("phan_loai_sku", 290), ("lich_khuyen_mai", 302), ("giao_dich_sach", 314),
                                  ("nhat_ky_sua_loi", 326), ("nhu_cau_that", 338)]):
        r(b, sku, (260, giua(b)), (lan, giua(b)), (lan, 205 + 40 * i), (360, 205 + 40 * i))
    r("du_bao", sku, (680, 260), (610, 260))
    r("du_bao", "mo_hinh", (790, 150), (790, 97), (980, 97))
    r("ket_qua_mo_hinh", "mo_hinh", (1100, 200), (1100, day("mo_hinh")))
    ds = day(sku)
    r("tham_so_ton_kho", sku, (420, 700), (420, ds))
    r("ket_qua_ton_kho", sku, (630, 700), (630, 450), (500, 450), (500, ds))
    r("mo_phong_ngay", sku, (1050, 700), (1050, 430), (540, 430), (540, ds))
    r("ket_qua_do_nhay", sku, (1300, 700), (1300, 410), (580, 410), (580, ds))
    r("tham_so_ton_kho", "chinh_sach", (570, 700), (570, 530), (720, 530))
    r("ket_qua_ton_kho", "chinh_sach", (770, 700), (770, day("chinh_sach")))
    r("mo_phong_ngay", "chinh_sach", (910, 700), (910, day("chinh_sach")))
    r("ket_qua_do_nhay", "chinh_sach", (1110, 700), (1110, 560), (960, 560))
    r("ket_qua_do_nhay", "kich_ban_do_nhay", (1205, day("ket_qua_do_nhay")), (1205, 900))
    can = {(b, p) for b, t in sch.items() for p in set(t["fk"].values())}
    if can != ve:
        sys.exit(f"ERD: quan he chua ve {sorted(can - ve)}; ve thua {sorted(ve - can)}")
    s.duong([(20, 1037), (1320, 1037)], net="dashed", mui=False)
    s.nhan(670, 1222, ["_Dưới đường nét đứt: bảng không có khóa ngoại (lịch, dữ liệu thô, nhật ký). "
                       "PK: khóa chính (gạch chân), FK: khóa ngoại. Ký hiệu chân gà: một – nhiều; vòng tròn: một – không hoặc một."],
           fs=13, nen=False)
    s.nhan(670, 1245, [f"_Đọc trực tiếp từ database/schema.sql: {len(sch)} bảng, {sum(len(t['fk']) for t in sch.values())} khóa ngoại."],
           fs=13, nen=False)
    s.vua_khung()
    return s


# ------------------------------------------------------------------ xuat
def trinh_duyet():
    for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe", shutil.which("msedge") or "", shutil.which("google-chrome") or ""):
        if p and os.path.exists(p):
            return p
    return None


def xuat_png(svg, png, w, h, ti_le=3):
    tdu = trinh_duyet()
    if not tdu:
        print("  Khong tim thay Edge / Chrome: chi co SVG")
        return False
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as hs:
        subprocess.run([tdu, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={hs}",
                        f"--force-device-scale-factor={ti_le}", f"--window-size={w},{h}", f"--screenshot={png}",
                        "file:///" + svg.replace("\\", "/")], capture_output=True, timeout=120)
        for _ in range(40):                     # trinh duyet co the ghi tep sau khi tien trinh chinh thoat
            if os.path.exists(png):
                return True
            time.sleep(0.25)
    return False


def danh_sach():
    """[(ma, ten hien thi, ham ve, muc dung trong do an)] theo thu tu hinh."""
    import so_do_chuc_nang as F
    return [("1_luong_du_lieu", "Luồng dữ liệu tổng thể của hệ thống", F.luong_du_lieu, "4.1"),
            ("2_nguoi_dung", "Luồng người dùng trên dashboard", so_nguoi_dung, "4.9.1"),
            ("3_use_case", "Sơ đồ use case", so_use_case, "4.9"),
            ("4_erd", "Sơ đồ thực thể – liên kết (ERD) của cơ sở dữ liệu", so_erd, "4.1")] + F.DANH_SACH


def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    ds = danh_sach()
    chon = [d for d in ds if not sys.argv[1:] or any(a in d[0] for a in sys.argv[1:])]
    os.makedirs(RA, exist_ok=True)
    for ma, ten, ham, _ in chon:
        s = ham()
        s.ten = ma
        f = os.path.join(RA, ma + ".svg")
        with open(f, "w", encoding="utf-8") as t:
            t.write(s.svg())
        with open(f[:-4] + ".drawio", "w", encoding="utf-8") as t:
            t.write(s.drawio())
        png = f[:-4] + ".png"
        if os.path.exists(png):
            os.remove(png)
        ok = xuat_png(f, png, s.w, s.h)
        print(f"{ma:<26} {s.w}x{s.h}  -> .svg .drawio{' .png' if ok else ''}")
    if not sys.argv[1:]:
        L = ["# Danh sách sơ đồ cho đồ án", "", "Tạo bằng `python src/ve_so_do.py`. Mỗi sơ đồ có `.png` (chèn Word), `.svg` và `.drawio` "
             "(mở bằng draw.io để sửa). Chú thích hình đặt dưới hình trong Word, đánh số lại theo mẫu của trường.", "",
             "| Tệp | Tên hình | Dùng ở mục |", "|---|---|---|"]
        L += [f"| `{ma}.png` | {ten} | {muc} |" for ma, ten, _, muc in ds]
        with open(os.path.join(RA, "danh_sach_hinh.md"), "w", encoding="utf-8") as t:
            t.write("\n".join(L) + "\n")
    if THIEU:
        sys.exit("Duong dan tren so do khong ton tai:\n  " + "\n  ".join(sorted(set(THIEU))))


if __name__ == "__main__":
    main()

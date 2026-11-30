"""Dung BIA NGOAI co GAY SACH theo trang 1 cua mau truong do_an/mau_truong/PL02_A_BiaThuyetMinh.pdf (in rieng khi dong bia cung).
Trang bia lot (trang 2 cua mau) nam trong do an chinh (tao_do_an.py). Thong tin lay tu do_an/thong_tin.json.
Vi tri / co chu do tu tep mau (pt, trang A4 595 x 842): gay x 44-83, y 17-827, vien 0,5 pt, chu dam 12 doc tu duoi len;
khung bia vien doi x 89-535, y 71-768; truong y 77, DO AN 25 pt y 277, nganh y 312, DE TAI y 376, ten de tai 20 pt y 406,
thong tin 14 pt y 608, Da Nang 13 pt y 730.
Chay: python src/bao_cao_word/tao_bia_ngoai.py [--khong_pdf]  -> reports/word/bia_ngoai.docx (+ .pdf neu co Word)."""
import os
import subprocess
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.shared import Cm, Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tao_do_an import FONT, GOC, TT, phan_tu, qn  # noqa: E402

RA = os.path.join(GOC, "reports", "word", "bia_ngoai.docx")
LOGO = os.path.join(GOC, "do_an", "mau_truong", "logo.png")


def chu_gay():
    """Dong chu tren gay: ten sinh vien, ten de tai (in hoa), nam (lay tu noi_thang_nam, VD 'Da Nang, 12/2026' -> 2026)."""
    nam = TT["noi_thang_nam"].strip().split("/")[-1]
    return f"{TT['sinh_vien']}{' ' * 10}{TT['ten_de_tai'].upper()}{' ' * 10}{nam}"


def doan(d, chu_hoac_phan, co, dam=True, sau=0, gian=1.0):
    """Mot doan can giua; chu_hoac_phan: chuoi, hoac [(chu, dam)] cho dong co nhan thuong + gia tri dam."""
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before, pf.space_after = Pt(0), Pt(sau)
    pf.line_spacing = gian
    for chu, dm in ([(chu_hoac_phan, dam)] if isinstance(chu_hoac_phan, str) else chu_hoac_phan):
        r = p.add_run(chu)
        r.font.name, r.font.size, r.font.bold = FONT, Pt(co), dm
    return p


def xuong_dong(p, co, dam=True):
    r = p.add_run()
    r.add_break()
    r.font.size, r.font.bold = Pt(co), dam


def bang_gay(d, chu):
    """Gay sach: bang noi 1 o, dat theo toa do trang (khong day noi dung bia), chu xoay doc doc tu duoi len (btLr)."""
    t = d.add_table(rows=1, cols=1)
    tbl = t._tbl
    tpr = tbl.tblPr
    tpr.append(phan_tu("w:tblpPr", **{"w:leftFromText": 0, "w:rightFromText": 0, "w:vertAnchor": "page", "w:horzAnchor": "page",
                                       "w:tblpX": 50 * 20, "w:tblpY": 17 * 20}))   # Word lui bang 6 pt (le o) -> canh vao x = 44 pt nhu mau
    tpr.append(phan_tu("w:tblW", **{"w:w": 39 * 20, "w:type": "dxa"}))
    bd = phan_tu("w:tblBorders")
    for k in ("top", "left", "bottom", "right"):
        bd.append(phan_tu(f"w:{k}", **{"w:val": "single", "w:sz": 4, "w:space": 0, "w:color": "000000"}))
    tpr.append(bd)
    tr = tbl.findall(qn("w:tr"))[0]
    trpr = phan_tu("w:trPr")
    trpr.append(phan_tu("w:trHeight", **{"w:val": 810 * 20, "w:hRule": "exact"}))
    tr.insert(0, trpr)
    o = t.cell(0, 0)
    o.width = Pt(39)
    tcpr = o._tc.get_or_add_tcPr()
    tcpr.append(phan_tu("w:textDirection", **{"w:val": "btLr"}))
    tcpr.append(phan_tu("w:vAlign", **{"w:val": "center"}))
    p = o.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(chu)
    r.font.name, r.font.size, r.font.bold = FONT, Pt(12), True
    return t


def main():
    d = Document()
    st = d.styles["Normal"]
    st.font.name, st.font.size = FONT, Pt(14)
    rpr = st.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = phan_tu("w:rFonts")
        rpr.insert(0, rf)
    for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(k), FONT)
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.top_margin, s.bottom_margin, s.left_margin, s.right_margin = Cm(2.75), Cm(2.8), Cm(3.4), Cm(2.4)
    bd = phan_tu("w:pgBorders", **{"w:offsetFrom": "text"})
    for k in ("top", "left", "bottom", "right"):
        bd.append(phan_tu(f"w:{k}", **{"w:val": "thinThickSmallGap", "w:sz": 24, "w:space": 4, "w:color": "000000"}))
    s._sectPr.append(bd)

    bang_gay(d, chu_gay())
    d.paragraphs[0]._p.getparent().remove(d.paragraphs[0]._p) if d.paragraphs and not d.paragraphs[0].text else None
    p = doan(d, TT["truong"], 14, sau=0)
    xuong_dong(p, 14)
    p.add_run(TT["khoa"]).font.bold = True
    p.paragraph_format.space_after = Pt(39)
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(41)
    p.add_run().add_picture(LOGO, width=Cm(3))
    doan(d, "ĐỒ ÁN TỐT NGHIỆP", 25, sau=6)
    doan(d, f"NGÀNH: {TT['nganh']}", 16, sau=45)
    doan(d, "ĐỀ TÀI:", 14, sau=14)
    dong = [x.strip() for x in TT.get("ten_de_tai_bia", TT["ten_de_tai"]).split("|")]
    p = doan(d, dong[0], 20, gian=1.15, sau=123)
    for x in dong[1:]:
        xuong_dong(p, 20)
        r = p.add_run(x)
        r.font.name, r.font.size, r.font.bold = FONT, Pt(20), True
    p = doan(d, [("Người hướng dẫn: ", False), (TT["huong_dan"].upper(), True)], 14)
    for nhan, gt in (("Sinh viên thực hiện: ", TT["sinh_vien"].upper()), ("Mã số sinh viên: ", TT["mssv"]), ("Lớp: ", TT["lop"])):
        xuong_dong(p, 14, False)
        p.add_run(nhan).font.bold = False
        p.add_run(gt).font.bold = True
    p.paragraph_format.space_after = Pt(58)
    doan(d, TT["noi_thang_nam"], 13)

    stg = d.settings.element                                   # khung bao vung chu, khong bao dau / chan trang (dung thu tu schema)
    sau_vien = {qn(f"w:{t}") for t in ("gutterAtTop", "hideSpellingErrors", "hideGrammaticalErrors", "activeWritingStyle", "proofState",
                                         "formsDesign", "attachedTemplate", "linkStyles", "stylePaneFormatFilter", "stylePaneSortMethod",
                                         "documentType", "mailMerge", "revisionView", "trackRevisions", "doNotTrackMoves", "doNotTrackFormatting",
                                         "documentProtection", "autoFormatOverride", "styleLockTheme", "styleLockQFSet", "defaultTabStop")}
    moc = next((c for c in stg if c.tag in sau_vien), None)
    for t in ("bordersDoNotSurroundHeader", "bordersDoNotSurroundFooter"):
        e = phan_tu(f"w:{t}")
        moc.addprevious(e) if moc is not None else stg.append(e)
    d.core_properties.title = "Bìa ngoài: " + TT["ten_de_tai"]
    d.core_properties.author = TT["sinh_vien"]
    os.makedirs(os.path.dirname(RA), exist_ok=True)
    d.save(RA)
    print(f"Da ghi {RA}")
    if "--khong_pdf" not in sys.argv:
        ps = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cap_nhat_xuat_pdf.ps1")
        r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps, "-RA", RA], capture_output=True, text=True)
        print(r.stdout.strip() or r.stderr.strip())


if __name__ == "__main__":
    main()

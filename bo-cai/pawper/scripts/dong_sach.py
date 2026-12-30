#!/usr/bin/env python3
"""Đóng bản tin thành EPUB 3. Dùng: python3 dong_sach.py noidung.json ket-qua.epub"""
import datetime, html, json, pathlib, sys, uuid, zipfile
import xml.etree.ElementTree as ET

CSS = """body{line-height:1.5;margin:0 4%}
h1{font-size:1.5em;line-height:1.25;border-bottom:2px solid #000;padding-bottom:.3em;margin:1em 0}
h2{font-size:1.2em;margin:1.3em 0 .4em}
p{margin:.6em 0}
li{margin:.4em 0}
img{max-width:100%;height:auto}
table{border-collapse:collapse;width:100%;font-size:.85em}
th,td{border:1px solid #666;padding:.3em;text-align:left;vertical-align:top}
blockquote{border-left:3px solid #000;margin:.8em 0;padding-left:.8em}
"""
LOAI = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif"}
XH = "http://www.w3.org/1999/xhtml"


def trang(ten, than, ngon_ngu):
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE html>\n<html xmlns="{XH}" '
            f'xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="{ngon_ngu}" lang="{ngon_ngu}">'
            f'<head><title>{html.escape(ten)}</title>'
            f'<link rel="stylesheet" type="text/css" href="kieu.css"/></head><body>{than}</body></html>')


def ve_bia(ten, ngay, phu_de, linh_vat=None, ten_linh_vat=""):
    """Bìa PNG đen trắng. Thiếu Pillow hoặc font thì bỏ bìa."""
    try:
        import io
        from PIL import Image, ImageDraw, ImageFont
        duong = "DejaVuSans-Bold.ttf"
        try:
            ImageFont.truetype(duong, 20)
        except OSError:
            import matplotlib
            duong = str(pathlib.Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSans-Bold.ttf")
        anh = Image.new("L", (1200, 1600), 255)
        ve = ImageDraw.Draw(anh)

        def viet(chu, y, co, toi_da):
            f = ImageFont.truetype(duong, co)
            dong = [""]
            for tu in chu.split():
                thu = (dong[-1] + " " + tu).strip()
                if dong[-1] and ve.textlength(thu, font=f) > 960:
                    dong.append(tu)
                else:
                    dong[-1] = thu
            if len(dong) > toi_da:
                dong = dong[:toi_da]
                dong[-1] += "…"
            for d in dong:
                ve.text((120, y), d, font=f, fill=0)
                y += int(co * 1.3)
            return y

        ve.rectangle((60, 60, 1140, 1540), outline=0, width=8)
        ve.rectangle((120, 150, 360, 170), fill=0)
        y = viet(ten, 230, 110, 3)
        y = viet(phu_de, y + 40, 54, 3 if linh_vat else 5)
        if linh_vat:
            hinh = Image.open(linh_vat).convert("RGBA")
            nen = Image.new("RGBA", hinh.size, "white")
            nen.alpha_composite(hinh)
            hinh = nen.convert("L")
            canh = min(700, 1310 - (y + 30))
            ti_le = canh / max(hinh.size)
            hinh = hinh.resize((round(hinh.width * ti_le), round(hinh.height * ti_le)), Image.LANCZOS)
            anh.paste(hinh, ((1200 - hinh.width) // 2, 1310 - hinh.height))
            if ten_linh_vat:
                viet(f"{ten_linh_vat} mang báo tới", 1335, 40, 1)
        viet(ngay, 1410, 64, 1)
        ra = io.BytesIO()
        anh.save(ra, "PNG")
        return ra.getvalue()
    except Exception as e:
        print(f"Bỏ bìa: {e}", file=sys.stderr)
        return None


def dong(vao, ra):
    vao = pathlib.Path(vao)
    d = json.loads(vao.read_text(encoding="utf-8"))
    ngay = datetime.date.fromisoformat(d["ngay"])
    ngay_viet = ngay.strftime("%d/%m/%Y")
    ngon_ngu = html.escape(d.get("ngon_ngu", "vi"), quote=True)
    ten_sach = f'{d["ten"]} {ngay_viet}'
    if not d.get("chuong"):
        sys.exit("Lỗi: chưa có chương nào.")

    tep, muc, trinh_tu, anh_da_co = {}, [], [], {}
    ET.register_namespace("", XH)
    for i, c in enumerate(d["chuong"], 1):
        try:
            goc = ET.fromstring(f'<body xmlns="{XH}">{c["html"]}</body>')
        except ET.ParseError as e:
            sys.exit(f'Lỗi XHTML ở chương "{c["ten"]}": {e}')
        for the in goc.iter(f"{{{XH}}}script"):
            sys.exit(f'Lỗi: chương "{c["ten"]}" có thẻ script.')
        for a in goc.iter(f"{{{XH}}}img"):
            nguon = a.get("src", "")
            p = vao.parent / nguon
            if p.suffix.lower() not in LOAI or not p.is_file():
                sys.exit(f'Lỗi: không dùng được ảnh "{nguon}" trong chương "{c["ten"]}".')
            if nguon not in anh_da_co:
                n = f"anh{len(anh_da_co) + 1}{p.suffix.lower()}"
                anh_da_co[nguon] = n
                tep[n] = p.read_bytes()
                muc.append((f"anh{len(anh_da_co)}", n, LOAI[p.suffix.lower()], ""))
            a.set("src", anh_da_co[nguon])
            a.set("alt", a.get("alt", ""))
        than = "".join([html.escape(goc.text or "")] + [ET.tostring(x, encoding="unicode") for x in goc])
        n = f"chuong{i}.xhtml"
        tep[n] = trang(c["ten"], f'<h1>{html.escape(c["ten"])}</h1>{than}', ngon_ngu)
        muc.append((f"c{i}", n, "application/xhtml+xml", ""))
        trinh_tu.append(f"c{i}")

    li = "".join(f'<li><a href="chuong{i}.xhtml">{html.escape(c["ten"])}</a></li>'
                 for i, c in enumerate(d["chuong"], 1))
    tep["mucluc.xhtml"] = trang("Mục lục", f'<nav epub:type="toc" id="toc"><h1>Mục lục</h1><ol>{li}</ol></nav>', ngon_ngu)
    muc.append(("nav", "mucluc.xhtml", "application/xhtml+xml", ' properties="nav"'))
    tep["kieu.css"] = CSS
    muc.append(("css", "kieu.css", "text/css", ""))
    dau, meta_bia = ["nav"], ""
    linh_vat = None
    if d.get("linh_vat"):
        linh_vat = vao.parent / d["linh_vat"]
        if not linh_vat.is_file():
            sys.exit(f'Lỗi: không thấy hình linh vật "{d["linh_vat"]}".')
    bia = ve_bia(d["ten"], ngay_viet, d.get("phu_de", ""), linh_vat, d.get("ten_linh_vat", ""))
    if bia:
        tep["bia.png"] = bia
        muc.append(("bia", "bia.png", "image/png", ' properties="cover-image"'))
        meta_bia = '<meta name="cover" content="bia"/>'

    ma = uuid.uuid4()
    luc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    manifest = "".join(f'<item id="{a}" href="{b}" media-type="{t}"{x}/>' for a, b, t, x in muc)
    spine = "".join(f'<itemref idref="{x}"/>' for x in dau + trinh_tu)
    tep["sach.opf"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<package xmlns="http://www.idpf.org/2007/opf" version="3.0" '
        'unique-identifier="ma"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/">'
        f'<dc:identifier id="ma">urn:uuid:{ma}</dc:identifier><dc:title>{html.escape(ten_sach)}</dc:title>'
        f'<dc:language>{ngon_ngu}</dc:language><dc:creator>{html.escape(d["ten"])}</dc:creator>'
        f'<dc:date>{ngay}</dc:date><meta property="dcterms:modified">{luc}</meta>{meta_bia}</metadata>'
        f'<manifest>{manifest}</manifest><spine>{spine}</spine></package>')

    with zipfile.ZipFile(ra, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("mimetype", "application/epub+zip", zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml",
                   '<?xml version="1.0"?><container version="1.0" '
                   'xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile '
                   'full-path="OEBPS/sach.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
        for n, noi_dung in tep.items():
            z.writestr(f"OEBPS/{n}", noi_dung)
    print(f"Xong: {ra} ({pathlib.Path(ra).stat().st_size // 1024} KB, {len(d['chuong'])} chương)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    dong(sys.argv[1], sys.argv[2])

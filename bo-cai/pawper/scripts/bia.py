"""Bìa bản tin theo phong cách. dong_sach.py gọi file này, không cần chạy riêng."""
import io, math, pathlib, random
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

CHU = pathlib.Path(__file__).resolve().parent.parent / "phong-chu"
S = 2  # vẽ to gấp đôi rồi thu nhỏ cho nét mịn
R, C = 1200, 1600
THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]

# mã: (tên, chữ tiêu đề, chữ phụ, kiểu trong sách)
PHONG_CACH = {
    "so-tay": ("Sổ tay", "Mali-Bold", "Mali-Regular",
               "body{font-family:'Mali-Regular',sans-serif}h1{border-bottom:3px solid #000;border-radius:0 0 40px 8px}"
               "blockquote{border:2px solid #000;border-radius:14px;padding:.4em .9em}"),
    "thuy-si": ("Thụy Sĩ", "Inter-ExtraBold", "Inter-ExtraBold",
                "h1{font-size:2em;line-height:1.1;border-top:10px solid #000;padding-top:.4em;letter-spacing:-.02em}"
                "h2{border-top:1px solid #000;padding-top:.4em}"),
    "truyen-tranh": ("Truyện tranh", "Bangers", "BeVietnamPro-Bold",
                     "h1{font-size:1.9em;border:4px solid #000;padding:.25em .5em;letter-spacing:.02em}"
                     "h2{font-size:1.45em}blockquote{border:3px solid #000;border-radius:24px;padding:.5em 1em}"),
    "dong-ho": ("Đông Hồ", "Phudu-ExtraBold", "BeVietnamPro-Bold",
                "h1{font-size:1.6em;border-top:6px double #000;border-bottom:6px double #000;padding:.35em 0;text-align:center}"
                "blockquote{border:5px double #000;padding:.4em .8em}"),
    "ban-ve": ("Bản vẽ", "JetBrainsMono-Bold", "JetBrainsMono-Bold",
               "h1{font-size:1.35em;border:2px solid #000;padding:.5em .6em}h2{font-size:1.1em;border-bottom:1px dashed #000;padding-bottom:.3em}"
               "blockquote{border:1px solid #000;padding:.4em .8em}"),
    "art-deco": ("Art Deco", "PawperDeco", "PawperDeco",
                 "h1{font-size:1.7em;text-align:center;border-top:2px solid #000;border-bottom:8px solid #000;padding:.4em 0}"
                 "h2{text-align:center;font-size:1.3em}blockquote{border:3px double #000;text-align:center;padding:.5em 1em}"),
    "pixel": ("Pixel", "Handjet-Bold", "Handjet-Bold",
              "h1{font-size:2.1em;line-height:1.05;border-bottom:8px dotted #000;padding-bottom:.3em}h2{font-size:1.6em}"
              "blockquote{border:6px dotted #000;padding:.5em .8em}"),
    "bao-sang": ("Báo sáng", "Literata-Black", "Literata-Black",
                 "h1{font-size:1.75em;line-height:1.15;border-top:4px solid #000;border-bottom:1px solid #000;padding:.4em 0}"
                 "h2{font-size:1.2em}blockquote{border-top:1px solid #000;border-bottom:1px solid #000;border-left:0;padding:.5em 0}"),
    "bauhaus": ("Bauhaus", "MontserratAlternates-ExtraBold", "MontserratAlternates-ExtraBold",
                "h1{font-size:1.55em;border-bottom:0;border-left:22px solid #000;padding:.1em 0 .1em .5em}h2{font-size:1.15em}"
                "blockquote{border-left:14px solid #888;padding-left:.8em}"),
    "cat-giay": ("Cắt giấy", "BricolageGrotesque-ExtraBold", "BricolageGrotesque-ExtraBold",
                 "h1{font-size:1.7em;border-bottom:0;background:#ddd;padding:.45em .6em;border-radius:4px 18px 7px 14px}"
                 "blockquote{border:0;background:#e6e6e6;padding:.6em .9em}"),
    "muc-tau": ("Mực tàu", "CormorantGaramond-Bold", "CormorantGaramond-Bold",
                "h1{font-size:2em;line-height:1.1;border-bottom:0;margin:1.6em 0 1em}h2{font-size:1.5em}"
                "blockquote{border-left:7px solid #000;padding-left:1em;font-style:italic}"),
    "may-chu": ("Máy đánh chữ", "Cousine-Bold", "Cousine-Bold",
                "h1{font-size:1.4em;border-bottom:2px dashed #000}h2{font-size:1.1em;text-decoration:underline}"
                "blockquote{border-left:0;border-top:1px dashed #000;border-bottom:1px dashed #000;padding:.5em 0}"),
    "net-manh": ("Nét mảnh", "BeVietnamPro-Bold", "BeVietnamPro-Bold",
                 "h1{font-size:1.5em;border-bottom:1px solid #000}h2{font-size:1.1em}blockquote{border-left:1px solid #000}"),
    "hinh-khoi": ("Hình khối", "Lexend-Bold", "Lexend-Bold",
                  "h1{font-size:1.5em;border:0;background:#000;color:#fff;padding:.6em .7em;border-radius:0 0 60px 0}"
                  "h2{font-size:1.15em}blockquote{border:0;background:#e6e6e6;border-radius:24px;padding:.7em 1em}"),
    "lop-xam": ("Lớp xám", "PlusJakartaSans-ExtraBold", "PlusJakartaSans-ExtraBold",
                "h1{font-size:1.6em;border-top:12px solid #ccc;border-bottom:12px solid #777;padding:.5em 0}h2{font-size:1.15em}"
                "blockquote{border-left:12px solid #aaa}"),
    "net-khac": ("Nét khắc", "PawperSerif", "PawperSerif",
                 "h1{font-size:1.7em;line-height:1.15;border-top:1px solid #000;border-bottom:5px double #000;padding:.4em 0}"
                 "h2{font-size:1.25em}blockquote{border-left:5px double #000;padding-left:.9em}"),
}


def kieu(ma):
    """CSS và các file chữ cần nhúng cho phần trong sách."""
    _, dam, thuong, rieng = PHONG_CACH[ma]
    tep = sorted({dam} | ({"Mali-Regular"} if ma == "so-tay" else set()))
    mat = "".join(f"@font-face{{font-family:'{t}';src:url('{t}.ttf')}}\n" for t in tep)
    return mat + f"h1,h2,th{{font-family:'{dam}',sans-serif;font-weight:normal}}\n{rieng}\n", [CHU / f"{t}.ttf" for t in tep]


class Giay:
    def __init__(self, nen=255):
        self.anh = Image.new("L", (R * S, C * S), nen)
        self.but = ImageDraw.Draw(self.anh)

    def net(self, d, w=6, to=0):
        d = [(x * S, y * S) for x, y in d]
        self.but.line(d, fill=to, width=round(w * S), joint="curve")
        r = w * S / 2
        if w > 3:
            for x, y in d:
                self.but.ellipse([x - r, y - r, x + r, y + r], fill=to)

    def hinh(self, d, to=None, w=0):
        d = [(x * S, y * S) for x, y in d]
        if to is not None:
            self.but.polygon(d, fill=to)
        if w:
            self.net([(x / S, y / S) for x, y in d + d[:2]], w)

    def khung(self, a, b, c, d, w=6, to=None):
        self.but.rectangle([a * S, b * S, c * S, d * S], outline=0 if w else None, width=round(w * S), fill=to)

    def tron(self, x, y, r, to=None, w=0, vien=0):
        self.but.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=to, outline=vien if w else None, width=round(w * S))

    def rong(self, chu, f, co):
        return self.but.textlength(chu, font=ImageFont.truetype(str(CHU / f"{f}.ttf"), co * S)) / S

    def chu(self, chu, x, y, f, co, to=0, neo="ls"):
        self.but.text((x * S, y * S), chu, font=ImageFont.truetype(str(CHU / f"{f}.ttf"), co * S), fill=to, anchor=neo)

    def doan(self, chu, x, y, f, co, rong, dong=2, gian=1.2, giua=False, nho=0.6, day=False):
        """Viết đoạn chữ, tự thu nhỏ cho vừa số dòng. y là mép trên, hoặc mép dưới nếu day=True."""
        nho_nhat = co * nho
        while True:
            ra = [""]
            for tu in chu.split():
                thu = (ra[-1] + " " + tu).strip()
                if ra[-1] and self.rong(thu, f, co) > rong:
                    ra.append(tu)
                else:
                    ra[-1] = thu
            if (len(ra) <= dong and all(self.rong(d, f, co) <= rong for d in ra)) or co * 0.94 < nho_nhat:
                break
            co = int(co * 0.94)
        if len(ra) > dong:
            ra = ra[:dong]
            while ra[-1] and self.rong(ra[-1] + "…", f, co) > rong:
                ra[-1] = ra[-1][:-1]
            ra[-1] = ra[-1].rstrip(" ,.") + "…"
        cao = co * gian
        if day:
            y -= cao * len(ra)
        for d in ra:
            y += cao
            self.chu(d, x, y - co * 0.22, f, co, neo="ms" if giua else "ls")
        return y

    def dan(self, hinh, x, y, cao, rong=None):
        """Dán linh vật, chân ở y, tâm ngang ở x. Phần ngoài thân trong suốt."""
        if hinh is None:
            return None
        ti = cao / hinh.height
        if rong and hinh.width * ti > rong:
            ti = rong / hinh.width
        w, h = round(hinh.width * ti * S), round(hinh.height * ti * S)
        h2 = hinh.resize((w, h), Image.LANCZOS)
        x0, y0 = round(x * S - w / 2), round(y * S - h)
        self.anh.paste(h2.getchannel("L"), (x0, y0), h2.getchannel("A"))
        return x0 / S, y0 / S, (x0 + w) / S, (y0 + h) / S

    def png(self):
        ra = io.BytesIO()
        self.anh.resize((R, C), Image.LANCZOS).quantize(32).convert("L").save(ra, "PNG", optimize=True)
        return ra.getvalue()


def cat_nen(duong):
    """Đọc hình linh vật, bỏ khoảng trắng bên ngoài, giữ lông trắng bên trong."""
    goc = Image.open(duong).convert("RGBA")
    nen = Image.new("RGBA", goc.size, "white")
    nen.alpha_composite(goc)
    xam = nen.convert("L")
    k = 1200 / max(xam.size)
    xam = xam.resize((round(xam.width * k), round(xam.height * k)), Image.LANCZOS)
    o = Image.new("L", (xam.width + 160, xam.height + 160), 255)
    o.paste(xam, (80, 80))
    net = o.point(lambda v: 0 if v < 160 else 255)
    # khép các kẽ hở nhỏ của nét vẽ, làm ở cỡ 1/3 cho nhanh
    kin = net.resize((net.width // 3, net.height // 3), Image.BOX).point(lambda v: 0 if v < 200 else 255).filter(ImageFilter.MinFilter(15))
    ImageDraw.floodfill(kin, (0, 0), 128)
    ngoai = kin.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.MaxFilter(15)).resize(net.size, Image.BICUBIC).point(lambda v: 255 if v > 100 else 0)
    than = ImageChops.invert(ngoai)
    muc = ImageChops.invert(o)
    alpha = ImageChops.lighter(than, muc).filter(ImageFilter.GaussianBlur(1))
    ra = Image.merge("LA", (o, alpha))
    return ra.crop(ImageChops.lighter(than, net.point(lambda v: 255 - v)).getbbox())


def hoa(g, x, y, r):
    for i in range(6):
        a = i * math.pi / 3
        g.tron(x + r * .78 * math.cos(a), y + r * .78 * math.sin(a), r * 0.46, 255, 5)
    g.tron(x, y, r * 0.42, 0)


def la(g, x, y, dai, goc):
    c, s = math.cos(goc), math.sin(goc)
    p = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
    ben = [(i / 16, math.sin(i / 16 * math.pi) * 0.21) for i in range(17)]
    g.hinh([p(u * dai, v * dai) for u, v in ben] + [p(u * dai, -v * dai) for u, v in ben[::-1]], 170, 6)
    g.net([p(0, 0), p(dai, 0)], 5)
    for i in range(2, 8):
        u = i / 9
        v = math.sin(u * math.pi) * 0.15
        g.net([p((u + .07) * dai, v * dai), p(u * dai, 0), p((u + .07) * dai, -v * dai)], 4)


def gai(x, y, r1, r2, n, lech=0.0, dep=1.0):
    return [(x + (r1 if i % 2 else r2) * math.cos(i * math.pi / n + lech), y + (r1 if i % 2 else r2) * dep * math.sin(i * math.pi / n + lech))
            for i in range(2 * n)]


def so_tay(g, t):
    for y in range(80, C, 76):
        g.net([(0, y), (R, y)], 2.5, 205)
    g.chu(t["ten"], 78, 130, t["dam"], 62)
    g.chu(t["thu"], R - 78, 130, t["thuong"], 42, neo="rs")
    o = g.dan(t["hinh"], 560, 1065, 760, 720)
    g.net([(250, 1070), (420, 1064), (640, 1071), (820, 1066), (930, 1069)], 6)
    for x, y, r in ((160, 370, 44), (245, 285, 28), (1040, 620, 32)):
        g.hinh(gai(x, y, r * .45, r, 5, -math.pi / 2), 255, 5)
    if o:
        g.chu(t["linh_vat"] or "dễ thương!", 1010, 300, t["thuong"], 48, neo="ms")
        g.net([(1000, 325), (985, 370), (945, 405), (900, 420)], 5)
        g.net([(932, 392), (900, 420), (940, 434)], 5)
    y = g.doan(t["tieu_de"], 78, 1140, t["dam"], 92, 1040, 3, 1.2)
    if t["phu"]:
        g.doan(t["phu"], 78, y + 14, t["thuong"], 44, 1040, 1)


def thuy_si(g, t):
    g.chu(t["ten"], 76, 112, t["dam"], 40)
    g.chu(t["thu"], 610, 112, t["dam"], 34)
    if t["linh_vat"]:
        g.chu(t["linh_vat"], R - 76, 112, t["dam"], 34, neo="rs")
    g.khung(76, 150, R - 76, 166, 0, 0)
    y = g.doan(t["tieu_de"], 70, 205, t["dam"], 142, 1060, 4, 1.04, nho=.5)
    if t["hinh"]:
        g.khung(0, C - 210, R, C, 0, 0)
        g.dan(t["hinh"], 720, C - 110, min(900, C - 110 - y - 50), 860)


def truyen_tranh(g, t):
    day = 1090
    for hang, y in enumerate(range(0, 720, 22)):
        r = 12.5 * (1 - y / 760)
        for x in range(0 if hang % 2 else 11, R + 22, 22):
            g.tron(x, y, r, 0)
    g.hinh([(x, min(y, day)) for x, y in gai(600, 700, 430, 640, 13, .1, .95)], 255, 12)
    g.khung(0, day, R, C, 0, 255)
    g.net([(0, day), (R, day)], 14)
    g.dan(t["hinh"], 560, day - 6, 780, 760)
    nhan = f'{t["ten"]} {t["ngay_ngan"]}'.upper()
    g.khung(48, 48, 48 + g.rong(nhan, t["dam"], 58) + 56, 142, 9, 255)
    g.chu(nhan, 76, 116, t["dam"], 58)
    g.hinh(gai(965, 235, 140, 205, 11), 255, 10)
    g.doan("TIN MỚI!", 965, 158, t["dam"], 84, 210, 2, .98, giua=True)
    y = g.doan(t["tieu_de"].upper(), 60, 1142, t["dam"], 118, 1080, 3, 1.14)
    duoi = t["phu"] or (f'{t["linh_vat"]} mang báo tới' if t["linh_vat"] else "")
    if duoi:
        g.doan(duoi, 60, y + 14, t["thuong"], 38, 1080, 1)


def dong_ho(g, t):
    g.khung(46, 46, R - 46, 1110, 13, 255)
    g.khung(74, 74, R - 74, 1082, 4)
    la(g, 105, 420, 270, -1.05)
    la(g, 115, 455, 220, -.12)
    la(g, R - 150, 850, 280, -1.5)
    hoa(g, 180, 190, 52)
    hoa(g, R - 180, 210, 78)
    hoa(g, R - 330, 140, 42)
    song = [(90 + i * 10, 985 + 12 * math.sin(i / 7)) for i in range(103)]
    g.net(song, 9)
    for x in range(120, R - 100, 56):
        g.net([(x + 13 * math.cos(a), 1050 - 13 * math.sin(a)) for a in (0, .6, 1.2, 1.9, 2.5, 3.14)], 5)
    g.dan(t["hinh"], 600, 995, 760, 640)
    y = g.doan(t["tieu_de"].upper(), 60, 1150, t["dam"], 104, 1080, 3, 1.16)
    g.chu(t["phu"] or (f'{t["linh_vat"]} mang báo tới' if t["linh_vat"] else ""), 60, C - 56, t["thuong"], 36)
    g.chu(f'{t["ten"]} {t["ngay_ngan"]}', R - 60, C - 56, t["thuong"], 36, neo="rs")


def ban_ve(g, t):
    for x in range(0, R + 1, 40):
        g.net([(x, 0), (x, 1130)], 3 if x % 200 == 0 else 1.5, 205)
    for y in range(0, 1131, 40):
        g.net([(0, y), (R, y)], 3 if y % 200 == 0 else 1.5, 205)
    o = g.dan(t["hinh"], 600, 960, 740, 620)
    if o:
        a, b, c, d = o
        xam = 90
        for x in range(int(a) - 40, int(c) + 40, 46):
            g.net([(x, (b + d) / 2), (x + 28, (b + d) / 2)], 2.5, xam)
        for y in range(int(b) - 40, int(d) + 30, 46):
            g.net([((a + c) / 2, y), ((a + c) / 2, y + 28)], 2.5, xam)
        tr = a - 90
        g.net([(tr, b), (tr, d)], 3)
        g.net([(a, d + 60), (c, d + 60)], 3)
        for y, h in ((b, 1), (d, -1)):
            g.net([(tr - 26, y), (a + 40, y)], 2.5)
            g.hinh([(tr, y), (tr - 9, y + 28 * h), (tr + 9, y + 28 * h)], 0)
        for x, h in ((a, 1), (c, -1)):
            g.net([(x, d + 34), (x, d + 86)], 3)
            g.hinh([(x, d + 60), (x + 28 * h, d + 51), (x + 28 * h, d + 69)], 0)
        ten = t["linh_vat"] or "linh vật"
        w = g.rong(ten, t["dam"], 36) + 40
        g.khung((a + c - w) / 2, d + 36, (a + c + w) / 2, d + 86, 0, 255)
        g.chu(ten, (a + c) / 2, d + 73, t["dam"], 36, neo="ms")
        g.net([(c - 50, b + 60), (c + 40, b - 10), (c + 80, b - 10)], 3)
        g.khung(c + 84, b - 38, min(R - 20, c + 84 + g.rong("rất vui", t["dam"], 34) + 16), b + 14, 0, 255)
        g.chu("rất vui", c + 92, b + 2, t["dam"], 34)
    g.khung(54, 1190, R - 54, 1550, 6, 255)
    g.doan(t["tieu_de"], 90, 1206, t["dam"], 70, 1020, 3, 1.18, nho=.55)
    g.net([(54, 1462), (R - 54, 1462)], 5)
    for x in (300, 900):
        g.net([(x, 1462), (x, 1550)], 5)
    g.chu(t["ten"], 90, 1519, t["dam"], 38)
    g.doan(t["phu"] or "Bản tin riêng của bạn", 330, 1478, t["thuong"], 32, 540, 1)
    g.chu(t["ngay_ngan"], 936, 1519, t["dam"], 38)


def art_deco(g, t):
    for i, (m, w) in enumerate(((36, 9), (60, 4))):
        b = 34
        trai, tren, phai, duoi = m, m, R - m, C - m
        g.hinh([(trai + 2 * b, tren), (phai - 2 * b, tren), (phai - 2 * b, tren + b), (phai - b, tren + b), (phai - b, tren + 2 * b), (phai, tren + 2 * b),
                (phai, duoi - 2 * b), (phai - b, duoi - 2 * b), (phai - b, duoi - b), (phai - 2 * b, duoi - b), (phai - 2 * b, duoi), (trai + 2 * b, duoi),
                (trai + 2 * b, duoi - b), (trai + b, duoi - b), (trai + b, duoi - 2 * b), (trai, duoi - 2 * b), (trai, tren + 2 * b), (trai + b, tren + 2 * b),
                (trai + b, tren + b), (trai + 2 * b, tren + b)], None, w)
    g.chu(t["ten"], R / 2, 168, t["dam"], 58, neo="ms")
    x, r, y0, day = R / 2, 450, 665, 1110
    vom = [(x + r * math.cos(math.pi + i * math.pi / 60), y0 + r * math.sin(math.pi + i * math.pi / 60)) for i in range(61)]
    lop = Giay()
    for i in range(0, 48, 2):
        a, b = math.pi * .93 + i * math.pi * 1.14 / 47, math.pi * .93 + (i + 1) * math.pi * 1.14 / 47
        lop.hinh([(x + q * math.cos(p), 740 + q * math.sin(p)) for p, q in ((a, 330), (a, 900), (b, 900), (b, 330))], 0)
    mat = Image.new("L", lop.anh.size, 0)
    ImageDraw.Draw(mat).polygon([(a * S, b * S) for a, b in vom + [(x + r, day), (x - r, day)]], fill=255)
    g.anh.paste(lop.anh, (0, 0), mat)
    g.tron(x, 740, 305, 255, 6)
    g.khung(x - r, 860, x + r, day, 0, 255)
    g.hinh(vom + [(x + r, day), (x - r, day)], None, 10)
    g.dan(t["hinh"], x, day - 4, 690, 600)
    g.khung(x - 370, day + 24, x + 370, day + 36, 0, 0)
    g.khung(x - 260, day + 54, x + 260, day + 64, 0, 0)
    y = g.doan(t["tieu_de"], x, day + 92, t["dam"], 86, 960, 3, 1.14, giua=True)
    duoi = f'{t["linh_vat"]} mang báo tới, {t["ngay_ngan"]}' if t["linh_vat"] else t["thu"]
    g.chu(duoi, x, min(y + 58, C - 82), t["thuong"], 38, neo="ms")


def dao(hinh):
    """Âm bản linh vật: thân đen, nét trắng."""
    if hinh is None:
        return None
    xam = hinh.getchannel("L")
    am = ImageChops.invert(xam)
    # mảng đen đặc (tai, đốm, mắt) giữ màu đen, thêm viền trắng cho khỏi chìm
    dac = xam.point(lambda q: 255 if q < 130 else 0).filter(ImageFilter.MinFilter(21)).filter(ImageFilter.MaxFilter(25))
    vien = dac.filter(ImageFilter.MaxFilter(15))
    am.paste(255, (0, 0), vien)
    am.paste(0, (0, 0), dac)
    # chấm nhỏ như mắt thì để trắng hẳn
    k = dac.resize((dac.width // 4, dac.height // 4), Image.BOX).point(lambda q: 255 if q > 127 else 0)
    px, but = k.load(), ImageDraw.Draw(am)
    for y in range(k.height):
        for x in range(k.width):
            if px[x, y] == 255:
                ImageDraw.floodfill(k, (x, y), 128)
                a, b, c, d = k.point(lambda q: 255 if q == 128 else 0).getbbox()
                if max(c - a, d - b) < 19:
                    but.rectangle([a * 4 - 14, b * 4 - 14, c * 4 + 14, d * 4 + 14], fill=0)
                    but.ellipse([a * 4 - 4, b * 4 - 4, c * 4 + 4, d * 4 + 4], fill=255)
                k = k.point(lambda q: 64 if q == 128 else q)
                px = k.load()
    return Image.merge("LA", (am, hinh.getchannel("A")))


def dau(g, t, to=0, y=112):
    g.chu(t["ten"], 78, y, t["dam"], 52, to)
    g.chu(t["thu"], R - 78, y, t["thuong"], 34, to, neo="rs")


def chan(g, t, y=1200, to=0, dong=3, co=94, co_phu=36):
    """Tít và dòng phụ ở phần dưới bìa."""
    y = g.doan(t["tieu_de"], 78, y, t["dam"], co, 1044, dong, 1.17)
    duoi = t["phu"] or (f'{t["linh_vat"]} mang báo tới' if t["linh_vat"] else "")
    if duoi:
        g.doan(duoi, 78, y + 16, t["thuong"], co_phu, 1044, 1)


BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def canh_pixel(g, t, tren, day, o=8):
    """Bầu trời chấm điểm, mặt trời và linh vật, ghép từ các ô vuông."""
    w, h = R // o, (day - tren) // o
    k = Image.new("L", (w, h), 255)
    b = ImageDraw.Draw(k)
    for y in range(h):
        b.line([(0, y), (w, y)], fill=int(70 + 185 * (y / h) ** 1.2))
    m = h * .40
    b.ellipse([w * .54, h * .5 - m, w * .54 + 2 * m, h * .5 + m], fill=255)
    for x, y, q in ((.10, .27, .055), (.17, .22, .075), (.24, .27, .055)):
        b.ellipse([w * (x - q), h * y - w * q, w * (x + q), h * y + w * q], fill=235)
    c = Image.new("1", (w, h))
    px, kx = c.load(), k.load()
    for y in range(h):
        for x in range(w):
            px[x, y] = kx[x, y] > BAYER[y % 4][x % 4] * 16 + 6
    c = c.convert("L")
    if t["hinh"]:
        cao = int(h * .86)
        v = t["hinh"]
        rg = round(v.width * cao / v.height)
        # làm nét dày lên trước khi thu nhỏ để không bị mất nét
        dam = v.getchannel("L").filter(ImageFilter.MinFilter(9)).resize((rg, cao), Image.BOX)
        dp = dam.load()
        for y in range(cao):
            for x in range(rg):
                dp[x, y] = 0 if dp[x, y] < 46 or (dp[x, y] < 130 and (x + y) % 2) else 255
        mat = v.getchannel("A").resize((rg, cao), Image.BOX).point(lambda q: 255 if q > 100 else 0)
        x0, y0 = round(w * .47 - rg / 2), h - cao - 3
        vien = Image.new("L", (w, h), 0)
        vien.paste(mat, (x0, y0))
        c.paste(255, (0, 0), vien.filter(ImageFilter.MaxFilter(3)))
        c.paste(dam, (x0, y0), mat)
    g.anh.paste(c.resize((w * o * S, h * o * S), Image.NEAREST), (0, tren * S))


def pixel(g, t):
    g.chu(t["ten"], 74, 196, t["dam"], 196)
    a, b = t["thu"].split(", ")
    g.chu(a, R - 76, 138, t["dam"], 62, neo="rs")
    g.chu(b, R - 76, 196, t["dam"], 62, neo="rs")
    canh_pixel(g, t, 256, 1096)
    chan(g, t, 1130, co=128, co_phu=56)


def bao_sang(g, t):
    g.chu(t["ten"], 60, 176, t["dam"], 150)
    g.chu(t["thu"], R - 60, 176, t["dam"], 34, neo="rs")
    g.khung(60, 204, R - 60, 212, 0, 0)
    y = g.doan(t["tieu_de"], 60, 226, t["dam"], 92, 1080, 3, 1.1)
    day = 1130
    canh_pixel(g, t, int(y) // 8 * 8 + 32, day, 6)
    muc = [m for m in t["muc"] if m][:4]
    g.net([(R / 2, day + 50), (R / 2, C - 60)], 2.5)
    trai = t["phu"] or (f'{t["linh_vat"]} mang báo tới cùng những tin đáng đọc nhất sáng nay.' if t["linh_vat"] else "Những tin đáng đọc nhất sáng nay.")
    g.doan(trai, 60, day + 44, t["dam"], 42, 500, 7, 1.35)
    y = day + 44
    for i, m in enumerate(muc):
        if i:
            g.net([(R / 2 + 36, y + 14), (R - 60, y + 14)], 2.5)
            y += 24
        y = g.doan(m, R / 2 + 36, y, t["dam"], 38, 500, 1, 1.5)


def bauhaus(g, t):
    g.hinh([(0, 0), (560, 0), (0, 560)], 212)
    g.chu(t["ten"], 78, 118, t["dam"], 52)
    g.khung(150, 230, 640, 720, 0, 165)
    g.tron(640, 475, 245, 165)
    g.hinh([(150, 1010), (150, 230), (400, 1010)], 0)
    for x in range(760, 1090, 52):
        g.khung(x, 640, x + 26, 1010, 0, 0)
    g.khung(120, 1010, 1080, 1052, 0, 0)
    g.tron(1010, 330, 92, 0)
    g.dan(t["hinh"], 590, 1012, 720, 680)
    g.chu(t["ngay_ngan"], R - 78, 118, t["dam"], 40, neo="rs")
    chan(g, {**t, "tieu_de": t["tieu_de"]}, 1120)


def xe(diem, rung, may, buoc=16):
    """Biến các cạnh thẳng thành mép giấy xé."""
    ra = []
    for (x1, y1), (x2, y2) in zip(diem, diem[1:] + diem[:1]):
        n = max(1, int(math.hypot(x2 - x1, y2 - y1) / buoc))
        ra += [(x1 + (x2 - x1) * i / n + may.uniform(-rung, rung), y1 + (y2 - y1) * i / n + may.uniform(-rung, rung)) for i in range(n)]
    return ra


def cat_giay(g, t):
    m = random.Random(7)
    g.khung(0, 0, R, C, 0, 236)
    g.hinh(xe([(-20, 240), (640, 225), (600, 960), (-20, 950)], 5, m), 206)
    g.hinh(xe([(560, -20), (R + 20, -20), (R + 20, 960), (585, 960)], 5, m), 186)
    vong = [(860 + 290 * math.cos(i / 20 * math.pi), 560 + 290 * math.sin(i / 20 * math.pi)) for i in range(40)]
    g.hinh(xe(vong, 3, m, 30), 250)
    for x, day, cao, h, mau in ((130, 960, 380, 1, 110), (1090, 960, 470, -1, 20)):
        g.net([(x, day), (x + 14 * h, day - cao)], 18, mau)
        for i in range(3):
            for k in (-1, 1):
                cx, cy = x + 66 * k, day - 110 - i * cao * .29
                goc = -.7 * k
                g.hinh(xe([(cx + 78 * math.cos(a) * math.cos(goc) - 36 * math.sin(a) * math.sin(goc),
                            cy + 78 * math.cos(a) * math.sin(goc) + 36 * math.sin(a) * math.cos(goc)) for a in [j * math.pi / 9 for j in range(18)]], 2, m, 30), mau)
    g.hinh(xe([(-20, 940), (R + 20, 930), (R + 20, C + 20), (-20, C + 20)], 6, m), 250)
    v = dao(t["hinh"])
    if v:
        # viền giấy trắng và bóng đổ như hình cắt dán
        cao, h = 720, v.getchannel("A")
        ti = min(cao / v.height, 640 / v.width)
        co = (round(v.width * ti * S), round(v.height * ti * S))
        le = 40
        a = Image.new("L", (co[0] + 2 * le, co[1] + 2 * le), 0)
        a.paste(h.resize(co, Image.LANCZOS), (le, le))
        rong = a.filter(ImageFilter.MaxFilter(27))
        x0, y0 = round(560 * S - a.width / 2), round(1050 * S - a.height)
        g.anh.paste(120, (x0 + 16, y0 + 18), rong)
        g.anh.paste(250, (x0, y0), rong)
        g.anh.paste(v.resize(co, Image.LANCZOS).getchannel("L").point(lambda q: max(q, 24)), (x0 + le, y0 + le), v.resize(co, Image.LANCZOS).getchannel("A"))
    dau(g, t)
    chan(g, t, 1130)


def muc_tau(g, t):
    m = random.Random(3)
    g.chu(t["ten"], 78, 124, t["dam"], 66)
    g.chu(t["ngay_ngan"], 78, 176, t["dam"], 40)
    # vệt mực dưới chân
    for i in range(70):
        y = 1052 + m.gauss(0, 13)
        a, b = 150 + m.uniform(0, 200), 1080 - m.uniform(0, 260)
        g.net([(a, y), ((a + b) / 2, y + m.uniform(-5, 5)), (b, y - 6)], m.uniform(1, 3), m.choice([170, 185, 200]))
    v = t["hinh"]
    if v:
        cao = 860
        ti = min(cao / v.height, 860 / v.width)
        co = (round(v.width * ti * S), round(v.height * ti * S))
        le = 60
        net = Image.new("L", (co[0] + 2 * le, co[1] + 2 * le), 0)
        net.paste(ImageChops.invert(v.getchannel("L").resize(co, Image.LANCZOS)).point(lambda q: 255 if q > 205 else 0), (le, le))
        than = Image.new("L", net.size, 0)
        than.paste(v.getchannel("A").resize(co, Image.LANCZOS), (le, le))
        # nét cọ: dày mỏng khác nhau theo vùng, có sợi khô
        W, H = net.size
        def nhieu(a, b, hat):
            q = Image.new("L", (a, b))
            z = random.Random(hat)
            q.putdata([z.randrange(256) for _ in range(a * b)])
            return q.resize((W, H), Image.BICUBIC)
        day = nhieu(7, 9, 11)
        to = net.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(4))
        vua = net.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
        co_net = Image.composite(to, vua, day.point(lambda q: 255 if q > 128 else q * 2 if q > 90 else 0))
        rung = nhieu(W // 14, H // 14, 5)
        co_net = ImageChops.add(co_net, rung.point(lambda q: q // 3), 1, -42).point(lambda q: 255 if q > 118 else 0)
        soi = nhieu(W // 90, H // 5, 8).point(lambda q: 0 if q > 196 else 255)
        soi = ImageChops.lighter(soi, day.point(lambda q: 0 if q > 140 else 255))
        co_net = ImageChops.darker(co_net, soi).filter(ImageFilter.GaussianBlur(1.2))
        x0, y0 = round(620 * S - W / 2), round(1060 * S - H + le)
        g.anh.paste(255, (x0, y0), than)
        loang = ImageChops.darker(nhieu(4, 5, 21).point(lambda q: 255 if q > 120 else 0).filter(ImageFilter.GaussianBlur(9)), than.filter(ImageFilter.MinFilter(25)))
        g.anh.paste(204, (x0, y0), loang)
        nhat = Image.new("L", net.size, 0)
        nhat.paste(v.getchannel("L").resize(co, Image.LANCZOS).point(lambda q: 255 if 45 < q < 110 else 0).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(13)), (le, le))
        g.anh.paste(120, (x0, y0), nhat.filter(ImageFilter.GaussianBlur(2)))
        g.anh.paste(16, (x0, y0), co_net)
    chan(g, t, 1130, co=104, co_phu=46)
    g.khung(R - 158, C - 158, R - 78, C - 78, 0, 16)
    g.chu(t["ten"][:1].upper(), R - 118, C - 96, t["dam"], 66, 255, "ms")


def may_chu(g, t):
    dau(g, t)
    v = t["hinh"]
    if v:
        chu = ".".join((t["tieu_de"] + " " + t["phu"]).split()) + "."
        co, bw, bh = 21, 12.6, 20
        cot, hang = int(840 / bw), int(900 / bh)
        ti = min(cot * bw / v.width, hang * bh / v.height)
        cot, hang = int(v.width * ti / bw), int(v.height * ti / bh)
        dam = Image.new("L", v.size, 255)
        dam.paste(v.getchannel("L").filter(ImageFilter.MinFilter(15)), (0, 0), v.getchannel("A"))
        dam = dam.resize((cot, hang), Image.BOX).load()
        than = v.getchannel("A").resize((cot, hang), Image.BOX).load()
        x0, i = (R - cot * bw) / 2, 0
        for y in range(hang):
            for x in range(cot):
                if than[x, y] > 110:
                    c = chu[i % len(chu)]
                    toi = dam[x, y] < 165
                    g.chu(c.upper() if toi else c, x0 + x * bw, 200 + (y + 1) * bh, t["dam"], co, 0 if toi else 165)
                i += 1
    chan(g, t, 1180, co=84)


def net_manh(g, t):
    dau(g, t)
    g.tron(1000, 330, 86, 0)
    for a in ([(130, 420), (420, 420)],):
        g.net(a, 5)
    may = [(130, 420)] + [(195 + 65 * math.cos(math.pi + i * math.pi / 12), 410 + 48 * math.sin(math.pi + i * math.pi / 12)) for i in range(9)] \
        + [(285 + 72 * math.cos(math.pi * 1.1 + i * math.pi * .8 / 12), 372 + 62 * math.sin(math.pi * 1.1 + i * math.pi * .8 / 12)) for i in range(13)] \
        + [(368 + 52 * math.cos(-math.pi * .55 + i * math.pi * .55 / 8), 410 + 42 * math.sin(-math.pi * .55 + i * math.pi * .55 / 8)) for i in range(9)] + [(420, 420)]
    g.net(may, 5)
    g.dan(t["hinh"], 540, 1062, 770, 700)
    g.net([(78, 1064), (R - 78, 1064)], 5)
    g.net([(150, 1104), (320, 1104)], 5)
    g.net([(860, 1104), (980, 1104)], 5)
    g.hinh([(900, 975), (1100, 975), (1072, 1062), (928, 1062)], 255, 5)
    g.net([(930 + i * 14, 973 - 32 * math.sin(i * math.pi / 10)) for i in range(11)], 5)
    chan(g, t, 1160, co=88)


def hinh_khoi(g, t):
    g.khung(0, 0, R, 1130, 0, 0)
    g.tron(720, 560, 420, 255)
    g.tron(300, 1330, 360, 255)
    g.tron(860, 1420, 520, 255)
    g.khung(0, 1130, R, C, 0, 255)
    for x, y, r in ((170, 370, 13), (110, 640, 9), (260, 560, 7), (1120, 170, 12), (330, 250, 6)):
        g.tron(x, y, r, 255)
    g.dan(dao(t["hinh"]), 720, 950, 650, 600)
    g.chu(t["ten"], 78, 128, t["dam"], 58, 255)
    g.chu(t["thu"], 78, 180, t["dam"], 34, 255)
    chan(g, t, 1160)


def lop_xam(g, t):
    g.khung(0, 0, R, C, 0, 218)
    dau(g, t)
    chan(g, t, 150)
    g.tron(790, 880, 300, 250)
    lop = [(196, 1010, 46, 0.0), (166, 1090, 38, 1.7)]
    for mau, y, bien, pha in lop:
        g.hinh([(x, y + bien * math.sin(x / 190 + pha)) for x in range(0, R + 20, 20)] + [(R, C), (0, C)], mau)
    g.dan(dao(t["hinh"]), 760, 1196, 580, 560)
    for mau, y, bien, pha in ((108, 1200, 24, .6), (70, 1340, 34, 2.4), (34, 1480, 28, 4.0)):
        g.hinh([(x, y + bien * math.sin(x / 190 + pha)) for x in range(0, R + 20, 20)] + [(R, C), (0, C)], mau)


def net_khac(g, t):
    dau(g, t)
    chan(g, t, 140)
    tren, day = 560, 1400
    for i, y in enumerate(range(tren, day, 17)):
        g.net([(0, y), (R, y)], max(2, 13 - i * .24))
    g.tron(600, 985, 385, 255)
    m = random.Random(5)
    for _ in range(12):
        x, y = m.uniform(60, R - 60), m.uniform(1450, 1560)
        g.net([(x, y), (x + 8, y - 22), (x + 22, y - 36)], 4)
        g.net([(x + 12, y), (x + 22, y - 16), (x + 36, y - 24)], 4)
    v = t["hinh"]
    if v:
        # thân linh vật phủ sọc ngang, chừa vùng sáng quanh mắt mũi nhờ nét gốc
        soc = Image.new("L", v.size, 255)
        b = ImageDraw.Draw(soc)
        for y in range(0, v.height, 34):
            b.line([(0, y), (v.width, y)], fill=0, width=9)
        sang = v.getchannel("L").filter(ImageFilter.MinFilter(41)).point(lambda q: 255 if q < 90 else 0)
        soc.paste(255, (0, 0), sang)
        g.dan(Image.merge("LA", (ImageChops.darker(v.getchannel("L"), soc), v.getchannel("A"))), 600, 1420, 760, 700)
    g.net([(0, 1420), (R, 1420)], 6)


VE = {"so-tay": so_tay, "thuy-si": thuy_si, "truyen-tranh": truyen_tranh, "dong-ho": dong_ho, "ban-ve": ban_ve, "art-deco": art_deco,
      "pixel": pixel, "bao-sang": bao_sang, "bauhaus": bauhaus, "cat-giay": cat_giay, "muc-tau": muc_tau, "may-chu": may_chu,
      "net-manh": net_manh, "hinh-khoi": hinh_khoi, "lop-xam": lop_xam, "net-khac": net_khac}


def ve_bia(ma, ten, ngay, tieu_de, phu="", linh_vat=None, ten_linh_vat="", muc=()):
    _, dam, thuong, _ = PHONG_CACH[ma]
    g = Giay()
    VE[ma](g, {"ten": ten, "tieu_de": tieu_de or ten, "phu": phu, "dam": dam, "thuong": thuong,
               "thu": f"{THU[ngay.weekday()]}, {ngay:%d/%m}", "ngay_ngan": f"{ngay:%d/%m}",
               "hinh": cat_nen(linh_vat) if linh_vat else None, "linh_vat": ten_linh_vat, "muc": list(muc)})
    return g.png()

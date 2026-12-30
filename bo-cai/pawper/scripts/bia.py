"""Bìa bản tin theo phong cách. dong_sach.py gọi file này, không cần chạy riêng."""
import contextlib, datetime, io, math, pathlib, random
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from linh_vat import cong, duong

CHU = pathlib.Path(__file__).resolve().parent.parent / "phong-chu"
R, C = 1200, 1600
W, H = 632, 632 * C / R  # khung của bản thiết kế gốc
TI = R / W * 2  # vẽ to gấp đôi rồi thu nhỏ cho nét mịn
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
    "vuon-hoa": ("Vườn hoa", "Phudu-ExtraBold", "BeVietnamPro-Bold",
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


class Ve:
    """Mặt giấy. Tọa độ 632 x 842.67, có thể dời, phóng và xoay."""

    def __init__(self, w=W, h=H, ti=TI, nen=255, mem=True):
        self.ti, self.mem = ti, mem
        self.anh = Image.new("L", (round(w * ti), round(h * ti)), nen)
        self.but = ImageDraw.Draw(self.anh)
        self.m = (1, 0, 0, 1, 0, 0)

    @contextlib.contextmanager
    def dat(self, x=0, y=0, s=1, goc=0, cx=0, cy=0, lat=False):
        cu, r = self.m, math.radians(goc)
        c, k = math.cos(r) * s, math.sin(r) * s
        sx = -1 if lat else 1
        a, b, d, e = c * sx, k * sx, -k, c
        ox, oy = cx - (math.cos(r) * cx - math.sin(r) * cy), cy - (math.sin(r) * cx + math.cos(r) * cy)
        tx, ty = x + ox * s * sx, y + oy * s
        A, B, C_, D, E, F = cu
        self.m = (A * a + C_ * b, B * a + D * b, A * d + C_ * e, B * d + D * e, A * tx + C_ * ty + E, B * tx + D * ty + F)
        yield self
        self.m = cu

    def co(self):
        return math.hypot(self.m[0], self.m[1])

    def diem(self, net):
        a, b, c, d, e, f = self.m
        return [((a * x + c * y + e) * self.ti, (b * x + d * y + f) * self.ti) for x, y in net]

    def net(self, d, w=4, mau=0):
        """Nét đều, đầu tròn."""
        to = w * self.co() * self.ti
        for n in duong(d):
            p = self.diem(n)
            self.but.line(p, fill=mau, width=max(1, round(to)), joint="curve" if self.mem else None)
            if self.mem and to > 4:
                r = to / 2
                for x, y in p:
                    self.but.ellipse([x - r, y - r, x + r, y + r], fill=mau)

    def hinh(self, d, to=None, vien=None, w=0):
        if to is not None:
            for n in duong(d):
                if len(n) > 2:
                    self.but.polygon(self.diem(n), fill=to)
        if vien is not None and w:
            self.net(d, w, vien)

    def tron(self, x, y, r, to=None, vien=None, w=0):
        self.hinh([[(x + r * math.cos(i * math.pi / 40), y + r * math.sin(i * math.pi / 40)) for i in range(81)]], to, vien, w)

    def khung(self, x, y, w, h, to=None, vien=None, day=0):
        if to is not None:
            self.hinh([[(x, y), (x + w, y), (x + w, y + h), (x, y + h)]], to)
        if vien is not None:
            t = day / 2
            for a in ((x - t, y - t, w + day, day), (x - t, y + h - t, w + day, day), (x - t, y - t, day, h + day), (x + w - t, y - t, day, h + day)):
                self.khung(*a, vien)

    def mat_na(self, *ds):
        m = Image.new("L", self.anh.size, 0)
        b = ImageDraw.Draw(m)
        for d in ds:
            for n in duong(d):
                b.polygon(self.diem(n), fill=255)
        return m

    def trong(self, d, ve):
        """Gọi ve() nhưng chỉ giữ phần nằm trong hình d."""
        cu = self.anh
        self.anh = cu.copy()
        self.but = ImageDraw.Draw(self.anh)
        ve()
        cu.paste(self.anh, (0, 0), self.mat_na(d))
        self.anh, self.but = cu, ImageDraw.Draw(cu)

    def font(self, f, co):
        return ImageFont.truetype(str(CHU / f"{f}.ttf"), co * self.ti)

    def rong(self, chu, f, co):
        return self.but.textlength(chu, font=self.font(f, co)) / self.ti

    def chu(self, chu, x, y, f, co, mau=0, neo="ls"):
        self.but.text((x * self.ti, y * self.ti), chu, font=self.font(f, co), fill=mau, anchor=neo)

    def chu_xoay(self, chu, x, y, f, co, goc, mau=0):
        ft = self.font(f, co)
        a, b, c, d = self.but.textbbox((0, 0), chu, font=ft, anchor="ls")
        o = Image.new("L", (c - a + 20, d - b + 20), 0)
        ImageDraw.Draw(o).text((10 - a, 10 - b), chu, font=ft, fill=255, anchor="ls")
        o = o.rotate(-goc, Image.BICUBIC, expand=True)
        self.anh.paste(mau, (round(x * self.ti - o.width / 2), round(y * self.ti - o.height / 2)), o)

    def doan(self, chu, x, y, f, co, rong, dong=2, gian=1.15, giua=False, nho=.6, mau=0, day=False):
        """Đoạn chữ, tự thu nhỏ cho vừa số dòng. y là mép trên, hoặc mép dưới khi day=True."""
        nho_nhat = co * nho
        while True:
            ra = [""]
            for tu in chu.split():
                thu = (ra[-1] + " " + tu).strip()
                if ra[-1] and self.rong(thu, f, co) > rong:
                    ra.append(tu)
                else:
                    ra[-1] = thu
            if (len(ra) <= dong and all(self.rong(d, f, co) <= rong for d in ra)) or co * .95 < nho_nhat:
                break
            co *= .95
        if len(ra) > dong:
            ra = ra[:dong]
            while ra[-1] and self.rong(ra[-1] + "…", f, co) > rong:
                ra[-1] = ra[-1][:-1]
            ra[-1] = ra[-1].rstrip(" ,.") + "…"
        elif len(ra) == 2 and not giua and len(ra[1].split()) == 1 and len(ra[0].split()) > 3:
            tu = ra[0].split()  # tránh dòng cuối còn đúng một chữ
            if self.rong(tu[-1] + " " + ra[1], f, co) <= rong:
                ra = [" ".join(tu[:-1]), tu[-1] + " " + ra[1]]
        cao = co * gian
        if day:
            y -= cao * len(ra)
        for d in ra:
            y += cao
            self.chu(d, x, y - co * .24, f, co, mau, "ms" if giua else "ls")
        return y

    def png(self):
        ra = io.BytesIO()
        self.anh.resize((R, C), Image.LANCZOS).quantize(48).convert("L").save(ra, "PNG", optimize=True)
        return ra.getvalue()


# ---------- dụng cụ vẽ ----------
def deu(p, buoc):
    """Rải điểm cách đều trên một nét."""
    r, du = [p[0]], 0
    for a, b in zip(p, p[1:]):
        d = math.dist(a, b)
        if not d:
            continue
        k = buoc - du
        while k <= d:
            r.append((a[0] + (b[0] - a[0]) * k / d, a[1] + (b[1] - a[1]) * k / d))
            k += buoc
        du = (du + d) % buoc
    return r


def xe(d, hat, rung=2.6, buoc=9):
    """Mép giấy xé."""
    m = random.Random(hat)
    q = [(x + m.uniform(-rung, rung), y + m.uniform(-rung, rung)) for x, y in deu(duong(d)[0], buoc)]
    return [q + q[:1]]


def run(g, d, hat, rung=1.6, buoc=15, w=4, lan=2, mau=0):
    """Nét tay hơi run, đi hai lần như vẽ bút bi."""
    for k in range(lan):
        m = random.Random(hat + k * 77)
        for n in duong(d):
            q = deu(n, buoc) + [n[-1]]
            q = [(x + m.uniform(-rung, rung), y + m.uniform(-rung, rung)) for x, y in q]
            g.net([cong(q, False) if len(q) > 2 else q], w if k == 0 else w * .5, mau)


def gach(g, d, hat, thua=9, goc=-35, w=2.6):
    """Tô bằng nét gạch tay bên trong hình."""
    m, q = random.Random(hat), duong(d)[0]
    xs, ys = [a for a, _ in q], [b for _, b in q]
    cx, cy, r = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(max(xs) - min(xs), max(ys) - min(ys)) * .8
    z, k, i = [], -r, 0
    while k < r:
        z += [(-r if i % 2 == 0 else r, k + m.uniform(-2, 2)), (r if i % 2 == 0 else -r, k + thua / 2 + m.uniform(-2, 2))]
        k += thua
        i += 1
    c, s = math.cos(math.radians(goc)), math.sin(math.radians(goc))
    g.trong(d, lambda: g.net([[(cx + a * c - b * s, cy + a * s + b * c) for a, b in z]], w))


def co_ve(g, d, w, hat, mau=0, ap=None, kho=.5, nen=255):
    """Nét cọ mực: dày mỏng theo lực tay, cuối nét khô xước."""
    m = random.Random(hat)
    ap = ap or (lambda u: .35 + .9 * max(0, math.sin(math.pi * min(1, u * 1.05))) ** .6 * (1 - .45 * u))
    q = deu(duong(d, 30)[0], 4)
    n = len(q)
    if n < 4:
        return
    pha, L, P, tam = m.uniform(0, 6), [], [], []
    for i, (x, y) in enumerate(q):
        a, b = q[max(0, i - 3)], q[min(n - 1, i + 3)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        dai = math.hypot(dx, dy) or 1
        nx, ny = -dy / dai, dx / dai
        t = w * ap(i / (n - 1)) / 2 * (1 + .09 * math.sin(i * .31 + pha))
        a, b = t + m.uniform(-.5, .5), t + m.uniform(-.5, .5)
        L.append((x + nx * a, y + ny * a))
        P.append((x - nx * b, y - ny * b))
        tam.append((x, y, nx, ny, t))
    g.hinh([L + P[::-1] + L[:1]], mau, mau, 1.5)
    for _ in range(int(w * kho)):
        a, b, o = int(n * m.uniform(.45, .85)), min(n - 1, int(n * m.uniform(.9, 1))), m.uniform(-.92, .92)
        if b - a > 4:
            g.net([[(tam[i][0] + tam[i][2] * tam[i][4] * o, tam[i][1] + tam[i][3] * tam[i][4] * o) for i in range(a, b)]], m.uniform(.8, 2.2), nen)


def soc(g, n, y0, thua, w0, w1, bien, goc=0, tam=(0, 0)):
    """Các vạch khắc lượn sóng, dày dần hoặc mỏng dần."""
    with g.dat(0, 0, 1, goc, *tam):
        for k in range(n):
            y, t = y0 + k * thua, w0 + (w1 - w0) * k / n
            tren = duong(f"M-20 {y}C120 {y - bien} 260 {y + bien} 420 {y - bien * .4}")[0]
            g.hinh([tren + [(x, v + t) for x, v in tren[::-1]]], 0)


def xoan(x, y, r, vong=2.2, a0=0, h=1):
    return [[(x + r * (1 - i / 60) * math.cos(a0 + h * i / 60 * vong * 6.283), y + r * (1 - i / 60) * math.sin(a0 + h * i / 60 * vong * 6.283))
             for i in range(58)]]


def gai(x, y, r1, r2, n, lech=0.0):
    p = [(x + (r1 if i % 2 else r2) * math.cos(lech + i * math.pi / n), y + (r1 if i % 2 else r2) * math.sin(lech + i * math.pi / n)) for i in range(2 * n)]
    return [p + p[:1]]


def tam(d):
    q = duong(d)[0]
    return sum(x for x, _ in q) / len(q), sum(y for _, y in q) / len(q)


def vach(g, d, w, dai=(14, 5, 3, 5), mau=0):
    """Nét gạch chấm của bản vẽ kỹ thuật."""
    for n in duong(d):
        q, i, k = deu(n, 1), 0, 0
        while i < len(q) - 1:
            b = dai[k % len(dai)]
            if k % 2 == 0:
                g.net([q[i:min(len(q), i + b + 1)]], w, mau)
            i += b
            k += 1


# ---------- linh vật theo từng kiểu nét ----------
def net_thu(g, v, than=255, dau=255, tai=None, vien=0, w=4, dui=None, co=0, dom=60, ke=True, mat=True):
    """Thú có nét viền. ke: vẽ miệng, râu, vằn."""
    tai = (dau if not v["tai_dam"] else dom) if tai is None else tai
    for k, mau in (("duoi", than), ("than", than)):
        g.hinh(v[k], mau, vien, w)
    for d in v["dom_than"]:
        g.trong(v["than"], lambda: g.hinh(d, dom))
        g.net(v["than"], w, vien)
    g.hinh(v["dui"], than if dui is None else dui, vien, w)
    g.net(v["ngon"], w, vien)
    tai_truoc = v["nghieng"] or v["kieu_tai"] == "cup"

    def ve_tai():
        for t in v["tai"]:
            g.hinh(t, tai, vien, w)
        for t in v["tai_trong"]:
            g.hinh(t, vien)
    if not v["nghieng"]:
        g.hinh(v["co"], co, vien, w * .6)
    if not tai_truoc:
        ve_tai()
    g.hinh(v["dau"], dau, vien, w)
    if v["dom"]:
        def d_():
            for d in v["dom"]:
                g.hinh(d, dom)
        g.trong(v["dau"], d_)
        g.net(v["dau"], w, vien)
    if v["nghieng"]:
        g.hinh(v["co"], co, vien, w * .6)
    if tai_truoc:
        ve_tai()
    if ke:
        g.net(v["van"], w, vien)
        g.net(v["rau"], w * .7, vien)
        g.net(v["mieng"], w * (1 if v["nghieng"] else .8), vien)
    g.hinh(v["mui"], vien, vien, 1)
    if mat:
        for x, y in v["mat"]:
            if any(trong_hinh((x, y), d) for d in v["dom"]):
                g.tron(x, y, 13, 255)
            g.tron(x, y, 8 if v["nghieng"] else 10, vien)


def trong_hinh(p, d):
    q, kq = duong(d)[0], False
    for (a, b), (c, e) in zip(q, q[1:] + q[:1]):
        if (b > p[1]) != (e > p[1]) and p[0] < (c - a) * (p[1] - b) / (e - b) + a:
            kq = not kq
    return kq


def dac_thu(g, v, to=0, ho=255, w=6, dom=95, chi_dau=False, chan=True):
    """Thú tô đặc, các bộ phận tách nhau bằng khe sáng."""
    if not chi_dau:
        g.hinh(v["duoi"], to)
        g.hinh(v["than"], to)
        for d in v["dom_than"]:
            g.trong(v["than"], lambda: g.hinh(d, dom))
        g.hinh(v["dui"], to, ho, w)
        g.net(v["ngon"], w * .8, ho)
        g.hinh(v["co"], ho)
    g.net(v["rau"], w * .7, to)
    truoc = v["nghieng"] or v["kieu_tai"] == "cup"
    tai_ = lambda: [g.hinh(t, to, ho, w) for t in v["tai"]] + [g.hinh(t, ho) for t in v["tai_trong"]]
    if not truoc:
        tai_()
    g.hinh(v["dau"], to, None if v["nghieng"] else ho, w)
    if v["dom"]:
        g.trong(v["dau"], lambda: [g.hinh(d, dom) for d in v["dom"]])
    if truoc:
        tai_()
    for x, y in v["mat"]:
        g.tron(x, y, 9 if v["nghieng"] else 11, ho)
    g.hinh(v["mui"], to if v["nghieng"] else ho)
    g.net(v["mieng"], w * .8, ho)
    g.net(v["van"], w * .8, ho)
    if v["rau"]:
        g.trong(v["dau"], lambda: g.net(v["rau"], w * .6, ho))


def mat_to(g, v, r, ngoai, trong, w, sang=False):
    """Mắt tròn to có tròng, dùng cho các kiểu vui."""
    for x, y in v["mat"]:
        g.tron(x, y, r, ngoai, 0 if w else None, w)
        lech = r * .3 if v["nghieng"] else 0
        g.tron(x + lech, y + 1, trong, 0)
        if sang:
            g.tron(x + lech + trong * .4, y - trong * .35, trong * .35, 255)


def may_(g, v, w, cao=30):
    if v["nghieng"]:
        g.net("M236 74Q258 58 284 72", w)
    else:
        for k, (x, y) in enumerate(v["mat"]):
            h = -1 if k == 0 else 1
            g.net(f"M{x - 17} {y - cao + 3 * h}Q{x} {y - cao - 11} {x + 17} {y - cao - 3 * h}", w)


def hop(v, dem=0):
    """Khung bao quanh cả con."""
    q = [p for k in ("duoi", "than", "dau") for n in v[k] for p in n] + [p for t in v["tai"] for n in t for p in n]
    xs, ys = [a for a, _ in q], [b for _, b in q]
    return min(xs) - dem, min(ys) - dem, max(xs) + dem, max(ys) + dem


def cho(g, v, x, y, s, cao=None):
    """Đặt thú: x, y, s theo bản thiết kế gốc. Tai dài thì thu nhỏ quanh chân cho vừa chiều cao cho phép."""
    if cao:
        tren = hop(v)[1]
        k = min(1, cao / ((414 - tren) * s))
        x, y, s = x + 190 * s * (1 - k), y + 414 * s * (1 - k), s * k
    return g.dat(x, y, s)


def tieu_chan(t):
    return t["phu"] or (f'{t["linh_vat"]} mang báo tới' if t["linh_vat"] else "")


def dau_trang(g, t, co=30, le=44, y=62, mau=0):
    g.chu(t["ten"], le, y, t["dam"], co, mau)
    g.chu(t["thu"], W - le, y, t["thuong"], 19, mau, "rs")


def chan(g, t, co=46, le=44, phu=21, dong=3, day=H - 38, rong=None, gian=1.13):
    """Tít và dòng phụ, neo từ đáy bìa lên."""
    d = tieu_chan(t)
    if d:
        day = g.doan(d, le, day, t["thuong"], phu, (rong or W - 2 * le), 1, 1.3, day=True) - phu * 1.3 - 6
    g.doan(t["tieu_de"], le, day, t["dam"], co, rong or W - 2 * le, dong, gian, day=True)


# ---------- 16 phong cách ----------
def so_tay(g, t):
    for y in range(42, 842, 40):
        g.net([[(0, y), (W, y)]], 1.5, 205)
    v = t["thu_cung"]
    if v:
        with cho(g, v, 112, 122, 1.06, 480):
            for k in ("duoi", "than", "dui"):
                g.hinh(v[k], 255)
            run(g, v["duoi"], 1)
            run(g, "M150 200C112 240 90 290 88 346", 6)
            run(g, "M262 200C268 268 256 330 250 384L268 386C288 388 288 412 266 412H140", 41)
            for d in v["dom_than"]:
                g.trong(v["than"], lambda: gach(g, d, 8, 6))
            if v["nghieng"]:
                gach(g, "M100 350C100 330 108 306 124 294C130 340 150 390 190 404C160 414 104 414 100 350Z", 2, 10)
            run(g, v["dui"], 16)
            if v["nghieng"]:
                run(g, "M206 262C214 300 214 344 208 384", 21)
            run(g, v["ngon"], 26)
            if not v["nghieng"]:
                g.hinh(v["co"], 255)
                run(g, v["co"], 44, 1, 12, 3.5, 1)
            truoc = v["nghieng"] or v["kieu_tai"] == "cup"

            def tai_():
                for i, d in enumerate(v["tai"]):
                    g.hinh(d, 255)
                    if v["tai_dam"]:
                        gach(g, d, 1 + i, 7)
                    run(g, d, 11 + i)
                for i, d in enumerate(v["tai_trong"]):
                    gach(g, d, 3 + i, 6)
            if not truoc:
                tai_()
            g.hinh(v["dau"], 255)
            for i, d in enumerate(v["dom"]):
                g.trong(v["dau"], lambda: gach(g, d, 5 + i, 6))
            if v["nghieng"]:
                run(g, "M206 60C260 26 298 72 304 102L340 112C364 119 364 150 342 160C312 174 290 188 254 196C210 204 176 190 160 172", 43)
                run(g, "M160 190C190 212 226 216 262 200M156 206C190 228 226 232 262 216", 44, 1, 12, 3.5, 1)
            else:
                run(g, v["dau"], 43)
            if truoc:
                tai_()
            run(g, v["van"], 6, .5, 7, 4, 1)
            run(g, v["rau"], 8, .5, 8, 3, 1)
            run(g, v["mieng"], 7, .6, 8, 4, 1)
            g.hinh(xe(v["mui"], 3, .8, 7), 0)
            for x, y in v["mat"]:
                if any(trong_hinh((x, y), d) for d in v["dom"]):
                    g.tron(x, y, 14, 255)
                g.tron(x, y, 8 if v["nghieng"] else 10, 0)
        g.chu_xoay(t["linh_vat"] or "dễ thương!", 474, 142, t["thuong"], 25, -6)
        run(g, "M470 166C474 190 462 206 446 216M446 216L450 200M446 216L464 214", 9, 1, 10, 3.5, 1)
        g.chu_xoay("ăn nhiều lắm", 505, 412, t["thuong"], 24, 5)
        run(g, "M470 436C440 460 420 452 398 436M398 436L402 452M398 436L416 438", 10, 1, 10, 3.5, 1)
    run(g, "M140 562C240 552 380 572 500 558", 12, 2, 20, 3.5)
    for x, y, s, h in ((84, 190, 1.1, 4), (128, 148, .7, 5), (560, 250, .9, 6)):
        with g.dat(x, y, s):
            run(g, "M0 -20L6 -6L20 -5L9 5L13 20L0 11L-13 20L-9 5L-20 -5L-6 -6Z", h, .8, 9, 3, 1)
    dau_trang(g, t, 34, 40)
    chan(g, t, 46, 40, 22, gian=1.18)


def thuy_si(g, t):
    g.chu(t["ten"], 40, 56, t["dam"], 20)
    g.chu(t["thu"], 326, 56, t["dam"], 18)
    if t["linh_vat"]:
        g.chu(t["linh_vat"], W - 40, 56, t["dam"], 18, neo="rs")
    y = g.doan(t["tieu_de"], 38, 100, t["dam"], 70, 556, 4, 1.02, nho=.55)
    v, d = t["thu_cung"], tieu_chan(t)
    if v and v["nghieng"]:
        s = min(2.05, (H - y - 14) / 222)
        with g.dat(-150 + (2.05 - s) * 190, y - 38 * s + 16, s, -14, 230, 120):
            dac_thu(g, v, 0, 255, 4, chi_dau=True)
        if d:
            g.doan(d, 40, H - 36, t["thuong"], 19, 200, 3, 1.35, day=True)
    else:
        if d:
            y = g.doan(d, 40, y + 12, t["thuong"], 21, 540, 1, 1.35)
        if v:
            # đầu to ló lên từ mép dưới, cắt ở cằm
            tren = min(p[1] for x in v["tai"] + [v["dau"]] for n in x for p in n)
            s = min(2.75, (H - y - 24) / (214 - tren))
            with g.dat(316 - 202 * s, H - 214 * s, s):
                dac_thu(g, v, 0, 255, 4, chi_dau=True)


def truyen_tranh(g, t):
    for j in range(40):
        y = j * 9.5
        r = 6.6 * (1 - y / 390)
        if r > .9:
            for i in range(-2, 40):
                g.tron(i * 17 + (8.5 if j % 2 else 0), y, r, 0)
    g.trong([[(0, 0), (W, 0), (W, 576), (0, 576)]], lambda: g.hinh(gai(300, 372, 216, 300, 17, .1), 255, 0, 8))
    v = t["thu_cung"]
    if v:
        with cho(g, v, 76, 130, 1.06, 470):
            net_thu(g, v, 255, 255, 0 if v["tai_dam"] else 255, 0, 8, dom=0, mat=False)

            def cham(d):
                def ve():
                    for i in range(0, 62):
                        for j in range(0, 66):
                            g.tron(20 + i * 6.4 + (3.2 if j % 2 else 0), j * 6.4 * 1.02, 2.9 * .8, 0)
                g.trong(d, ve)
            cham("M154 208C130 240 104 290 102 340C130 300 150 250 210 222Z")
            if v["nghieng"]:
                cham("M160 140C170 176 210 192 254 186C290 180 310 168 336 156C300 160 220 176 160 140Z")
            for d in v["tai_trong"]:
                g.hinh(d, 0)
            if v["nghieng"]:
                g.hinh("M300 166C300 192 326 194 326 164Z", 255, 0, 6)
            else:
                x, y = tam(v["mui"])
                y = max(p[1] for n in v["mieng"] for p in n) - 3
                g.hinh(f"M{x - 12} {y}C{x - 12} {y + 24} {x + 12} {y + 24} {x + 12} {y}Z", 255, 0, 5)
            mat_to(g, v, 19 if v["nghieng"] else 18, 255, 10, 6, True)
            may_(g, v, 8, 32)
    g.hinh(gai(500, 130, 78, 112, 12, .2), 255, 0, 8)
    tieng = {"cho": "GÂU!", "meo": "MEO!", "tho": "CHÀO!"}[v["loai"]] if v else "TIN MỚI!"
    g.chu_xoay(tieng, 500, 130, t["dam"], 58 if len(tieng) < 5 else 44, -8)
    g.net([[(0, 576), (W, 576)]], 8)
    nhan = f'{t["ten"]} {t["ngay_ngan"]}'.upper()
    g.khung(27, 27, g.rong(nhan, t["dam"], 29) + 30, 46, 255, 0, 6)
    g.chu(nhan, 42, 60, t["dam"], 29)
    y = g.doan(t["tieu_de"].upper(), 30, 602, t["dam"], 60, 572, 3, 1.12)
    if tieu_chan(t):
        g.doan(tieu_chan(t), 30, y + 8, t["thuong"], 21, 572, 1)


def hoa(g, x, y, r):
    for i in range(6):
        a = i * math.pi / 3
        ox, oy = x + r * .62 * math.cos(a), y + r * .62 * math.sin(a)
        p = [(r * .46 * math.cos(k * math.pi / 14), r * .32 * math.sin(k * math.pi / 14)) for k in range(29)]
        g.hinh([[(ox + u * math.cos(a) - z * math.sin(a), oy + u * math.sin(a) + z * math.cos(a)) for u, z in p]], 255, 0, 4)
    g.tron(x, y, r * .26, 0)


def la(g, x, y, goc, dai=150, w=34):
    with g.dat(x, y, 1, goc):
        g.hinh(f"M0 0Q{dai * .45} {-w * 1.5} {dai} 0Q{dai * .45} {w * 1.5} 0 0Z", 194, 0, 6)
        g.net([[(0, 0), (dai - 8, 0)]], 3.5)
        for k in range(16, dai - 34, 20):
            z = w * .62 * math.sin(math.pi * (k + 20) / dai)
            for h in (-1, 1):
                g.net(f"M{k} 0Q{k + 14} {h * w * .5} {k + 24} {h * z}", 3.5)


def con_dau(g, x, y, s, chu, f):
    g.khung(x, y, s, s, 0)
    g.chu(chu[:1].upper(), x + s / 2, y + s * .78, f, s * .78, 255, "ms")


def vuon_hoa(g, t):
    g.khung(26, 26, 580, 560, None, 0, 7)
    g.khung(37, 37, 558, 538, None, 0, 2.5)
    la(g, 60, 214, -52, 160)
    la(g, 64, 232, -14, 120, 26)
    la(g, 566, 250, 90, 150, 26)
    hoa(g, 520, 108, 46)
    hoa(g, 446, 72, 26)
    hoa(g, 98, 96, 30)
    g.net("M46 540C70 530 160 528 200 538C250 548 300 528 360 536C430 546 500 526 586 534", 6)
    for x in range(60, 570, 46):
        g.net(f"M{x} 556Q{x + 8} 540 {x + 16} 556", 4)
    v = t["thu_cung"]
    if v:
        with cho(g, v, 120, 84, 1.1, 460):
            tai = 142 if v["tai_dam"] else 196
            net_thu(g, v, 196, 196, tai, 0, 9, dom=120, mat=False)
            g.net(xoan(152, 346, 38), 6)
            if v["nghieng"]:
                g.net(xoan(154, 140, 22, 1.6, 1), 5, 255)
            else:
                for i, d in enumerate(v["tai"]):
                    if not v["tai_trong"]:
                        x, y = tam(d)
                        g.net(xoan(x, y, 15, 1.6, 1, 1 if i else -1), 5, 255 if v["tai_dam"] else 0)
            for x, y in ((196, 236), (222, 250), (196, 262), (222, 280), (228, 308), (120, 262), (142, 240), (166, 232)):
                g.net(f"M{x} {y}Q{x + 10} {y + 12} {x + 20} {y}", 4.5)
            g.tron(214, 232, 13, 255, 0, 5)
            mat_to(g, v, 15, 255, 7, 5)
            may_(g, v, 6, 26)
            if v["nghieng"]:
                for x, y in ((306, 140), (312, 150), (318, 138)):
                    g.tron(x, y, 2.6, 0)
    con_dau(g, 530, 494, 42, t["ten"], t["dam"])
    y = g.doan(t["tieu_de"].upper(), 30, 606, t["dam"], 54, 572, 3, 1.12)
    g.doan(tieu_chan(t), 30, H - 32, t["thuong"], 19, 420, 1, 1.3, day=True)
    g.chu(f'{t["ten"]} {t["ngay_ngan"]}', W - 30, H - 38, t["thuong"], 19, neo="rs")


def ban_ve(g, t):
    for x in range(24, 632, 24):
        g.net([[(x, 0), (x, 600)]], 2 if x % 120 == 0 else 1, 208)
    for y in range(24, 601, 24):
        g.net([[(0, y), (W, y)]], 2 if y % 120 == 0 else 1, 208)
    v = t["thu_cung"]
    nhan = lambda c, x, y, neo="ls": g.chu(c, x, y, t["dam"], 18, neo=neo)
    if v:
        o, k = hop(v), min(1, 440 / ((414 - hop(v)[1]) * 1.05))
        s = 1.05 * k
        x0, y0 = 112 + 199 * (1 - k), 102 + 435 * (1 - k)
        with g.dat(x0, y0, s):
            tai = v["tai"]
            net_thu(g, v, 255, 255, 255, 0, 3, co=0, dom=255, mat=False)
            ke = lambda d, thua=8: g.trong(d, lambda: [g.net([[(q - 420, 460), (q + 60, -20)]], 1.8) for q in [i * thua * 1.41 for i in range(0, 75)]])
            for d in (tai if v["tai_dam"] else v["tai_trong"]):
                g.hinh(d, 255)
                ke(d)
                g.net(d, 3)
            for d in v["dom"]:
                g.trong(v["dau"], lambda: ke(d))
                g.net(d, 1.5)
            for x, y in v["mat"]:
                g.tron(x, y, 8 if v["nghieng"] else 11, 255, 0, 3)
            g.hinh(v["mui"], 255, 0, 3)
            hx, hy = (236, 122) if v["nghieng"] else tam(v["dau"])
            r = 80 if v["nghieng"] else 84
            for x, y, q, d in ((hx, hy, r, 100), (150, 348, 64, 82)):
                vach(g, [[(x + q * math.cos(i * math.pi / 60), y + q * math.sin(i * math.pi / 60)) for i in range(121)]], 1.5)
                vach(g, [[(x - d, y), (x + d + (46 if y == hy else 0), y)], [(x, y - d), (x, y + d)]], 1.5)
        a, tren, day = x0 + o[0] * s, y0 + o[1] * s, y0 + 412 * s
        g.net([[(a + 60, tren), (80, tren)], [(a + 40, day), (80, day)]], 1.5)
        ten_nho = {"cho": "chó con", "meo": "mèo con", "tho": "thỏ con"}[v["loai"]]
        for p, q in (((92, tren), (92, day)), ((a + 50, day + 24), (x0 + 288 * s, day + 24))):
            g.net([[p, q]], 2)
            for (x, y), (u, z) in ((p, q), (q, p)):
                e = math.atan2(z - y, u - x)
                g.hinh([[(x, y)] + [(x + 13 * math.cos(e + h), y + 13 * math.sin(e + h)) for h in (-.33, .33)] + [(x, y)]], 0)
        g.khung(78, (tren + day) / 2 - 62, 28, 124, 255)
        g.chu_xoay("sẽ còn lớn", 92, (tren + day) / 2, t["dam"], 18, -90)
        ten = t["linh_vat"] or ten_nho
        gx = (a + 50 + x0 + 288 * s) / 2
        rg = g.rong(ten, t["dam"], 18) + 16
        g.khung(gx - rg / 2, day + 12, rg, 25, 255)
        nhan(ten, gx, day + 31, "ms")
        g.net([[(x0 + 262 * s, y0 + 300 * s), (424, 372), (452, 372)]], 2)
        g.khung(456, 358, g.rong("phải nuôi", t["dam"], 18) + 8, 26, 255)
        nhan("phải nuôi", 460, 378)
        dx, dy = (x0 + 300 * s, y0 + 72 * s) if v["nghieng"] else (x0 + 272 * s, y0 + 130 * s)
        g.net([[(dx, dy), (462, 116), (482, 116)]], 2)
        g.khung(486, 101, g.rong("rất vui", t["dam"], 18) + 8, 26, 255)
        nhan("rất vui", 490, 122)
    g.khung(0, 602, W, 242, 255)
    g.khung(28, 640, 576, 170, 255, 0, 3)
    g.doan(t["tieu_de"], 46, 652, t["dam"], 33, 540, 3, 1.2, nho=.55)
    g.net([[(28, 766), (604, 766)]], 3)
    g.net([[(138, 766), (138, 810)]], 3)
    g.net([[(504, 766), (504, 810)]], 3)
    g.chu(t["ten"], 46, 795, t["dam"], 18)
    g.doan(tieu_chan(t) or "Bản tin riêng của bạn", 152, 774, t["thuong"], 17, 344, 1)
    g.chu(t["ngay_ngan"], 520, 795, t["dam"], 18)


def art_deco(g, t):
    vom = "M66 590V340A250 250 0 0 1 566 340V590Z"

    def nen_():
        for i in range(30):
            a = math.pi + .026 + i * math.pi / 30
            g.hinh([[(316, 470)] + [(316 + 900 * math.cos(b), 470 + 900 * math.sin(b)) for b in (a, a + .052)] + [(316, 470)]], 0)
        g.tron(316, 360, 172, 255)
        g.tron(316, 360, 158, None, 0, 4)
    g.trong(vom, nen_)
    g.net(vom, 6)
    v = t["thu_cung"]
    if v:
        than = "M0 180C40 190 50 214 44 232C70 262 92 330 96 440H0Z"
        ke = "M0 290C26 300 34 340 34 440M56 440C62 380 60 330 46 294M14 440V330M44 232C30 244 14 248 0 248M42 250C28 260 14 264 0 264"
        for lat in (False, True):
            with g.dat(316, 140, 1.02, lat=lat):
                if v["nghieng"]:
                    g.hinh("M0 96C30 96 58 110 70 140C78 172 60 206 44 232C70 262 92 330 96 440H0Z", 0)
                    g.hinh("M40 98C78 78 112 104 116 160C118 196 102 218 86 214C72 196 76 150 40 98Z", 0, 255, 5)
                    g.tron(27, 156, 10, 255)
                    g.hinh("M0 192C14 192 18 178 18 172C10 164 0 165 0 165Z", 255)
                    g.net("M0 192V206C10 214 22 212 28 204", 5, 255)
                else:
                    g.hinh(than, 0)
                g.net(ke, 5, 255)
        if not v["nghieng"]:
            d = v["dau_nho"]
            s = 1.25 if v["loai"] != "tho" else 1.15
            with g.dat(316 - 100 * s, 374 - 152 * s, s):
                dac_thu(g, {**v, **d}, 0, 255, 4, chi_dau=True)
                for k in (0, 1):
                    f = (lambda n: n) if k == 0 else (lambda n: [[(200 - x, y) for x, y in q] for q in n])
                    for r_ in (0, 9):
                        g.trong(d["dau"], lambda: g.net(f(duong(f"M{88 - r_} 36C{90 - r_} 52 {84 - r_} 62 {74 - r_} 72")), 3, 255) if not v["van"] and not v["dom"] else None)
    for x, y, w in ((66, 590, 500), (120, 604, 392), (176, 618, 280)):
        g.net([[(x, y), (x + w, y)]], 7)
    for o, w in ((0, 6), (11, 3)):
        a, b, c = 20 + o, 38 + o, 56 + o
        p = [(c, a), (W - c, a), (W - c, b), (W - b, b), (W - b, c), (W - a, c), (W - a, H - c), (W - b, H - c), (W - b, H - b), (W - c, H - b), (W - c, H - a),
             (c, H - a), (c, H - b), (b, H - b), (b, H - c), (a, H - c), (a, c), (b, c), (b, b), (c, b), (c, a)]
        g.net([p], w)
    g.chu(t["ten"], 316, 74, t["dam"], 30, neo="ms")
    y = g.doan(t["tieu_de"], 316, 636, t["dam"], 41, 490, 3, 1.12, True)
    d = " ".join(x for x in (tieu_chan(t), t["ngay_ngan"]) if x)
    g.doan(d, 316, min(y + 6, 768), t["thuong"], 20, 480, 1, 1.3, True)


BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def canh_pixel(g, v, tren, day, o):
    """Trời chấm điểm, mặt trời, mây và linh vật ghép từ các ô vuông. o là cỡ ô."""
    w, h = round(W / o), round((day - tren) / o)
    k = Image.new("L", (w, h))
    b = ImageDraw.Draw(k)
    for y in range(h):
        b.line([(0, y), (w, y)], fill=int(90 + 120 * min(1, y / (h * .8))))
    r = h * .33
    b.ellipse([w * .70 - r, h * .42 - r, w * .70 + r, h * .42 + r], fill=255)
    for cx, cy, z, m in ((.15, .25, h * .0072, 238), (.95, .62, h * .0058, 215)):
        for dx, dy, q in ((-20, 2, 9), (-9, -4, 12), (6, -7, 14), (20, -1, 11), (31, 3, 8)):
            b.ellipse([w * cx + (dx - q) * z, h * cy + (dy - q) * z, w * cx + (dx + q) * z, h * cy + (dy + q) * z], fill=m)
    for i, (c, m) in enumerate(((.82, 190), (.90, 225), (.97, 255))):
        for j in range(-1, 12):
            x, q = j * w / 9 + i * w / 17, h * (.075 + .035 * ((j * 7 + i * 3) % 4) / 3)
            b.ellipse([x - q * 1.5, h * c - q, x + q * 1.5, h * c + q], fill=m)
        b.rectangle([0, h * c + 2, w, h], fill=m)
    c = Image.new("L", (w, h))
    p, q = c.load(), k.load()
    for y in range(h):
        for x in range(w):
            p[x, y] = 255 if q[x, y] > (BAYER[y % 4][x % 4] + .5) * 16 else 0
    if v:
        t_, tr, ph, dy = hop(v)
        s = min(h * .84 / (414 - tr), w * .62 / (ph - t_))
        n = Ve(w, h, 1, 0, mem=False)
        x0, y0 = w * .42 - (t_ + ph) / 2 * s, h * .93 - 414 * s
        with n.dat(x0, y0, s):
            for d in [v["duoi"], v["than"], v["dau"]] + v["tai"]:
                n.hinh(d, 255, 255, 1 / s)
        c.paste(255, (0, 0), n.anh.filter(ImageFilter.MaxFilter(5)))
        n = Ve(w, h, 1, 255, mem=False)
        n.anh.paste(c)
        ln = 1.6 / s if s > .25 else 1 / s
        with n.dat(x0, y0, s):
            n.hinh(v["duoi"], 0)
            n.hinh(v["than"], 0)
            n.hinh(v["dui"], 0)
            # mảng sáng chấm trên đùi cho có khối
            m_ = n.mat_na(v["dui"])
            pm, pn = m_.filter(ImageFilter.MinFilter(3)).load(), n.anh.load()
            for y in range(h):
                for x in range(w):
                    if pm[x, y] and (x + y) % 2 == 0:
                        pn[x, y] = 255
            n.net(v["dui"], ln, 255)
            n.net(v["ngon"], 1 / s, 255)
            n.hinh(v["co"], 255)
            n.net(v["rau"], 1 / s, 0)
            truoc = v["nghieng"] or v["kieu_tai"] == "cup"

            def tai_():
                for d in v["tai"]:
                    n.hinh(d, 0, 255, ln)
                for d in v["tai_trong"]:
                    n.hinh(d, 255)
            if not truoc:
                tai_()
            n.hinh(v["dau"], 0, None if v["nghieng"] else 255, ln)
            for d in v["dom"]:
                m_ = ImageChops.darker(n.mat_na(d), n.mat_na(v["dau"])).load()
                pn = n.anh.load()
                for y in range(h):
                    for x in range(w):
                        if m_[x, y] and (x + y) % 2 == 0:
                            pn[x, y] = 255
            if truoc:
                tai_()
            for a, e in v["mat"]:
                x, y = n.diem([(a, e)])[0]
                z = max(1, round(9 * s))
                n.but.rectangle([round(x) - z, round(y) - z, round(x) + z, round(y) + z], fill=255)
                n.but.rectangle([round(x) - z + 1, round(y) - z + 1, round(x) + z - 1, round(y) + z - 1], fill=0)
            n.hinh(v["mui"], 0 if v["nghieng"] else 255, 0 if v["nghieng"] else 255, 1 / s)
            n.net(v["mieng"], 1 / s, 255)
            n.net(v["van"], 1 / s, 255)
        c = n.anh
    x0, y0, x1, y1 = 0, round(tren * g.ti), g.anh.width, round(day * g.ti)
    g.anh.paste(c.resize((x1 - x0, y1 - y0), Image.NEAREST), (x0, y0))


def pixel(g, t):
    g.chu(t["ten"], 38, 106, t["dam"], 104)
    a, b = t["thu"].split(", ")
    g.chu(a, W - 40, 76, t["dam"], 32, neo="rs")
    g.chu(b, W - 40, 106, t["dam"], 32, neo="rs")
    canh_pixel(g, t["thu_cung"], 136, 584, 4)
    y = g.doan(t["tieu_de"], 40, 602, t["dam"], 60, 552, 3, 1.02)
    if tieu_chan(t):
        g.doan(tieu_chan(t), 40, y + 10, t["thuong"], 28, 552, 1)


def bao_sang(g, t):
    g.chu(t["ten"], 32, 86, t["dam"], 74)
    g.chu(t["thu"], W - 32, 86, t["dam"], 17, neo="rs")
    g.khung(32, 100, 568, 5, 0)
    y = g.doan(t["tieu_de"], 32, 114, t["dam"], 45, 568, 3, 1.1) + 16
    canh_pixel(g, t["thu_cung"], y, 596, 2.6)
    trai = t["phu"] or (f'{t["linh_vat"]} mang báo tới cùng những tin đáng đọc nhất sáng nay.' if t["linh_vat"] else "Những tin đáng đọc nhất sáng nay.")
    g.doan(trai, 32, 616, t["dam"], 23, 262, 6, 1.35)
    g.net([[(316, 620), (316, H - 34)]], 1.3)
    y = 616
    for i, m in enumerate([m for m in t["muc"] if m][:4]):
        if i:
            g.net([[(336, y + 7), (600, y + 7)]], 1.3)
            y += 13
        y = g.doan(m, 336, y, t["dam"], 20, 264, 1, 1.5)


def bauhaus(g, t):
    g.tron(534, 484, 56, 0)
    g.hinh([[(0, 0), (250, 0), (0, 250), (0, 0)]], 212)
    v = t["thu_cung"]
    if v:
        with g.dat(70, 62, 1.04):
            g.trong([[(0, 200), (400, 200), (400, 440), (0, 440)]], lambda: g.tron(150, 366, 110, None, 0, 24))
            g.khung(40, 436, 336, 24, 0)
            g.khung(144, 240, 166, 196, 255)
            for i in range(6):
                g.khung(150 + i * 26, 246, 13, 190, 0)
            if v["nghieng"]:
                g.hinh("M144 60H310A92 92 0 0 1 310 244H144Z", 168)
                g.hinh("M310 152L418 198L310 244Z", 0)
                g.tron(418, 194, 19, 0)
                g.hinh("M144 60V216A78 78 0 0 1 144 60Z", 0)
                g.tron(278, 126, 26, 255)
                g.tron(286, 126, 12, 0)
            else:
                kt = v["kieu_tai"]
                if kt == "dai":
                    g.hinh("M156 96V2A31 31 0 0 1 218 2V96Z", 0)
                    g.hinh("M236 96V2A31 31 0 0 1 298 2V96Z", 105)
                    g.tron(227, 156, 90, 168)
                else:
                    g.hinh("M135 74H319V152A92 92 0 0 1 135 152Z", 168)
                    if kt == "dung":
                        g.hinh("M135 98V4L219 74H319V4", None)
                        g.hinh([[(135, 98), (135, -6), (222, 74), (135, 98)]], 0)
                        g.hinh([[(319, 98), (319, -6), (232, 74), (319, 98)]], 0)
                    else:
                        g.hinh("M135 74V196A61 61 0 0 1 135 74Z", 0)
                        g.hinh("M319 74V196A61 61 0 0 0 319 74Z", 0)
                x1, x2 = 187, 267
                if v["dom"]:
                    trai = tam(v["dom"][0])[0] < 202
                    g.tron(x1 if trai else x2, 146, 37, 0)
                for x in (x1, x2):
                    g.tron(x, 146, 23, 255)
                    g.tron(x + 3, 146, 11, 0)
                if v["loai"] == "cho":
                    g.tron(227, 204, 20, 0)
                else:
                    g.hinh([[(206, 184), (248, 184), (227, 212), (206, 184)]], 0)
                if v["rau"]:
                    for y in (186, 202):
                        g.khung(88, y, 60, 6, 0)
                        g.khung(306, y, 60, 6, 0)
    g.chu(t["ten"], 40, 62, t["dam"], 32)
    d = tieu_chan(t)
    g.doan(d, 40, H - 38, t["thuong"], 19, 460, 1, 1.3, day=True)
    g.chu(t["ngay_ngan"], W - 40, H - 44, t["thuong"], 19, neo="rs")
    g.doan(t["tieu_de"], 40, H - 74, t["dam"], 43, 552, 3, 1.12, day=True)


DUONG_XI = ("M0 0C-8 -30 -8 -40 -6 -56C-40 -40 -58 -58 -50 -76C-30 -84 -12 -76 -4 -66C-4 -86 -4 -94 -2 -108C-36 -98 -50 -118 -40 -134C-20 -138 -4 -126 0 -116"
            "C2 -140 8 -160 20 -172C32 -156 28 -132 12 -116C30 -128 50 -120 52 -104C44 -88 22 -90 8 -104C6 -90 6 -80 6 -64C24 -80 50 -72 52 -54C42 -36 18 -42 6 -54C6 -36 8 -20 12 0Z")


def giay(g, d, mau, hat, bong=(6, 8), rung=2.4, buoc=22):
    """Mảnh giấy cắt tay, có bóng."""
    q = xe(d, hat, rung, buoc)
    g.hinh([[(x + bong[0], y + bong[1]) for x, y in q[0]]], 139)
    g.hinh(q, mau)


def cat_giay(g, t):
    g.khung(0, 0, W, H, 230)

    def mang(x, y, w, h, mau, hat):
        d = [[(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]]
        g.hinh([[(a + 4, b + 5) for a, b in xe(d, hat + 1, 5, 14)[0]]], 250)
        g.hinh(xe(d, hat, 5, 14), mau)
    mang(300, -20, 360, 330, 189, 11)
    mang(-20, 130, 330, 420, 207, 13)
    g.hinh(xe("M330 300C330 210 400 150 480 150C560 150 610 220 600 300C590 390 540 430 460 430C380 430 330 390 330 300Z", 15, 2, 24), 250)
    for x, y, s, q, m in ((82, 520, 1.5, -12, 107), (566, 520, 1.7, 14, 20)):
        with g.dat(x, y, s, q):
            g.hinh(DUONG_XI, m)
    mang(-20, 500, 680, 380, 246, 17)
    v = t["thu_cung"]
    if v:
        with cho(g, v, 116, 104, 1.1, 480):
            giay(g, v["duoi"], 20, 3)
            giay(g, v["than"], 20, 4)
            for i, d in enumerate(v["dom_than"]):
                g.trong(v["than"], lambda: g.hinh(xe(d, 30 + i, 2, 16), 163))
            giay(g, v["dui"], 75, 5)
            g.net("M240 390V408M258 390V408", 4, 246)
            truoc = v["nghieng"] or v["kieu_tai"] == "cup"

            def tai_():
                for i, d in enumerate(v["tai"]):
                    giay(g, d, 163, 7 + i, (5, 6), 2, 16)
                for i, d in enumerate(v["tai_trong"]):
                    g.hinh(xe(d, 40 + i, 1.4, 12), 246)
            if not v["nghieng"]:
                giay(g, v["co"], 246, 8, (3, 4), 1.5)
            if not truoc:
                tai_()
            giay(g, v["dau"], 20, 6)
            if v["dom"]:
                g.trong(v["dau"], lambda: [g.hinh(xe(d, 20 + i, 2, 14), 163) for i, d in enumerate(v["dom"])])
            if v["nghieng"]:
                giay(g, v["co"], 246, 8, (3, 4), 1.5)
            if truoc:
                tai_()
            for x, y in v["mat"]:
                g.tron(x, y, 15, 246)
                g.tron(x + (3 if v["nghieng"] else 0), y + 1, 7, 20)
            g.hinh(xe(v["mui"], 9, 1, 8), 163)
            g.net(v["mieng"], 5, 246)
            g.net(v["van"], 5, 246)
            for i, n in enumerate(v["rau"]):
                (a, b), (c, d) = n[0], n[-1]
                g.hinh([[(a, b - 3), (c, d - 2), (c, d + 2), (a, b + 3), (a, b - 3)]], 246 if trong_hinh((c, d), v["dau"]) else 139)
    dau_trang(g, t, 32, 40)
    chan(g, t, 49, 40, 21, gian=1.06)


def muc_tau(g, t):
    g.chu(t["ten"], 44, 72, t["dam"], 37)
    g.chu(t["ngay_ngan"], 44, 100, t["dam"], 21)
    v = t["thu_cung"]
    if v:
        with cho(g, v, 190, 64, 1.12, 480):
            nhoe = lambda d, m, h: g.hinh(xe(d, h, 1.5, 20), m, m, 10)
            nhoe("M168 200C140 240 116 300 118 372C160 392 210 384 236 360C250 300 250 250 244 216Z", 210, 2)
            nhoe("M150 300C120 320 116 372 140 396C176 400 200 380 196 340C190 306 170 294 150 300Z", 181, 3)
            for i, d in enumerate(v["dom_than"]):
                nhoe(d, 120, 50 + i)
            co_ve(g, "M156 196C116 236 92 296 92 350C94 396 122 410 158 408", 30, 7, kho=.7)
            co_ve(g, "M150 300C186 286 212 316 208 362C206 390 190 404 168 408", 17, 8)
            co_ve(g, "M262 192C268 250 260 320 252 384C262 392 276 396 286 406", 22, 9, kho=.8)
            co_ve(g, "M210 262C218 300 216 350 208 396C218 404 230 406 240 408", 14, 10)
            co_ve(g, "M96 384C54 372 30 336 44 296C48 284 56 280 66 284", 24, 11, ap=lambda u: 1 - .75 * u, kho=.6)
            if v["nghieng"]:
                co_ve(g, "M200 62C156 52 118 96 114 150C114 184 136 190 150 172C174 142 190 108 200 74", 46, 5, ap=lambda u: .5 + .75 * math.sin(math.pi * u), kho=.2)
                co_ve(g, "M196 60C232 34 284 48 302 96C322 106 352 108 358 128C358 150 326 166 286 176", 15, 6)
            else:
                g.hinh(v["dau"], 255)
                for i, d in enumerate(v["dom"]):
                    nhoe(d, 120, 60 + i)
                if v["kieu_tai"] != "cup":
                    for d in v["tai"]:
                        g.hinh(d, 255)
                for i, d in enumerate(v["tai"]):
                    q = duong(d)[0]
                    if v["tai_dam"] or v["kieu_tai"] == "cup":
                        if v["tai_dam"]:
                            g.hinh(d, 0)
                        co_ve(g, [q], 26 if v["tai_dam"] else 15, 5 + i, ap=lambda u: .5 + .6 * math.sin(math.pi * u), kho=.5)
                    else:
                        co_ve(g, [q], 17, 5 + i, kho=.6)
                for i, d in enumerate(v["tai_trong"]):
                    g.hinh(xe(d, 70 + i, 1.5, 10), 120)
                q = duong(v["dau"])[0]
                n = len(q)
                co_ve(g, [q[int(n * .04):int(n * .56)]], 19, 6, kho=.6)
                co_ve(g, [q[int(n * .60):][::-1][:int(n * .36)][::-1]], 14, 16, kho=.7)
            for i, (x, y) in enumerate(v["mat"]):
                k = 1 if v["nghieng"] else 1.25
                co_ve(g, f"M{x - 12 * k} {y + 2}C{x - 6 * k} {y - 9 * k} {x + 8 * k} {y - 9 * k} {x + 14 * k} {y + 2}", 11, 12 + i, ap=lambda u: .8, kho=0)
            g.hinh(xe(v["mui"], 4, 1, 8), 0)
            for i, n in enumerate(v["mieng"]):
                co_ve(g, [n], 8, 13 + i, kho=0)
            for i, n in enumerate(v["rau"] + v["van"]):
                co_ve(g, [n], 7, 23 + i, kho=.3)
        co_ve(g, "M60 556C200 546 380 566 590 548", 26, 31, 185, lambda u: .3 + .5 * math.sin(math.pi * u), .9)
    con_dau(g, 544, 744, 44, t["ten"], t["dam"])
    chan(g, t, 54, 44, 25, rong=480, gian=1.06)


def may_chu(g, t):
    dau_trang(g, t, 28, 40)
    v = t["thu_cung"]
    if v:
        n = Ve(400, 520, 1, 0, mem=False)
        lech = max(0, 20 - hop(v)[1])
        with n.dat(0, lech):
            for k in ("duoi", "than"):
                n.hinh(v[k], 1)
            for d in v["dom_than"]:
                n.trong(v["than"], lambda: n.hinh(d, 3))
            n.hinh(v["dui"], 1)
            n.net([duong(v["dui"])[0][:44]], 8, 0)
            n.hinh(v["co"], 0)
            truoc = v["nghieng"] or v["kieu_tai"] == "cup"
            tai_ = lambda: [n.hinh(d, 3 if v["tai_dam"] else 1, 0, 6) for d in v["tai"]] + [n.hinh(d, 3) for d in v["tai_trong"]]
            if not truoc:
                tai_()
            n.hinh(v["dau"], 1, None if v["nghieng"] else 0, 6)
            for d in v["dom"]:
                n.trong(v["dau"], lambda: n.hinh(d, 3))
            if truoc:
                tai_()
            for x, y in v["mat"]:
                n.tron(x, y, 14, 0)
                if not v["nghieng"]:
                    n.tron(x, y, 8, 3)
            n.hinh(v["mui"], 3, 3, 4)
            n.net(v["mieng"], 8, 0)
            n.net(v["van"], 7, 3)
        o = n.anh.load()
        chu = ".".join((t["tieu_de"] + " " + t["phu"]).lower().replace(",", "").split()) + "."
        cw, ch, s, i = 7.6, 12, min(1.36, 548 / (414 + lech)), 0
        for r in range(47):
            for c in range(72):
                x, y = (c * cw) / s + 14, (r * ch + ch / 2) / s + 26
                m = o[int(x), int(y)] if 0 <= x < 400 and 0 <= y < 520 else 0
                if m:
                    k = chu[i % len(chu)]
                    i += 1
                    g.chu(k.upper() if m == 3 else k, 316 - 190 * s + 14 * s + c * cw, 86 + (r + 1) * ch, t["dam"], 12.8, 0 if m == 3 else 95)
    chan(g, t, 38, 40, 20, gian=1.18)


def net_manh(g, t):
    dau_trang(g, t)
    g.tron(540, 196, 46, 0)
    with g.dat(52, 274, .9):
        g.hinh("M0 0H120C142 0 142 -30 118 -30C116 -56 80 -64 66 -44C52 -58 26 -48 28 -26C8 -30 -14 0 0 0Z", 255, 0, 4.4)
    v = t["thu_cung"]
    if v:
        with cho(g, v, 116, 184, 1.02, 500):
            net_thu(g, v, 255, 255, 255 if not v["tai_dam"] or v["nghieng"] else 0, 0, 4, co=0, dom=0)
    do = {"cho": None, "meo": "cá", "tho": "cà rốt"}[v["loai"]] if v else None
    with g.dat(474, 558):
        if do == "cá":
            g.hinh("M4 24C22 -4 62 -4 82 22L106 2V46L82 26C62 52 22 52 4 24Z", 255, 0, 4)
            g.tron(24, 20, 4, 0)
            g.net("M42 6C50 18 50 32 42 42", 4)
        elif do:
            g.hinh("M2 40C14 18 48 6 74 12C82 22 78 34 68 38C44 46 20 46 2 40Z", 255, 0, 4)
            g.net("M76 18C88 4 100 0 108 2M78 24C92 18 104 18 112 24M30 24L34 32M50 16L54 26", 4)
        else:
            g.net("M12 0C20 -22 84 -22 92 0", 4)
            g.hinh("M0 0H104L90 44H14Z", 255, 0, 4)
            g.net("M22 20H82", 4)
    g.net("M44 605H592M80 626H168M470 626H524", 4)
    chan(g, t, 43)


def hinh_khoi(g, t):
    g.khung(0, 0, W, 562, 0)
    g.tron(404, 262, 200, 255)
    for x, y, r in ((92, 190, 7), (160, 286, 4), (58, 336, 5), (596, 60, 6)):
        g.tron(x, y, r, 255)
    g.hinh("M0 564V500A190 190 0 0 1 230 470A330 330 0 0 1 632 470V564Z", 255)
    v = t["thu_cung"]
    if v:
        with cho(g, v, 240, 92, .86, 372):
            dac_thu(g, v, 0, 255, 6)
    g.chu(t["ten"], 44, 70, t["dam"], 33, 255)
    g.chu(t["thu"], 44, 97, t["thuong"], 18, 255)
    chan(g, t, 45)


def doi(g, cao, mau):
    n = len(cao) - 1
    w = 652 / n
    d = f"M-10 {H}V{cao[0]}"
    for i in range(n):
        x = -10 + i * w
        d += f"C{x + w * .5} {cao[i]} {x + w * .5} {cao[i + 1]} {x + w} {cao[i + 1]}"
    g.hinh(d + f"V{H}Z", mau)


def lop_xam(g, t):
    g.khung(0, 0, W, H, 222)
    g.tron(420, 470, 152, 248)
    doi(g, [600, 540, 590, 530, 560], 195)
    doi(g, [610, 650, 596, 612, 660], 156)
    v = t["thu_cung"]
    if v:
        with cho(g, v, 216, 310, .76, 330):
            dac_thu(g, v, 14, 222, 5)
    doi(g, [690, 640, 618, 650, 630], 110)
    doi(g, [700, 730, 690, 734, 700], 74)
    doi(g, [790, 760, 800, 770, 800], 40)
    dau_trang(g, t)
    y = g.doan(t["tieu_de"], 44, 92, t["dam"], 47, 544, 3, 1.12)
    if tieu_chan(t):
        g.doan(tieu_chan(t), 44, y + 8, t["thuong"], 20, 544, 1)


def net_khac(g, t):
    dau_trang(g, t)
    y = g.doan(t["tieu_de"], 44, 86, t["dam"], 47, 544, 3, 1.1)
    if tieu_chan(t):
        g.doan(tieu_chan(t), 44, y + 4, t["thuong"], 20, 544, 1)
    with g.dat(0, H - 560):
        for k in range(0, 470, 9):
            g.khung(0, k, W, 7 - 5.6 * k / 470, 0)
        g.tron(330, 236, 206, 255)
        g.hinh("M0 562V452C140 424 260 440 360 446C460 452 560 420 632 440V562Z", 255)
        for x, k in ((48, 486), (120, 470), (516, 476), (574, 494), (452, 506), (70, 530)):
            g.net(f"M{x} {k}Q{x + 4} {k - 16} {x + 10} {k - 20}M{x + 4} {k}Q{x + 10} {k - 10} {x + 18} {k - 12}", 3)
        v = t["thu_cung"]
        if v:
            with cho(g, v, 136, 58, 1, 420):
                def khac(d, *a, **k):
                    g.hinh(d, 255)
                    g.trong(d, lambda: soc(g, *a, **k))
                    g.net(d, 4.5)
                khac(v["duoi"], 48, 20, 9, 4, 5, 8)
                khac(v["than"], 48, 20, 9, 2, 6, 14)
                for d in v["dom_than"]:
                    g.trong(v["than"], lambda: g.trong(d, lambda: soc(g, 60, 20, 7, 5.6, 5.6, 14)))
                khac(v["dui"], 48, 20, 9, 5.5, 2, 16, goc=62, tam=(150, 348))
                g.net(v["ngon"], 4.5)
                truoc = v["nghieng"] or v["kieu_tai"] == "cup"

                def tai_():
                    for d in v["tai"]:
                        if v["tai_dam"]:
                            g.hinh(d, 0, 255, 4)
                        else:
                            khac(d, 60, -20, 8, 1.6, 4, 6, goc=20, tam=tam(d))
                    for d in v["tai_trong"]:
                        g.hinh(d, 0)
                if not v["nghieng"]:
                    g.hinh(v["co"], 0)
                if not truoc:
                    tai_()
                if v["nghieng"]:
                    khac(v["dau"], 48, 20, 9, 1.2, 14, 10)
                else:
                    khac(v["dau"], 30, 50, 9, 5, .8, 10)
                for d in v["dom"]:
                    g.trong(v["dau"], lambda: g.trong(d, lambda: soc(g, 60, 0, 7, 5.8, 5.8, 10)))
                if v["nghieng"]:
                    g.hinh(v["co"], 0)
                if truoc:
                    tai_()
                for x, k in v["mat"]:
                    g.tron(x, k, 15, 255, 0, 4)
                    g.tron(x + (3 if v["nghieng"] else 0), k, 7.5, 0)
                g.hinh(v["mui"], 0, 0, 2)
                g.net(v["mieng"], 13 if v["nghieng"] else 11, 255)
                g.net(v["mieng"], 5)
                g.net(v["van"], 10, 255)
                g.net(v["van"], 5)
                g.net(v["rau"], 8, 255)
                g.net(v["rau"], 3)


VE = {"so-tay": so_tay, "thuy-si": thuy_si, "truyen-tranh": truyen_tranh, "vuon-hoa": vuon_hoa, "ban-ve": ban_ve, "art-deco": art_deco,
      "pixel": pixel, "bao-sang": bao_sang, "bauhaus": bauhaus, "cat-giay": cat_giay, "muc-tau": muc_tau, "may-chu": may_chu,
      "net-manh": net_manh, "hinh-khoi": hinh_khoi, "lop-xam": lop_xam, "net-khac": net_khac}


def ve_bia(ma, ten, ngay, tieu_de, phu="", thu_cung=None, ten_linh_vat="", muc=()):
    """thu_cung: kết quả của linh_vat.mo(), hoặc None nếu không có linh vật."""
    _, dam, thuong, _ = PHONG_CACH[ma]
    g = Ve()
    VE[ma](g, {"ten": ten, "tieu_de": tieu_de or ten, "phu": phu, "dam": dam, "thuong": thuong,
               "thu": f"{THU[ngay.weekday()]}, {ngay:%d/%m}", "ngay_ngan": f"{ngay:%d/%m}",
               "thu_cung": thu_cung, "linh_vat": ten_linh_vat, "muc": list(muc)})
    return g.png()


def xem_thu(thu_cung, ra, ma=("so-tay", "hinh-khoi", "vuon-hoa", "muc-tau")):
    """Ghép vài bìa để người dùng duyệt linh vật."""
    o = Image.new("L", (len(ma) * 620 + 20, 840), 200)
    for i, m in enumerate(ma):
        b = ve_bia(m, "Pawper", datetime.date.today(), "Linh vật của bạn trên bìa báo", "", thu_cung)
        o.paste(Image.open(io.BytesIO(b)).resize((600, 800), Image.LANCZOS), (20 + i * 620, 20))
    o.save(ra)

#!/usr/bin/env python3
"""Linh vật chia theo bộ phận, để mỗi phong cách tự vẽ lại theo nét của mình.
Xem thử: python3 linh_vat.py ban-ve.json xem-thu.png (hoặc cun, meo, tho thay cho file)"""
import json, math, pathlib, re, sys


def cong(d, kin):
    """Đường cong mềm đi qua mọi điểm."""
    n = len(d)
    lay = (lambda i: d[i % n]) if kin else (lambda i: d[max(0, min(n - 1, i))])
    ra = []
    for i in range(n if kin else n - 1):
        a, b, c, e = lay(i - 1), lay(i), lay(i + 1), lay(i + 2)
        for k in range(12):
            t = k / 12
            ra.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * t * t
                                  + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * t ** 3) for j in (0, 1)))
    ra.append(tuple(d[0] if kin else d[-1]))
    return ra


def cung(x, y, u, v, r, lon, chieu):
    """Cung tròn từ (x,y) tới (u,v), giống lệnh A của SVG."""
    d = math.dist((x, y), (u, v))
    r = max(r, d / 2)
    h = math.sqrt(max(0, r * r - d * d / 4)) * (1 if lon != chieu else -1)
    cx, cy = (x + u) / 2 - h * (v - y) / d, (y + v) / 2 + h * (u - x) / d
    a, b = math.atan2(y - cy, x - cx), math.atan2(v - cy, u - cx)
    if chieu and b < a:
        b += 2 * math.pi
    if not chieu and b > a:
        b -= 2 * math.pi
    return [(cx + r * math.cos(a + (b - a) * i / 40), cy + r * math.sin(a + (b - a) * i / 40)) for i in range(1, 41)]


def duong(d, n=20):
    """Đổi đường SVG (M L H V C Q A Z viết hoa) thành danh sách nét gấp khúc."""
    if not isinstance(d, str):
        return d
    ra, net, t, i, c, x, y = [], [], re.findall(r"[A-Z]|-?\d*\.?\d+", d), 0, "", 0.0, 0.0
    while i < len(t):
        if t[i].isalpha():
            c = t[i]
            i += 1
            if c == "Z":
                net.append(net[0])
                continue
        so = [float(v) for v in t[i:i + {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "Q": 4, "A": 7}[c]]]
        i += len(so)
        if c == "M":
            net = [(so[0], so[1])]
            ra.append(net)
            c = "L"
        elif c == "L":
            net.append((so[0], so[1]))
        elif c == "H":
            net.append((so[0], y))
        elif c == "V":
            net.append((x, so[0]))
        elif c == "A":
            net += cung(x, y, so[5], so[6], so[0], so[3], so[4])
        else:
            if c == "Q":
                a, b, u, v = so
                so = [x + (a - x) * 2 / 3, y + (b - y) * 2 / 3, u + (a - u) * 2 / 3, v + (b - v) * 2 / 3, u, v]
            for k in range(1, n + 1):
                p = k / n
                q = 1 - p
                net.append(tuple(q ** 3 * o + 3 * q * q * p * so[j] + 3 * q * p * p * so[2 + j] + p ** 3 * so[4 + j]
                                 for j, o in ((0, x), (1, y))))
        x, y = net[-1]
    return ra


THAN = dict(
    duoi="M108 372C62 366 36 330 48 292C54 272 76 276 74 296C72 322 88 338 112 340Z",
    than="M158 176C116 220 88 284 88 346C88 392 106 412 140 412H266C288 412 288 388 268 386L250 384C256 330 268 268 262 200Z",
    dui="M100 350C100 300 134 276 166 284C206 294 216 340 200 384C190 410 160 412 140 412C112 412 100 392 100 350Z",
    ngon="M238 386V410M256 386V410",
    co="M160 184C190 206 226 210 262 194L262 212C226 228 186 224 152 200Z")

# chú cún nhìn nghiêng, tọa độ chung với thân
CUN = dict(
    dau="M150 122C148 70 188 42 236 44C276 46 298 72 304 102L340 112C364 119 364 150 342 160C312 174 290 188 254 196C202 206 152 178 150 122Z",
    tai=["M196 60C152 50 112 92 108 142C105 184 130 202 152 188C182 168 196 120 206 84C209 72 206 63 196 60Z"],
    mui="M330 124A16 12 0 0 1 362 124A16 12 0 0 1 330 124Z", mieng="M336 158C314 172 296 170 284 158", mat=[(262, 104)])

# đầu nhìn thẳng, vẽ trong khung 200x160, tâm ngang ở x=100. Tai chỉ ghi bên trái.
DAU = {
    "cho": dict(dau="M100 36C140 36 160 62 160 96C160 134 138 154 100 154C62 154 40 134 40 96C40 62 60 36 100 36Z",
                mui="M85 106C85 97 115 97 115 106C115 116 106 122 100 122C94 122 85 116 85 106Z",
                mieng="M100 122V130M100 130C96 140 82 140 78 132M100 130C104 140 118 140 122 132", mat=74),
    "meo": dict(dau="M100 40C142 40 162 66 162 98C162 134 136 152 100 152C64 152 38 134 38 98C38 66 58 40 100 40Z",
                mui="M90 111H110L100 123Z", mieng="M100 122C99 134 84 135 81 128M100 122C101 134 116 135 119 128", mat=72,
                van="M88 46V62M100 43V64M112 46V62", rau="M52 112L20 106M52 122L22 128M148 112L180 106M148 122L178 128"),
    "tho": dict(dau="M100 58C138 58 154 80 154 106C154 136 132 152 100 152C68 152 46 136 46 106C46 80 62 58 100 58Z",
                mui="M92 116C92 111 108 111 108 116C108 121 103 124 100 124C97 124 92 121 92 116Z",
                mieng="M100 124V131M100 131C96 139 86 138 84 133M100 131C104 139 114 138 116 133", mat=74),
}
TAI = {
    "cup": ("M64 46C36 36 14 62 14 98C14 128 32 140 46 128C60 114 60 78 72 52Z", None),
    "dung": ("M46 78L44 20L88 46Z", "M54 58L53 36L70 47Z"),
    "dai": ("M76 72C54 50 48 -24 70 -26C92 -26 96 30 92 66Z", "M76 52C67 36 64 -4 71 -8C80 -4 82 32 82 50Z"),
}
TAI_MAC_DINH = {"cho": "cup", "meo": "dung", "tho": "dai"}


def _lat(d):
    return [[(200 - x, y) for x, y in n] for n in duong(d)]


def _diem(d, noi):
    try:
        d = [(float(x), float(y)) for x, y in d]
    except (TypeError, ValueError):
        sys.exit(f'Lỗi bản vẽ: "{noi}" phải là danh sách điểm [x, y].')
    if len(d) < 3:
        sys.exit(f'Lỗi bản vẽ: "{noi}" cần ít nhất 3 điểm.')
    return [cong(d, True)]


def doc(nguon):
    """nguon: "cun", "meo", "tho", hoặc dict bản vẽ thú cưng. Trả về các bộ phận đã thành nét."""
    t = {k: duong(v) for k, v in THAN.items()}
    if nguon == "cun":
        t.update(loai="cho", nghieng=True, kieu_tai="cup", dau=duong(CUN["dau"]), tai=[duong(x) for x in CUN["tai"]], tai_trong=[], tai_dam=True,
                 mui=duong(CUN["mui"]), mieng=duong(CUN["mieng"]), mat=CUN["mat"], van=[], rau=[], dom=[], dom_than=[])
        t["dau_nho"] = None
        return t
    v = {"goc": nguon} if isinstance(nguon, str) else dict(nguon)
    goc = v.get("goc")
    if goc not in DAU:
        sys.exit('Lỗi bản vẽ: "goc" phải là cho, meo hoặc tho.')
    kieu = v.get("tai") or TAI_MAC_DINH[goc]
    if kieu not in TAI:
        sys.exit('Lỗi bản vẽ: "tai" phải là cup, dung hoặc dai.')
    m, (ngoai, trong) = DAU[goc], TAI[kieu]
    trai = _diem(v["tai_trai"], "tai_trai") if v.get("tai_trai") else duong(ngoai)
    phai = _diem(v["tai_phai"], "tai_phai") if v.get("tai_phai") else _lat(ngoai)
    rieng = v.get("tai_trai") or v.get("tai_phai")
    mat = v.get("mat", m["mat"])
    d = dict(dau=_diem(v["dau"], "dau") if v.get("dau") else duong(m["dau"]), tai=[trai, phai],
             tai_trong=[] if rieng or not trong or v.get("tai_dam") else [duong(trong), _lat(trong)],
             mui=duong(m["mui"]), mieng=duong(m["mieng"]), mat=[(mat, 98 if goc != "tho" else 102), (200 - mat, 98 if goc != "tho" else 102)],
             van=duong(m.get("van", "")) if v.get("van", isinstance(nguon, str)) else [], rau=duong(m.get("rau", "")),
             dom=[_diem(x, "dom") for x in v.get("dom", [])])
    dam = v.get("tai_dam", False)
    t.update(loai=goc, nghieng=False, kieu_tai=kieu, tai_dam=dam if isinstance(dam, bool) else True, dau_nho=d,
             dom_than=[_diem(x, "dom_than") for x in v.get("dom_than", [])])
    dich = lambda n: [[(x * 1.22 + 80, y * 1.22 + (26 if goc == "tho" else 30)) for x, y in k] for k in n]
    for k in ("dau", "mui", "mieng", "van", "rau"):
        t[k] = dich(d[k])
    for k in ("tai", "tai_trong", "dom"):
        t[k] = [dich(x) for x in d[k]]
    t["mat"] = dich([d["mat"]])[0]
    return t


def mo(nguon):
    """Đọc "cun", "meo", "tho" hoặc đường dẫn tới bản vẽ JSON."""
    if str(nguon) in ("cun", "meo", "tho"):
        return doc(str(nguon))
    p = pathlib.Path(nguon)
    if not p.is_file():
        sys.exit(f'Lỗi: không thấy bản vẽ linh vật "{nguon}".')
    try:
        return doc(json.loads(p.read_text(encoding="utf-8")))
    except json.JSONDecodeError as e:
        sys.exit(f"Lỗi: bản vẽ không phải JSON hợp lệ: {e}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    import bia
    bia.xem_thu(mo(sys.argv[1]), sys.argv[2])
    print(f"Xong: {sys.argv[2]}")

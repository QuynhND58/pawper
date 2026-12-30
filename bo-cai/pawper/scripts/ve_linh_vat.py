#!/usr/bin/env python3
"""Vẽ linh vật từ bản vẽ JSON thành PNG đen trắng.
Dùng: python3 ve_linh_vat.py ban-ve.json linh-vat.png"""
import json, pathlib, sys
from PIL import Image, ImageDraw

CO, MIN = 600, 3  # khung 600x600, vẽ to gấp 3 rồi thu nhỏ cho nét mịn


def cong(d, kin):
    """Đường cong mềm đi qua mọi điểm (Catmull-Rom)."""
    n = len(d)
    lay = (lambda i: d[i % n]) if kin else (lambda i: d[max(0, min(n - 1, i))])
    ra = []
    for i in range(n if kin else n - 1):
        a, b, c, e = lay(i - 1), lay(i), lay(i + 1), lay(i + 2)
        for k in range(24):
            t = k / 24
            ra.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * t * t
                                   + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * t ** 3) for j in (0, 1)))
    ra.append(tuple(lay(0) if kin else d[-1]))
    return ra


def ve(ban_ve):
    anh = Image.new("L", (CO * MIN, CO * MIN), 255)
    but = ImageDraw.Draw(anh)
    for so, h in enumerate(ban_ve, 1):
        kieu, net, to = h.get("k"), h.get("net", 8) * MIN, h.get("to")
        try:
            if kieu == "elip":
                x, y, rx, ry = h["d"]
                but.ellipse([(x - rx) * MIN, (y - ry) * MIN, (x + rx) * MIN, (y + ry) * MIN],
                            fill=to, outline=0 if net else None, width=net)
                continue
            if kieu not in ("kin", "ho", "gay"):
                raise ValueError(f'kiểu "{kieu}" không có')
            diem = [(float(x) * MIN, float(y) * MIN) for x, y in h["d"]]
            if len(diem) < 2:
                raise ValueError("cần ít nhất 2 điểm")
            duong = diem if kieu == "gay" else cong(diem, kieu == "kin")
            if to is not None and kieu != "ho":
                but.polygon(duong, fill=to)
            if net:
                if kieu == "gay" and to is not None:
                    duong = duong + duong[:1]
                but.line(duong, fill=0, width=net, joint="curve")
                r = net / 2
                for x, y in duong:
                    but.ellipse([x - r, y - r, x + r, y + r], fill=0)
        except (KeyError, TypeError, ValueError) as e:
            sys.exit(f"Lỗi ở hình số {so}: {e}")
    return anh.resize((CO, CO), Image.LANCZOS)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    ve(json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))).save(sys.argv[2])
    print(f"Xong: {sys.argv[2]}")

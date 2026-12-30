#!/usr/bin/env python3
"""Đóng bo-cai/pawper thành bo-cai-pawper.zip. Chạy lại mỗi khi sửa bộ cài."""
import pathlib, zipfile
goc = pathlib.Path(__file__).parent
with zipfile.ZipFile(goc / "bo-cai-pawper.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted((goc / "bo-cai/pawper").rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            z.write(p, p.relative_to(goc / "bo-cai"))

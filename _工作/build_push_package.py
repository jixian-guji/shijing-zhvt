# -*- coding: utf-8 -*-
"""构建诗经干净推送包：只收 305 篇 tex+pdf + 必要脚本。原目录只读。"""
import os, re, shutil

SRC = r"C:/Users/Administrator/Desktop/LaTex/诗经"
DST = r"C:/Users/Administrator/Desktop/LaTex/诗经/_推送包"
VOLUMES = ["guofeng", "xiaoya", "dayu", "zhousong", "lusong", "shangsong"]

if os.path.exists(DST):
    shutil.rmtree(DST)
os.makedirs(DST)

count = 0
for vol in VOLUMES:
    vdir = os.path.join(SRC, vol)
    for group in sorted(os.listdir(vdir)):
        gdir = os.path.join(vdir, group)
        if not os.path.isdir(gdir) or group.startswith("_"):
            continue
        for piece in sorted(os.listdir(gdir)):
            pdir = os.path.join(gdir, piece)
            if not os.path.isdir(pdir) or not re.match(r"\d{3}", piece):
                continue
            out_piece = os.path.join(DST, vol, group, piece)
            os.makedirs(out_piece, exist_ok=True)
            for ext in (".tex", ".pdf"):
                f = piece + ext
                src_f = os.path.join(pdir, f)
                if os.path.exists(src_f):
                    shutil.copy2(src_f, os.path.join(out_piece, f))
                    count += 1

# 工作脚本：只收顶层 _诊断 里非临时的核心脚本（有可复现价值的）
# 诗经无独立 _工作，诊断脚本多为一次性；只挑 build/verify 类
core_scripts = ["audit_for_push.py", "build_push_package.py"]
wd = os.path.join(DST, "_工作")
os.makedirs(wd, exist_ok=True)
for f in core_scripts:
    sf = os.path.join(SRC, "_诊断", f)
    if os.path.exists(sf):
        shutil.copy2(sf, os.path.join(wd, f))

# 校验
tex_n = sum(1 for r, _, fs in os.walk(DST) for f in fs if f.endswith(".tex"))
pdf_n = sum(1 for r, _, fs in os.walk(DST) for f in fs if f.endswith(".pdf"))
total = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(DST) for f in fs)
print("复制文件:", count)
print("tex:", tex_n, " pdf:", pdf_n)
print("大小: %.1f MB" % (total / 1024 / 1024))
assert tex_n == 305 and pdf_n == 305, "篇目数不符！"
print("校验通过：305 tex + 305 pdf")

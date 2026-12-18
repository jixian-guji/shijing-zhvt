# -*- coding: utf-8 -*-
"""诗经推送前盘点：精确统计正式篇目、tex/pdf 对应、页数、杂质。只读，不改动。"""
import os, re, subprocess

SRC = r"C:/Users/Administrator/Desktop/LaTex/诗经"
VOLUMES = ["guofeng", "xiaoya", "dayu", "zhousong", "lusong", "shangsong"]

# 收集正式篇目目录：分卷/之什/NNN篇名
items = []
for vol in VOLUMES:
    vdir = os.path.join(SRC, vol)
    if not os.path.isdir(vdir):
        continue
    for group in sorted(os.listdir(vdir)):
        gdir = os.path.join(vdir, group)
        if not os.path.isdir(gdir) or group.startswith("_"):
            continue
        for piece in sorted(os.listdir(gdir)):
            pdir = os.path.join(gdir, piece)
            if not os.path.isdir(pdir):
                continue
            m = re.match(r"(\d{3})", piece)
            if not m:
                continue
            tex = os.path.join(pdir, piece + ".tex")
            pdf = os.path.join(pdir, piece + ".pdf")
            items.append({
                "vol": vol, "group": group, "piece": piece,
                "num": int(m.group(1)), "dir": pdir,
                "tex": tex, "pdf": pdf,
                "has_tex": os.path.exists(tex), "has_pdf": os.path.exists(pdf),
            })

print("正式篇目目录数:", len(items))
print("有 tex:", sum(1 for i in items if i["has_tex"]))
print("有 pdf:", sum(1 for i in items if i["has_pdf"]))
print("tex+pdf 齐全:", sum(1 for i in items if i["has_tex"] and i["has_pdf"]))
print("缺 pdf:", [i["piece"] for i in items if not i["has_pdf"]][:20])
print("缺 tex:", [i["piece"] for i in items if not i["has_tex"]][:20])

# 编号范围检查（各卷独立编号，需按卷分组看）
from collections import defaultdict
byvol = defaultdict(list)
for i in items:
    byvol[i["vol"]].append(i["num"])
for vol, nums in byvol.items():
    print(f"  {vol}: {len(nums)} 篇, 编号 {min(nums)}-{max(nums)}")

# 页数统计（齐全的）
total_pages = 0
bad = []
for i in items:
    if not i["has_pdf"]:
        continue
    r = subprocess.run(["pdfinfo", i["pdf"]], capture_output=True)
    out = r.stdout.decode("utf-8", errors="ignore")
    m = re.search(r"Pages:\s*(\d+)", out)
    if m:
        total_pages += int(m.group(1))
    else:
        bad.append(i["piece"])
print("总页数:", total_pages, " 页数读取失败:", bad[:10])

# 杂质统计（篇目目录内）
junk = defaultdict(int)
for i in items:
    for f in os.listdir(i["dir"]):
        low = f.lower()
        if f.startswith("_") or ".bak-" in f:
            junk["其他备份/日志"] += 1
        elif low.endswith(".log"):
            junk[".log"] += 1
        elif low.endswith(".aux"):
            junk[".aux"] += 1
        elif low.endswith(".png"):
            junk[".png"] += 1
        elif low.endswith(".txt"):
            junk[".txt底本"] += 1
print("篇目目录内杂质:", dict(junk))

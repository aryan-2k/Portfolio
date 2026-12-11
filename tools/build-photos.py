#!/usr/bin/env python3
"""Download pin photos from the TSV and write lib/photos.js. Re-runnable."""
import csv, json, os, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSV = "/mnt/project-files/portfolio/data/pin-photos.tsv"
OUT = os.path.join(ROOT, "img", "p")
PREFIX = "https://images.unsplash.com/photo-"
os.makedirs(OUT, exist_ok=True)
photos = {}
with open(TSV, newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter="\t"):
        url = (r["image_url"] or "").strip()
        if not url.startswith(PREFIX):
            continue
        i = int(r["index"])
        dest = os.path.join(OUT, f"{i}.webp")
        if not os.path.exists(dest):
            src = url.split("?")[0] + "?w=480&h=270&fit=crop&fm=webp&q=60"
            try:
                req = urllib.request.Request(src, headers={"User-Agent": "portfolio-build/1.0"})
                with urllib.request.urlopen(req, timeout=30) as resp:
                    data = resp.read()
                if len(data) < 500:
                    raise ValueError("too small")
                with open(dest, "wb") as o:
                    o.write(data)
            except Exception as e:
                print("skip", i, r["place"], e)
                continue
        photos[i] = [f"p/{i}.webp", r["photographer"].strip(), r["photo_page"].strip()]
body = ",".join(f"{i}:{json.dumps(v, ensure_ascii=False, separators=(',', ':'))}" for i, v in sorted(photos.items()))
with open(os.path.join(ROOT, "lib", "photos.js"), "w", encoding="utf-8") as o:
    o.write("window.PHOTOS={" + body + "};\n")
print(len(photos), "photos")

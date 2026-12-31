"""Turns the renders into web pictures. python3 finish.py spin <folder> | fit <folder>"""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter
what, W = sys.argv[1:3]
PUB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/room")
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../lib/room.json")
os.makedirs(PUB, exist_ok=True)
data = json.load(open(DATA)) if os.path.exists(DATA) else {}
if what == "spin":
    for mode in ("games", "club"):
        files = sorted(f for f in os.listdir(W) if f.startswith(mode + "-") and f.endswith(".png") and "soft" not in f)
        for i, f in enumerate(files):
            im = Image.open(f"{W}/{f}").convert("RGB"); w, h = im.size
            a = np.asarray(im).astype(float) / 255
            hot = Image.fromarray((np.clip(a - 0.55, 0, 1) / 0.45 * 255 * np.clip(a.max(2, keepdims=True) * 1.2, 0, 1)).clip(0, 255).astype("uint8"))
            for q, k in ((w * 0.006, 0.32), (w * 0.022, 0.24)):  # the lights glow a little
                a = 1 - (1 - a) * (1 - np.asarray(hot.filter(ImageFilter.GaussianBlur(q))).astype(float) / 255 * k)
            y, x = np.mgrid[0:h, 0:w]; x, y = x / w, y / h
            ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
            a = np.clip((a - 0.022) / 0.978, 0, 1) * (ease(x / 0.05) * ease((1 - x) / 0.05) * ease(y / 0.1) * ease((1 - y) / 0.28))[..., None]  # melts into the black page
            im = Image.fromarray((a * 255 + 0.5).astype("uint8"))
            im.resize((1000, round(1000 * h / w / 2) * 2), Image.LANCZOS).save(f"{W}/{f[:-4]}-soft.png")  # for sway.py
            for size in (720, 1200):
                im.resize((size, round(size * h / w)), Image.LANCZOS).save(f"{PUB}/{mode}-{size}-{i:02d}.webp", quality=74 if size == 1200 else 72, method=6)
        data[mode] = json.load(open(f"{W}/{mode}.json"))
    data["frames"] = len(files)
else:
    for f in ("room", "yard", "drive", "hall", "lot"):
        im = Image.open(f"{W}/fit-{f}.png").convert("RGBA"); a = np.asarray(im).astype(float); h, w = a.shape[:2]
        if f == "room":
            a[..., :3] = np.clip((a[..., :3] / 255) ** 1.12, 0, 1) * 255
        else:
            y, x = np.mgrid[0:h, 0:w]; edge = np.clip(np.minimum(np.minimum(x, w - 1 - x) / (w * 0.07), np.minimum(y, h - 1 - y) / (h * 0.05)), 0, 1)
            al = a[..., 3] / 255
            thin = np.clip((al - 0.05) / 0.95, 0, 1)  # the faint grey of the empty page goes, shadows stay
            a[..., 3] = np.where(al > 0.985, al, thin * edge) * 255
        Image.fromarray(a.clip(0, 255).astype("uint8")).save(f"{PUB}/fit-{f}.webp", quality=84, method=6)
    data["fit"] = json.load(open(f"{W}/fit.json"))
json.dump(data, open(DATA, "w"), separators=(",", ":"))
print({f[:9]: 0 for f in []} or f"{sum(os.path.getsize(f'{PUB}/{f}') for f in os.listdir(PUB)) // 1024} KB in public/room")

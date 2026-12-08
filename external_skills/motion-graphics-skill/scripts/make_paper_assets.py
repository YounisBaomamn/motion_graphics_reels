"""Generate archive-style paper assets in Bisho's palette (white paper, greys, black/red accents)."""
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

OUT = sys.argv[1]          # media folder
ART = sys.argv[2]          # artboard images folder
rng = np.random.default_rng(7)
random.seed(7)


def lowfreq(w, h, cells, amp):
    small = rng.normal(0, 1, (max(2, h // cells), max(2, w // cells)))
    im = Image.fromarray(((small - small.min()) / (np.ptp(small) + 1e-9) * 255).astype(np.uint8))
    im = im.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(cells / 3))
    a = np.asarray(im).astype(np.float32) / 255.0
    return (a - 0.5) * 2 * amp


def fibers(draw, w, h, n, col_lo, col_hi, alpha):
    for _ in range(n):
        x, y = random.uniform(0, w), random.uniform(0, h)
        L = random.uniform(6, 26); ang = random.uniform(0, math.pi)
        pts = []
        for k in range(5):
            t = k / 4
            pts.append((x + math.cos(ang) * L * t + random.uniform(-1.5, 1.5), y + math.sin(ang) * L * t + random.uniform(-1.5, 1.5)))
        c = random.randint(col_lo, col_hi)
        draw.line(pts, fill=(c, c, c, alpha), width=1)


def paper(w, h, base, mott=4.0, grain=3.0, nfib=None, fib=(205, 235), fib_a=70, vignette=0.0):
    arr = np.ones((h, w, 3), np.float32) * np.array(base, np.float32)
    m = lowfreq(w, h, 90, mott) + lowfreq(w, h, 22, mott * 0.5)
    arr += m[..., None]
    arr += rng.normal(0, grain, (h, w, 1))
    if vignette:
        yy, xx = np.mgrid[0:h, 0:w]
        d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
        arr -= (np.clip(d - 0.55, 0, 1) ** 1.6 * vignette)[..., None]
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    fibers(d, w, h, nfib if nfib is not None else w * h // 2500, fib[0], fib[1], fib_a)
    return Image.alpha_composite(im, ov)


def torn_mask(w, h, margin, amp=4, step=3, torn_sides="tblr"):
    def edge(p0, p1, torn):
        (x0, y0), (x1, y1) = p0, p1
        L = math.hypot(x1 - x0, y1 - y0); n = max(2, int(L / step))
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        pts = []
        for i in range(n):
            t = i / n
            if torn:
                o = random.uniform(-amp, amp) * (0.35 + 0.65 * abs(math.sin(i * 0.37 + random.random())))
                if random.random() < 0.06: o -= random.uniform(2, amp * 1.6)   # occasional deeper bite
            else:
                o = random.uniform(-0.6, 0.6)
            pts.append((x0 + (x1 - x0) * t + nx * o, y0 + (y1 - y0) * t + ny * o))
        return pts
    m = margin
    c = [(m, m), (m + w, m), (m + w, m + h), (m, m + h)]
    pts = edge(c[0], c[1], "t" in torn_sides) + edge(c[1], c[2], "r" in torn_sides) + \
          edge(c[2], c[3], "b" in torn_sides) + edge(c[3], c[0], "l" in torn_sides)
    mask = Image.new("L", (w + 2 * m, h + 2 * m), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    return mask, pts


def torn_sheet(name, w, h, base, torn_sides="tb", edge_col=(170, 170, 168), mott=5, grain=4, fib_a=80):
    m = 16
    pap = paper(w + 2 * m, h + 2 * m, base, mott=mott, grain=grain, fib_a=fib_a)
    mask, pts = torn_mask(w, h, m, torn_sides=torn_sides)
    pap.putalpha(mask)
    fr = Image.new("RGBA", pap.size, (0, 0, 0, 0)); df = ImageDraw.Draw(fr)
    df.line(pts + [pts[0]], fill=(255, 255, 255, 235), width=3)
    df.line(pts + [pts[0]], fill=edge_col + (90,), width=1)
    fr = fr.filter(ImageFilter.GaussianBlur(0.5))
    pap = Image.alpha_composite(pap, fr)
    pap.save(f"{OUT}/{name}.png")
    return pap


def folder(name, w, h, col=(206, 206, 203), tab_col=(188, 188, 185)):
    m = 16
    tab_w, tab_h = int(w * 0.22), 46
    im = Image.new("RGBA", (w + 2 * m, h + tab_h + 2 * m), (0, 0, 0, 0))
    body = paper(w, h, col, mott=5, grain=3.5, fib=(170, 200), fib_a=60)
    tab = paper(tab_w, tab_h + 12, tab_col, mott=4, grain=3.5, fib_a=40)
    tm = Image.new("L", tab.size, 0)
    ImageDraw.Draw(tm).rounded_rectangle([0, 0, tab_w - 1, tab_h + 30], radius=14, fill=255)
    tab.putalpha(tm)
    im.alpha_composite(tab, (m + 40, m))
    bm = Image.new("L", (w, h), 0); ImageDraw.Draw(bm).rounded_rectangle([0, 0, w - 1, h - 1], radius=8, fill=255)
    body.putalpha(bm)
    im.alpha_composite(body, (m, m + tab_h))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([m, m + tab_h, m + w - 1, m + tab_h + h - 1], radius=8, outline=(150, 150, 148, 160), width=2)
    im.save(f"{OUT}/{name}.png")


def paperclip(name, scale=1.0):
    W, H = int(70 * scale), int(210 * scale)
    big = Image.new("RGBA", (W * 4, H * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    s = 4 * scale; lw = int(6 * s)
    def rr(box, r): d.rounded_rectangle([v * s for v in box], radius=r * s, outline=(120, 120, 122, 255), width=lw)
    rr((6, 6, 64, 200), 29)
    rr((18, 40, 52, 170), 17)
    d.rectangle([18 * s, 130 * s, 40 * s, 178 * s], fill=(0, 0, 0, 0))  # open end
    hi = Image.new("RGBA", big.size, (0, 0, 0, 0)); dh = ImageDraw.Draw(hi)
    dh.rounded_rectangle([8 * s, 8 * s, 62 * s, 198 * s], radius=27 * s, outline=(235, 235, 238, 200), width=int(2 * s))
    big = Image.alpha_composite(big, hi)
    big.resize((W, H), Image.LANCZOS).save(f"{OUT}/{name}.png")


def photo_sleeve(name, src, disp_w):
    ph = Image.open(src).convert("RGB")
    s = disp_w / ph.width
    ph = ph.resize((disp_w, int(ph.height * s)), Image.LANCZOS)
    b = 12
    framed = Image.new("RGB", (ph.width + 2 * b, ph.height + 2 * b), (247, 246, 242))
    framed.paste(ph, (b, b))
    ml, mo = 64, 26
    W, H = framed.width + ml + mo, framed.height + 2 * mo
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im.alpha_composite(framed.convert("RGBA"), (ml, mo))
    sl = Image.new("RGBA", (W, H), (255, 255, 255, 0)); d = ImageDraw.Draw(sl)
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=10, fill=(250, 250, 252, 46), outline=(255, 255, 255, 170), width=3)
    d.rounded_rectangle([3, 3, W - 4, H - 4], radius=9, outline=(160, 160, 165, 70), width=1)
    for k in range(3):
        cy = int(H * (0.2 + 0.3 * k)); r = 13
        d.ellipse([ml / 2 - r, cy - r, ml / 2 + r, cy + r], fill=(235, 235, 235, 40), outline=(150, 150, 155, 140), width=2)
    # diagonal sheen
    sh = Image.new("L", (W, H), 0); ds = ImageDraw.Draw(sh)
    ds.polygon([(W * 0.55, 0), (W * 0.75, 0), (W * 0.35, H), (W * 0.15, H)], fill=34)
    sh = sh.filter(ImageFilter.GaussianBlur(30))
    sheen = Image.new("RGBA", (W, H), (255, 255, 255, 0)); sheen.putalpha(sh)
    im = Image.alpha_composite(im, sl); im = Image.alpha_composite(im, sheen)
    im.save(f"{OUT}/{name}.png")
    return im.size


def sketch(name, art, box, thresh=18, gain=4.0):
    im = Image.open(f"{ART}/{art}.jpg").convert("L").crop(box)
    a = np.asarray(im).astype(np.float32)
    bg = np.percentile(a, 80)
    ink = np.clip((bg - a - thresh) * gain, 0, 255).astype(np.uint8)
    out = Image.new("RGBA", im.size, (40, 40, 40, 0)); out.putalpha(Image.fromarray(ink))
    out.save(f"{OUT}/{name}.png")


# ---- background paper (covers the frame with room for the opening pull-back) ----
bg = paper(2700, 1520, (251, 251, 249), mott=3.0, grain=2.6, fib=(215, 238), fib_a=55, vignette=14)
marks = Image.new("RGBA", bg.size, (0, 0, 0, 0))
d = ImageDraw.Draw(marks)
d.line([(0, int(1520 * 0.2)), (2700, int(1520 * 0.2))], fill=(0, 0, 0, 26), width=2)          # hairline rule
for (x, y) in [(470, 300), (2230, 300), (470, 1230), (2230, 1230)]:                           # registration marks
    d.line([(x - 14, y), (x + 14, y)], fill=(0, 0, 0, 55), width=2); d.line([(x, y - 14), (x, y + 14)], fill=(0, 0, 0, 55), width=2)
    d.ellipse([x - 7, y - 7, x + 7, y + 7], outline=(0, 0, 0, 55), width=2)
for _ in range(16):                                                                          # ink specks
    x, y = random.uniform(380, 2320), random.uniform(230, 1300); r = random.uniform(0.8, 2.2)
    col = (216, 46, 44, random.randint(70, 140)) if random.random() < 0.45 else (20, 20, 20, random.randint(50, 110))
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
marks = marks.filter(ImageFilter.GaussianBlur(0.6))
bg = Image.alpha_composite(bg, marks)
bg.convert("RGB").save(f"{OUT}/paper_bg.png")

# ---- documents ----
torn_sheet("clip_1", 1020, 700, (243, 242, 238), "tblr")
torn_sheet("clip_2", 720, 540, (243, 242, 238), "tblr")
torn_sheet("clip_3", 1000, 700, (243, 242, 238), "tblr")
torn_sheet("clip_4", 1120, 760, (243, 242, 238), "tblr")
torn_sheet("card_leila", 560, 600, (247, 246, 242), "b")
torn_sheet("back_sheet", 980, 690, (232, 231, 227), "tr", mott=7)
folder("folder_a", 1160, 760)
folder("folder_b", 1180, 780, col=(198, 198, 195), tab_col=(180, 180, 177))
paperclip("paperclip")
swing = paper(1400, 1600, (252, 252, 250), mott=3, grain=2.5, fib_a=50)
crease = Image.new("RGBA", swing.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(crease)
for k in range(26):                                                                         # soft fold crease
    ds.line([(560 + k, 0), (560 + k, 1600)], fill=(0, 0, 0, max(0, 18 - abs(k - 6) * 2)))
swing = Image.alpha_composite(swing, crease)
swing.convert("RGB").save(f"{OUT}/swing_sheet.png")
gs = paper(1400, 1600, (226, 226, 224), mott=4, grain=3, fib_a=40)
gs.convert("RGB").save(f"{OUT}/swing_sheet_grey.png")

sizes = {}
sizes["sleeve_p2"] = photo_sleeve("sleeve_p2", f"{OUT}/portrait_2.png", 300)
sizes["sleeve_p3"] = photo_sleeve("sleeve_p3", f"{OUT}/portrait_3.png", 430)
sizes["sleeve_p4"] = photo_sleeve("sleeve_p4", f"{OUT}/portrait_4.png", 400)
sizes["sleeve_cam"] = photo_sleeve("sleeve_cam", f"{OUT}/camera.png", 300)
# «ليلى» 1927 press clipping supplied by the user (B&W, cropped to its content)
ImageOps.grayscale(Image.open(f"{ART}/5.webp").convert("RGB").crop((80, 16, 873, 1363))).convert("RGB").save(f"{OUT}/leila_poster.png")
sizes["sleeve_leila"] = photo_sleeve("sleeve_leila", f"{OUT}/leila_poster.png", 330)

# ---- faded sketches from the user's artboards (no logos / hashtags / tags) ----
sketch("sketch_cameras_L", 1, (0, 330, 330, 1080))
sketch("sketch_camera_R", 1, (1590, 0, 1920, 260))
sketch("sketch_reels_L", 2, (20, 180, 330, 1080))
sketch("sketch_projector", 3, (0, 600, 330, 1080))
sketch("sketch_mosque", 4, (0, 175, 320, 560))
sketch("sketch_handwriting", 4, (1655, 220, 1920, 560))
print(sizes)

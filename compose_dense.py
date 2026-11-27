#!/usr/bin/env python3
"""Dense front-page composer for the make.fun daily news-image series.

Built from a study of the 20261117/18/19 winners (2026-11-21): every
top image is a newspaper front page carrying 33-52 stories, not a
5-panel poster. Layout: giant date masthead + coverage strap ->
region bar with counts -> day-in-numbers strip -> 12 illustrated
cards (number, REGION-TOPIC tag, headline, summary with figures,
named source) -> numbered one-line briefs -> red DATE CHECK box ->
footer. All text rendered here; card art is flat code-drawn motifs,
one palette.

Usage: python3 compose_dense.py spec.json entry.png
Deterministic: same spec -> same bytes. Also writes <name>_q.png
(256-colour quantized) for the 1 MiB cap.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W = 1024
PAPER = (246, 241, 231)
INK = (24, 28, 34)
GREY = (84, 90, 99)
NAVY = (18, 32, 52)
GOLD = (201, 162, 39)
RED = (179, 57, 46)
WHITE = (255, 255, 255)

REGION_COLORS = {
    "ASIA": (196, 84, 52), "EUROPE": (52, 96, 164), "AMERICAS": (46, 139, 87),
    "AFRICA": (214, 158, 44), "MIDEAST": (142, 68, 173), "OCEANIA": (32, 148, 170),
    "WORLD": (96, 96, 96),
}

F_BLACK = "/usr/share/fonts/truetype/noto/NotoSans-Black.ttf"
F_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def fit(draw, text, path, size, max_w, min_size=10):
    s = size
    while s > min_size:
        f = font(path, s)
        if draw.textlength(text, font=f) <= max_w:
            return f
        s -= 1
    return font(path, min_size)


def wrap(draw, text, f, max_w, max_lines):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if draw.textlength(t, font=f) <= max_w:
            cur = t
        else:
            lines.append(cur)
            cur = w_
            if len(lines) == max_lines:
                return lines
    if cur and len(lines) < max_lines:
        lines.append(cur)
    return lines


def motif(d, box, kind, color):
    """Tiny flat motifs drawn in code, one per card header strip."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=color)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    r = 13
    if kind == "sun":
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 214, 90))
    elif kind == "wave":
        for i in range(3):
            yy = y0 + 14 + i * 13
            d.arc([x0 + 18, yy - 8, x1 - 18, yy + 10], 0, 180, fill=WHITE, width=3)
    elif kind == "chart":
        pts = [(x0 + 20, y1 - 12), (x0 + 55, y0 + 26), (x0 + 90, y1 - 22),
               (x0 + 125, y0 + 14), (x0 + 160, y1 - 30), (x1 - 20, y0 + 18)]
        d.line(pts, fill=(255, 214, 90), width=4)
    elif kind == "columns":
        step = max(14, (x1 - x0 - 20) // 4)
        for i in range(4):
            xx = x0 + 10 + i * step
            d.rectangle([xx, y0 + 16, xx + step - 6, y1 - 10], fill=WHITE)
        d.rectangle([x0 + 6, y0 + 8, x1 - 6, y0 + 14], fill=WHITE)
    elif kind == "peak":
        d.polygon([(x0 + 30, y1 - 8), (cx - 10, y0 + 10), (cx + 26, y1 - 8)],
                  fill=WHITE)
        d.polygon([(cx + 6, y1 - 8), (cx + 44, y0 + 16), (x1 - 26, y1 - 8)],
                  fill=(220, 220, 220))
    else:  # star
        d.polygon([(cx, cy - 16), (cx + 5, cy - 5), (cx + 16, cy - 4),
                   (cx + 7, cy + 3), (cx + 10, cy + 14), (cx, cy + 7),
                   (cx - 10, cy + 14), (cx - 7, cy + 3), (cx - 16, cy - 4),
                   (cx - 5, cy - 5)], fill=(255, 214, 90))


def main() -> None:
    spec_path, out_path = sys.argv[1], sys.argv[2]
    spec = json.load(open(spec_path))
    cards = spec["cards"]
    briefs = spec["briefs"]
    assert len(cards) == 12, "layout holds exactly 12 cards"

    canvas = Image.new("RGB", (W, W), PAPER)
    d = ImageDraw.Draw(canvas)

    # ---------- masthead ----------
    d.rectangle([0, 0, W, 30], fill=NAVY)
    t = spec.get("masthead", "THE WORLD IN ONE IMAGE")
    f = fit(d, t, F_BOLD, 19, 700)
    d.text((14, 5), t, font=f, fill=WHITE)
    f = fit(d, spec.get("edition", ""), F_REG, 15, 300)
    d.text((W - 14 - d.textlength(spec.get("edition", ""), font=f), 7),
           spec.get("edition", ""), font=f, fill=GOLD)
    f = fit(d, spec["date_big"], F_BLACK, 62, 996)
    d.text((14, 36), spec["date_big"], font=f, fill=INK)
    total = len(cards) + len(briefs)
    strap = spec["strap"].replace("{total}", str(total))
    f = fit(d, strap, F_BOLD, 21, 996)
    d.text((14, 104), strap, font=f, fill=RED)
    d.line([0, 132, W, 132], fill=INK, width=3)

    # ---------- region bar ----------
    counts = {}
    for c in cards:
        counts[c["region"]] = counts.get(c["region"], 0) + 1
    for b in briefs:
        counts[b["region"]] = counts.get(b["region"], 0) + 1
    x = 14
    y = 140
    for region, n in counts.items():
        label = f"{region} {n}"
        f = font(F_BOLD, 14)
        w_ = int(d.textlength(label, font=f)) + 16
        d.rectangle([x, y, x + w_, y + 22], fill=REGION_COLORS.get(region, GREY))
        d.text((x + 8, y + 3), label, font=f, fill=WHITE)
        x += w_ + 6
    nums = "  ·  ".join(spec["numbers"])
    f = fit(d, nums, F_BOLD, 16, 996)
    d.text((14, 170), nums, font=f, fill=NAVY)

    # ---------- cards: 4 cols x 3 rows ----------
    CW, CH, GX, GY, X0, Y0 = 244, 160, 8, 6, 14, 196
    for i, c in enumerate(cards):
        x = X0 + (i % 4) * (CW + GX)
        y = Y0 + (i // 4) * (CH + GY)
        d.rectangle([x, y, x + CW, y + CH], outline=INK, width=1)
        d.rectangle([x + 1, y + 1, x + CW - 1, y + 45],
                    fill=REGION_COLORS.get(c["region"], GREY))
        motif(d, [x + CW - 92, y + 1, x + CW - 1, y + 45],
              c.get("motif", "star"), REGION_COLORS.get(c["region"], GREY))
        d.ellipse([x + 6, y + 6, x + 34, y + 34], fill=NAVY)
        nf = font(F_BLACK, 17)
        num = str(i + 1)
        d.text((x + 20 - d.textlength(num, font=nf) / 2, y + 9), num,
               font=nf, fill=WHITE)
        tag = f"{c['region']} · {c['topic']}"
        f = fit(d, tag, F_BOLD, 12, CW - 46 - 96)
        d.text((x + 42, y + 12), tag, font=f, fill=WHITE)
        f = font(F_BOLD, 16)
        for j, line in enumerate(wrap(d, c["headline"], f, CW - 12, 2)):
            d.text((x + 6, y + 50 + j * 20), line, font=f, fill=INK)
        f = font(F_REG, 13)
        for j, line in enumerate(wrap(d, c["summary"], f, CW - 12, 3)):
            d.text((x + 6, y + 90 + j * 15), line, font=f, fill=GREY)
        src = c["source"] + ("  ·  CLAIM" if c.get("claim") else "  ·  CONFIRMED")
        f = fit(d, src, F_BOLD, 11, CW - 12)
        d.text((x + 6, y + CH - 16), src, font=f,
               fill=RED if c.get("claim") else NAVY)

    # ---------- briefs ----------
    by = Y0 + 3 * CH + 2 * GY + 6
    title = spec["briefs_title"].replace("{total}", str(total))
    f = fit(d, title, F_BLACK, 20, 996)
    d.text((14, by), title, font=f, fill=INK)
    d.line([0, by + 26, W, by + 26], fill=INK, width=2)
    f = font(F_REG, 13)
    col_w = 492
    per_col = (len(briefs) + 1) // 2
    for i, b in enumerate(briefs):
        col, row = divmod(i, per_col)
        x = 14 + col * (col_w + 16)
        y = by + 32 + row * 15
        n = len(cards) + i + 1
        label = f"{n}. {b['text']}"
        f2 = fit(d, label, F_REG, 13, col_w, min_size=10)
        d.text((x, y), label, font=f2, fill=INK)

    # ---------- date check + footer ----------
    fy = by + 32 + per_col * 15 + 6
    d.rectangle([12, fy, W - 12, fy + 52], outline=RED, width=2)
    f = font(F_BOLD, 13)
    d.text((20, fy + 5), "DATE CHECK — " + spec["date_check_title"],
           font=f, fill=RED)
    f = font(F_REG, 12)
    for j, line in enumerate(wrap(d, spec["date_check"], f, W - 40, 2)):
        d.text((20, fy + 24 + j * 14), line, font=f, fill=INK)
    f = fit(d, spec["footer"], F_REG, 12, 996)
    d.text((14, fy + 58), spec["footer"], font=f, fill=GREY)

    canvas.save(out_path)
    print("saved", out_path, os.path.getsize(out_path), "bytes")
    q = canvas.quantize(colors=256, method=Image.MEDIANCUT)
    qpath = out_path.replace(".png", "_q.png")
    q.save(qpath)
    print("quantized", qpath, os.path.getsize(qpath), "bytes")


if __name__ == "__main__":
    main()

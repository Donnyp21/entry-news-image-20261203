#!/usr/bin/env python3
"""Generate entry.png: a newspaper front page summing up 3 December 2026's
world news in one 1024x1024 image.

Stories (all reported on Thursday 3 December 2026, verified against BBC /
NYT / FT / Reuters coverage that day):
  1. Tributes pour in for Warren Buffett, 96, of Berkshire Hathaway,
     who died on Tuesday 1 December (Obama and Clinton lead the tributes).
  2. The Pentagon confirms China has tested a space weapon; Trump urges
     Congress to pass a $1.5 trillion defence budget, citing China's
     military build-up.
  3. At least 224 people die as a migrant boat carrying about 300
     capsizes off Mauritania; hundreds feared dead.
Also: US Senate passes the Epstein files bill (heads to Trump's desk);
the yen breaks 160 per dollar.

Drawn procedurally with Pillow so every label is crisp and correctly
spelled (no AI-image garbled text). Run: python3 generate.py
"""
import math
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (248, 244, 235)
INK = (26, 26, 26)
GREY = (74, 74, 74)
RED = (155, 27, 27)
GOLD = (176, 132, 52)
NAVY = (22, 35, 63)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def letterspaced(draw, text, x, y, fnt, fill, spacing=3):
    cx = x
    for ch in text:
        draw.text((cx, y), ch, font=fnt, fill=fill)
        cx += draw.textlength(ch, font=fnt) + spacing
    return cx


# ---------------------------------------------------------------- art panels
# Each art function draws on its own s×s image so nothing can spill into
# neighbouring bands, then the panel is pasted onto the page.
def art_buffett(d, x0, y0, s):
    """Flat portrait of an elderly man with white hair and glasses,
    over a navy panel with a rising gold chart."""
    d.rectangle([x0, y0, x0 + s, y0 + s], fill=NAVY)
    # small gold bars, bottom-left corner only (clear of the portrait)
    for i, bh in enumerate((18, 30, 44)):
        bx = x0 + 12 + i * 16
        d.rectangle([bx, y0 + s - 12 - bh, bx + 10, y0 + s - 12], fill=GOLD)
    # short rising line, top-right corner only
    d.line([(x0 + 128, y0 + 34), (x0 + 150, y0 + 20), (x0 + 172, y0 + 8)],
           fill=GOLD, width=4)
    d.ellipse([x0 + 168, y0 + 4, x0 + 176, y0 + 12], fill=GOLD)
    cx, cy = x0 + s // 2, y0 + 92
    # shoulders / suit
    d.polygon([(x0 + 28, y0 + s), (x0 + 58, y0 + 138),
               (x0 + s - 58, y0 + 138), (x0 + s - 28, y0 + s)],
              fill=(16, 24, 44))
    # shirt + tie
    d.polygon([(cx - 16, y0 + 138), (cx + 16, y0 + 138), (cx, y0 + 168)],
              fill=(245, 245, 240))
    d.polygon([(cx - 6, y0 + 146), (cx + 6, y0 + 146), (cx + 4, y0 + 186),
               (cx - 4, y0 + 186)], fill=RED)
    # head
    d.ellipse([cx - 34, cy - 36, cx + 34, cy + 36], fill=(232, 185, 138))
    # white hair
    d.pieslice([cx - 36, cy - 42, cx + 36, cy + 4], 180, 360, fill=(240, 240, 235))
    d.ellipse([cx - 36, cy - 40, cx + 36, cy - 8], fill=(240, 240, 235))
    # glasses
    for gx in (cx - 22, cx + 6):
        d.rounded_rectangle([gx, cy - 6, gx + 16, cy + 10], radius=4,
                            outline=(20, 20, 20), width=3)
    d.line([(cx - 6, cy + 2), (cx + 6, cy + 2)], fill=(20, 20, 20), width=3)
    # smile
    d.arc([cx - 12, cy + 14, cx + 12, cy + 28], 20, 160,
          fill=(120, 70, 40), width=3)


def art_space(d, x0, y0, s):
    """Satellite above the Earth, dashed orbit, star field."""
    d.rectangle([x0, y0, x0 + s, y0 + s], fill=(8, 14, 34))
    import random
    rng = random.Random(7)
    for _ in range(46):
        px, py = x0 + rng.randint(4, s - 4), y0 + rng.randint(4, s - 30)
        r = rng.choice([1, 1, 2])
        d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 255, 255))
    # orbit ellipse (dashed)
    for a in range(0, 360, 12):
        a1, a2 = math.radians(a), math.radians(a + 6)
        ex, ey = x0 + s // 2, y0 + s // 2 + 18
        d.line([(ex + 82 * math.cos(a1), ey + 30 * math.sin(a1)),
                (ex + 82 * math.cos(a2), ey + 30 * math.sin(a2))],
               fill=(150, 180, 220), width=2)
    # Earth arc at the bottom (clipped to the panel by the caller)
    d.ellipse([x0 - 40, y0 + s - 44, x0 + s + 40, y0 + s + 130],
              fill=(38, 92, 168))
    d.ellipse([x0 + 18, y0 + s - 34, x0 + 96, y0 + s + 6], fill=(64, 140, 90))
    d.ellipse([x0 + 108, y0 + s - 26, x0 + 150, y0 + s + 2], fill=(64, 140, 90))
    # satellite
    sx, sy = x0 + 96, y0 + 52
    d.polygon([(sx - 26, sy - 8), (sx - 52, sy - 18), (sx - 52, sy + 2),
               (sx - 26, sy + 10)], fill=(90, 120, 180))   # left panel
    d.polygon([(sx + 26, sy - 8), (sx + 52, sy - 18), (sx + 52, sy + 2),
               (sx + 26, sy + 10)], fill=(90, 120, 180))   # right panel
    d.rectangle([sx - 22, sy - 12, sx + 22, sy + 12], fill=(200, 205, 215))
    d.rectangle([sx - 22, sy - 12, sx + 22, sy - 2], fill=(150, 160, 175))
    d.ellipse([sx - 5, sy - 3, sx + 5, sy + 7], fill=GOLD)
    d.line([(sx, sy - 12), (sx, sy - 30)], fill=(200, 205, 215), width=3)
    d.ellipse([sx - 4, sy - 34, sx + 4, sy - 26], fill=RED)


def art_sea(d, x0, y0, s):
    """Stormy sea at dusk, a small boat and an orange life ring."""
    d.rectangle([x0, y0, x0 + s, y0 + s], fill=(14, 52, 66))
    d.ellipse([x0 + s - 52, y0 + 14, x0 + s - 16, y0 + 50], fill=(232, 190, 120))
    # waves
    for wy, ww in ((y0 + 118, 3), (y0 + 142, 4), (y0 + 168, 4)):
        for k in range(4):
            d.arc([x0 - 20 + k * 52, wy, x0 + 32 + k * 52, wy + 26],
                  180, 360, fill=(210, 225, 230), width=ww)
    # boat, tilted
    bx, by = x0 + 58, y0 + 96
    d.line([(bx + 8, by), (bx + 8, by - 46)], fill=(90, 60, 40), width=4)
    d.polygon([(bx + 12, by - 44), (bx + 12, by - 6), (bx + 44, by - 6)],
              fill=(245, 240, 225))
    d.polygon([(bx - 34, by + 2), (bx + 62, by + 2), (bx + 50, by + 22),
               (bx - 22, by + 22)], fill=(120, 62, 34))
    # life ring
    rx, ry, rr = x0 + 132, y0 + 138, 30
    d.ellipse([rx - rr, ry - rr, rx + rr, ry + rr], fill=(235, 110, 30))
    d.ellipse([rx - 15, ry - 15, rx + 15, ry + 15], fill=(14, 52, 66))
    for ang in (45, 135, 225, 315):
        a = math.radians(ang)
        x1, y1 = rx + 15 * math.cos(a), ry + 15 * math.sin(a)
        x2, y2 = rx + 30 * math.cos(a), ry + 30 * math.sin(a)
        d.line([(x1, y1), (x2, y2)], fill=(245, 245, 240), width=9)


# ------------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # outer double border
    d.rectangle([14, 14, W - 15, H - 15], outline=INK, width=3)
    d.rectangle([22, 22, W - 23, H - 23], outline=INK, width=1)

    # masthead
    f_kick = font(SANS_B, 21)
    kick = "THE WORLD IN ONE PICTURE"
    kw = sum(d.textlength(c, font=f_kick) + 3 for c in kick)
    letterspaced(d, kick, (W - kw) // 2, 40, f_kick, RED, spacing=3)
    f_title = font(SERIF_B, 88)
    title = "3 DECEMBER 2026"
    tw = d.textlength(title, font=f_title)
    d.text(((W - tw) / 2, 66), title, font=f_title, fill=INK)
    f_sub = font(SANS, 21)
    sub = "THURSDAY  •  THE DAY'S WORLD NEWS IN A SINGLE IMAGE"
    sw = d.textlength(sub, font=f_sub)
    d.text(((W - sw) / 2, 168), sub, font=f_sub, fill=GREY)
    d.line([(44, 202), (W - 44, 202)], fill=INK, width=3)
    d.line([(44, 208), (W - 44, 208)], fill=INK, width=1)

    stories = [
        ("FINANCE  •  OBITUARY",
         "The world mourns Buffett, 96",
         "Tributes pour in for Berkshire Hathaway's Warren Buffett, "
         "who died on Tuesday. Obama and Clinton lead praise for the "
         "investor who turned a textile mill into an empire.",
         art_buffett),
        ("SPACE  •  DEFENCE",
         "China tested a space weapon, Pentagon confirms",
         "Washington warns Beijing is building arms that threaten US "
         "security — as Trump urges a $1.5 trillion defence budget.",
         art_space),
        ("MIGRATION  •  TRAGEDY AT SEA",
         "Hundreds feared dead as migrant boat capsizes",
         "At least 224 people die after a boat carrying about 300 "
         "sinks off Mauritania — one of the deadliest crossings "
         "of the year.",
         art_sea),
    ]

    y = 224
    band_h = 200
    art_s = 184
    for i, (tag, head, body, art) in enumerate(stories):
        # render the art on its own canvas so it is clipped to its panel
        panel = Image.new("RGB", (art_s, art_s), PAPER)
        pd = ImageDraw.Draw(panel)
        art(pd, 0, 0, art_s)
        img.paste(panel, (44, y + 8))
        tx = 44 + art_s + 26
        tw_text = W - 44 - tx
        f_tag = font(SANS_B, 19)
        d.text((tx, y + 8), tag, font=f_tag, fill=RED)
        f_head = font(SERIF_B, 37)
        hlines = wrap(d, head, f_head, tw_text)
        yy = draw_lines(d, hlines, tx, y + 36, f_head, INK, 44)
        f_body = font(SANS, 21)
        blines = wrap(d, body, f_body, tw_text)
        draw_lines(d, blines, tx, yy + 6, f_body, GREY, 28)
        y += band_h
        if i < 2:
            d.line([(44, y - 6), (W - 44, y - 6)], fill=(190, 182, 168), width=1)

    # footer: also today
    fy = y + 2
    d.line([(44, fy), (W - 44, fy)], fill=INK, width=3)
    f_ftag = font(SANS_B, 19)
    d.text((44, fy + 12), "ALSO ON 3 DECEMBER", font=f_ftag, fill=RED)
    f_item = font(SANS_B, 20)
    f_item2 = font(SANS, 20)
    col_w = (W - 88 - 30) // 2
    items = [
        ("EPSTEIN FILES BILL — ",
         "US Senate passes the bill to release the Epstein files; "
         "it heads to Trump's desk."),
        ("YEN BREAKS 160 — ",
         "Japan's currency hits its weakest since July as officials "
         "warn of action."),
    ]
    for ci, (bold, rest) in enumerate(items):
        cx = 44 + ci * (col_w + 30)
        yy = fy + 42
        words = rest.split()
        bold_w = d.textlength(bold, font=f_item)
        # first line: bold prefix + as many plain words as fit beside it
        first, acc_w = [], bold_w
        for w in words:
            ww = d.textlength((" " if first else "") + w, font=f_item2)
            if acc_w + ww <= col_w:
                first.append(w)
                acc_w += ww
            else:
                break
        plain_first = " ".join(first)
        d.text((cx, yy), bold, font=f_item, fill=INK)
        d.text((cx + bold_w, yy), plain_first, font=f_item2, fill=INK)
        yy += 27
        rem = " ".join(words[len(first):])
        rlines = wrap(d, rem, f_item2, col_w)
        draw_lines(d, rlines, cx, yy, f_item2, INK, 27)
    f_src = font(SANS, 16)
    src = "As reported on 3 December 2026  •  Sources: BBC, The New York Times, Financial Times, Reuters"
    sw = d.textlength(src, font=f_src)
    d.text(((W - sw) / 2, H - 58), src, font=f_src, fill=GREY)

    img.save("entry.png", optimize=True)
    import os
    print("entry.png:", os.path.getsize("entry.png"), "bytes,", img.size)


if __name__ == "__main__":
    main()

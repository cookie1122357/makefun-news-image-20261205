#!/usr/bin/env python3
"""Draw the 1024x1024 newspaper-style infographic for 5 December 2026.

Layout (all px, canvas 1024x1024, margin 32, content width 960):
  masthead  y 44-130, date row 142-180, hero 204-444,
  grid rows 456-700 and 712-956, footer 970-1000.
Each grid cell: kicker + big number on one row, 2-line title,
up to 3 lines of body. Colours: navy is the only structural colour;
one red and one blue accent appear only as small bars.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 32
CONTENT_W = W - 2 * MARGIN  # 960

PAPER = (247, 243, 234)
INK = (26, 42, 74)          # navy: titles, numbers, rules
BODY = (51, 48, 43)
MUTED = (110, 104, 92)
CARD = (255, 253, 248)
LINE = (216, 210, 196)
RED = (163, 35, 43)         # conflict accent
BLUE = (43, 90, 138)        # civic accent
WHITE = (255, 255, 255)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap measured with textlength; never truncates."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def autofit(draw, text, path, start, max_w, minimum=20):
    """Largest size at or below start whose text fits max_w."""
    size = start
    while size > minimum and draw.textlength(text, font=font(path, size)) > max_w:
        size -= 1
    return font(path, size)


def draw_wrapped(draw, lines, fnt, x, y, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead -------------------------------------------------
    d.line([(MARGIN, 28), (W - MARGIN, 28)], fill=INK, width=2)
    mast = autofit(d, "THE WORLD IN ONE DAY", SERIF_B, 80, 940)
    mw = d.textlength("THE WORLD IN ONE DAY", font=mast)
    d.text(((W - mw) / 2, 44), "THE WORLD IN ONE DAY", font=mast, fill=INK)

    date_f = font(SERIF_B, 38)
    date = "SATURDAY, 5 DECEMBER 2026"
    dw = d.textlength(date, font=date_f)
    d.text(((W - dw) / 2, 142), date, font=date_f, fill=INK)
    d.line([(MARGIN, 192), (W - MARGIN, 192)], fill=INK, width=2)

    # ---- hero: Fort Hood firing squad ------------------------------
    hy0, hy1 = 204, 444
    d.rectangle([MARGIN, hy0, W - MARGIN, hy1], fill=INK)
    hx = MARGIN + 24
    # kicker
    d.rectangle([hx, hy0 + 22, hx + 10, hy0 + 46], fill=RED)
    kick_f = font(SANS_B, 22)
    d.text((hx + 20, hy0 + 20), "FORT HOOD, TEXAS  ·  1 PM CST", font=kick_f, fill=(255, 214, 200))
    # headline, two lines, autofit to the left column (<=600px wide)
    hl_f = autofit(d, "FIRING SQUAD", SERIF_B, 68, 600)
    d.text((hx, hy0 + 40), "FIRING SQUAD", font=hl_f, fill=WHITE)
    d.text((hx, hy0 + 104), "AT FORT HOOD", font=hl_f, fill=WHITE)
    # sub, two lines
    sub_f = font(SANS, 24)
    sub = wrap(d, "Army to execute Nidal Hasan, 56 — first military execution in 65 years.", sub_f, 620)
    assert len(sub) <= 2, f"hero sub overflow: {sub}"
    draw_wrapped(d, sub, sub_f, hx, hy0 + 180, (226, 232, 240), 26)
    # right-hand number column
    num_x = W - MARGIN - 24 - 250
    d.line([(num_x - 28, hy0 + 24), (num_x - 28, hy1 - 24)], fill=(90, 106, 140), width=2)
    big_f = font(SERIF_B, 96)
    d.text((num_x, hy0 + 26), "65", font=big_f, fill=WHITE)
    yrs_f = font(SANS_B, 30)
    d.text((num_x + 6, hy0 + 130), "YEARS", font=yrs_f, fill=(255, 214, 200))
    small_f = font(SANS, 21)
    d.text((num_x + 6, hy1 - 60), "FIRST SINCE 1961", font=small_f, fill=(226, 232, 240))
    d.text((num_x + 6, hy1 - 34), "13 KILLED IN 2009", font=small_f, fill=(226, 232, 240))

    # ---- grid ------------------------------------------------------
    cells = [
        ("RUSSIA", "600,000+", RED,
         "MI6: Russian troops killed in Ukraine pass 600,000",
         "MI6 chief Metreweli told the Doha Forum: "
         "1.6M total Russian casualties, 50,000 a month; Moscow gained "
         "just 0.3% of Ukraine in 2026."),
        ("CHINA", "26 DEAD", BLUE,
         "Tunnel fire kills 26 in Fujian",
         "A truck tyre fire trapped vehicles in the Jikeng Tunnel, "
         "Ningde, late Dec 4; 22 died at the scene, 4 more in hospital. "
         "The driver was detained."),
        ("HORMUZ", "1 PILOT SAVED", RED,
         "F-16 down near Hormuz; drone boat rescues pilot",
         "The jet went down Dec 4; a Saronic Corsair drone boat picked "
         "the pilot up, in good condition. Iran claims it was shot down; "
         "the cause is under inquiry."),
        ("US JOBS", "-6,000", BLUE,
         "Jobs shock sinks Wall Street",
         "US employers cut 6,000 jobs in Nov vs 90,000 expected. "
         "S&P 500 fell 1.5%, Nasdaq 2.4%, Nvidia 7.8%."),
    ]
    col_x = [MARGIN, MARGIN + 474 + 12]
    row_y = [456, 712]
    cell_w, cell_h = 474, 244
    pad = 16
    inner_w = cell_w - 2 * pad
    kick_f2 = font(SANS_B, 34)
    title_f = font(SANS_B, 26)
    body_f = font(SANS, 19)

    for i, (kicker, number, accent, title, body) in enumerate(cells):
        x0 = col_x[i % 2]
        y0 = row_y[i // 2]
        d.rectangle([x0, y0, x0 + cell_w, y0 + cell_h], fill=CARD, outline=LINE, width=1)
        cx, cy = x0 + pad, y0 + pad
        # kicker row: colour bar + kicker left, big number right (autofit)
        d.rectangle([cx, cy + 4, cx + 8, cy + 34], fill=accent)
        d.text((cx + 18, cy), kicker, font=kick_f2, fill=INK)
        kx = cx + 18 + d.textlength(kicker, font=kick_f2)
        num_f = autofit(d, number, SERIF_B, 44, inner_w - (kx - cx) - 12, minimum=28)
        nw = d.textlength(number, font=num_f)
        d.text((x0 + cell_w - pad - nw, cy + 2), number, font=num_f, fill=INK)
        # title, up to 2 lines
        ty = cy + 48
        tlines = wrap(d, title, title_f, inner_w)
        assert len(tlines) <= 2, f"cell {i} title overflow: {tlines}"
        draw_wrapped(d, tlines, title_f, cx, ty, INK, 30)
        # body, up to 4 lines (bottom assert below is the hard bound)
        by = ty + 30 * len(tlines) + 8
        blines = wrap(d, body, body_f, inner_w)
        assert len(blines) <= 4, f"cell {i} body overflow: {blines}"
        end_y = draw_wrapped(d, blines, body_f, cx, by, BODY, 23)
        assert end_y <= y0 + cell_h - pad, f"cell {i} bottom overflow: {end_y}"

    # ---- footer ----------------------------------------------------
    d.line([(MARGIN, 970), (W - MARGIN, 970)], fill=INK, width=1)
    foot_f = font(SANS, 17)
    foot = ("Sources: Reuters · AP · The Straits Times · WSJ · CCTV / Xinhua · "
            "CENTCOM — 5 December 2026")
    fw = d.textlength(foot, font=foot_f)
    d.text(((W - fw) / 2, 980), foot, font=foot_f, fill=MUTED)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()

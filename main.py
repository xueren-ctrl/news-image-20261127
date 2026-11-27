#!/usr/bin/env python3
"""Draw one 1024x1024 newspaper page summing up Friday 27 November 2026.

Standard library only. No network, no fonts on disk, no timestamps:
the picture is drawn from a small 5x7 bitmap font defined below, and
the PNG encoder writes fixed chunks, so two runs write identical bytes.

Run it with:  python3 main.py
It writes entry.png next to this file, or to $MAKEFUN_OUTPUT_DIR/entry.png
when that variable is set (the grader sets it to /output).
"""

import os
import struct
import zlib
from pathlib import Path

W = 1024
H = 1024

PAPER = (247, 243, 232)
INK = (26, 26, 26)
RED = (185, 28, 28)
BLUE = (29, 78, 216)
GREY = (110, 110, 105)
LIGHT = (233, 228, 214)
OCEAN = (214, 230, 240)
LAND = (196, 198, 178)
GOLD = (146, 96, 20)


def _crc(chunk_type, data):
    return zlib.crc32(chunk_type + data) & 0xFFFFFFFF


def _chunk(chunk_type, data):
    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(
        ">I", _crc(chunk_type, data)
    )


def write_png(path, pixels):
    """pixels: bytearray of W*H*3 RGB bytes, row major, top to bottom."""
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n"
    blob += _chunk(b"IHDR", ihdr)
    blob += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    blob += _chunk(b"IEND", b"")
    Path(path).write_bytes(blob)


class Page:
    def __init__(self):
        self.px = bytearray(PAPER * (W * H))

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(W, x + w)
        y1 = min(H, y + h)
        for yy in range(y0, y1):
            base = (yy * W + x0) * 3
            row = bytes(color) * (x1 - x0)
            self.px[base:base + len(row)] = row

    def rect(self, x, y, w, h, color, thick=1):
        self.fill(x, y, w, thick, color)
        self.fill(x, y + h - thick, w, thick, color)
        self.fill(x, y, thick, h, color)
        self.fill(x + w - thick, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.set(xx, yy, color)

    def poly(self, pts, color):
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                    self.set(x, y, color)


# A 5x7 bitmap font, drawn from scratch. "#" is ink, "." is empty.
# Only capitals, digits and the marks the page needs are defined;
# text is upper-cased before drawing, which suits a newspaper.
GLYPHS = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.#.#", "#..##"),
    "&": (".###.", "#...#", "#...#", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "$": ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(page, x, y, text, scale, color):
    text = text.upper()
    cx = x
    for ch in text:
        glyph = GLYPHS.get(ch, GLYPHS["?"])
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "#":
                    page.fill(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx - x


def wrap_lines(text, scale, max_w):
    """Split text into lines that fit max_w pixels, by whole words."""
    words = text.upper().split()
    lines = []
    cur = ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_block(page, x, y, text, scale, color, max_w, leading):
    lines = wrap_lines(text, scale, max_w)
    for i, ln in enumerate(lines):
        draw_text(page, x, y + i * leading, ln, scale, color)
    return y + len(lines) * leading


# Rough continent outlines, as (longitude, latitude) points.
# They only need to read as a world map at a glance, at small size.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 71), (-95, 80), (-80, 73), (-75, 62),
     (-65, 45), (-80, 32), (-90, 21), (-97, 16), (-105, 20), (-115, 28),
     (-125, 40), (-125, 49), (-150, 60)],
    [(-80, 10), (-60, 8), (-50, 0), (-40, -5), (-35, -10), (-40, -20),
     (-50, -30), (-60, -35), (-70, -40), (-73, -50), (-70, -55),
     (-75, -35), (-80, -20), (-80, -5)],
    [(-10, 36), (-9, 43), (0, 44), (5, 48), (8, 55), (10, 58), (18, 56),
     (21, 55), (28, 60), (30, 70), (40, 68), (45, 60), (35, 50),
     (28, 45), (20, 40), (12, 44), (3, 42), (-2, 37)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31),
     (35, 28), (40, 15), (48, 11), (51, 12), (44, 0), (40, -10),
     (35, -20), (30, -30), (20, -35), (15, -30), (12, -18), (8, 4), (-8, 5)],
    [(40, 68), (60, 70), (80, 73), (100, 76), (120, 73), (140, 72),
     (160, 70), (178, 65), (170, 60), (158, 52), (142, 45), (140, 38),
     (130, 35), (127, 40), (122, 30), (115, 22), (108, 12), (105, 8),
     (100, 8), (95, 15), (90, 22), (80, 15), (75, 8), (70, 20),
     (60, 25), (55, 27), (50, 30), (45, 30)],
    [(113, -22), (114, -30), (120, -34), (130, -32), (140, -38),
     (150, -37), (153, -27), (150, -22), (142, -11), (135, -12),
     (130, -13), (122, -17), (115, -20)],
]

# Pins on the map: (label number, name, longitude, latitude).
# Only six, spaced wide apart: the Middle East pins would pile on top
# of each other in a map this flat, so Jazan, Kuwait, Gaza and Bekaa
# stay in the story list below and off the map.
PINS = [
    (1, "TEHRAN", 51.4, 35.7),
    (2, "KYIV", 30.5, 50.4),
    (3, "LONDON", -0.1, 51.5),
    (4, "BUENOS AIRES", -58.4, -34.6),
    (5, "TOKYO", 139.7, 35.7),
    (6, "WELLINGTON", 174.8, -41.3),
]


def draw_map(page, x, y, w, h):
    page.fill(x, y, w, h, OCEAN)
    page.rect(x, y, w, h, INK, 2)
    for cont in CONTINENTS:
        pts = []
        for lon, lat in cont:
            px = x + int((lon + 180.0) / 360.0 * w)
            py = y + int((90.0 - lat) / 180.0 * h)
            pts.append((px, py))
        page.poly(pts, LAND)
    for num, name, lon, lat in PINS:
        px = x + int((lon + 180.0) / 360.0 * w)
        py = y + int((90.0 - lat) / 180.0 * h)
        page.disc(px, py, 7, RED)
        page.disc(px, py, 7, INK)
        page.disc(px, py, 5, RED)
        draw_text(page, px - 3, py - 4, str(num), 1, PAPER)


def kicker(page, x, y, text, color=RED):
    draw_text(page, x, y, text, 1, color)
    return y + 11


def headline(page, x, y, text, scale, max_w):
    return draw_block(page, x, y, text, scale, INK, max_w, 7 * scale + 4)


def rule(page, y, color=INK, thick=2):
    page.fill(28, y, W - 56, thick, color)
    return y + thick


def section_head(page, x, y, text):
    draw_text(page, x, y, text, 2, PAPER)
    return y


def bar(page, x, y, w, text):
    page.fill(x, y, w, 24, INK)
    draw_text(page, x + 10, y + 5, text, 2, PAPER)


def main():
    page = Page()
    page.rect(8, 8, W - 16, H - 16, INK, 2)

    # Masthead.
    name = "THE ONE-PAGE GAZETTE"
    draw_text(page, (W - text_width(name, 5)) // 2, 20, name, 5, INK)
    sub = "FRIDAY 27 NOVEMBER 2026  -  BLACK FRIDAY  -  WORLD NEWS IN ONE IMAGE"
    draw_text(page, (W - text_width(sub, 2)) // 2, 60, sub, 2, RED)
    rule(page, 82, INK, 3)
    rule(page, 88, INK, 1)

    # Date strip.
    draw_text(page, 28, 96, "FRIDAY 27 NOVEMBER 2026", 2, INK)
    right = "BLACK FRIDAY"
    draw_text(page, W - 28 - text_width(right, 2), 96, right, 2, RED)

    # Big headline, two lines.
    draw_text(page, 28, 118, "TRUMP: IRAN WAR NEAR VICTORY,", 4, INK)
    draw_text(page, 28, 152, "BUT A DEAL IS STILL ON OFFER", 4, INK)

    # Timeline: three boxes.
    ty = 188
    box_w = (W - 56 - 16) // 3
    boxes = [
        ("THU 26 NOV", "THANKSGIVING DAY IN THE US. MARKETS SHUT."),
        ("FRI 27 NOV", "BLACK FRIDAY. US MARKETS CLOSE EARLY TODAY."),
        ("DEC 2026", "UKRAINE TALKS MAY RESUME. NO DATE OR PLACE SET."),
    ]
    for i, (d, t) in enumerate(boxes):
        bx = 28 + i * (box_w + 8)
        page.fill(bx, ty, box_w, 48, LIGHT)
        page.rect(bx, ty, box_w, 48, INK, 1)
        draw_text(page, bx + 8, ty + 6, d, 2, RED)
        draw_block(page, bx + 8, ty + 24, t, 1, INK, box_w - 16, 10)

    # Story 1, full width.
    y = 250
    y = kicker(page, 28, y, "WASHINGTON  -  WHAT HE SAID, AND WHAT IS UNVERIFIED")
    y = headline(page, 28, y + 4,
                 "TRUMP SAYS VICTORY IS NEAR IN IRAN - AND NAMES A TARGET IF TALKS FAIL",
                 3, W - 56)
    body1 = (
        "Trump said the war with Iran was near victory and that he was "
        "willing to give Tehran a chance to reach a deal. He named Pickaxe "
        "Mountain as a target if strikes were to resume. No new strike has "
        "been ordered. His claims - 150 missiles fired, Iran's air force, "
        "navy and air defences wiped out, and struck nuclear sites silent - "
        "are his alone. They have not been verified."
    )
    y = draw_block(page, 28, y + 4, body1, 2, INK, W - 56, 16) + 6
    rule(page, y, INK, 1)
    y += 10

    # Story 2, full width.
    y = kicker(page, 28, y, "KYIV  -  BBC INTERVIEW")
    y = headline(page, 28, y + 4,
                 "ZELENSKY: US IS TOO FOCUSED ON THE MIDDLE EAST", 3, W - 56)
    body2 = (
        "Volodymyr Zelensky told the BBC that Washington was too focused on "
        "the Middle East. He called it strange that Trump speaks of Putin "
        "as a friend, and said Patriot missile deliveries were delayed. He "
        "expects talks to resume in December. No date or place has been set."
    )
    y = draw_block(page, 28, y + 4, body2, 2, INK, W - 56, 16) + 6
    rule(page, y, INK, 1)
    y += 10

    # Story 3, full width. No office-holder names or titles here, by design.
    y = kicker(page, 28, y, "LONDON  -  TEXTS PUBLISHED")
    y = headline(page, 28, y + 4,
                 "UK PUBLISHES ITS POST-BREXIT EU DEAL TEXTS", 3, W - 56)
    body3 = (
        "Britain published the texts of two post-Brexit deals with the "
        "European Union. They set a fee at 4% of the main payment, give "
        "Britain observer status, and let ministers adopt EU rules by "
        "secondary legislation. The deals are expected to take effect in "
        "2028. The text on youth visas has not been published."
    )
    y = draw_block(page, 28, y + 4, body3, 2, INK, W - 56, 16) + 6

    # Ten more stories, two columns.
    bar(page, 28, y + 6, W - 56, "AROUND THE WORLD - TEN MORE STORIES")
    items = [
        ("REFINERY HIT, ONE WORKER KILLED",
         "JAZAN, SAUDI ARABIA - ATTACKER NOT IDENTIFIED."),
        ("IRAN DENIES DRONE ATTACK",
         "KUWAIT - TEHRAN OFFERS A JOINT INQUIRY. BLAME UNASSIGNED."),
        ("CONGRESS BARS MONEY PRINTING",
         "ARGENTINA - CENTRAL BANK MAY NO LONGER FUND THE GOVERNMENT."),
        ("STORM CUTS POWER TO NEARLY 1M HOMES",
         "UNITED STATES - THANKSGIVING STORM LEAVES HOMES IN THE DARK."),
        ("SPAIN'S DE COS TO LEAD THE ECB",
         "EUROPE - PABLO HERNANDEZ DE COS TO HEAD EUROPEAN CENTRAL BANK."),
        ("AIR STRIKE KILLS ABOUT 10 PEOPLE",
         "GAZA - COUNTS DIFFER, 10 AGAINST 8, SO THIS PAGE SAYS ABOUT 10."),
        ("CORE INFLATION 2.9%, 16-MONTH HIGH",
         "TOKYO - PRICES RISE AT THE FASTEST PACE IN 16 MONTHS."),
        ("FINAL COUNT LEAVES HUNG PARLIAMENT",
         "NEW ZEALAND - NO PARTY WON A MAJORITY. NO SEAT COUNTS YET."),
        ("ISRAEL STRIKES HEZBOLLAH IN BEKAA",
         "LEBANON - TARGETS HIT IN THE BEKAA VALLEY."),
        ("DIESEL TANKER CAPSIZES, ONE KILLED",
         "IBIZA - A TANKER WENT DOWN NEARBY. ONE PERSON DIED."),
    ]
    iy = y + 2 + 24 + 4
    col_w = (W - 56 - 24) // 2
    for i, (head, sub) in enumerate(items):
        col = i % 2
        row = i // 2
        ix = 28 + col * (col_w + 24)
        yy = iy + row * 26
        draw_text(page, ix, yy, str(i + 1) + ".", 2, RED)
        draw_text(page, ix + 36, yy, head, 2, INK)
        draw_text(page, ix + 36, yy + 14, sub, 1, GREY)
    my = iy + 5 * 26 + 4

    # Map on the left, ALSO ON on the right.
    bar(page, 28, my, 580, "THE WORLD AT A GLANCE")
    bar(page, 628, my, W - 56 - 600, "ALSO ON")
    draw_map(page, 28, my + 30, 580, 100)
    pins = "1 TEHRAN  2 KYIV  3 LONDON  4 BUENOS AIRES  5 TOKYO  6 WELLINGTON"
    draw_text(page, 28, my + 136, pins, 1, INK)
    also = [
        "TRUMP OFFERS TEHRAN A DEAL",
        "PICKAXE MOUNTAIN NAMED AS TARGET",
        "IRAN CLAIMS UNVERIFIED",
        "ZELENSKY SPEAKS TO THE BBC",
        "PATRIOT DELIVERIES DELAYED, KYIV SAYS",
        "TALKS MAY RESUME IN DECEMBER",
        "UK-EU DEAL TEXTS PUBLISHED",
        "FEE SET AT 4% OF MAIN PAYMENT",
        "YOUTH VISA TEXT STILL UNPUBLISHED",
        "JAZAN REFINERY HIT",
        "IRAN DENIES KUWAIT DRONE ATTACK",
        "ARGENTINA BARS MONEY PRINTING",
        "STORM CUTS POWER TO NEARLY 1M HOMES",
        "DE COS TO HEAD THE ECB",
        "GAZA STRIKE KILLS ABOUT 10",
        "TOKYO INFLATION 2.9%",
        "HUNG PARLIAMENT IN NEW ZEALAND",
    ]
    ay = my + 26
    for j, line in enumerate(also):
        draw_text(page, 628, ay + j * 8, "- " + line, 1, INK)

    # Footer: how to read it, and the date check.
    fy = my + 164
    rule(page, fy, INK, 2)
    draw_text(page, 28, fy + 7,
              "CONFIRMED = REPORTED AND CONFIRMED  -  CLAIMED = ONE SIDE'S CLAIM, NOT VERIFIED  -  EXPECTED = PLANNED, NOT YET DONE",
              1, GREY)
    check = ("DATE CHECK: TODAY IS FRIDAY 27 NOVEMBER 2026. "
             "YESTERDAY, THURSDAY 26 NOVEMBER, WAS THANKSGIVING.")
    draw_text(page, 28, fy + 18, check, 1, RED)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    out = Path(out_dir) / "entry.png"
    write_png(out, page.px)
    print("wrote", out, "bytes:", out.stat().st_size)


if __name__ == "__main__":
    main()

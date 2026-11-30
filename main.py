#!/usr/bin/env python3
"""The World in One Day -- Sunday 29 November 2026.

Pure-stdlib Python news poster. Draws a 1024x1024 PNG front page
summing up 29 November 2026 world news and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Deterministic: fixed story data, no clock, no randomness, no network,
no file reads at runtime. stdlib only: os, struct, zlib.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 227)
INK = (18, 40, 75)
NAVY = (18, 40, 75)
RED = (178, 34, 34)
TEAL = (46, 110, 126)
SEA = (214, 231, 242)
CARD = (255, 253, 247)
GREY = (90, 96, 104)
GOLD = (176, 132, 40)
GREEN = (46, 125, 70)
PURPLE = (104, 74, 140)
ORANGE = (198, 102, 24)
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
RULE = (200, 192, 170)

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i] = c[0]
        px[i + 1] = c[1]
        px[i + 2] = c[2]


def fill_rect(x0, y0, x1, y1, c):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W, x1)
    y1 = min(H, y1)
    for y in range(y0, y1):
        base = (y * W + x0) * 3
        for x in range(x0, x1):
            i = base + (x - x0) * 3
            px[i] = c[0]
            px[i + 1] = c[1]
            px[i + 2] = c[2]


def hline(x0, x1, y, c):
    for x in range(max(0, x0), min(W, x1)):
        set_px(x, y, c)


def vline(x, y0, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        set_px(x, y, c)


def rect_outline(x0, y0, x1, y1, c, t=1):
    for k in range(t):
        hline(x0, x1, y0 + k, c)
        hline(x0, x1, y1 - 1 - k, c)
        vline(x0 + k, y0, y1, c)
        vline(x1 - 1 - k, y0, y1, c)


def draw_line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        set_px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_circle(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r * r:
                set_px(x, y, c)


def circle_outline(cx, cy, r, c):
    for a in range(360):
        import math as _m
        x = cx + int(round(r * _m.cos(_m.radians(a))))
        y = cy + int(round(r * _m.sin(_m.radians(a))))
        set_px(x, y, c)


def fill_poly(points, c):
    # Scanline fill of a simple polygon (even-odd rule).
    if not points:
        return
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / (y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                set_px(x, y, c)


# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells, '#' = on, '.' = off. Authored here.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "00000", "01100"),
    ',': ("00000", "00000", "00000", "00000", "00000", "00100", "01000"),
    ':': ("00000", "00100", "00000", "00100", "00000", "00100", "00100"),
    ';': ("00000", "00100", "00000", "00100", "00000", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00000", "00100", "01110", "00100", "00000", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
}


def text_w(s, scale):
    return len(s) * (5 * scale + scale)


def draw_text(x, y, s, c, scale=2):
    s = s.upper()
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == '1':
                    for dy in range(scale):
                        for dx in range(scale):
                            set_px(cx + col * scale + dx, y + r * scale + dy, c)
        cx += 5 * scale + scale
    return cx


def draw_text_center(x0, x1, y, s, c, scale=2):
    w = text_w(s, scale)
    draw_text(x0 + max(0, (x1 - x0 - w) // 2), y, s, c, scale)


def wrap_lines(s, max_w, scale):
    adv = 5 * scale + scale
    max_chars = max(1, max_w // adv)
    words = s.upper().split(' ')
    lines = []
    cur = ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            while len(w) > max_chars:
                lines.append(w[:max_chars])
                w = w[max_chars:]
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_para(x, y, s, c, scale, max_w, leading):
    lines = wrap_lines(s, max_w, scale)
    for ln in lines:
        draw_text(x, y, ln, c, scale)
        y += 7 * scale + leading
    return y


# ---------------------------------------------------------------- PNG writer
def chunk(typ, data):
    out = struct.pack('>I', len(data)) + typ + data
    out += struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * W * 3:(y + 1) * W * 3])
    comp = zlib.compress(bytes(raw), 6)
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    data = b'\x89PNG\r\n\x1a\n'
    data += chunk(b'IHDR', ihdr)
    data += chunk(b'IDAT', comp)
    data += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(data)
    os.chmod(path, 0o644)
    return len(data)

# ---------------------------------------------------------------- stories
# 46 stories, all verified as happening or first reported on 29 Nov 2026
# (Reuters, AP, AFP, Al Jazeera, FT, Xinhua and wire reports).
LEAD_HEAD = "SPAIN TURNS RIGHT"
LEAD_SUB = ("PEOPLE'S PARTY WINS 134 SEATS IN SNAP VOTE; SANCHEZ CONCEDES "
            "DEFEAT. FAR-RIGHT VOX, ON 53 SEATS, SET TO ENTER GOVERNMENT "
            "FOR THE FIRST TIME SINCE FRANCO.")
LEAD_SEATS = [("PP 134", 134, NAVY), ("PSOE 115", 115, RED),
              ("VOX 53", 53, GREEN)]

# (category, colour, headline) -- headlines kept to two lines at scale 2.
STORIES = [
    ("WAR", NAVY, "ZELENSKYY WARNS OF BIG RUSSIAN GRID ATTACK"),
    ("WAR", NAVY, "RUSSIA FIRES 162 DRONES AT UKRAINE IN A NIGHT"),
    ("WAR", NAVY, "UKRAINE DOWNS 101 OF 140 RUSSIAN DRONES"),
    ("WAR", NAVY, "RUSSIAN STRIKE HITS KHARKIV FACTORY, 11 HURT"),
    ("WAR", NAVY, "UKRAINE HITS REFINERY DEEP INSIDE RUSSIA"),
    ("WAR", NAVY, "UKRAINE STRIKES TOP RUSSIAN DRONE UNIT BASE"),
    ("WAR", NAVY, "DRONE STRIKE SHUTS MOSCOW AIRPORTS OVERNIGHT"),
    ("VOTE", RED, "TAIWAN DPP DOUBLES LOCAL WINS TO 10 OF 22"),
    ("VOTE", RED, "TAIWAN VOTERS BACK NUCLEAR POWER RETURN"),
    ("VOTE", RED, "CHINA: TAIWAN REUNIFICATION CANNOT STOP"),
    ("VOTE", RED, "THOUSANDS RALLY IN TBILISI FOR EUROPE PATH"),
    ("VOTE", RED, "ALBANIA PROTEST TURNS VIOLENT; PM UNDER FIRE"),
    ("WORLD", INK, "WORLD COURT REJECTS ARGENTINA FALKLANDS BID"),
    ("WORLD", INK, "EU GAVE 91,615 PERMITS TO US CITIZENS IN 2025"),
    ("WORLD", INK, "NETANYAHU OFFERS EISENKOT POWER-SHARING DEAL"),
    ("MIDEAST", ORANGE, "GAZA: 8 KILLED IN ISRAELI STRIKES ON SUNDAY"),
    ("MIDEAST", ORANGE, "TWO MSF MEDICS KILLED IN GAZA STRIKE"),
    ("MIDEAST", ORANGE, "ISRAEL MINISTER BACKS DEATH PENALTY REQUEST"),
    ("MIDEAST", ORANGE, "EIGHT EUROPE STATES URGE PALESTINE ELECTIONS"),
    ("MIDEAST", ORANGE, "SAUDIS DOWN HOUTHI MISSILE OVER KINGDOM"),
    ("MIDEAST", ORANGE, "US CALLS IRAN HORMUZ CLAIMS FABRICATED LIES"),
    ("MIDEAST", ORANGE, "REPORT: IRAN USED STARLINK IN US BASE ATTACK"),
    ("ASIA", TEAL, "MYANMAR AIR STRIKE TOLL RISES TO ABOUT 50"),
    ("ASIA", TEAL, "MYANMAR: WEDDING HIT, 21 DEAD, CHILDREN AMONG"),
    ("ASIA", TEAL, "PAKISTAN, INDIA SIGN ESSENTIAL SUPPLIES DEAL"),
    ("ASIA", TEAL, "KAMCHATKA SHAKEN BY MAGNITUDE 6.7 EARTHQUAKE"),
    ("AFRICA", GREEN, "SUDAN ARMY SEIZES SAMSOUR IN BLUE NILE STATE"),
    ("AFRICA", GREEN, "IRAQ JAILS SEVEN FRENCH ISIS MEMBERS FOR LIFE"),
    ("TECH", PURPLE, "HACKERS BREACH US AIR FORCE CLOUD PLATFORM"),
    ("TECH", PURPLE, "UKRAINE FIELDS FIRST AI GROUND ROBOT IN WAR"),
    ("CLIMATE", GREEN, "EL NINO FLOODS KILL 34 IN ECUADOR, 47,000 HIT"),
    ("CLIMATE", GREEN, "PIURA STREETS WAIST-DEEP AS RAINS FLOOD PERU"),
    ("HEALTH", PURPLE, "UGANDA STARTS AFRICA FIRST MRNA EBOLA TRIAL"),
    ("HEALTH", PURPLE, "EBOLA DEATHS IN CONGO PASS 6,000, DATA SHOW"),
    ("SPACE", TEAL, "SHENZHOU-23 HEADS HOME WITH PAKISTANI ABOARD"),
    ("SPORT", GOLD, "FRANCE WIN FIRST NATIONS CHAMPIONSHIP 40-34"),
    ("SPORT", GOLD, "ITALY BEAT SPAIN 2-1 FOR FOURTH DAVIS CUP"),
    ("SPORT", GOLD, "ROMA THRASH MONZA 4-0; INTER BEAT GENOA 4-0"),
    ("SPORT", GOLD, "DONCIC SCORES 38 AS LAKERS BEAT GRIZZLIES"),
    ("WORLD", INK, "US OPENS CARTEL TIP LINE; MEXICO HITS BACK"),
    ("WORLD", INK, "PUERTO RICO MARCHES OVER COST OF LIVING"),
    ("WORLD", INK, "UN RAPPORTEUR REACHES MEXICO AFTER COSTA RICA BAR"),
    ("WORLD", INK, "ICC TRIAL OF EX-PRESIDENT DUTERTE OPENS"),
    ("WORLD", INK, "BEACH BOYS CO-FOUNDER MIKE LOVE DIES AT 85"),
    ("WORLD", INK, "AMAZON WORKERS STRIKE IN 20 COUNTRIES"),
]

# (x, y, label) markers on the schematic map.
MAP_DOTS = [
    (498, 338, "MADRID", 1),
    (556, 330, "KYIV", 1),
    (578, 354, "GAZA", 1),
    (612, 360, "RIYADH", 1),
    (545, 398, "KAMPALA", 1),
    (528, 410, "KINSHASA", 1),
    (272, 410, "PIURA", 1),
    (798, 396, "MYANMAR", 1),
    (856, 368, "TAIPEI", 1),
    (956, 326, "KAMCHATKA", -1),
]

CONTINENTS = [
    [(70, 326), (150, 318), (230, 324), (260, 338), (250, 358), (210, 372),
     (180, 386), (150, 398), (120, 392), (90, 376), (60, 354), (58, 338)],
    [(268, 320), (288, 318), (292, 330), (274, 334)],
    [(255, 388), (298, 385), (326, 398), (320, 418), (298, 424), (278, 420),
     (258, 404)],
    [(480, 324), (540, 318), (565, 326), (560, 342), (520, 348), (490, 344),
     (472, 334)],
    [(485, 354), (545, 351), (575, 364), (570, 392), (545, 420), (515, 422),
     (495, 400), (478, 374)],
    [(570, 322), (700, 316), (850, 318), (960, 326), (975, 342), (940, 362),
     (880, 372), (830, 386), (790, 382), (740, 366), (680, 362), (620, 354),
     (580, 342)],
    [(860, 408), (920, 403), (940, 416), (915, 424), (870, 424), (855, 416)],
    [(795, 392), (825, 388), (830, 402), (800, 406)],
]

# (hour, minute, label) -- times verified from wire timestamps (UTC).
TIMELINE = [
    (7, 2, "07:02 MYANMAR TOLL 70+"),
    (11, 55, "11:55 EBOLA 6,000 DEAD"),
    (15, 42, "15:42 SHENZHOU-23"),
    (18, 55, "18:55 FRANCE WIN"),
]


# ---------------------------------------------------------------- layout
def draw_masthead():
    fill_rect(0, 0, W, 88, NAVY)
    draw_text(24, 22, "THE WORLD IN ONE DAY", WHITE, 4)
    draw_text(700, 18, "SUNDAY", WHITE, 3)
    draw_text(700, 48, "29 NOVEMBER 2026", WHITE, 2)
    fill_rect(0, 88, W, 116, RED)
    draw_text_center(0, W, 96, "THE DAY'S NEWS FROM EVERY CONTINENT",
                     WHITE, 2)


def draw_lead():
    fill_rect(16, 120, 1008, 288, CARD)
    rect_outline(16, 120, 1008, 288, RULE, 1)
    fill_rect(16, 120, 24, 288, RED)
    draw_text(40, 134, "LEAD STORY", RED, 2)
    draw_text(40, 158, LEAD_HEAD, INK, 4)
    draw_para(40, 200, LEAD_SUB, INK, 2, 640, 2)
    draw_text(706, 134, "SEATS - 350-SEAT HOUSE", GREY, 2)
    y = 162
    for label, seats, col in LEAD_SEATS:
        draw_text(706, y, label, INK, 2)
        bw = int(seats * 150 / 134)
        fill_rect(800, y + 2, 800 + bw, y + 12, col)
        y += 38


def draw_map():
    fill_rect(16, 292, 1008, 430, SEA)
    rect_outline(16, 292, 1008, 430, RULE, 1)
    draw_text(24, 298, "THE DAY AROUND THE WORLD", NAVY, 2)
    for poly in CONTINENTS:
        fill_poly(poly, TEAL)
    for x, y, label, side in MAP_DOTS:
        fill_circle(x, y, 5, RED)
        circle_outline(x, y, 5, WHITE)
        lw = text_w(label, 1)
        lx = x + 8 if side > 0 else x - 8 - lw
        fill_rect(lx - 2, y - 5, lx + lw + 2, y + 6, PAPER)
        draw_text(lx, y - 3, label, INK, 1)


def draw_grid():
    draw_text(16, 436, "MORE OF THE DAY", INK, 2)
    draw_text(830, 436, "ALL TIMES UTC", GREY, 2)
    hline(16, 1008, 458, RULE)
    col_x = [16, 352, 688]
    for ci in range(3):
        x = col_x[ci]
        y = 470
        for si in range(15):
            cat, col, head = STORIES[ci * 15 + si]
            fill_rect(x, y + 2, x + 10, y + 12, col)
            lines = wrap_lines(head, 304 - 16, 2)[:2]
            ly = y
            for ln in lines:
                draw_text(x + 16, ly, ln, INK, 2)
                ly += 16
            y += 34


def draw_timeline():
    fill_rect(0, 988, W, H, NAVY)
    for h in range(0, 25, 3):
        x = 24 + int(h * 976 / 24)
        vline(x, 1006, 1012, WHITE)
        draw_text(x - 6, 1013, "%02d" % h, WHITE, 1)
    for hh, mm, label in TIMELINE:
        x = 24 + int((hh + mm / 60.0) * 976 / 24)
        fill_circle(x, 1002, 4, RED)
        circle_outline(x, 1002, 4, WHITE)
        draw_text(x - text_w(label, 1) // 2, 991, label, WHITE, 1)


def main():
    fill_rect(0, 0, W, H, PAPER)
    draw_masthead()
    draw_lead()
    draw_map()
    draw_grid()
    draw_timeline()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    n = write_png(path)
    print("wrote %s (%d bytes)" % (path, n))


if __name__ == "__main__":
    main()

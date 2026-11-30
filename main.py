import os
import struct
import zlib

W = 1024
H = 1024
PX = bytearray(W * H * 3)

NAVY = (13, 27, 48)
PAPER = (246, 241, 229)
INK = (24, 24, 28)
MUTED = (82, 78, 70)
RED = (178, 43, 43)
BLUE = (35, 92, 150)
TEAL = (20, 122, 116)
GOLD = (190, 128, 28)
GREEN = (48, 128, 72)
PURPLE = (104, 72, 150)
LINE = (205, 196, 176)
WHITE = (255, 255, 255)

FONT = {
    " ": ["00000"] * 7,
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    "X": ["10001", "01010", "00100", "00100", "00100", "01010", "10001"],
    "Y": ["10001", "01010", "00100", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    ";": ["00000", "01100", "01100", "00000", "01100", "00100", "01000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "+": ["00000", "00100", "00100", "01110", "00100", "00100", "00000"],
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "?": ["01110", "10001", "00001", "00010", "00100", "00000", "00100"],
}


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PX[i:i + 3] = bytes(color)


def rect(x, y, w, h, color):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            put(xx, yy, color)


def line(x1, y1, x2, y2, color, thick=3):
    steps = max(abs(x2 - x1), abs(y2 - y1), 1)
    for s in range(steps + 1):
        x = x1 + (x2 - x1) * s // steps
        y = y1 + (y2 - y1) * s // steps
        rect(x - thick // 2, y - thick // 2, thick, thick, color)


def circle(cx, cy, r, color, thick=3):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
            if r * r - thick * r <= d <= r * r + thick * r:
                put(xx, yy, color)


def text_w(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(x, y, text, scale, color):
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch, FONT["?"])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(cx + gx * scale, y + gy * scale, scale, scale, color)
        cx += 6 * scale
    return cx - x


def wrap(text, scale, max_w):
    words = text.upper().split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(x, y, text, scale, color, max_w, leading):
    yy = y
    for ln in wrap(text, scale, max_w):
        draw_text(x, yy, ln, scale, color)
        yy += leading
    return yy


def icon_ballot(x, y, color):
    rect(x + 8, y + 22, 54, 34, color)
    rect(x + 18, y + 14, 34, 8, INK)
    line(x + 24, y + 38, x + 34, y + 48, WHITE, 5)
    line(x + 34, y + 48, x + 50, y + 30, WHITE, 5)


def icon_drone(x, y, color):
    rect(x + 28, y + 24, 22, 12, color)
    line(x + 28, y + 26, x + 10, y + 12, color, 4)
    line(x + 50, y + 26, x + 68, y + 12, color, 4)
    line(x + 28, y + 34, x + 12, y + 48, color, 4)
    line(x + 50, y + 34, x + 66, y + 48, color, 4)
    circle(x + 10, y + 10, 8, color, 3)
    circle(x + 68, y + 10, 8, color, 3)
    circle(x + 12, y + 50, 7, color, 3)
    circle(x + 66, y + 50, 7, color, 3)


def icon_tanker(x, y, color):
    rect(x + 8, y + 34, 58, 12, color)
    rect(x + 18, y + 24, 12, 10, INK)
    rect(x + 36, y + 20, 10, 14, INK)
    line(x + 4, y + 54, x + 22, y + 50, BLUE, 4)
    line(x + 24, y + 54, x + 42, y + 50, BLUE, 4)
    line(x + 44, y + 54, x + 62, y + 50, BLUE, 4)
    line(x + 62, y + 54, x + 74, y + 50, BLUE, 4)


def icon_shield(x, y, color):
    rect(x + 18, y + 8, 42, 34, color)
    rect(x + 24, y + 42, 30, 10, color)
    rect(x + 30, y + 52, 18, 8, color)
    line(x + 30, y + 30, x + 38, y + 38, WHITE, 5)
    line(x + 38, y + 38, x + 52, y + 22, WHITE, 5)


def icon_flag(x, y, color):
    rect(x + 18, y + 8, 5, 52, INK)
    rect(x + 23, y + 10, 42, 22, color)
    rect(x + 23, y + 32, 30, 8, WHITE)


def icon_globe(x, y, color):
    circle(x + 39, y + 32, 26, color, 4)
    line(x + 39, y + 8, x + 39, y + 56, color, 3)
    line(x + 15, y + 32, x + 63, y + 32, color, 3)
    line(x + 22, y + 18, x + 56, y + 18, color, 3)
    line(x + 22, y + 46, x + 56, y + 46, color, 3)


def draw_scene(kind, x, y, w, color):
    rect(x, y, w, 104, (238, 232, 216))
    cx = x + w // 2
    if kind == 0:
        rect(cx - 70, y + 42, 140, 44, color)
        rect(cx - 42, y + 18, 84, 24, WHITE)
        rect(cx - 42, y + 18, 84, 4, INK)
        line(cx - 28, y + 62, cx - 8, y + 76, WHITE, 7)
        line(cx - 8, y + 76, cx + 34, y + 48, WHITE, 7)
    elif kind == 1:
        rect(cx - 34, y + 42, 68, 24, color)
        line(cx - 34, y + 44, cx - 84, y + 18, color, 6)
        line(cx + 34, y + 44, cx + 84, y + 18, color, 6)
        line(cx - 34, y + 62, cx - 76, y + 84, color, 6)
        line(cx + 34, y + 62, cx + 76, y + 84, color, 6)
        circle(cx - 92, y + 16, 14, color, 4)
        circle(cx + 92, y + 16, 14, color, 4)
        circle(cx - 84, y + 86, 12, color, 4)
        circle(cx + 84, y + 86, 12, color, 4)
    elif kind == 2:
        rect(cx - 96, y + 48, 192, 22, color)
        rect(cx - 58, y + 28, 34, 20, INK)
        rect(cx + 8, y + 22, 28, 26, INK)
        for i in range(5):
            line(x + 28 + i * 72, y + 84, x + 58 + i * 72, y + 78, BLUE, 5)
    elif kind == 3:
        rect(cx - 46, y + 14, 92, 58, color)
        rect(cx - 32, y + 72, 64, 16, color)
        rect(cx - 16, y + 88, 32, 10, color)
        line(cx - 24, y + 48, cx - 6, y + 62, WHITE, 7)
        line(cx - 6, y + 62, cx + 28, y + 30, WHITE, 7)
    elif kind == 4:
        rect(cx - 70, y + 12, 8, 82, INK)
        rect(cx - 62, y + 14, 110, 38, color)
        rect(cx - 62, y + 52, 78, 14, WHITE)
        circle(cx + 76, y + 66, 18, color, 4)
        line(cx + 62, y + 66, cx + 90, y + 66, color, 4)
    else:
        circle(cx, y + 52, 38, color, 5)
        line(cx, y + 16, cx, y + 88, color, 4)
        line(cx - 36, y + 52, cx + 36, y + 52, color, 4)
        line(cx - 26, y + 32, cx + 26, y + 32, color, 4)
        line(cx - 26, y + 72, cx + 26, y + 72, color, 4)
        rect(cx + 52, y + 30, 10, 34, RED)
        rect(cx + 40, y + 42, 34, 10, RED)


STORIES = [
    ("EUROPE / SPAIN", RED, "SPAIN SWINGS RIGHT", "PEOPLE'S PARTY AND VOX WIN A MAJORITY; SANCHEZ CONCEDES AFTER SNAP VOTE.", icon_ballot),
    ("UKRAINE WAR", BLUE, "1,246 DRONES CLAIMED", "RUSSIA SAYS 1,246 DRONES DOWNED; STRIKES KILL 10+.", icon_drone),
    ("GULF SHIPPING", TEAL, "HORMUZ TANKERS HIT", "IRAN SAYS TWO TANKERS STRUCK MINES AS THE US BLOCKADE CONTINUES.", icon_tanker),
    ("SAUDI / YEMEN", GOLD, "PAKISTAN SENDS TROOPS", "TROOPS HEAD TO SAUDI ARABIA AFTER REPEATED HOUTHI ATTACKS.", icon_shield),
    ("GAZA / ISRAEL", PURPLE, "GAZA PILOT APPROVED", "ISRAEL APPROVES A PILOT STABILIZATION FORCE; UNITY TALKS STALL.", icon_flag),
    ("GLOBAL HEALTH", GREEN, "MEASLES DEATHS FALL", "WHO SAYS WORLDWIDE MEASLES DEATHS REACH A HISTORIC LOW.", icon_globe),
]


def draw():
    rect(0, 0, W, H, PAPER)
    rect(0, 0, W, 132, NAVY)
    rect(0, 132, W, 6, RED)
    draw_text(36, 24, "THE WORLD TODAY", 7, WHITE)
    draw_text(38, 88, "SUNDAY 29 NOVEMBER 2026", 3, (255, 220, 150))
    draw_text(760, 34, "ONE DAY", 3, WHITE)
    draw_text(760, 62, "SIX STORIES", 3, WHITE)

    margin = 36
    gap = 16
    top = 154
    bw = (W - margin * 2 - gap) // 2
    bh = 272
    for i, (tag, color, headline, summary, icon) in enumerate(STORIES):
        col = i % 2
        row = i // 2
        x = margin + col * (bw + gap)
        y = top + row * (bh + 14)
        rect(x, y, bw, bh, WHITE)
        rect(x, y, bw, 6, color)
        rect(x, y + bh - 2, bw, 2, LINE)
        rect(x, y, 2, bh, LINE)
        rect(x + bw - 2, y, 2, bh, LINE)
        draw_text(x + 18, y + 20, tag, 2, color)
        icon(x + bw - 92, y + 14, color)
        hy = draw_wrapped(x + 18, y + 54, headline, 3, INK, 344, 27)
        draw_wrapped(x + 18, hy + 10, summary, 2, MUTED, bw - 36, 19)
        draw_scene(i, x + 18, y + 150, bw - 36, color)

    rect(0, 992, W, 32, NAVY)
    draw_text(36, 1002, "29 NOV 2026 - WORLD NEWS IN ONE IMAGE", 2, WHITE)


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def save_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(PX[y * W * 3:(y + 1) * W * 3])
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    save_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()

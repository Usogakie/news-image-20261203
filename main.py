"""news-image-20261203: draw a newspaper front page summing up the world
news of Thursday 3 December 2026. Pure Python standard library only.
Writes a 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png (or /output).
Deterministic: no randomness, no clock, no network.
"""
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 232)
INK = (22, 22, 22)
RED = (178, 34, 34)
BLUE = (28, 58, 110)
GOLD = (201, 162, 39)
GREY = (90, 86, 76)
LIGHT = (232, 226, 210)
SKY = (168, 196, 222)
WHITE = (255, 255, 255)
DARKRED = (140, 20, 20)

# 5x7 bitmap font: each glyph is 7 rows of 5 bits (bit 4 = leftmost pixel).
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "-": (0, 0, 0, 0x1F, 0, 0, 0),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        for i in range(w * h):
            self.px[i * 3] = bg[0]
            self.px[i * 3 + 1] = bg[1]
            self.px[i * 3 + 2] = bg[2]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def draw_text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def draw_text_center(self, cx, y, s, scale, c):
        w = self.text_width(s, scale)
        return self.draw_text(cx - w // 2, y, s, scale, c)


def wrap_text(text, max_chars):
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        elif cur:
            cur = cur + " " + word
        else:
            cur = word
    if cur:
        lines.append(cur)
    return lines


def chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def draw_flag_china(cv, x, y, w, h):
    cv.rect(x, y, w, h, RED)
    cv.circle(x + w // 5, y + h // 4, max(3, h // 8), GOLD)
    for sx, sy in ((w // 2, h // 6), (w * 3 // 5, h // 3),
                   (w * 3 // 5, h // 2), (w // 2, h * 2 // 3)):
        cv.circle(x + sx, y + sy, max(2, h // 14), GOLD)


def draw_flag_nk(cv, x, y, w, h):
    cv.rect(x, y, w, h // 6, BLUE)
    cv.rect(x, y + h // 6, w, h * 2 // 3, WHITE)
    cv.rect(x, y + h * 5 // 6, w, h // 6, RED)
    cv.circle(x + w // 4, y + h // 2, h // 4, RED)
    cv.circle(x + w // 4, y + h // 2, h // 6, WHITE)


def draw_lead_art(cv, x, y, w, h):
    # Sky, sun, Beijing skyline with a gate, and the two flags.
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w // 2, y + 36, 22, GOLD)
    cv.rect(x, y + h - 58, w, 58, (120, 110, 96))
    for bx, bw, bh in ((8, 44, 66), (64, 30, 92), (106, 52, 58),
                       (168, 28, 84), (206, 46, 62), (264, 30, 96)):
        cv.rect(x + bx, y + h - 58 - bh, bw, bh, (74, 68, 60))
    # Gate in the middle: base, columns, roof.
    gx = x + w // 2 - 52
    gy = y + h - 58
    cv.rect(gx, gy - 46, 104, 46, DARKRED)
    cv.rect(gx - 12, gy - 58, 128, 14, GOLD)
    cv.rect(gx - 20, gy - 66, 144, 10, DARKRED)
    for cx in (gx + 12, gx + 46, gx + 80):
        cv.rect(cx, gy - 42, 8, 42, GOLD)
    # Flag poles and flags.
    cv.vline(x + 26, y + 12, h - 70, INK, 3)
    cv.vline(x + w - 30, y + 12, h - 70, INK, 3)
    draw_flag_china(cv, x + 30, y + 14, 74, 48)
    draw_flag_nk(cv, x + w - 104, y + 14, 74, 48)


def draw_panel(cv, x, y, w, h, kicker, headline, body):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 5, RED)
    cv.draw_text(x + 14, y + 14, kicker, 2, RED)
    lines = wrap_text(headline, (w - 28) // (6 * 3))
    ty = y + 34
    for ln in lines[:2]:
        cv.draw_text(x + 14, ty, ln, 3, INK)
        ty += 25
    blines = wrap_text(body, (w - 28) // (6 * 2))
    by = ty + 2
    for ln in blines[:3]:
        cv.draw_text(x + 14, by, ln, 2, (52, 52, 48))
        by += 16


def draw_page():
    cv = Canvas(W, H, PAPER)
    # Outer frame.
    cv.rect(0, 0, W, 10, INK)
    cv.rect(0, H - 10, W, 10, INK)
    cv.rect(0, 0, 10, H, INK)
    cv.rect(W - 10, 0, 10, H, INK)

    # Masthead.
    cv.draw_text_center(W // 2, 30, "THE WORLD", 11, INK)
    cv.hline(30, 122, W - 60, INK, 4)
    cv.draw_text_center(W // 2, 134, "THURSDAY 3 DECEMBER 2026", 4, RED)
    cv.hline(30, 166, W - 60, INK, 2)

    # Lead story.
    lx, ly, lw, lh = 30, 180, 964, 258
    cv.rect(lx, ly, lw, lh, WHITE)
    cv.rect(lx, ly, lw, 5, RED)
    cv.draw_text(lx + 16, ly + 18, "LEAD STORY - BEIJING", 2, RED)
    cv.draw_text(lx + 16, ly + 46, "XI WELCOMES", 6, INK)
    cv.draw_text(lx + 16, ly + 92, "KIM IN BEIJING", 6, INK)
    lead = ("KIM JONG UN MAKES HIS FIRST STATE VISIT TO CHINA. "
            "XI JINPING WELCOMES HIM IN BEIJING AS THE TWO "
            "LEADERS PLEDGE CLOSER ECONOMIC AND DIPLOMATIC TIES.")
    by = ly + 146
    for ln in wrap_text(lead, 44):
        cv.draw_text(lx + 16, by, ln, 2, (52, 52, 48))
        by += 18
    draw_lead_art(cv, lx + 600, ly + 12, 348, 234)

    # News grid: 2 columns x 3 rows.
    panels = [
        ("EUROPE", "ESTONIA CLOSES BORDER",
         "Estonia shuts its border with Russia indefinitely after "
         "a suspected sabotage and arson plot."),
        ("MIDDLE EAST", "UN PROBE: WAR CRIMES?",
         "UN investigators say there are strong grounds Israel may "
         "have committed war crimes in Lebanon."),
        ("UKRAINE", "KYIV HIT IN RUSSIAN STRIKES",
         "Missiles and drones hit the British ambassador's home "
         "and the German embassy. 24 killed across Ukraine."),
        ("MIGRATION", "MIGRANT BOAT SINKS",
         "At least 50 dead and dozens missing after a migrant boat "
         "capsizes off Mauritania."),
        ("WEATHER", "STORM THREATENS CALIFORNIA",
         "Heavy rain and dangerous flooding hit Southern California. "
         "One feared dead in LA flash floods."),
        ("UNITED STATES", "EPSTEIN FILES BILL PASSES",
         "The US Senate passes the Epstein files bill. It now heads "
         "to President Trump's desk."),
    ]
    gx, gy = 30, 452
    cw, ch = 477, 140
    for i, (kick, head, body) in enumerate(panels):
        px = gx + (i % 2) * (cw + 10)
        py = gy + (i // 2) * (ch + 10)
        draw_panel(cv, px, py, cw, ch, kick, head, body)

    # Also-today strip.
    sy = 902
    cv.rect(30, sy, 964, 62, LIGHT)
    cv.rect(30, sy, 964, 4, BLUE)
    cv.draw_text(44, sy + 12, "ALSO TODAY:", 2, BLUE)
    also = ("WARREN BUFFETT DIED 1 DEC, AGED 96 - INDIA BILL PASSES "
            "363-166 - S. AFRICA BEAT BANGLADESH - GUKESH DRAWS GAME 7 "
            "- ESPINOSA QUITS UN CHIEF RACE")
    ay = sy + 30
    for ln in wrap_text(also, 76):
        cv.draw_text(44, ay, ln, 2, INK)
        ay += 15

    # Footer.
    cv.hline(30, 982, W - 60, INK, 2)
    cv.draw_text_center(W // 2, 992,
                        "SOURCES: BBC - REUTERS - UNITED NATIONS",
                        2, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = draw_page()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))


if __name__ == "__main__":
    main()

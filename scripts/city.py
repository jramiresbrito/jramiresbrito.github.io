#!/usr/bin/env python3
"""A pixel city of Belo Horizonte, built from one year of public GitHub activity.

Each building is one week. More contributions make a taller building, and each lit
window row at the top is a day with work on it. The guest tower has one window per
visitor who asked for one, and the light board shows the newest articles. The hills,
the church, the trees and the bus are scenery. No dependencies; the same data always
gives the same city.

    python3 scripts/city.py            read GitHub, then write every file
    python3 scripts/city.py --offline  use the days already in data/days.json
"""
import datetime as dt
import html
import json
import math
import pathlib
import random
import re
import sys
import unicodedata
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
USER = "jramiresbrito"
W, H, GROUND = 484, 152, 128

NIGHT = {
    "s0": "#0a0e24", "s1": "#11163a", "s2": "#1e1b4e", "s3": "#3a2461", "s4": "#6a3168", "s5": "#a8475f", "s6": "#de7a55",
    "sun": "#f6efd2", "sunb": "#d9cfae", "star": "#cfd6ff", "cloud": "#2a2658",
    "h0": "#2b1f4f", "h1": "#1c1840", "h2": "#141333",
    "b0": "#232650", "b1": "#2d2454", "b2": "#1c2d50", "b3": "#38264f", "b4": "#20224a",
    "e": "#3d3f73", "w": "#12132f", "l0": "#ffd27a", "l1": "#ffb04f", "l2": "#fff0c0", "roof": "#454878", "tank": "#3f6fb0", "ant": "#6b6ea0", "red": "#ff5a4d",
    "road": "#171731", "walk": "#2c2c50", "line": "#c9a95a", "curb": "#40406a",
    "g0": "#1d4a45", "g1": "#2b6654", "y0": "#c98a1c", "y1": "#f2bd3d", "p0": "#8d3f7c", "p1": "#cf6aa6", "trunk": "#3a2a3a",
    "white": "#cdd3ee", "blue": "#4f79c4", "shade": "#8d94bd", "shop": "#2a2147", "shopd": "#1b1532", "sign": "#120f26", "lamp": "#ffe2a0", "glow": "#ffd27a", "ink": "#ffe9b8",
    "a0": "#e2574c", "a1": "#3aa6a0", "a2": "#e9a23b", "a3": "#7d6be0", "a4": "#e8743b", "phone": "#f07a24", "bb": "#2f8fd0", "busd": "#1d5f94", "glass": "#ffe2a0",
    "n0": "#5ff0ff", "n1": "#ff5fa8", "n2": "#ffd27a", "pan": "#0d0b22", "panb": "#4a4c80", "led": "#ff9d3b", "ledo": "#2a1c1c", "t0": "#3b3470", "t1": "#5a4fa0",
}
DAY = {
    "s0": "#57aee6", "s1": "#6cbcec", "s2": "#84caf0", "s3": "#9fd8f3", "s4": "#bde5f4", "s5": "#d9f0f1", "s6": "#f2f3e2",
    "sun": "#fff2b0", "sunb": "#fff2b0", "star": "#ffffff00", "cloud": "#ffffff",
    "h0": "#9cc7b4", "h1": "#74ad8f", "h2": "#4f8f72",
    "b0": "#ecd9b6", "b1": "#d99e7e", "b2": "#c3d3d6", "b3": "#f1e8d8", "b4": "#b7c6a4",
    "e": "#ffffff", "w": "#7d98a6", "l0": "#3f6f8c", "l1": "#4f86a5", "l2": "#2f5a75", "roof": "#8a7f78", "tank": "#3f8fe0", "ant": "#6b6b72", "red": "#e2574c",
    "road": "#6d7280", "walk": "#d8d3c6", "line": "#f7e3a1", "curb": "#b5afa2",
    "g0": "#3f8a4f", "g1": "#66b060", "y0": "#e0a21e", "y1": "#ffd23f", "p0": "#c25a98", "p1": "#f08fc0", "trunk": "#7a5a44",
    "white": "#ffffff", "blue": "#3f78d0", "shade": "#c9d2dc", "shop": "#fbf3e2", "shopd": "#7a6a5c", "sign": "#2a2434", "lamp": "#8f8f99", "glow": "#ffffff00", "ink": "#fff6dc",
    "a0": "#e2574c", "a1": "#2f9d96", "a2": "#f0a830", "a3": "#7463d8", "a4": "#e8743b", "phone": "#f07a24", "bb": "#2f8fd0", "busd": "#1d5f94", "glass": "#dff1fa",
    "n0": "#1f7fb8", "n1": "#d8433f", "n2": "#6a5a4c", "pan": "#fffaf0", "panb": "#8a7f78", "led": "#ff9d3b", "ledo": "#33262a", "t0": "#7463d8", "t1": "#9a8cf0",
}
FONT = {  # 3 x 5
    "A": "757 55", "B": "656 56", "C": "744 47", "D": "655 56", "E": "746 47", "F": "746 44", "G": "745 57", "H": "557 55", "I": "722 27", "J": "111 57",
    "K": "556 55", "L": "444 47", "M": "577 55", "N": "655 55", "O": "755 57", "P": "757 44", "R": "656 55", "S": "747 17", "T": "722 22", "U": "555 57",
    "V": "555 52", "X": "552 55", "Y": "552 22", "Z": "712 47", ".": "000 02", " ": "000 00", "'": "220 00", "W": "555 77", "Q": "755 71",
    "0": "755 57", "1": "262 27", "2": "717 47", "3": "717 17", "4": "557 11", "5": "747 17", "6": "747 57", "7": "711 11", "8": "757 57", "9": "757 17",
    ",": "000 24", ":": "020 20", "-": "007 00", "?": "712 02", "!": "222 02", "+": "027 20", "*": "052 50", "&": "252 56", "/": "112 44",
}
BIG = {  # 5 x 7, for the sign on the roofs
    "J": "1.1.1.1.1.17.14", "O": "14.17.17.17.17.17.14", "A": "14.17.17.31.17.17.17", "R": "30.17.17.30.20.18.17",
    "M": "17.27.21.21.17.17.17", "I": "14.4.4.4.4.4.14", "E": "31.16.16.30.16.16.31", "S": "15.16.16.14.1.1.30",
}
CLIP = [0, 0, W, H]  # only what is inside is drawn, so a slice of the city stays small
SHOPS = [  # sign, awning colour, address, what it is
    ("ABOUT ME", "a4", "https://joaoramires.xyz/about/", "About me: my career and my CV"),
    ("MY WORK", "a1", "https://joaoramires.xyz/projects/", "My work: AI agents, accounting systems and more"),
    ("MY ROOM", "a2", "https://joaoramires.xyz/", "My 3D room: walk in and look around"),
    ("BLACK MAGE", "a3", "https://joaoramires.xyz/projects/black-mage/", "Black Mage: a game I co-author"),
    ("MODS", "a0", "https://mods.joaoramires.xyz/", "New Bark Town: my Pokemon Gold mods"),
    ("OMARCHY", "a1", "https://github.com/jramiresbrito/omarchy-bar-zoom", "Bar zoom: my Omarchy plugin"),
]


GUEST_URL = "https://github.com/jramiresbrito/jramiresbrito.github.io/issues/new?template=window.md&title=Light+my+window"
FEED = "https://joaoramires.xyz/rss.xml"


def read_titles():
    req = urllib.request.Request(FEED, headers={"User-Agent": "city"})
    feed = urllib.request.urlopen(req, timeout=30).read().decode()
    found = re.findall(r"<item>.*?<title>(.*?)</title>", feed, re.S)[:4]
    return [html.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", x)).strip() for x in found]


def read_days():
    """The calendar that every visitor of the profile sees: no token, so nothing private."""
    req = urllib.request.Request("https://github.com/users/%s/contributions" % USER, headers={"User-Agent": "city"})
    page = urllib.request.urlopen(req, timeout=30).read().decode()
    ids = dict(re.findall(r'data-date="(\d{4}-\d\d-\d\d)"[^>]*?\bid="([^"]+)"', page))
    tips = {i: t for i, t in re.findall(r'<tool-tip[^>]*?\bfor="([^"]+)"[^>]*>([^<]*)<', page)}
    days = {}
    for date, i in ids.items():
        n = re.match(r"\s*([\d,]+) contribution", tips.get(i, ""))
        days[date] = int(n.group(1).replace(",", "")) if n else 0
    if len(days) < 300 or not any(days.values()):
        raise ValueError("GitHub's calendar could not be read (%d days): nothing written" % len(days))
    return dict(sorted(days.items()))


def weeks(days):
    out = {}
    for d, n in days.items():
        day = dt.date.fromisoformat(d)
        first = day - dt.timedelta(days=(day.weekday() + 1) % 7)
        out.setdefault(first, [0] * 7)[(day - first).days] = n
    return sorted(out.items())[-53:]


class Layer:
    """Rectangles, gathered by colour so that each colour is one path."""

    def __init__(self):
        self.by = {}

    def r(self, x, y, w, h, c):
        x1, y1 = min(x + w, CLIP[2]), min(y + h, CLIP[3])
        x, y = max(x, CLIP[0]), max(y, CLIP[1])
        w, h = x1 - x, y1 - y
        if w > 0 and h > 0:
            self.by.setdefault(c, []).append("M%d %dh%dv%dh-%dz" % (x, y, w, h, w))

    def text(self, x, y, s, c):
        for ch in s:
            rows = FONT[ch].replace(" ", "")
            for j, v in enumerate(rows):
                for i in range(3):
                    if int(v) & (4 >> i):
                        self.r(x + i, y + j, 1, 1, c)
            x += 4

    def svg(self):
        return "".join('<path class="%s" d="%s"/>' % (c, "".join(d)) for c, d in self.by.items())


def hills(L, base, amp, seed, c):
    rnd = random.Random(seed)
    ph = [rnd.random() * 6.3 for _ in range(4)]
    for x in range(0, W, 2):
        y = base - amp * (0.5 + 0.28 * math.sin(x / 61 + ph[0]) + 0.16 * math.sin(x / 23 + ph[1]) + 0.08 * math.sin(x / 9 + ph[2]))
        L.r(x, round(y), 2, GROUND - round(y), c)


def tree(L, x, kind, rnd):
    if kind == "palm":
        L.r(x + 3, GROUND - 25, 1, 25, "trunk")
        for dx, dy, w in ((0, 3, 2), (1, 1, 2), (2, 0, 3), (4, 1, 2), (5, 3, 2), (1, 2, 1), (5, 2, 1)):
            L.r(x + dx, GROUND - 29 + dy, w, 1, "g1")
        L.r(x + 2, GROUND - 28, 3, 2, "g0")
        return
    a, b = {"ipe": ("y0", "y1"), "pink": ("p0", "p1"), "green": ("g0", "g1")}[kind]
    L.r(x + 5, GROUND - 7, 2, 7, "trunk")
    for dx, dy, w, h in ((1, 6, 10, 5), (2, 3, 8, 3), (4, 1, 5, 2)):
        L.r(x + dx, GROUND - 18 + dy, w, h, a)
    for _ in range(16):
        L.r(x + 1 + rnd.randrange(10), GROUND - 16 + rnd.randrange(8), 1, 1, b)
    L.r(x + 3, GROUND - 16, 4, 2, b)


def church(L, x):
    """Sao Francisco de Assis, in Pampulha: Niemeyer's row of curved vaults."""
    def vault(x0, w, h):
        for i in range(w):
            t = (i + 0.5) / w * 2 - 1
            y = round(h * (1 - t * t) ** 0.62)
            L.r(x0 + i, GROUND - y, 1, y, "white")
            L.r(x0 + i, GROUND - y, 1, 1, "shade")
            if 2 <= i < w - 2 and y > 5:
                L.r(x0 + i, GROUND - y + 3, 1, y - 3, "blue")
                if (i * 7 + w) % 5 < 2:
                    L.r(x0 + i, GROUND - max(3, y // 2), 1, 2, "white")
    vault(x + 9, 9, 9)
    vault(x + 17, 20, 17)
    vault(x + 36, 9, 9)
    vault(x + 44, 7, 7)
    for i in range(26):  # the bell tower gets narrower toward the street
        L.r(x + 2 + (i > 13), GROUND - 26 + i, 4 - (i > 13) * 1, 1, "white" if i % 3 else "shade")


def obelisk(L, x):
    """The Pirulito of Praca Sete."""
    L.r(x, GROUND - 3, 9, 3, "shade")
    L.r(x + 1, GROUND - 6, 7, 3, "white")
    L.r(x + 3, GROUND - 30, 3, 24, "white")
    L.r(x + 5, GROUND - 30, 1, 24, "shade")
    L.r(x + 4, GROUND - 33, 1, 3, "white")


spots = []  # (first x, last x, address, words) of each shop, for the slices


def shop(L, x, name, awn):
    w = max(len(name) * 4 + 5, 26)
    top = GROUND - 22
    L.r(x, top, w, 22, "shop")
    L.r(x, top - 1, w, 1, "shopd")
    L.r(x + 1, top + 1, w - 2, 7, "sign")
    L.text(x + (w - len(name) * 4 + 1) // 2, top + 2, name, "ink")
    for i in range(0, w + 2, 2):
        L.r(x - 1 + i, top + 9, 2, 3 if i % 4 else 4, awn if i % 4 else "white")
    door = x + w - 9
    L.r(door, GROUND - 9, 6, 9, "shopd")
    L.r(door + 1, GROUND - 8, 4, 7, awn)
    L.r(door + 4, GROUND - 5, 1, 1, "ink")
    L.r(x + 2, GROUND - 8, w - 13, 6, "shopd")
    L.r(x + 3, GROUND - 7, w - 15, 4, "glass")
    return w


def tower(x, n, days, top, seed):
    """One week: the lit floors from the top are its days with work on them."""
    rnd = random.Random(seed)
    base, L = "b%d" % rnd.randrange(5), Layer()
    h = GROUND - top
    L.r(x, top, 7, h, base)
    L.r(x, top, 1, h, "e")
    L.r(x, top, 7, 1, "roof")
    kind = rnd.randrange(5)
    if n and kind == 0:
        L.r(x + 3, top - 7, 1, 7, "ant")
    elif n and kind == 1:
        L.r(x + 2, top - 3, 3, 3, "tank")
        L.r(x + 2, top - 3, 3, 1, "e")
    elif n and kind == 2:
        L.r(x + 1, top - 2, 5, 2, "roof")
    lit = []
    for f in range((h - 4) // 4):
        y = top + 3 + f * 4
        on = f < 7 and days[f] > 0
        for i, wx in enumerate((x + 2, x + 5)):
            c = "l%d" % rnd.randrange(3) if on or rnd.random() < 0.22 else "w"
            if c != "w" and rnd.random() < 0.12:
                lit.append((wx, y, c))
                c = "w"
            L.r(wx, y, 1, 2, c)
    blink = [Layer(), Layer(), Layer()]
    for wx, y, c in lit:
        blink[(wx + y) % 3].r(wx, y, 1, 2, c)
    if n and kind == 0:
        blink[1].r(x + 3, top - 8, 1, 1, "red")
    return L.svg() + "".join('<g class="k%d">%s</g>' % (k, b.svg()) for k, b in enumerate(blink) if b.by)


def neon(x, y):
    """The sign on the roofs: a board on posts, so it stays readable over any skyline."""
    L, lit, flick, posts = Layer(), Layer(), Layer(), Layer()
    w = 12 * 18 + 9
    for px in range(x + 8, x + w, 30):
        posts.r(px, y + 45, 2, GROUND - y - 45, "ant")
    for px in range(x + 8, x + w - 30, 30):
        for i in range(0, 30, 2):
            posts.r(px + i, y + 46 + i // 3, 2, 1, "ant")
    L.r(x, y, w, 46, "panb")
    L.r(x + 1, y + 1, w - 2, 44, "pan")
    cx = x + 6
    for k, ch in enumerate("JO~O RAMIRES"):
        c = "n0" if k < 4 else "n1"
        for j, v in enumerate(BIG.get("A" if ch == "~" else ch, "").split(".") if ch != " " else ()):
            for i in range(5):
                if int(v) & (16 >> i):
                    (flick if k == 9 else lit).r(cx + i * 3, y + 10 + j * 3, 3, 3, c)
        if ch == "~":
            for i, dy in ((1, 1), (2, 0), (3, 1), (4, 0)):
                lit.r(cx + i * 3 - 1, y + 4 + dy * 2, 3, 2, c)
        cx += 18 if ch != " " else 12
    lit.text(x + 8, y + 36, "SENIOR APPLIED AI ENGINEER * BELO HORIZONTE, BRAZIL", "n2")
    return posts.svg(), L.svg() + lit.svg() + '<g class="k2">%s</g>' % flick.svg()


GUEST_ROWS, GUEST_COLS = 19, 5


def guest_tower(x, guests):
    """One window per visitor, the newest at the top."""
    L, on = Layer(), []
    top = GROUND - 22 - GUEST_ROWS * 4 - 12
    L.r(x, top, 27, GROUND - top, "t0")
    L.r(x, top, 1, GROUND - top, "t1")
    L.r(x - 1, top - 1, 29, 1, "t1")
    L.r(x + 1, top + 2, 25, 7, "sign")
    L.text(x + 2, top + 3, "GUESTS", "ink")
    for i in range(GUEST_ROWS * GUEST_COLS):
        wx, wy = x + 3 + (i % GUEST_COLS) * 5, top + 12 + (i // GUEST_COLS) * 4
        if i < len(guests):
            g = Layer()
            g.r(wx, wy, 2, 2, ("n0", "n1", "l0", "l1", "l2")[sum(map(ord, guests[i])) % 5])
            on.append('<g data-t="%s lives here">%s</g>' % (html.escape(guests[i]), g.svg()))
        else:
            L.r(wx, wy, 2, 2, "w")
    L.r(x + 3, GROUND - 19, 21, 7, "sign")
    L.text(x + 4, GROUND - 18, "COME", "ink")
    L.text(x + 20, GROUND - 18, "!", "ink")
    L.r(x + 8, GROUND - 10, 11, 10, "shopd")
    L.r(x + 9, GROUND - 9, 9, 9, "glass")
    L.r(x + 13, GROUND - 9, 1, 9, "shopd")
    return '<g data-t="The guest tower: ask for a window">%s</g>%s' % (L.svg(), "".join(on))


def ticker(titles):
    """A light board with the newest article titles, on a loop."""
    text = "  *  ".join(titles) + "  *  "
    text = "".join(c for c in unicodedata.normalize("NFD", text.upper().replace("\u2019", "'")) if c in FONT)
    L, back = Layer(), Layer()
    keep, CLIP[:] = CLIP[:], [0, 0, 10 ** 6, H]
    w = len(text) * 4
    for k in range(1 + -(-W // w)):  # enough copies to fill the board while it loops
        L.text(k * w, 3, text, "led")
    CLIP[:] = keep
    back.r(0, 0, W, 11, "ledo")
    return w, back.svg() + '<g class="tick">%s</g>' % L.svg()


def city(ws, links, guests=()):
    rnd = random.Random(7)
    out = []
    sky = Layer()
    bands = [0, 34, 56, 74, 90, 103, 113, GROUND]
    for i in range(7):
        sky.r(0, bands[i], W, bands[i + 1] - bands[i], "s%d" % i)
        if i:  # a dithered edge between two bands
            for x in range(0, W, 2):
                sky.r(x, bands[i] - 1, 1, 1, "s%d" % i)
                if x % 4 == 0:
                    sky.r(x + 1, bands[i] - 3, 1, 1, "s%d" % i)
    for dx, dy, w, h in ((3, 0, 8, 14), (0, 3, 14, 8), (1, 1, 12, 12)):
        sky.r(388 + dx, 14 + dy, w, h, "sun")
    for dx, dy, w, h in ((4, 4, 2, 2), (8, 7, 3, 2), (5, 9, 1, 1)):
        sky.r(388 + dx, 14 + dy, w, h, "sunb")
    out.append(sky.svg())
    for k in range(3):
        s = Layer()
        for _ in range(26):
            s.r(rnd.randrange(W), rnd.randrange(70), 1, 1, "star")
        out.append('<g class="k%d">%s</g>' % (k, s.svg()))
    for k, (cx, cy) in enumerate(((40, 22), (190, 12), (300, 34))):
        c = Layer()
        for dx, dy, w, h in ((4, 0, 12, 3), (0, 3, 26, 3), (10, -2, 7, 2), (16, 1, 7, 2)):
            c.r(cx + dx, cy + dy, w, h, "cloud")
        out.append('<g class="c%d">%s</g>' % (k, c.svg()))
    hl = Layer()
    hills(hl, 112, 44, 3, "h0")
    hills(hl, 120, 34, 11, "h1")
    hills(hl, 126, 22, 5, "h2")
    out.append(hl.svg())

    posts, board = neon(26, 24)
    out.append(posts)
    most = max(sum(d) for _, d in ws) or 1
    x0 = 18
    for i, (first, days) in enumerate(ws):
        n = sum(days)
        h = 30 + round(76 * math.sqrt(n / most)) if n else 16
        label = "%s: %s" % (first.strftime("Week of %b %-d, %Y"), "%d contribution%s" % (n, "" if n == 1 else "s") if n else "a quiet week")
        out.append('<g class="b" data-t="%s">%s</g>' % (label, tower(x0 + i * 8, n, days, GROUND - h, first.isoformat())))

    out.append(board)
    tower_svg = guest_tower(W - 32, list(guests))
    out.append('<a href="%s" aria-label="Ask for a window in the guest tower">%s</a>' % (html.escape(GUEST_URL), tower_svg) if links else tower_svg)
    st = Layer()
    st.r(0, GROUND, W, 6, "walk")
    for x in range(0, W, 6):  # the wave of the Portuguese pavement
        st.r(x, GROUND + 2 + (x // 6) % 2, 3, 1, "curb")
    st.r(0, GROUND + 6, W, 1, "curb")
    st.r(0, GROUND + 7, W, H - GROUND - 7, "road")
    for x in range(4, W, 16):
        st.r(x, GROUND + 17, 8, 1, "line")
    out.append(st.svg())

    front, shops, x = Layer(), [], 4
    spots.clear()
    church(front, x)
    x += 56
    lamps, glow = Layer(), Layer()
    order = [0, "ipe", 1, "lamp", 2, "palm", "obelisk", 3, "pink", 4, "lamp", "phone", 5, "palm", "ipe", "lamp"]
    for it in order:
        if isinstance(it, int):
            name, awn, url, what = SHOPS[it]
            L = Layer()
            w = shop(L, x + 1, name, awn)
            g = '<g class="shop" data-t="%s">%s</g>' % (html.escape(what), L.svg())
            spots.append((x - 1, x + w + 3, url, what))
            shops.append('<a href="%s" aria-label="%s">%s</a>' % (url, html.escape(what), g) if links else g)
            x += w + 5
        elif it == "obelisk":
            obelisk(front, x + 1)
            x += 13
        elif it == "lamp":
            lamps.r(x + 1, GROUND - 19, 1, 24, "ant")
            lamps.r(x + 1, GROUND - 19, 4, 1, "ant")
            lamps.r(x + 4, GROUND - 18, 2, 1, "lamp")
            glow.r(x, GROUND + 5, 10, 1, "glow")
            glow.r(x + 2, GROUND + 4, 6, 1, "glow")
            x += 8
        elif it == "phone":  # the orelhao, the big ear
            front.r(x + 4, GROUND - 12, 1, 12, "ant")
            for dy, a, b in ((0, 2, 5), (1, 1, 7), (2, 0, 9), (3, 0, 9), (4, 0, 9), (5, 0, 8), (6, 1, 6)):
                front.r(x + a, GROUND - 16 + dy, b, 1, "phone")
            front.r(x + 3, GROUND - 13, 4, 4, "shopd")
            x += 13
        else:
            tree(front, x, it, rnd)
            x += 9 if it == "palm" else 14
    out.append(front.svg() + "".join(shops))
    out.append(lamps.svg() + '<g opacity=".45">%s</g>' % glow.svg())
    bus = Layer()
    by = GROUND + 8
    bus.r(0, by, 34, 11, "bb")
    bus.r(0, by + 8, 34, 1, "white")
    bus.r(1, by - 1, 31, 1, "busd")
    for i in range(6):
        bus.r(2 + i * 5, by + 2, 4, 4, "glass")
    bus.r(32, by + 2, 2, 4, "glass")
    bus.r(33, by + 7, 1, 1, "lamp")
    for wx in (5, 25):
        bus.r(wx, by + 9, 4, 4, "sign")
        bus.r(wx + 1, by + 10, 2, 2, "shade")
    out.append('<g class="bus">%s</g>' % bus.svg())
    return "".join(out)


MOTION = (
    ".k0{animation:k 5s steps(1) infinite}.k1{animation:k 7s steps(1) -2s infinite}.k2{animation:k 11s steps(1) -5s infinite}@keyframes k{0%,86%{opacity:1}87%,99%{opacity:.15}}"
    ".c0{animation:c 90s linear infinite alternate}.c1{animation:c 120s linear infinite alternate-reverse}.c2{animation:c 70s linear infinite alternate}@keyframes c{to{transform:translateX(60px)}}"
    ".bus{animation:bus 26s linear -9s infinite}@keyframes bus{0%{transform:translateX(-40px)}70%,to{transform:translateX(490px)}}"
)
STILL = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
ALT = "A pixel-art street in Belo Horizonte. Behind the Pampulha church, trees and small shops, each building is one week of my last year on GitHub: taller when I did more."


def fills(p):
    return "".join(".%s{fill:%s}" % kv for kv in p.items())


def standalone(body, p, box=(0, 0, W, H), extra="", label=ALT):
    x, y, w, h = box
    body = re.sub(r' data-t="[^"]*"', "", body)
    used = set(re.findall(r'class="(\w+)', body))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%d %d %d %d" width="%d" height="%d" shape-rendering="crispEdges" role="img" aria-label="%s"><style>%s%s%s</style>%s</svg>\n'
            % (x, y, w, h, w * 2, h * 2, html.escape(label), fills({k: v for k, v in p.items() if k in used}), MOTION + extra, STILL, body))


def slice_of(ws, guests, box):
    CLIP[:] = [box[0], box[1], box[0] + box[2], box[1] + box[3]]
    body = city(ws, False, guests)
    CLIP[:] = [0, 0, W, H]
    return body


ROOFS, FEET = GROUND - 24, GROUND + 7  # the lines where the profile page cuts the city


def profile(ws, guests, titles):
    """The city in pieces for the profile page, so that each shop there is a link."""
    city(ws, False, guests)
    cuts, x = [], 0
    for a, b, url, what in list(spots):
        cuts += [(x, a, "https://joaoramires.xyz", "The street in front of my city")] if a > x else []
        cuts.append((a, b, url, what))
        x = b
    door = W - 33
    cuts += [(x, door, "https://joaoramires.xyz", "The end of the street"), (door, W, GUEST_URL, "The guest tower: ask for a window")]
    pieces = [("sky", (0, 0, W, ROOFS), "https://jramiresbrito.github.io", ALT)]
    pieces += [("street-%d" % k, (a, ROOFS, b - a, FEET - ROOFS), url, what) for k, (a, b, url, what) in enumerate(cuts)]
    pieces += [("road", (0, FEET, W, H - FEET), "https://jramiresbrito.github.io", "A bus on its way across the city")]
    out = ROOT / "profile"
    out.mkdir(exist_ok=True)
    rows, line = [], ""
    for name, box, url, what in pieces:
        body = slice_of(ws, guests, box)
        for mode, p in (("night", NIGHT), ("day", DAY)):
            (out / ("%s-%s.svg" % (name, mode))).write_text(standalone(body, p, box, label=what))
        line += tile(name, url, what, box[2])
        if box[0] + box[2] == W:
            rows.append(line)
            line = ""
    w, board = ticker(titles)
    run = ".tick{animation:tick %ds linear infinite}@keyframes tick{to{transform:translateX(-%dpx)}}" % (w // 22, w)
    for mode, p in (("night", NIGHT), ("day", DAY)):
        (out / ("news-%s.svg" % mode)).write_text(standalone(board, p, (0, 0, W, 11), run, "My newest articles: " + "; ".join(titles)))
    rows.append(tile("news", "https://joaoramires.xyz/writing/", "My newest articles", W))
    return "".join(rows)


def tile(name, url, what, w):
    at = "https://jramiresbrito.github.io/profile/" + name
    return ('<a href="%s"><picture><source media="(prefers-color-scheme: dark)" srcset="%s-night.svg"><img align="top" width="%s%%" src="%s-day.svg" alt="%s"></picture></a>'
            % (html.escape(url), at, ("%.4f" % (w * 100 / W)).rstrip("0").rstrip("."), at, html.escape(what)))


def keep(name, read):
    """Fresh data when it can be read; what the last run saved when it cannot."""
    f = ROOT / "data" / name
    if "--offline" not in sys.argv or not f.exists():
        try:
            new = read()
            if new:
                f.parent.mkdir(exist_ok=True)
                f.write_text(json.dumps(new, indent=0, ensure_ascii=False) + "\n")
        except Exception as e:
            print("%s: kept the saved copy (%s)" % (name, e))
    return json.loads(f.read_text())


def main():
    days, titles = keep("days.json", read_days), keep("titles.json", read_titles)
    guests_file = ROOT / "data" / "guests.json"
    guests = json.loads(guests_file.read_text())[::-1] if guests_file.exists() else []
    ws = weeks(days)
    body = city(ws, False, guests)
    (ROOT / "city-night.svg").write_text(standalone(body, NIGHT))
    (ROOT / "city-day.svg").write_text(standalone(body, DAY))
    (ROOT / "profile-banner.html").write_text(profile(ws, guests, titles) + "\n")
    page = ROOT / "index.html"
    if page.exists():
        svg = '<svg viewBox="0 0 %d %d" shape-rendering="crispEdges" role="group" aria-label="%s">%s</svg>' % (W, H, html.escape(ALT), city(ws, True, guests))
        css = "".join(".%s{fill:var(--%s)}" % (k, k) for k in NIGHT) + MOTION + STILL
        pal = lambda p: "".join("--%s:%s;" % kv for kv in p.items())
        t = page.read_text()
        for a, b, new in (("/*PALETTE*/", "/*END*/", ":root{%s}\n:root[data-sky=day]{%s}\n%s" % (pal(NIGHT), pal(DAY), css)), ("<!--CITY-->", "<!--END-->", svg)):
            i = t.index(a) + len(a)
            t = t[:i] + "\n" + new + "\n" + t[t.index(b, i):]
        page.write_text(t)
    print("%d weeks, %d guests, newest article: %s" % (len(ws), len(guests), titles[0]))


if __name__ == "__main__":
    main()

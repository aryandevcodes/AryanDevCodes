#!/usr/bin/env python3
"""Regenerates every art asset.  Usage:  python3 tools/build.py   (needs Pillow)"""
import base64, math, random, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
from pixel import *

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets"
N, MS, W = 24, 125, 440          # 24 frames x 125 ms = 3 s seamless loop; 440 px logical -> 880 px

KEEPOUT = []                     # areas where decorative dots must not touch type

# ---------- primitives ----------
def canvas(h, w=W, bg=BG):
    im = Image.new("RGB", (w, h), bg)
    return im, ImageDraw.Draw(im)

def box(d, x, y, w, h, fill=None, line=None):
    if fill: d.rectangle([x, y, x+w-1, y+h-1], fill=fill)
    if line: d.rectangle([x, y, x+w-1, y+h-1], outline=line)

def text(d, x, y, s, c=TXT, scale=1, shadow=None):
    if shadow:
        for r in glyph_rects(x+scale//2+1, y+scale//2+1, s, scale): box(d, *r, fill=shadow)
    for r in glyph_rects(x, y, s, scale): box(d, *r, fill=c)

def panel(d, x, y, w, h, accent=PUR, fill=BG2):
    """Window with notched pixel corners and accent brackets."""
    box(d, x, y, w, h, fill, BRD)
    for cx, cy, dx, dy in ((x, y, 1, 1), (x+w-1, y, -1, 1), (x, y+h-1, 1, -1), (x+w-1, y+h-1, -1, -1)):
        d.point((cx, cy), fill=BG)
        d.line([cx+dx, cy, cx+7*dx, cy], fill=accent)
        d.line([cx, cy+dy, cx, cy+7*dy], fill=accent)

def header(d, h, code, title, f, accent=CYA):
    panel(d, 2, 2, W-4, h-4)
    box(d, 3, 3, W-6, 17, SURF)
    text(d, 11, 8, code, accent)
    text(d, 17+width(code), 8, title, TXT)
    for i, c in enumerate((GRN, CYA, PUR)):
        box(d, W-40+i*10, 9, 5, 5, c if (f//8) % 3 == i else BRD)

def stars(d, f, x0, y0, x1, y1, n, seed):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y, ph = rnd.randint(x0, x1), rnd.randint(y0, y1), rnd.randrange(N)
        lvl = math.sin(2*math.pi*(f+ph)/N)
        if any(a <= x <= c and b <= y <= e for a, b, c, e in KEEPOUT): continue
        d.point((x, y), fill=TXT if lvl > .85 else MUT if lvl > .2 else BRD)
        if lvl > .96:
            for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)): d.point((x+dx, y+dy), fill=BRD)

def particles(d, f, w, h, n, seed):
    """Rising squares; each travels a whole number of screen heights per loop so it wraps cleanly."""
    rnd = random.Random(seed)
    for _ in range(n):
        x, y, c = rnd.randrange(4, w-4), rnd.randrange(h), rnd.choice((PUR, CYA, BRD, BRD))
        y = (y - f*2) % 48 + (y//48)*48
        if not any(a <= x <= cc and b <= y <= e for a, b, cc, e in KEEPOUT):
            box(d, x, y, 2, 2, c)

def scanlines(im, f):
    px = im.load(); w, h = im.size
    band = int(f * (h+20) / N) - 10
    for y in range(h):
        if y % 4 == 3 or abs(y-band) < 2:
            k = .84 if y % 4 == 3 else 1.16
            for x in range(w):
                r, g, b = px[x, y]
                if max(r, g, b) < 70:        # only dim the background, never the type
                    px[x, y] = (int(r*k), int(g*k), int(b*k))

def packet(d, pts, t, color, size=3):
    """Square moving along a polyline, t in [0,1)."""
    segs = [(a, b, math.dist(a, b)) for a, b in zip(pts, pts[1:])]
    dist = (t % 1) * sum(s[2] for s in segs)
    for a, b, l in segs:
        if dist <= l:
            x = a[0]+(b[0]-a[0])*dist/l; y = a[1]+(b[1]-a[1])*dist/l
            box(d, round(x)-size//2, round(y)-size//2, size, size, color); return
        dist -= l

# ---------- character ----------
def placeholder_avatar():
    """64x72 hooded silhouette. Deliberately faceless: it must never pass for a real likeness."""
    im, d = canvas(72, 64, SURF)
    for x in range(4, 64, 8): d.line([x, 0, x, 71], fill=BG2)
    d.polygon([(6,71),(10,54),(22,47),(42,47),(54,54),(58,71)], fill=BRD)
    d.polygon([(14,44),(13,24),(20,12),(32,8),(44,12),(51,24),(50,44),(40,52),(24,52)], fill=BRD)
    d.line([(14,44),(13,24),(20,12),(32,8)], fill=PUR, width=2)
    d.line([(32,8),(44,12),(51,24),(50,44)], fill=CYA, width=2)
    d.polygon([(19,40),(19,25),(25,18),(39,18),(45,25),(45,40),(37,47),(27,47)], fill=BG)
    text(d, 27, 25, "?", MUT, 2)
    d.line([(26,55),(26,66)], fill=PUR); d.line([(38,55),(38,66)], fill=CYA)
    return im

PORTRAIT = A / "character" / "portrait.png"
IS_PLACEHOLDER = not PORTRAIT.exists()
AVATAR = placeholder_avatar() if IS_PLACEHOLDER else Image.open(PORTRAIT).convert("RGB").resize((64, 72), Image.NEAREST)

def avatar_card(im, d, x, y, f, scale=1):
    w, h = 64*scale, 72*scale
    box(d, x-3, y-3, w+6, h+6, BG, BRD)
    art = AVATAR.resize((w, h), Image.NEAREST)
    im.paste(art, (x, y))
    sweep = (f * (h+24)//N) - 12
    if 0 <= sweep < h: d.line([x, y+sweep, x+w-1, y+sweep], fill=CYA)
    for cx, cy, dx, dy, c in ((x-3,y-3,1,1,PUR), (x+w+2,y-3,-1,1,CYA), (x-3,y+h+2,1,-1,PUR), (x+w+2,y+h+2,-1,-1,CYA)):
        d.line([cx, cy, cx+9*dx, cy], fill=c); d.line([cx, cy, cx, cy+9*dy], fill=c)

def bot(d, x, y, step, color=CYA):
    """Tiny 9x12 companion robot with a two-frame walk."""
    d.line([x+4, y-2, x+4, y], fill=MUT); d.point((x+4, y-3), fill=PNK)
    box(d, x, y, 9, 7, color); box(d, x+2, y+2, 5, 2, BG)
    d.point((x+3, y+2), fill=GRN); d.point((x+5, y+2), fill=GRN)
    box(d, x+2, y+7, 5, 2, PUR)
    a, b = (0, 1) if step else (1, 0)
    box(d, x+2, y+9, 2, 3-a, color); box(d, x+5, y+9, 2, 3-b, color)

# ---------- scenes ----------
def hero(f):
    H = 208
    im, d = canvas(H)
    KEEPOUT[:] = [(100, 25, 410, 135), (10, 132, 94, 146)]
    stars(d, f, 4, 24, 435, 150, 70, 7)
    # synthwave floor
    hz = 160
    d.line([0, hz, W, hz], fill=PUR)
    for i in range(-10, 11): d.line([220+i*14, hz+1, 220+i*60, H], fill=BRD)
    for i in range(5):
        t = (i + f/N*1) % 5 / 5
        y = hz + 1 + int(t*t*(H-hz)); d.line([0, y, W, y], fill=BRD)
    # workstation (kept dim so type stays dominant)
    box(d, 366, 108, 58, 40, BG2, BRD); box(d, 370, 112, 50, 32, BG)
    for i, l in enumerate((30, 40, 22, 36, 18)):
        d.line([374, 117+i*6, 374+min(l, max(2, ((f*4 - i*10) % 96))), 117+i*6], fill=(CYA, PUR, GRN)[i % 3])
    box(d, 391, 148, 8, 9, BRD); box(d, 381, 157, 28, 3, BRD)
    box(d, 342, 130, 18, 30, BG2, BRD)
    for i in range(4): box(d, 346, 135+i*6, 3, 2, GRN if (f//6+i) % 4 else BRD)
    particles(d, f, W, 144, 12, 3)
    # top bar
    box(d, 0, 0, W, 19, BG2); d.line([0, 19, W, 19], fill=BRD)
    text(d, 10, 6, "PIXEL STUDIO // ARYAN RAJ", PUR)
    text(d, 342, 6, "ONLINE", MUT)
    for i, c in enumerate((GRN, CYA, PNK)):
        box(d, 390+i*14, 7, 6, 6, c if (f + i*8) % 24 < 18 else BRD)
    # avatar
    avatar_card(im, d, 16, 38, f, 1)
    box(d, 13, 118, 70, 13, SURF, BRD)
    box(d, 17, 122, 4, 4, GRN if f % 16 < 11 else BRD)
    text(d, 25, 121, "PLAYER 01", GRN)
    if IS_PLACEHOLDER: text(d, 13, 135, "PORTRAIT SLOT", MUT)
    # identity
    x = 104
    text(d, x, 30, "> SYSTEM INITIALIZED", GRN)
    if f % 12 < 7: box(d, x+width("> SYSTEM INITIALIZED")+4, 30, 5, 7, GRN)
    text(d, x, 45, "ARYAN RAJ", TXT, 5, shadow="#4C3D8F")
    text(d, x, 87, "PLAYER 01 — ARYAN RAJ", CYA)
    text(d, x, 101, "JAVA BACKEND", PUR, 2); text(d, x, 118, "DEVELOPER", PUR, 2)
    box(d, 8, 170, 424, 29, BG2, BRD); box(d, 8, 170, 3, 29, CYA)
    s = "BUILDING SYSTEMS THAT STAY CORRECT UNDER PRESSURE."
    text(d, 220-width(s)//2, 175, s, TXT)
    # boot bar: decorative only, all information above is always visible
    for i in range(48):
        box(d, 76+i*6, 189, 4, 4, (CYA if i % 2 else PUR) if i <= f*47/(N-5) else BRD)
    scanlines(im, f)
    return im

def profile(f):
    H = 150
    im, d = canvas(H); header(d, H, "[02]", "CHARACTER PROFILE", f)
    avatar_card(im, d, 17, 34, f, 1)
    text(d, 17, 117, "ARYAN RAJ", TXT); text(d, 17, 130, "PLAYER 01", GRN)
    rows = (("NAME", "ARYAN RAJ"), ("CLASS", "SOFTWARE ENGINEER"), ("SPEC", "JAVA BACKEND DEVELOPER"),
            ("EDU", "B.TECH, AI & ML (2026)"), ("BASE", "INDIA"))
    for i, (k, v) in enumerate(rows):
        y = 30 + i*15
        text(d, 98, y, k, MUT); text(d, 138, y, v, TXT)
        d.line([98, y+10, 424, y+10], fill=SURF)
    text(d, 98, 108, "CURRENT INTERESTS", CYA)
    x, y = 98, 120
    for i, s in enumerate(("DISTRIBUTED SYSTEMS", "EVENT-DRIVEN", "DATABASES", "AI INTEGRATION")):
        w = width(s)+10
        if x+w > 430: x, y = 98, y+13
        box(d, x, y, w, 11, SURF, PUR if (f//6) % 4 == i else BRD); text(d, x+5, y+2, s, TXT); x += w+5
    return im

ICONS = {
 "cup":    "..#.#...|.#.#....|........|######..|######.#|######.#|######..|.####...",
 "snake":  ".#####..|.#.###..|....##..|.#####..|##......|##......|##.###.#|.#####..",
 "db":     ".######.|########|.######.|#......#|.######.|#......#|########|.######.",
 "power":  "...##...|.#.##.#.|##.##.##|#..##..#|#......#|##....##|.######.|..####..",
 "shield": "########|##....##|##...###|###.##.#|##.#..##|.##...#.|..####..|...##...",
 "layers": "...##...|.##..##.|...##...|##....##|.##..##.|...##...|##....##|..####..",
 "map":    "###..###|#.####.#|###..###|..#..#..|..#..#..|###..###|#.####.#|###..###",
 "bolt":   "....###.|...###..|..###...|.######.|...###..|..###...|.##.....|##......",
 "nodes":  "##......|##.#....|....#.##|##...###|##...#..|....#.##|##.#..##|##......",
 "boxes":  "..##....|..##....|##.##.##|##.##.##|........|########|.######.|..####..",
 "branch": ".##.....|.##..##.|.#...##.|.#...#..|.#..#...|.###....|.##.....|.##.....",
 "play":   ".######.|#......#|#.##...#|#.####.#|#.####.#|#.##...#|#......#|.######.",
 "term":   "########|#......#|#.#....#|#..#...#|#.#....#|#...##.#|#......#|########",
 "cloud":  "........|...###..|..#...#.|.##...##|#......#|#......#|.######.|........",
}
def icon(d, x, y, name, c, s=2):
    for r, row in enumerate(ICONS[name].split("|")):
        for i, v in enumerate(row):
            if v == "#": box(d, x+i*s, y+r*s, s, s, c)

STACK = (
 ("PROGRAMMING LANGUAGES", CYA, (("JAVA","cup"), ("PYTHON","snake"), ("SQL","db"))),
 ("BACKEND ENGINEERING", PUR, (("SPRING BOOT","power"), ("SPRING SECURITY","shield"), ("SPRING DATA JPA","layers"), ("HIBERNATE","map"))),
 ("DATABASES & MESSAGING", GRN, (("POSTGRESQL","db"), ("REDIS","bolt"), ("APACHE KAFKA","nodes"))),
 ("TOOLS & INFRASTRUCTURE", PNK, (("DOCKER","boxes"), ("GIT","branch"), ("GITHUB ACTIONS","play"), ("LINUX","term"), ("AWS BASICS","cloud"))),
)
def tech(f):
    H = 262
    im, d = canvas(H); header(d, H, "[03]", "TECH ARSENAL", f)
    for g, (title, c, items) in enumerate(STACK):
        y = 28 + g*57
        box(d, 12, y, 3, 7, c); text(d, 20, y, title, c)
        lx = 26+width(title)
        d.line([lx, y+3, 424, y+3], fill=BRD)
        packet(d, [(lx, y+3), (424, y+3)], f/N + g/4, c)
        w = 416 // len(items)
        for i, (name, ic) in enumerate(items):
            x = 12 + i*w
            lit = (f//3) % 8 == (i+g*2) % 8
            box(d, x, y+12, w-4, 40, SURF, c if lit else BRD)
            icon(d, x+(w-4)//2-8, y+16, ic, c)
            label = name
            if width(label) > w-8:
                a, b = label.rsplit(" ", 1)
                text(d, x+(w-4)//2-width(a)//2, y+34, a); text(d, x+(w-4)//2-width(b)//2, y+43, b)
            else:
                text(d, x+(w-4)//2-width(label)//2, y+38, label)
    return im

def chips(d, x, y, items, c, maxx=430):
    x0 = x
    for s in items:
        w = width(s)+8
        if x+w > maxx: x, y = x0, y+14
        box(d, x, y, w, 12, SURF, BRD); d.line([x, y+11, x+w-1, y+11], fill=c); text(d, x+4, y+2, s); x += w+4

def mission(f, num, name, c, lines, techs):
    H = 152
    im, d = canvas(H); header(d, H, f"MISSION {num}", f"// {name}", f, c)
    box(d, 10, 27, 176, 115, BG, BRD)
    for gx in range(18, 184, 12):
        for gy in range(34, 140, 12): d.point((gx, gy), fill=SURF)
    text(d, 197, 30, name, TXT, 2, shadow=SURF)
    d.line([197, 48, 197+width(name, 2), 48], fill=c)
    for i, l in enumerate(lines): text(d, 197, 55+i*11, l, MUT)
    chips(d, 197, 101, techs, c)
    return im, d

def ledger(f):
    im, d = mission(f, "01", "DOUBLE LEDGER", GRN,
        ("IMMUTABLE DOUBLE-ENTRY LEDGER", "AND PAYMENT BACKEND: CORRECT", "TRANSACTIONS, IDEMPOTENCY,", "SECURE OPERATIONS."),
        ("JAVA 21", "SPRING BOOT", "POSTGRESQL", "SPRING SECURITY", "JWT", "REACT", "TYPESCRIPT"))
    for x, t, c in ((16, "ACCT A", CYA), (130, "ACCT B", PUR)):
        box(d, x, 33, 50, 17, SURF, c); text(d, x+8, 38, t)
    d.line([66, 41, 129, 41], fill=BRD); packet(d, [(66,41), (129,41)], f/N*2, GRN, 5)
    text(d, 22, 58, "DEBIT", PNK); text(d, 112, 58, "CREDIT", GRN)
    d.line([16, 68, 179, 68], fill=BRD); d.line([98, 56, 98, 122], fill=BRD)
    # illustrative rows: equal-width bars on both sides, no invented amounts
    for i in range(5):
        y = 74 + i*10; w = (46, 30, 54, 38, 42)[i]
        new = (f // 5) % 5 == i
        box(d, 22, y, w, 4, PNK if new else BRD); box(d, 106, y, w, 4, GRN if new else BRD)
    box(d, 16, 126, 164, 12, SURF)
    text(d, 22, 129, "DEBITS = CREDITS", GRN)
    box(d, 170, 129, 5, 5, GRN if f % 16 < 11 else BRD)
    return im

def computer(d, x, y, c, f, phase):
    box(d, x, y, 40, 28, SURF, c); box(d, x+3, y+3, 34, 20, BG)
    for i in range(3): d.line([x+6, y+7+i*6, x+10+((f+phase+i*7) % 24), y+7+i*6], fill=c)
    box(d, x+17, y+28, 6, 4, BRD); box(d, x+9, y+32, 22, 2, BRD)

def syncora(f):
    im, d = mission(f, "02", "SYNCORA", PUR,
        ("REAL-TIME COLLABORATION", "PLATFORM EXPLORING", "EVENT-DRIVEN ARCHITECTURE."),
        ("SPRING BOOT", "APACHE KAFKA"))
    hub = (98, 84)
    nodes = ((16,34), (140,34), (16,102), (140,102))
    for i, (x, y) in enumerate(nodes):
        path = [(x+20, y+(34 if y < 80 else 0)), (x+20, 84), hub]
        d.line(path, fill=BRD)
        packet(d, path if i % 2 == 0 else path[::-1], f/N + i*.23, CYA if i % 2 == 0 else PNK, 4)
    for i, (x, y) in enumerate(nodes): computer(d, x, y, (CYA, PUR, GRN, PNK)[i], f, i*5)
    box(d, 80, 74, 37, 21, SURF, PUR); text(d, 84, 81, "EVENT", TXT)
    return im

def rag(f):
    im, d = mission(f, "03", "RAG CHATBOT", PNK,
        ("DOCUMENT-BASED AI ASSISTANT", "USING RETRIEVAL-AUGMENTED", "GENERATION."),
        ("SPRING AI", "POSTGRESQL", "PGVECTOR"))
    for k in (2, 1, 0):
        x, y = 18+k*4, 36+k*4
        box(d, x, y, 28, 36, SURF, CYA if k == 0 else BRD)
    for i in range(5): d.line([22, 42+i*6, 40-(i % 2)*5, 42+i*6], fill=MUT)
    d.line([22, 42+(f//5)%5*6, 40-((f//5)%5 % 2)*5, 42+(f//5)%5*6], fill=PNK)
    pts = ((90,40), (118,56), (96,70), (140,38), (160,62), (132,78), (170,40))
    for a, b in ((0,1),(1,2),(1,3),(3,4),(4,5),(1,5),(3,6),(4,6)): d.line([pts[a], pts[b]], fill=BRD)
    hot = ((1,3), (4,5), (0,2))[(f//8) % 3]
    for i, (x, y) in enumerate(pts):
        box(d, x-2, y-2, 5, 5, PNK if i in hot else PUR)
        if i in hot: box(d, x-4, y-4, 9, 9, line=PNK)
    packet(d, [(50,56), (90,40), (118,56)], f/N, CYA, 4)
    packet(d, [(118,56), (132,78), (98,98)], f/N, PNK, 4)
    box(d, 16, 94, 164, 44, BG2, PUR)
    text(d, 22, 100, "> ASK THE DOCS", CYA)
    text(d, 22, 113, "RETRIEVING", MUT)
    for i in range(3): box(d, 86+i*6, 118, 2, 2, PNK if (f//4) % 4 > i else BRD)
    for i, w in enumerate((120, 90)): d.line([22, 125+i*6, 22+min(w, max(0, f*9-i*60)), 125+i*6], fill=TXT)
    return im

def engineering(f):
    H = 176
    im, d = canvas(H); header(d, H, "[05]", "ENGINEERING INTERESTS // SYSTEM MAP", f)
    for x in range(16, 430, 16):
        for y in range(30, 168, 16): d.point((x, y), fill=BRD)
    core = (220, 98)
    nodes = (("BACKEND ARCHITECTURE", 18, 36, CYA), ("DISTRIBUTED SYSTEMS", 296, 36, PUR),
             ("EVENT-DRIVEN SYSTEMS", 18, 140, PNK), ("DATABASE ENGINEERING", 296, 140, GRN),
             ("AI INTEGRATION", 168, 148, CYA))
    for i, (s, x, y, c) in enumerate(nodes):
        w = 126 if i < 4 else 104
        if i < 4:
            sx = x+w//2; sy = y+20 if y < 90 else y
            path = [(sx, sy), (sx, 98), core]
        else:
            path = [(220, 148), core]
        d.line(path, fill=BRD)
        packet(d, path, f/N + i*.2, c, 4)
    for i, (s, x, y, c) in enumerate(nodes):
        w = 126 if i < 4 else 104
        box(d, x, y, w, 20, SURF, c); text(d, x+w//2-width(s)//2, y+7, s)
    box(d, 190, 78, 60, 40, BG, PUR)
    for i in range(6):
        for yy in (74, 118): box(d, 195+i*9, yy, 3, 4, MUT)
    text(d, 220-width("JVM")//2, 87, "JVM", TXT); text(d, 220-width("CORE")//2, 101, "CORE", CYA)
    return im

def divider(f):
    H = 20
    im, d = canvas(H)
    d.line([0, 15, W, 15], fill=BRD)
    for x in range(0, W, 12): box(d, x, 17, 6, 2, SURF)
    for k in range(3):
        packet(d, [(0,15), (W,15)], f/N/1 + k/3, (PUR, CYA, GRN)[k], 3)
    x = int(f * (W+20) / N) - 10      # crosses the screen once per loop
    bot(d, x, 3, (f//2) % 2)
    return im

def footer(f):
    H = 150
    im, d = canvas(H)
    KEEPOUT[:] = [(60, 12, 380, 84)]
    stars(d, f, 4, 4, 435, 90, 50, 11)
    s = "GAME NEVER OVER."; text(d, 220-width(s, 3)//2, 18, s, TXT, 3, shadow="#4C3D8F")
    s = "KEEP BUILDING.";  text(d, 220-width(s, 2)//2, 48, s, CYA, 2)
    s = "INSERT COIN TO CONTINUE..."
    text(d, 220-width(s)//2, 72, s, PNK if f % 12 < 8 else BRD)
    d.line([0, 130, W, 130], fill=PUR)
    for x in range(-(f*2 % 16), W, 16): box(d, x, 136, 8, 3, BRD)
    # arcade cabinet
    box(d, 370, 86, 34, 44, SURF, PUR); box(d, 375, 92, 24, 17, BG, CYA)
    box(d, 380, 96+int(4*math.sin(2*math.pi*f/N)), 4, 4, GRN)
    box(d, 378, 115, 4, 4, PNK); box(d, 388, 115, 4, 4, CYA)
    # coin and walking character
    cw = (6, 4, 2, 4)[(f//3) % 4]
    box(d, 332-cw//2, 102, cw, 8, PNK)
    x = int(f * (W+20) / N) - 10
    bot(d, x, 118, (f//2) % 2)
    scanlines(im, f)
    return im

def avatar(f):
    im, d = canvas(96, 88)
    avatar_card(im, d, 12, 12, f, 1)
    box(d, 12, 87, 5, 5, GRN if f % 16 < 11 else BRD); text(d, 22, 86, "PLAYER 01", GRN)
    return im

# ---------- export ----------
def to_svg(im, path, title, portrait_box=None):
    """Merge equal-coloured pixel runs into one path per colour."""
    w, h = im.size; px = im.load(); runs = {}
    for y in range(h):
        x = 0
        while x < w:
            c, x0 = px[x, y], x
            while x < w and px[x, y] == c: x += 1
            runs.setdefault("#%02x%02x%02x" % c, []).append((x0, y, x-x0, 1))
    s = Svg(w, h, title)
    bg = max(runs, key=lambda k: sum(r[2] for r in runs[k]))
    s.rect(0, 0, w, h, bg)
    s.paths += [(c, r) for c, r in runs.items() if c != bg]
    s.save(path)
    if portrait_box and PORTRAIT.exists():
        x, y, pw, ph = portrait_box
        encoded = base64.b64encode(PORTRAIT.read_bytes()).decode("ascii")
        svg = Path(path).read_text()
        overlay = (
            f'<defs><clipPath id="portrait-crop"><rect x="{x}" y="{y}" '
            f'width="{pw}" height="{ph}"/></clipPath></defs>'
            f'<image href="data:image/png;base64,{encoded}" x="{x}" y="{y}" '
            f'width="{pw}" height="{ph}" preserveAspectRatio="xMidYMid slice" '
            f'clip-path="url(#portrait-crop)"/>'
        )
        Path(path).write_text(svg.replace("</svg>", overlay + "</svg>"))

def full_resolution_avatar_svg():
    if not PORTRAIT.exists():
        return
    with Image.open(PORTRAIT) as portrait:
        w, h = portrait.size
    encoded = base64.b64encode(PORTRAIT.read_bytes()).decode("ascii")
    (A / "character" / "avatar.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img"><title>Player 01 pixel avatar</title>'
        f'<image href="data:image/png;base64,{encoded}" width="{w}" height="{h}" '
        f'preserveAspectRatio="xMidYMid meet"/></svg>\n')

def export(fn, folder, name, title, still=0, svg=True, png=False, portrait_box=None):
    frames = [fn(f).resize((fn(0).width*2, fn(0).height*2), Image.NEAREST) for f in range(N)]
    if portrait_box and PORTRAIT.exists():
        x, y, pw, ph = portrait_box
        with Image.open(PORTRAIT) as portrait:
            full_res_portrait = ImageOps.fit(
                portrait.convert("RGB"), (pw*2, ph*2), Image.Resampling.LANCZOS,
                centering=(0.5, 0.5))
        for frame in frames:
            frame.paste(full_res_portrait, (x*2, y*2))
    # one shared palette for the whole loop = no colour flicker between frames
    strip = Image.new("RGB", (frames[0].width, frames[0].height*N))
    for i, fr in enumerate(frames): strip.paste(fr, (0, i*fr.height))
    pal = strip.quantize(colors=255, method=Image.Quantize.MAXCOVERAGE if len(strip.getcolors(10**6)) > 255
                         else Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [fr.quantize(palette=pal, dither=Image.Dither.NONE) for fr in frames]
    out = A / folder
    q[0].save(out / f"{name}.gif", save_all=True, append_images=q[1:], duration=MS, loop=0, optimize=True, disposal=1)
    if svg: to_svg(fn(still), out / f"{name}.svg", title, portrait_box)
    if png: frames[still].save(out / f"{name}-static.png", optimize=True)

def button(name, label, c):
    im, d = canvas(28, 120)
    panel(d, 0, 0, 120, 28, c, SURF)
    s = f"> {label}"; text(d, 60-width(s)//2, 11, s, TXT)
    to_svg(im, A / "footer" / f"btn-{name}.svg", label)

def readme_copy(name, title, description, technologies=None):
    """Render README captions with the same bitmap font used in the artwork."""
    desc = textwrap.wrap(f"{title}: {description}".upper(), width=68)
    tech = textwrap.wrap(technologies.upper(), width=68) if technologies else []
    height = 16 + len(desc) * 9 + len(tech) * 9
    s = Svg(W, height, f"{title}: {description}")
    s.rect(0, 0, W, height, BG2)
    s.rect(0, 0, W, 1, BRD)
    s.rect(0, height-1, W, 1, BRD)
    y = 5
    for line in desc:
        s.text(10, y, line, TXT); y += 9
    if tech:
        y += 2
        for line in tech:
            s.text(10, y, line, MUT); y += 9
    out = A / "readme"
    out.mkdir(parents=True, exist_ok=True)
    s.save(out / f"{name}.svg")

def readme_label(name, label, color=PUR, align="center"):
    """Render a linked README label as pixel text instead of browser text."""
    s = Svg(W, 18, label)
    s.rect(0, 0, W, 18, BG)
    x = (W-width(label))//2 if align == "center" else W-width(label)-8
    s.text(x, 5, label, color)
    out = A / "readme"
    out.mkdir(parents=True, exist_ok=True)
    s.save(out / f"{name}.svg")

def readme_button(name, label, color):
    """Render a README link button at its intended display size."""
    im, d = canvas(28, 120)
    panel(d, 0, 0, 120, 28, color, SURF)
    s = f"> {label}"; text(d, 60-width(s)//2, 11, s, TXT)
    out = A / "readme"
    out.mkdir(parents=True, exist_ok=True)
    to_svg(im, out / f"{name}.svg", label)

if __name__ == "__main__":
    S = 18   # frame used for stills: every element visible
    export(hero, "hero", "hero", "Aryan Raj, Java Backend Developer. Building systems that stay correct under pressure.", S, png=True,
           portrait_box=(16, 38, 64, 72))
    export(avatar, "character", "avatar", "Player 01 avatar", 1, png=True)
    full_resolution_avatar_svg()
    export(profile, "sections", "player-profile", "Character profile", 2,
           portrait_box=(17, 34, 64, 72))
    export(tech, "sections", "tech-arsenal", "Tech arsenal", 2)
    export(engineering, "sections", "engineering", "Engineering interests", 2)
    export(divider, "sections", "section-divider", "Section divider", 12)
    export(ledger, "projects", "double-ledger", "Mission 01: Double Ledger", S)
    export(syncora, "projects", "syncora", "Mission 02: Syncora", 6)
    export(rag, "projects", "rag-chatbot", "Mission 03: RAG Chatbot", S)
    export(footer, "footer", "footer", "Game never over. Keep building. Insert coin to continue.", 2)
    for n, l, c in (("github", "GITHUB", PUR), ("linkedin", "LINKEDIN", CYA), ("portfolio", "PORTFOLIO", GRN)):
        button(n, l, c)
    readme_label("role", "JAVA BACKEND DEVELOPER / SOFTWARE ENGINEER", CYA)
    readme_copy("double-ledger", "Double Ledger",
        "an immutable double-entry ledger and payment backend focused on transaction correctness, payment idempotency and secure financial operations",
        "Java 21 / Spring Boot / PostgreSQL / Spring Security / JWT / React / TypeScript")
    readme_copy("syncora", "Syncora",
        "a real-time collaboration platform exploring event-driven architecture",
        "Spring Boot / Apache Kafka")
    readme_copy("rag-chatbot", "RAG Chatbot",
        "a document-based AI assistant using retrieval-augmented generation",
        "Spring AI / PostgreSQL / pgvector")
    readme_label("live-contribution-graph", "LIVE CONTRIBUTION GRAPH ON GITHUB", CYA, "right")
    readme_button("repository", "REPOSITORY", GRN)
    readme_button("live-demo", "LIVE DEMO", CYA)
    print("built", "(placeholder portrait)" if IS_PLACEHOLDER else "(custom portrait)")

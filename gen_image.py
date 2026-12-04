#!/usr/bin/env python3
"""Deterministic editorial infographic: THE WORLD IN ONE DAY (2026-12-04).

Renders a 1024x1024 newspaper-style front page with six story cards and
writes it to entry.png (or the path given as argv[1]). No network, no
randomness: every element is placed at fixed coordinates.
"""

import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, FancyArrowPatch, Polygon, Rectangle

# ---------------------------------------------------------------- palette
PAPER = "#f4efe6"
CARD = "#fbf8f1"
INK = "#22201c"
INK_SOFT = "#4a443c"
RED = "#c0392b"

SIZE = 1024
W, H = SIZE, SIZE

def track(text, gap="\u2009"):
    """Letterspaced small-caps style tracking."""
    return gap.join(list(text.upper()))

# ---------------------------------------------------------------- figure
fig = plt.figure(figsize=(SIZE / 100, SIZE / 100), dpi=100)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.set_axis_off()
ax.set_facecolor(PAPER)
fig.patch.set_facecolor(PAPER)

# ================================================================ header
# kicker
ax.text(SIZE / 2, 1000, track("Crypto shock, a grilling, a leaked call"),
        ha="center", va="center", fontsize=12, color=RED, fontweight="bold")

# main title
ax.text(SIZE / 2, 948, "THE WORLD IN ONE DAY",
        ha="center", va="center", fontsize=46, color=INK, fontweight="bold")

# double rule
for y, lw in ((918, 2.0), (913, 1.0)):
    ax.plot([64, SIZE - 64], [y, y], color=INK, lw=lw, solid_capstyle="butt")

# date line, with red square ornaments at the rule ends (clear of the text)
ax.text(SIZE / 2, 886, track("Friday, December 4, 2026"),
        ha="center", va="center", fontsize=13, color=INK_SOFT)
for x in (64, SIZE - 72):
    ax.add_patch(Rectangle((x, 882), 8, 8, facecolor=RED, edgecolor="none"))

# ================================================================ cards
CARD_W, CARD_H, GAP_X, GAP_Y = 302, 348, 21, 24
X0 = 38
ROW_TOPS = [832, 460]          # y of the top edge of each row of cards
COL_XS = [X0, X0 + CARD_W + GAP_X, X0 + 2 * (CARD_W + GAP_X)]

STORIES = [
    {
        "no": "01",
        "headline": "CRYPTO PANIC",
        "tag": "MARKETS",
        "lines": ["Bitcoin nears $50,000, a 2-year low", "as AI code fears push cash to gold"],
        "icon": "coin",
    },
    {
        "no": "02",
        "headline": "NVIDIA ON THE HILL",
        "tag": "TECH",
        "lines": ["Huang grilled by both parties", "over chips, curbs, affair scandal"],
        "icon": "capitol",
    },
    {
        "no": "03",
        "headline": "CALL LEAK ROW",
        "tag": "DIPLOMACY",
        "lines": ["Russia summons UK, French envoys", "over a call both sides call fake"],
        "icon": "dove",
    },
    {
        "no": "04",
        "headline": "SHADOW FLEET HUNT",
        "tag": "SANCTIONS",
        "lines": ["40 nations meet in Paris to tighten", "the screws on 1,300 Russian tankers"],
        "icon": "ship",
    },
    {
        "no": "05",
        "headline": "EL NINO PEAKS",
        "tag": "CLIMATE",
        "lines": ["WMO: strongest event since 1950,", "to hold peak until at least March"],
        "icon": "globe",
    },
    {
        "no": "06",
        "headline": "RECORD SWIM",
        "tag": "SPORT",
        "lines": ["Zhang Zhanshuo breaks 400 free WR", "at 3:31.81; Tang Qianting adds gold"],
        "icon": "stopwatch",
    },
]

# ------------------------------------------------------------- icons
def icon_coin(cx, cy):
    """Bitcoin sliding down a red trend line."""
    ax.add_patch(Circle((cx + 14, cy + 22), 30, facecolor=PAPER, edgecolor=INK, lw=2.6))
    ax.text(cx + 14, cy + 22, "B", ha="center", va="center",
            fontsize=26, color=RED, fontweight="bold")
    ax.plot([cx - 40, cx - 24, cx - 34, cx - 18],
            [cy + 34, cy + 16, cy + 6, cy - 26], color=RED, lw=3,
            solid_capstyle="round", solid_joinstyle="round")
    ax.add_patch(Polygon([(cx - 18, cy - 26), (cx - 32, cy - 22), (cx - 22, cy - 12)],
                         closed=True, facecolor=RED, edgecolor="none"))
    for off in (-40, -48):
        xs = [cx + x for x in range(-36, 36, 5)]
        ys = [cy + off + (4 if ((x + cx) // 10) % 2 == 0 else 0) for x in range(-36, 36, 5)]
        ax.plot(xs, ys, color=INK, lw=1.8, solid_capstyle="round")

def icon_capitol(cx, cy):
    """Capitol dome on columns."""
    ax.add_patch(Circle((cx, cy + 30), 14, facecolor=RED, edgecolor="none"))
    ax.add_patch(Polygon([(cx - 34, cy + 16), (cx + 34, cy + 16), (cx + 20, cy + 2), (cx - 20, cy + 2)],
                         closed=True, facecolor=INK, edgecolor="none"))
    ax.add_patch(Rectangle((cx - 40, cy - 6), 80, 8, facecolor=INK, edgecolor="none"))
    for dx in (-28, -12, 4, 20):
        ax.add_patch(Rectangle((cx + dx, cy - 34), 8, 26, facecolor=INK, edgecolor="none"))
    ax.add_patch(Rectangle((cx - 44, cy - 40), 88, 6, facecolor=RED, edgecolor="none"))
    ax.plot([cx, cx], [cy + 44, cy + 54], color=INK, lw=2.4, solid_capstyle="round")
    ax.add_patch(Circle((cx, cy + 56), 3, facecolor=INK, edgecolor="none"))

def icon_dove(cx, cy):
    """Filled dove silhouette flying above an anchor."""
    # anchor (kept low, clear of the bird)
    ax.plot([cx, cx], [cy + 2, cy - 34], color=INK, lw=3, solid_capstyle="round")
    ax.plot([cx - 14, cx + 14], [cy - 10, cy - 10], color=INK, lw=3, solid_capstyle="round")
    ax.add_patch(Circle((cx, cy + 8), 5, facecolor="none", edgecolor=INK, lw=3))
    for side in (-1, 1):
        xs = [cx + side * t for t in (0, 10, 20, 27, 29)]
        ys = [cy - 34, cy - 26, cy - 22, cy - 28, cy - 16]
        ax.plot(xs, ys, color=INK, lw=3, solid_capstyle="round")
    # dove: two wings and a tapered body
    ax.add_patch(Polygon([(cx - 32, cy + 28), (cx - 10, cy + 50), (cx + 2, cy + 30)],
                         closed=True, facecolor=RED, edgecolor="none"))
    ax.add_patch(Polygon([(cx + 2, cy + 30), (cx + 18, cy + 48), (cx + 32, cy + 24)],
                         closed=True, facecolor=RED, edgecolor="none"))
    ax.add_patch(Polygon([(cx - 7, cy + 30), (cx + 11, cy + 30), (cx + 2, cy + 16)],
                         closed=True, facecolor=RED, edgecolor="none"))

def icon_hands(cx, cy):
    """Two clasped hands / handshake."""
    # sleeves
    ax.add_patch(FancyBboxPatch((cx - 46, cy - 2), 20, 18,
                                boxstyle="round,pad=0,rounding_size=4",
                                facecolor=INK, edgecolor="none"))
    ax.add_patch(FancyBboxPatch((cx + 26, cy - 2), 20, 18,
                                boxstyle="round,pad=0,rounding_size=4",
                                facecolor=INK, edgecolor="none"))
    # hands meeting at the centre
    ax.add_patch(FancyBboxPatch((cx - 30, cy + 2), 34, 14,
                                boxstyle="round,pad=0,rounding_size=6",
                                facecolor=RED, edgecolor="none"))
    ax.add_patch(FancyBboxPatch((cx - 4, cy - 14), 34, 14,
                                boxstyle="round,pad=0,rounding_size=6",
                                facecolor=RED, edgecolor="none"))
    # clasped fingers
    for dx in (-2, 6, 14):
        ax.add_patch(Rectangle((cx + dx, cy - 4), 7, 10, facecolor=PAPER, edgecolor=RED, lw=1.4))

def icon_ship(cx, cy):
    """Dark tanker hull riding red-flagged waves."""
    ax.add_patch(Polygon([(cx - 44, cy + 8), (cx + 44, cy + 8), (cx + 32, cy - 12), (cx - 32, cy - 12)],
                         closed=True, facecolor=INK, edgecolor="none"))
    ax.add_patch(Rectangle((cx - 18, cy + 8), 8, 26, facecolor=INK, edgecolor="none"))
    ax.add_patch(Rectangle((cx - 2, cy + 8), 8, 34, facecolor=INK, edgecolor="none"))
    ax.add_patch(Rectangle((cx + 14, cy + 8), 8, 26, facecolor=INK, edgecolor="none"))
    ax.add_patch(Polygon([(cx + 40, cy + 42), (cx + 40, cy + 22), (cx + 22, cy + 26)],
                         closed=True, facecolor=RED, edgecolor="none"))
    ax.plot([cx - 36, cx - 36], [cy + 8, cy + 34], color=RED, lw=2.4, solid_capstyle="round")
    ax.add_patch(Polygon([(cx - 36, cy + 34), (cx - 50, cy + 38), (cx - 36, cy + 42)],
                         closed=True, facecolor=RED, edgecolor="none"))
    for off in (-30, -40):
        xs = [cx + x for x in range(-38, 39, 5)]
        ys = [cy + off + (4 if ((x + cx) // 10) % 2 == 0 else 0) for x in range(-38, 39, 5)]
        ax.plot(xs, ys, color=INK, lw=1.8, solid_capstyle="round")

def icon_globe(cx, cy):
    """Cracked globe."""
    ax.add_patch(Circle((cx, cy), 40, facecolor=PAPER, edgecolor=INK, lw=2.6))
    ax.add_patch(Ellipse((cx, cy), 22, 80, facecolor="none", edgecolor=INK, lw=1.6))
    ax.plot([cx - 40, cx + 40], [cy, cy], color=INK, lw=1.6)
    crack = [(cx + 6, cy + 40), (cx - 6, cy + 22), (cx + 8, cy + 10),
             (cx - 2, cy - 6), (cx + 10, cy - 24), (cx + 2, cy - 40)]
    ax.plot([p[0] for p in crack], [p[1] for p in crack], color=RED, lw=2.6,
            solid_capstyle="round", solid_joinstyle="round")

def icon_stopwatch(cx, cy):
    """Stopwatch with a splash of record water."""
    ax.add_patch(Circle((cx, cy - 2), 36, facecolor=PAPER, edgecolor=INK, lw=3))
    ax.add_patch(Rectangle((cx - 7, cy + 34), 14, 10, facecolor=INK, edgecolor="none"))
    ax.plot([cx, cx + 16], [cy - 2, cy - 20], color=RED, lw=3, solid_capstyle="round")
    ax.plot([cx, cx - 12], [cy - 2, cy - 12], color=INK, lw=2.4, solid_capstyle="round")
    for ang in (0, 90, 180, 270):
        import math
        r = math.radians(ang)
        ax.plot([cx + 26 * math.cos(r), cx + 32 * math.cos(r)],
                [cy - 2 + 26 * math.sin(r), cy - 2 + 32 * math.sin(r)], color=INK, lw=2)
    for dx, dy in ((-44, 24), (-52, 8), (46, 20), (52, 2)):
        ax.add_patch(Circle((cx + dx, cy + dy), 4, facecolor=RED, edgecolor="none"))

ICONS = {
    "coin": icon_coin,
    "capitol": icon_capitol,
    "dove": icon_dove,
    "ship": icon_ship,
    "globe": icon_globe,
    "stopwatch": icon_stopwatch,
}

# ------------------------------------------------------------- card loop
for i, (col_x, row_top) in enumerate([(x, t) for t in ROW_TOPS for x in COL_XS]):
    story = STORIES[i]
    # card body + red masthead bar
    ax.add_patch(Rectangle((col_x, row_top - CARD_H), CARD_W, CARD_H,
                           facecolor=CARD, edgecolor=INK, lw=1.5))
    ax.add_patch(Rectangle((col_x, row_top - 10), CARD_W, 10,
                           facecolor=RED, edgecolor="none"))
    # story number, top-left
    ax.text(col_x + 16, row_top - 34, story["no"], ha="left", va="center",
            fontsize=13, color=RED, fontweight="bold")
    ax.plot([col_x + 46, col_x + CARD_W - 16], [row_top - 34, row_top - 34],
            color=INK, lw=0.8, alpha=0.35)

    # icon badge
    bx, by = col_x + CARD_W / 2, row_top - 102
    ax.add_patch(Circle((bx, by), 58, facecolor=PAPER, edgecolor=INK, lw=1.5))
    ICONS[story["icon"]](bx, by)

    # headline (17pt keeps the longest ones clear of the card borders)
    ax.text(bx, row_top - 196, story["headline"], ha="center", va="center",
            fontsize=17, color=INK, fontweight="bold")
    # red accent rule
    ax.add_patch(Rectangle((bx - 24, row_top - 214), 48, 4,
                           facecolor=RED, edgecolor="none"))
    # supporting lines
    ax.text(bx, row_top - 240, story["lines"][0], ha="center", va="center",
            fontsize=11, color=INK_SOFT)
    ax.text(bx, row_top - 258, story["lines"][1], ha="center", va="center",
            fontsize=11, color=INK_SOFT)

    # desk tag, anchoring the card's lower whitespace
    ax.add_patch(Rectangle((col_x + 16, row_top - CARD_H + 20), 8, 8,
                           facecolor=RED, edgecolor="none"))
    ax.text(col_x + 32, row_top - CARD_H + 24, track(story["tag"]),
            ha="left", va="center", fontsize=9, color=INK_SOFT, fontweight="bold")

# ================================================================ footer
ax.add_patch(Rectangle((0, 0), SIZE, 56, facecolor=INK, edgecolor="none"))
ax.add_patch(Rectangle((0, 56), SIZE, 4, facecolor=RED, edgecolor="none"))
ax.text(SIZE / 2, 28, track("Friday, December 4, 2026 · Six stories, one frame"),
        ha="center", va="center", fontsize=11, color=PAPER, fontweight="bold")

# ---------------------------------------------------------------- save
out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
fig.savefig(out, format="png", dpi=100, facecolor=PAPER, metadata={"Software": "gen_image.py"})
print(f"wrote {out}")

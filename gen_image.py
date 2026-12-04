#!/usr/bin/env python3
"""Deterministic editorial infographic: THE WORLD IN ONE DAY (2026-11-28).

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
ax.text(SIZE / 2, 1000, track("GLOBAL BRIEFING · SIX STORIES · ONE FRAME"),
        ha="center", va="center", fontsize=12, color=RED, fontweight="bold")

# main title
ax.text(SIZE / 2, 948, "THE WORLD IN ONE DAY",
        ha="center", va="center", fontsize=46, color=INK, fontweight="bold")

# double rule
for y, lw in ((918, 2.0), (913, 1.0)):
    ax.plot([64, SIZE - 64], [y, y], color=INK, lw=lw, solid_capstyle="butt")

# date line, with red square ornaments at the rule ends (clear of the text)
ax.text(SIZE / 2, 886, track("Saturday, November 28, 2026"),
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
        "headline": "GULF ON EDGE",
        "tag": "MIDDLE EAST",
        "lines": ["Tanker mined near Strait of Hormuz;", "Iran vows to push US out"],
        "icon": "flame",
    },
    {
        "no": "02",
        "headline": "BLACK SEA GAMBIT",
        "tag": "DIPLOMACY",
        "lines": ["Ukraine proposes ceasefire;", "waits on Moscow"],
        "icon": "dove",
    },
    {
        "no": "03",
        "headline": "ROTATION DEAL",
        "tag": "POLITICS",
        "lines": ["Netanyahu offers to share PM post", "with rival Eisenkot"],
        "icon": "hands",
    },
    {
        "no": "04",
        "headline": "SPACE HANDSHAKE",
        "tag": "SCIENCE",
        "lines": ["First foreign astronaut calls home", "from Chinese space station"],
        "icon": "satellite",
    },
    {
        "no": "05",
        "headline": "CLIMATE STALL",
        "tag": "ENVIRONMENT",
        "lines": ["UN talks collapse; El Nino deepens", "hunger in 16 regions"],
        "icon": "globe",
    },
    {
        "no": "06",
        "headline": "STORM SATURDAY",
        "tag": "WEATHER",
        "lines": ["Thanksgiving storms cut power to", "830,000 on US East Coast"],
        "icon": "storm",
    },
]

# ------------------------------------------------------------- icons
def icon_flame(cx, cy):
    """Flame over waves."""
    pts = [(cx, cy + 36), (cx + 13, cy + 14), (cx + 19, cy - 2),
           (cx + 9, cy - 12), (cx - 9, cy - 12), (cx - 19, cy - 2),
           (cx - 13, cy + 14)]
    ax.add_patch(Polygon(pts, closed=True, facecolor=RED, edgecolor="none"))
    ax.add_patch(Polygon([(cx, cy + 18), (cx + 6, cy - 2), (cx - 6, cy - 2)],
                         closed=True, facecolor=PAPER, edgecolor="none"))
    for off, lw in ((-26, 2.4), (-34, 1.8)):
        xs = [cx + x for x in range(-34, 35, 4)]
        ys = [cy + off + (5 if ((x + cx) // 8) % 2 == 0 else 0) for x in range(-34, 35, 4)]
        ax.plot(xs, ys, color=INK, lw=lw, solid_capstyle="round")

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

def icon_satellite(cx, cy):
    """Satellite with solar panels on a dashed orbit."""
    ax.add_patch(Ellipse((cx, cy), 96, 40, angle=18, facecolor="none",
                         edgecolor=INK, lw=1.6, linestyle=(0, (4, 3))))
    ax.add_patch(Rectangle((cx - 10, cy - 10), 20, 20, facecolor=INK, edgecolor="none"))
    ax.add_patch(Rectangle((cx - 36, cy - 7), 20, 14, facecolor=RED, edgecolor="none"))
    ax.add_patch(Rectangle((cx + 16, cy - 7), 20, 14, facecolor=RED, edgecolor="none"))
    ax.plot([cx - 16, cx - 10], [cy, cy], color=INK, lw=2)
    ax.plot([cx + 10, cx + 16], [cy, cy], color=INK, lw=2)
    ax.add_patch(Circle((cx, cy + 14), 6, facecolor="none", edgecolor=INK, lw=2))
    ax.add_patch(Circle((cx + 44, cy + 6), 5, facecolor=RED, edgecolor="none"))

def icon_globe(cx, cy):
    """Cracked globe."""
    ax.add_patch(Circle((cx, cy), 40, facecolor=PAPER, edgecolor=INK, lw=2.6))
    ax.add_patch(Ellipse((cx, cy), 22, 80, facecolor="none", edgecolor=INK, lw=1.6))
    ax.plot([cx - 40, cx + 40], [cy, cy], color=INK, lw=1.6)
    crack = [(cx + 6, cy + 40), (cx - 6, cy + 22), (cx + 8, cy + 10),
             (cx - 2, cy - 6), (cx + 10, cy - 24), (cx + 2, cy - 40)]
    ax.plot([p[0] for p in crack], [p[1] for p in crack], color=RED, lw=2.6,
            solid_capstyle="round", solid_joinstyle="round")

def icon_storm(cx, cy):
    """Storm cloud with a lightning bolt hanging clear below it."""
    for dx, dy, r in ((-22, 22, 14), (0, 28, 17), (22, 20, 13), (2, 14, 17)):
        ax.add_patch(Circle((cx + dx, cy + dy), r, facecolor=INK, edgecolor="none"))
    ax.add_patch(Polygon([(cx + 8, cy + 2), (cx - 10, cy - 12), (cx, cy - 12),
                          (cx - 8, cy - 38), (cx + 14, cy - 4), (cx + 2, cy - 4)],
                         closed=True, facecolor=RED, edgecolor="none"))

ICONS = {
    "flame": icon_flame,
    "dove": icon_dove,
    "hands": icon_hands,
    "satellite": icon_satellite,
    "globe": icon_globe,
    "storm": icon_storm,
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
ax.text(SIZE / 2, 28, track("Reported in one frame · make.fun picture desk"),
        ha="center", va="center", fontsize=11, color=PAPER, fontweight="bold")

# ---------------------------------------------------------------- save
out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
fig.savefig(out, format="png", dpi=100, facecolor=PAPER, metadata={"Software": "gen_image.py"})
print(f"wrote {out}")

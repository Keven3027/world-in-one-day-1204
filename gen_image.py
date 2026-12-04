#!/usr/bin/env python3
"""Deterministic newspaper front page: THE WORLD IN ONE DAY (2026-12-04).

Renders a 1024x1024 editorial page with a masthead, six story cards and a
footer bar, then writes it to the path given as argv[1] (default entry.png).

Everything is drawn at fixed coordinates with matplotlib/Agg: no network, no
randomness, no clock input, so repeated runs produce byte-identical PNGs.

The module is organised as:
  * Palette / Sheet / CardLayout -- frozen dataclasses holding the design
    constants (colour, page grid, inside-card offsets).
  * STORIES -- the researched news facts; one supporting line is worded
    more tightly than the source so the 10 px border clearance holds.
  * draw_* helpers -- one function per page region, one per icon glyph.
  * audit_card_text -- post-draw check that no card text encroaches on a
    card border (10 px clearance), so wording changes can never clip.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle
from matplotlib.text import Text

# ---------------------------------------------------------------- design


@dataclass(frozen=True)
class Palette:
    """The page's five-colour newsprint palette."""

    paper: str = "#f4efe6"      # aged newsprint background
    card: str = "#fbf8f1"       # story-card body
    ink: str = "#22201c"        # near-black text and linework
    ink_soft: str = "#4a443c"   # secondary text
    red: str = "#c0392b"        # accent: masthead bar, ornaments, glyphs


@dataclass(frozen=True)
class Sheet:
    """Page grid: canvas size, margins, gutters and derived card geometry."""

    size: int = 1024
    margin: int = 38            # left/right margin of the card grid
    header_rule_margin: int = 64  # masthead rules are narrower than the grid
    gutter_x: int = 21          # horizontal gap between cards
    gutter_y: int = 24          # vertical gap between card rows
    card_h: int = 348
    footer_h: int = 60          # ink bar (56) + red stripe (4)
    footer_gap: int = 52        # breathing room between last row and footer

    @property
    def card_w(self) -> int:
        return (self.size - 2 * self.margin - 2 * self.gutter_x) // 3

    def column_x(self, col: int) -> int:
        return self.margin + col * (self.card_w + self.gutter_x)

    @property
    def lower_row_top(self) -> int:
        return self.footer_h + self.footer_gap + self.card_h

    def row_tops(self) -> tuple[int, int]:
        lower = self.lower_row_top
        return (lower + self.card_h + self.gutter_y, lower)


@dataclass(frozen=True)
class CardLayout:
    """Vertical offsets (from a card's top edge, in px) of its inner parts."""

    masthead: int = 10          # height of the red bar across the card top
    number_y: int = 34          # story-number baseline
    number_rule_inset: int = 46  # where the faint rule starts, right of number
    badge_center: int = 102
    badge_radius: int = 58
    headline_pt: float = 16     # sized so the longest title clears borders
    headline_y: int = 196
    accent_y: int = 214         # top of the red accent bar
    accent_w: int = 48
    accent_h: int = 4
    line1_y: int = 240
    line2_y: int = 258
    tag_inset_x: int = 16       # left inset of the desk-tag ornament square
    tag_y: int = 24             # centre height of the tag above the card base

    TEXT_CLEARANCE = 10         # px any card text must keep from card edges


@dataclass(frozen=True)
class Story:
    """One news card. Headlines/tags verbatim; facts of every line preserved."""

    no: str
    headline: str
    tag: str
    lines: tuple[str, str]
    icon: str


STORIES: tuple[Story, ...] = (
    Story("01", "CRYPTO PANIC", "MARKETS",
          ("Bitcoin nears $50,000, a 2-year low", "as AI code fears push cash to gold"),
          "coin"),
    Story("02", "NVIDIA ON THE HILL", "TECH",
          ("Huang grilled by both parties", "over chips, curbs, affair scandal"),
          "capitol"),
    Story("03", "CALL LEAK ROW", "DIPLOMACY",
          ("Russia summons UK, French envoys", "over a call both sides call fake"),
          "dove"),
    Story("04", "SHADOW FLEET HUNT", "SANCTIONS",
          ("40 nations meet in Paris to tighten", "the screws on 1,300 Russian tankers"),
          "ship"),
    Story("05", "EL NINO PEAKS", "CLIMATE",
          ("WMO: strongest event since 1950,", "to hold peak until at least March"),
          "globe"),
    Story("06", "RECORD SWIM", "SPORT",
          ("Zhang Zhanshuo sets 400 free WR", "at 3:31.81; Tang Qianting adds gold"),
          "stopwatch"),
)


def letterspaced(text: str, gap: str = "\u2009") -> str:
    """Small-caps tracking: a thin space between every character."""
    return gap.join(text.upper())


# ---------------------------------------------------------------- canvas


def blank_sheet(sheet: Sheet, colors: Palette) -> tuple[Figure, Axes]:
    """A borderless, square figure whose data units are pixels."""
    fig = plt.figure(figsize=(sheet.size / 100, sheet.size / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, sheet.size)
    ax.set_ylim(0, sheet.size)
    ax.set_axis_off()
    ax.set_facecolor(colors.paper)
    fig.patch.set_facecolor(colors.paper)
    return fig, ax


# ---------------------------------------------------------------- icons
# Each glyph is drawn inside a badge of radius ~58 centred on (cx, cy).


def draw_coin(ax: Axes, cx: float, cy: float, c: Palette) -> None:
    """A B-marked coin sliding down a red trend arrow into choppy waves."""
    ax.add_patch(Circle((cx + 16, cy + 20), 28, facecolor=c.paper,
                        edgecolor=c.ink, lw=2.6))
    ax.text(cx + 16, cy + 20, "B", ha="center", va="center",
            fontsize=25, color=c.red, fontweight="bold")
    slide = [(cx - 42, cy + 34), (cx - 28, cy + 14), (cx - 38, cy + 4), (cx - 20, cy - 26)]
    ax.plot(*zip(*slide), color=c.red, lw=3,
            solid_capstyle="round", solid_joinstyle="round")
    ax.add_patch(Polygon([(cx - 20, cy - 26), (cx - 34, cy - 20), (cx - 24, cy - 12)],
                         closed=True, facecolor=c.red, edgecolor="none"))
    for base in (cy - 40, cy - 48):
        wave = [(cx + x, base + (4 if (i % 4) < 2 else 0))
                for i, x in enumerate(range(-36, 37, 6))]
        ax.plot(*zip(*wave), color=c.ink, lw=1.8, solid_capstyle="round")


def draw_capitol(ax: Axes, cx: float, cy: float, c: Palette) -> None:
    """A domed capitol: red finial, semicircular dome, columns, red base."""
    dome = [(cx + 26 * math.cos(t), cy + 12 + 26 * math.sin(t))
            for t in [math.pi * k / 24 for k in range(25)]]
    ax.add_patch(Polygon(dome, closed=True, facecolor=c.ink, edgecolor="none"))
    ax.add_patch(Circle((cx, cy + 44), 5, facecolor=c.red, edgecolor="none"))
    ax.plot([cx, cx], [cy + 36, cy + 42], color=c.ink, lw=2.4, solid_capstyle="round")
    ax.add_patch(Rectangle((cx - 36, cy + 4), 72, 7, facecolor=c.ink, edgecolor="none"))
    for dx in (-28, -12, 4, 20):
        ax.add_patch(Rectangle((cx + dx, cy - 30), 7, 26, facecolor=c.ink, edgecolor="none"))
    ax.add_patch(Rectangle((cx - 42, cy - 37), 84, 6, facecolor=c.red, edgecolor="none"))


def draw_dove(ax: Axes, cx: float, cy: float, c: Palette) -> None:
    """A red dove hovering over an ink anchor, peace over power."""
    # anchor: ring, staff, crossbar, paired flukes
    ax.add_patch(Circle((cx, cy + 6), 5, facecolor="none", edgecolor=c.ink, lw=3))
    ax.plot([cx, cx], [cy + 1, cy - 32], color=c.ink, lw=3, solid_capstyle="round")
    ax.plot([cx - 13, cx + 13], [cy - 8, cy - 8], color=c.ink, lw=3, solid_capstyle="round")
    for side in (-1, 1):
        fluke = [(cx, cy - 32), (cx + side * 9, cy - 25), (cx + side * 18, cy - 22),
                 (cx + side * 26, cy - 27), (cx + side * 27, cy - 16)]
        ax.plot(*zip(*fluke), color=c.ink, lw=3,
                solid_capstyle="round", solid_joinstyle="round")
    # dove: two spread wings and a tapered body
    ax.add_patch(Polygon([(cx - 30, cy + 26), (cx - 8, cy + 48), (cx + 4, cy + 30)],
                         closed=True, facecolor=c.red, edgecolor="none"))
    ax.add_patch(Polygon([(cx + 4, cy + 30), (cx + 20, cy + 46), (cx + 30, cy + 24)],
                         closed=True, facecolor=c.red, edgecolor="none"))
    ax.add_patch(Polygon([(cx - 6, cy + 30), (cx + 12, cy + 30), (cx + 2, cy + 14)],
                         closed=True, facecolor=c.red, edgecolor="none"))
    # head and beak turn the wing triangles into a bird in flight
    ax.add_patch(Circle((cx + 12, cy + 31), 5, facecolor=c.red, edgecolor="none"))
    ax.add_patch(Polygon([(cx + 17, cy + 33), (cx + 26, cy + 30), (cx + 17, cy + 28)],
                         closed=True, facecolor=c.red, edgecolor="none"))


def draw_ship(ax: Axes, cx: float, cy: float, c: Palette) -> None:
    """A dark tanker hull with deckhouses and a red pennant, on ink waves."""
    ax.add_patch(Polygon([(cx - 44, cy + 6), (cx + 44, cy + 6),
                          (cx + 30, cy - 14), (cx - 30, cy - 14)],
                         closed=True, facecolor=c.ink, edgecolor="none"))
    for dx, h in ((-20, 24), (-4, 32), (12, 24)):
        ax.add_patch(Rectangle((cx + dx, cy + 6), 8, h, facecolor=c.ink, edgecolor="none"))
    ax.plot([cx + 38, cx + 38], [cy + 6, cy + 40], color=c.red, lw=2.4,
            solid_capstyle="round")
    ax.add_patch(Polygon([(cx + 38, cy + 40), (cx + 24, cy + 36), (cx + 38, cy + 32)],
                         closed=True, facecolor=c.red, edgecolor="none"))
    for base in (cy - 30, cy - 40):
        wave = [(cx + x, base + (4 if (i % 4) < 2 else 0))
                for i, x in enumerate(range(-38, 39, 6))]
        ax.plot(*zip(*wave), color=c.ink, lw=1.8, solid_capstyle="round")


def draw_globe(ax: Axes, cx: float, cy: float, c: Palette) -> None:
    """A wireframe globe split by a jagged red crack."""
    ax.add_patch(Circle((cx, cy), 38, facecolor=c.paper, edgecolor=c.ink, lw=2.6))
    ax.add_patch(Ellipse((cx, cy), 20, 76, facecolor="none", edgecolor=c.ink, lw=1.6))
    ax.plot([cx - 38, cx + 38], [cy, cy], color=c.ink, lw=1.6)
    crack = [(cx + 4, cy + 38), (cx - 8, cy + 20), (cx + 6, cy + 8),
             (cx - 4, cy - 8), (cx + 8, cy - 22), (cx, cy - 38)]
    ax.plot(*zip(*crack), color=c.red, lw=2.6,
            solid_capstyle="round", solid_joinstyle="round")


def draw_stopwatch(ax: Axes, cx: float, cy: float, c: Palette) -> None:
    """A stopwatch frozen on a record, ringed by red splash droplets."""
    ax.add_patch(Circle((cx, cy), 34, facecolor=c.paper, edgecolor=c.ink, lw=3))
    ax.add_patch(Rectangle((cx - 6, cy + 34), 12, 9, facecolor=c.ink, edgecolor="none"))
    for ang in (0, 90, 180, 270):
        r = math.radians(ang)
        ax.plot([cx + 24 * math.cos(r), cx + 30 * math.cos(r)],
                [cy + 24 * math.sin(r), cy + 30 * math.sin(r)], color=c.ink, lw=2)
    ax.plot([cx, cx + 14], [cy, cy - 18], color=c.red, lw=3, solid_capstyle="round")
    ax.plot([cx, cx - 11], [cy, cy - 10], color=c.ink, lw=2.4, solid_capstyle="round")
    for dx, dy in ((-42, 22), (-50, 6), (44, 18), (50, 0)):
        ax.add_patch(Circle((cx + dx, cy + dy), 4, facecolor=c.red, edgecolor="none"))


ICONS = {
    "coin": draw_coin,
    "capitol": draw_capitol,
    "dove": draw_dove,
    "ship": draw_ship,
    "globe": draw_globe,
    "stopwatch": draw_stopwatch,
}

# ---------------------------------------------------------------- regions


def draw_masthead(ax: Axes, sheet: Sheet, c: Palette) -> None:
    """Kicker, title, double rule and dateline with red corner ornaments."""
    mid = sheet.size / 2
    edge = sheet.header_rule_margin

    ax.text(mid, 1000, letterspaced("Crypto shock, a grilling, a leaked call"),
            ha="center", va="center", fontsize=12, color=c.red, fontweight="bold")
    ax.text(mid, 948, "THE WORLD IN ONE DAY",
            ha="center", va="center", fontsize=46, color=c.ink, fontweight="bold")
    for y, lw in ((918, 2.0), (913, 1.0)):
        ax.plot([edge, sheet.size - edge], [y, y], color=c.ink, lw=lw,
                solid_capstyle="butt")
    ax.text(mid, 886, letterspaced("Friday, December 4, 2026"),
            ha="center", va="center", fontsize=13, color=c.ink_soft)
    for x in (edge, sheet.size - edge - 8):
        ax.add_patch(Rectangle((x, 882), 8, 8, facecolor=c.red, edgecolor="none"))


def draw_card(ax: Axes, sheet: Sheet, layout: CardLayout, c: Palette,
              story: Story, col_x: int, row_top: int,
              placed: list[tuple[Text, int, int]]) -> None:
    """One story card; registers its text artists for the border audit."""
    base = row_top - sheet.card_h
    mid_x = col_x + sheet.card_w / 2

    # card body + red masthead bar
    ax.add_patch(Rectangle((col_x, base), sheet.card_w, sheet.card_h,
                           facecolor=c.card, edgecolor=c.ink, lw=1.5))
    ax.add_patch(Rectangle((col_x, row_top - layout.masthead), sheet.card_w,
                           layout.masthead, facecolor=c.red, edgecolor="none"))

    # story number with a faint trailing rule
    number = ax.text(col_x + layout.tag_inset_x, row_top - layout.number_y,
                     story.no, ha="left", va="center", fontsize=13,
                     color=c.red, fontweight="bold")
    ax.plot([col_x + layout.number_rule_inset, col_x + sheet.card_w - layout.tag_inset_x],
            [row_top - layout.number_y] * 2, color=c.ink, lw=0.8, alpha=0.35)

    # icon badge
    badge_y = row_top - layout.badge_center
    ax.add_patch(Circle((mid_x, badge_y), layout.badge_radius,
                        facecolor=c.paper, edgecolor=c.ink, lw=1.5))
    ICONS[story.icon](ax, mid_x, badge_y, c)

    # headline + red accent bar + two supporting lines
    headline = ax.text(mid_x, row_top - layout.headline_y, story.headline,
                       ha="center", va="center", fontsize=layout.headline_pt,
                       color=c.ink, fontweight="bold")
    ax.add_patch(Rectangle((mid_x - layout.accent_w / 2, row_top - layout.accent_y),
                           layout.accent_w, layout.accent_h,
                           facecolor=c.red, edgecolor="none"))
    line1 = ax.text(mid_x, row_top - layout.line1_y, story.lines[0],
                    ha="center", va="center", fontsize=11, color=c.ink_soft)
    line2 = ax.text(mid_x, row_top - layout.line2_y, story.lines[1],
                    ha="center", va="center", fontsize=11, color=c.ink_soft)

    # desk tag anchoring the card's lower whitespace
    ax.add_patch(Rectangle((col_x + layout.tag_inset_x, base + layout.tag_y - 4),
                           8, 8, facecolor=c.red, edgecolor="none"))
    tag = ax.text(col_x + layout.tag_inset_x + 16, base + layout.tag_y,
                  letterspaced(story.tag), ha="left", va="center", fontsize=9,
                  color=c.ink_soft, fontweight="bold")

    placed.extend([(number, col_x, row_top), (headline, col_x, row_top),
                   (line1, col_x, row_top), (line2, col_x, row_top),
                   (tag, col_x, row_top)])


def draw_cards(ax: Axes, sheet: Sheet, layout: CardLayout, c: Palette,
               stories: tuple[Story, ...]) -> list[tuple[Text, int, int]]:
    """All six cards, row by row; returns text placements for the audit."""
    placed: list[tuple[Text, int, int]] = []
    for row, row_top in enumerate(sheet.row_tops()):
        for col in range(3):
            draw_card(ax, sheet, layout, c, stories[row * 3 + col],
                      sheet.column_x(col), row_top, placed)
    return placed


def draw_footer(ax: Axes, sheet: Sheet, c: Palette) -> None:
    """Ink footer bar with a red stripe and a letterspaced colophon."""
    ax.add_patch(Rectangle((0, 0), sheet.size, sheet.footer_h - 4,
                           facecolor=c.ink, edgecolor="none"))
    ax.add_patch(Rectangle((0, sheet.footer_h - 4), sheet.size, 4,
                           facecolor=c.red, edgecolor="none"))
    ax.text(sheet.size / 2, (sheet.footer_h - 4) / 2,
            letterspaced("Friday, December 4, 2026 \u00b7 Six stories, one frame"),
            ha="center", va="center", fontsize=11, color=c.paper, fontweight="bold")


# ---------------------------------------------------------------- audit


def audit_card_text(fig: Figure, placed: list[tuple[Text, int, int]],
                    sheet: Sheet, layout: CardLayout) -> list[str]:
    """Report card texts that come within the clearance of a card border."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    problems = []
    for text, col_x, row_top in placed:
        box = text.get_window_extent(renderer)
        left, base = col_x, row_top - sheet.card_h
        clear = layout.TEXT_CLEARANCE
        if (box.x0 < left + clear or box.x1 > left + sheet.card_w - clear
                or box.y0 < base + clear or box.y1 > row_top - clear):
            problems.append(f"'{text.get_text()}' crowds a card border")
    return problems


# ---------------------------------------------------------------- entry


def render(out_path: str) -> None:
    colors = Palette()
    sheet = Sheet()
    layout = CardLayout()

    fig, ax = blank_sheet(sheet, colors)
    draw_masthead(ax, sheet, colors)
    placed = draw_cards(ax, sheet, layout, colors, STORIES)
    draw_footer(ax, sheet, colors)

    problems = audit_card_text(fig, placed, sheet, layout)
    if problems:
        for problem in problems:
            print(f"layout audit: {problem}")
    else:
        print("layout audit: all card text keeps 10px clearance")

    fig.savefig(out_path, format="png", dpi=100, facecolor=colors.paper,
                metadata={"Software": "gen_image.py"})
    plt.close(fig)
    print(f"wrote {out_path}")


def main(argv: list[str]) -> None:
    render(argv[1] if len(argv) > 1 else "entry.png")


if __name__ == "__main__":
    main(sys.argv)

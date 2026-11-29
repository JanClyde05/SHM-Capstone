"""Plain black-and-white diagrams for the paper: boxes, flowchart symbols and right-angled arrows.

Coordinates are inches from the top left corner of the figure, y downward, so a figure can be laid out
on paper first. Every figure is saved as a 300 dpi PNG (for the Word file) and as an SVG with live text
(for editing in Inkscape, draw.io or PowerPoint).
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patches

LINE = 0.9
FONT = "Arial"
INK = "black"

plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["font.family"] = FONT
plt.rcParams["font.sans-serif"] = [FONT, "DejaVu Sans"]


class Shape:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    @property
    def top(self):
        return (self.cx, self.y)

    @property
    def bottom(self):
        return (self.cx, self.y + self.h)

    @property
    def left(self):
        return (self.x, self.cy)

    @property
    def right(self):
        return (self.x + self.w, self.cy)

    def at(self, fx, fy):
        """A point at fractions of the width and height (0, 0 is the top left corner)."""
        return (self.x + fx * self.w, self.y + fy * self.h)


class Diagram:
    def __init__(self, width, height, font_size=9.0):
        self.width, self.height = width, height
        self.font_size = font_size
        self.figure = plt.figure(figsize=(width, height))
        self.axes = self.figure.add_axes([0, 0, 1, 1])
        self.axes.set_xlim(0, width)
        self.axes.set_ylim(height, 0)
        self.axes.axis("off")

    # ---- text -------------------------------------------------------------------------------
    def text(self, x, y, value, size=None, bold=False, italic=False, align="center", valign="center", spacing=1.18, color=INK):
        self.axes.text(
            x,
            y,
            value,
            ha=align,
            va=valign,
            fontsize=size or self.font_size,
            fontweight="bold" if bold else "normal",
            fontstyle="italic" if italic else "normal",
            linespacing=spacing,
            color=color,
            zorder=5,
        )

    def lines(self, x, y, rows, size=None, step=0.158):
        """Left-aligned rows of text from (x, y) downward. A row that starts with '#' is a bold heading."""
        for row in rows:
            if row.startswith("#"):
                self.text(x, y, row[1:].strip(), size=size, bold=True, align="left", valign="top")
            elif row:
                self.text(x, y, row, size=size, align="left", valign="top")
            y += step if row else step * 0.45
        return y

    # ---- shapes -----------------------------------------------------------------------------
    def box(self, x, y, w, h, value="", size=None, bold=False, fill="white", line=LINE, dashed=False):
        self.axes.add_patch(
            patches.Rectangle(
                (x, y), w, h, facecolor=fill, edgecolor=INK, linewidth=line,
                linestyle=(0, (4, 3)) if dashed else "solid", zorder=2, joinstyle="miter",
            )
        )
        if value:
            self.text(x + w / 2, y + h / 2, value, size=size, bold=bold)
        return Shape(x, y, w, h)

    def terminator(self, x, y, w, h, value="", size=None, bold=False):
        # A rounded box whose corner radius is half its height: the flowchart "start/end" symbol.
        self.axes.add_patch(
            patches.FancyBboxPatch(
                (x + h / 2, y + h / 2), w - h, 0.0001, boxstyle=f"round,pad={h / 2}",
                facecolor="white", edgecolor=INK, linewidth=LINE, zorder=2,
            )
        )
        if value:
            self.text(x + w / 2, y + h / 2, value, size=size, bold=bold)
        return Shape(x, y, w, h)

    def decision(self, x, y, w, h, value="", size=None):
        points = [(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h), (x, y + h / 2)]
        self.axes.add_patch(patches.Polygon(points, closed=True, facecolor="white", edgecolor=INK, linewidth=LINE, zorder=2, joinstyle="miter"))
        if value:
            self.text(x + w / 2, y + h / 2, value, size=size)
        return Shape(x, y, w, h)

    def data(self, x, y, w, h, value="", size=None, skew=0.16):
        points = [(x + skew, y), (x + w, y), (x + w - skew, y + h), (x, y + h)]
        self.axes.add_patch(patches.Polygon(points, closed=True, facecolor="white", edgecolor=INK, linewidth=LINE, zorder=2, joinstyle="miter"))
        if value:
            self.text(x + w / 2, y + h / 2, value, size=size)
        return Shape(x, y, w, h)

    def connector(self, cx, cy, value, radius=0.15):
        """The round on-page connector of a flowchart: the same letter marks where the flow goes on."""
        self.axes.add_patch(patches.Circle((cx, cy), radius, facecolor="white", edgecolor=INK, linewidth=LINE, zorder=2))
        self.text(cx, cy, value, bold=True)
        return Shape(cx - radius, cy - radius, 2 * radius, 2 * radius)

    def frame(self, x, y, w, h, title="", size=None, title_height=0.26, dashed=True):
        """A region that groups other shapes, with its title in the top left corner."""
        self.axes.add_patch(
            patches.Rectangle(
                (x, y), w, h, facecolor="none", edgecolor=INK, linewidth=0.7,
                linestyle=(0, (5, 3)) if dashed else "solid", zorder=1,
            )
        )
        if title:
            self.text(x + 0.08, y + title_height / 2 + 0.02, title, size=size or self.font_size, bold=True, align="left")
        return Shape(x, y, w, h)

    def titled_box(self, x, y, w, h, title, body, title_height=0.34, size=None, body_size=None, body_align="left", pad=0.10):
        """A box with a grey heading band and a block of text under it (used for the IPO figure)."""
        self.axes.add_patch(patches.Rectangle((x, y), w, h, facecolor="white", edgecolor=INK, linewidth=LINE, zorder=2))
        self.axes.add_patch(patches.Rectangle((x, y), w, title_height, facecolor="#d9d9d9", edgecolor=INK, linewidth=LINE, zorder=3))
        self.text(x + w / 2, y + title_height / 2, title, size=size, bold=True)
        if body_align == "left":
            self.text(x + pad, y + title_height + pad, body, size=body_size, align="left", valign="top", spacing=1.32)
        else:
            self.text(x + w / 2, y + title_height + (h - title_height) / 2, body, size=body_size, spacing=1.32)
        return Shape(x, y, w, h)

    # ---- lines and arrows -------------------------------------------------------------------
    def line(self, points, dashed=False, width=LINE):
        xs = [point[0] for point in points]
        ys = [point[1] for point in points]
        self.axes.plot(xs, ys, color=INK, linewidth=width, linestyle=(0, (4, 3)) if dashed else "solid",
                       solid_capstyle="butt", solid_joinstyle="miter", zorder=3)

    def arrow(self, points, label=None, label_at=None, label_align="center", dashed=False, both=False, size=None):
        """A polyline that ends in an arrow head. points: a list of (x, y)."""
        if len(points) > 2:
            self.line(points[:-1], dashed=dashed)
        start, end = points[-2], points[-1]
        style = "<|-|>" if both and len(points) == 2 else "-|>"
        if both and len(points) > 2:
            # second arrow head at the start of the polyline
            self.axes.add_patch(
                patches.FancyArrowPatch(
                    points[1], points[0], arrowstyle="-|>", mutation_scale=9, linewidth=LINE, color=INK,
                    linestyle=(0, (4, 3)) if dashed else "solid", shrinkA=0, shrinkB=0, zorder=4,
                )
            )
        self.axes.add_patch(
            patches.FancyArrowPatch(
                start, end, arrowstyle=style, mutation_scale=9, linewidth=LINE, color=INK,
                linestyle=(0, (4, 3)) if dashed else "solid", shrinkA=0, shrinkB=0, zorder=4,
            )
        )
        if label:
            if label_at is None:
                label_at = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
            self.axes.text(
                label_at[0], label_at[1], label, ha=label_align, va="center", fontsize=size or self.font_size - 0.8,
                zorder=6, bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.2},
            )

    def connect(self, first, second, direction="down", label=None, dashed=False):
        """A straight arrow between two shapes that are in line with each other."""
        if direction == "down":
            self.arrow([first.bottom, second.top], label=label, dashed=dashed)
        elif direction == "up":
            self.arrow([first.top, second.bottom], label=label, dashed=dashed)
        elif direction == "right":
            self.arrow([first.right, second.left], label=label, dashed=dashed)
        else:
            self.arrow([first.left, second.right], label=label, dashed=dashed)

    # ---- output -----------------------------------------------------------------------------
    def save(self, folder, name, dpi=300):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        png = folder / f"{name}.png"
        svg = folder / f"{name}.svg"
        self.figure.savefig(png, dpi=dpi, facecolor="white")
        self.figure.savefig(svg, facecolor="white")
        plt.close(self.figure)
        return png

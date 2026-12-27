"""Plot the two contact dimensions on the original geometric scale."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as art
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import collections

from samples import make
from validate import margins


def chart():
    navy, steel, cyan, orange, paper = (
        "#122d41",
        "#43657b",
        "#006f6e",
        "#e38831",
        "#f4f6f7",
    )
    fig = plt.figure(figsize=(12, 8.8), facecolor=paper)

    def text(x, y, t, sz=11, c=navy, w="normal"):
        fig.text(x, y, t, fontsize=sz, color=c, weight=w, va="center")

    text(0.045, 0.94, "Where should the rail sit?", 25, w="bold")
    text(
        0.045,
        0.891,
        "One wheel, viewed end-on.  The orange rail moves inward toward the taper.  All dimensions in mm.",
        12,
        steel,
    )
    for j, (letter, g) in enumerate([("C", 31), ("E", 30.5), ("F", 30.2), ("G", 29.9)]):
        left = 0.045 + 0.234 * j
        gap, land = margins(g)
        text(
            left,
            0.82,
            f"{letter}    {g:.1f} centers",
            13,
            cyan if j == 2 else navy,
            "bold",
        )
        ax = fig.add_axes([left, 0.566, 0.215, 0.232])
        ax.set_xlim(11.8, 16.9)
        ax.set_ylim(-2.18, 1.09)
        ax.set_aspect("equal")
        ax.axis("off")
        a = (g - 1.8) / 2
        ax.add_patch(
            art.Polygon(
                [
                    (11.8, 1),
                    (16.125, 1),
                    (16.125, 0),
                    (13.875, 0),
                    (12.375, -1.5),
                    (11.8, -1.5),
                ],
                color=navy,
            )
        )
        ax.add_patch(art.Rectangle((a, -2.1), 1.8, 2.1, color=orange))
        ax.plot([a, a + land], [0, 0], lw=3, color="#1edabe", solid_capstyle="butt")
        ax.plot([13.875, 13.875], [0, -1.65], lw=1, color=cyan, linestyle=":")
        ax.plot([13.875, a], [-1.2, -1.2], lw=1, color=cyan, marker="|", markersize=8)
        ax.text(12.04, 0.38, "Wheel", color="white", weight="bold")
        ax.text(a + 0.9, -1.8, "Rail", color=navy, ha="center", weight="bold")
        text(left, 0.551, f"{gap:.3f}  to taper", 13, cyan, "bold")
        text(left, 0.519, f"{land:.3f}  tread overlap", 11, steel)
    text(0.045, 0.448, "Paired test piece   /   F", 17, w="bold")
    text(
        0.045,
        0.41,
        "Two 50.8 mm sections hold both wheel groups level. Center the wheels over the rails and roll 8 mm each way.",
        11,
        steel,
    )
    ax = fig.add_axes([0.045, 0.095, 0.63, 0.29])
    ax.set_aspect("equal")
    ax.axis("off")
    m = make("F", True)
    for z, color in [(1.4, steel), (2, "white"), (4.4, orange)]:
        tri = m.triangles[np.all(np.isclose(m.triangles[:, :, 2], z), axis=1)]
        ax.add_collection(
            collections.PolyCollection(
                tri[:, :, :2], facecolors=color, edgecolors=color, linewidths=0.24
            )
        )
    for side in [-1, 1]:
        for t in [-15, 0, 15]:
            ax.plot([side * 36.75 + t] * 2, [-12, 12], color="#8da6b1", lw=1, ls=":")
            for sign in [-1, 1]:
                ax.scatter(
                    [side * 36.75 + t],
                    [15.1 * sign],
                    color=navy,
                    edgecolor="white",
                    s=56,
                    zorder=5,
                )
    ax.set_xlim(-63, 63)
    ax.set_ylim(-20, 20)
    text(0.706, 0.34, "12 wheel positions", 12, w="bold")
    text(0.706, 0.301, "Dots show a centered engine.", 10, steel)
    text(0.706, 0.265, "Flatbeds use the outer four", 10, steel)
    text(0.706, 0.239, "axles, two at each end.", 10, steel)
    text(0.706, 0.179, "Orange shows the rail tops.", 10, steel)
    text(0.706, 0.147, "Mint marks the supported tread.", 10, steel)
    text(
        0.045,
        0.054,
        "Nominal CAD dimensions. Wheel and rail sections are cropped. Actual print tolerances and rolling fit still need checking.",
        10,
        steel,
    )
    fig.savefig("Contact.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    chart()

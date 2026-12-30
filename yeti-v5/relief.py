"""Back sculpt for print-in-place bodies. The cutting surface is a height field."""

import manifold3d as md
import numpy as np
from scipy.ndimage import gaussian_filter


def sculpt(s, rows, joints=(), pitch=0.275, depth=4.4):
    x0, y0, _, x1, y1, _ = s.bounding_box()
    X, Y = np.meshgrid(
        np.arange(x0 - 1.11, x1 + 1.6, pitch), np.arange(y0 - 1.24, y1 + 1.62, pitch)
    )
    z = np.full_like(X, depth)
    for x, y, u, v, r, bend in rows:
        # Swept locks with a blunt root and a narrow, curved trailing tip.
        length = np.hypot(u - x, v - y)
        t = ((X - x) * (u - x) + (Y - y) * (v - y)) / length**2
        q = np.clip(t, 0, 1)
        across = ((X - x) * (y - v) + (Y - y) * (u - x)) / length - bend * np.sin(
            np.pi * q
        )
        radius = r * (1 - 0.95 * q**1.58)
        side = np.hypot(across, (t - q) * length)
        h = 1.24 * (side - radius)
        z = np.minimum(z, h)
    # Keep the pivot bearings on their exact original axes.
    for x, y in joints:
        dx = np.maximum(0, abs(X - x) - 5.15)
        dy = np.maximum(0, abs(Y - y) - 3.43)
        z = np.minimum(z, np.hypot(dx, dy) * 1.17 - 0.21)
    if depth > 4:
        # Curve the nape and crown off the bed and carry the locks onto the sides.
        rr = np.hypot(X * 0.95, (Y - 28) * 0.93)
        envelope = np.clip((Y - 8) / 9, 0, 1)
        arch = np.maximum(0, rr - 8.3) ** 1.46 * 0.108
        z += envelope * (
            np.minimum(arch, 5.1)
            + 0.64 * np.clip((rr - 9) / 4, 0, 1) * np.clip(-z, 0, 1.6)
        )
        # Continue each upper lock onto the bed, avoiding a floating start at the crown.
        contact = np.hypot(abs(X) - 7.92, np.maximum(0, abs(Y - 37.05) - 1.95))
        z = np.minimum(z, 1.38 * (contact - 1.61))
    z = gaussian_filter(z, 0.94)
    z = np.maximum(z, -0.31)
    n, m = X.shape
    verts = np.column_stack([X.ravel(), Y.ravel(), z.ravel()])
    i = np.arange(n * m).reshape(n, m)[:-1, :-1].ravel()
    tri = np.vstack([np.c_[i, i + 1, i + m], np.c_[i + 1, i + m + 1, i + m]])
    edge = np.r_[
        np.arange(m - 1),
        np.arange(m - 1, n * m - 1, m),
        np.arange(n * m - 1, (n - 1) * m, -1),
        np.arange((n - 1) * m, 0, -m),
    ]
    lower = verts[edge].copy()
    lower[:, 2] = -5
    a = n * m + np.arange(len(edge))
    b = np.roll(a, -1)
    j = np.roll(edge, -1)
    tri = np.vstack(
        [
            tri,
            np.c_[edge, a, j],
            np.c_[a, b, j],
            np.c_[b, a, np.full(len(a), n * m + len(a))],
        ]
    )
    verts = np.vstack([verts, lower, [(x0 + x1) / 2, (y0 + y1) / 2, -5]])
    cutter = md.Manifold(md.Mesh(verts.astype("f"), tri.astype("uint32"))).simplify(
        0.027
    )
    assert cutter.volume() > 0
    body = s - cutter
    return max(body.decompose(), key=lambda p: p.volume())


def symmetric(rows):
    return rows + [(-x, y, -u, v, r, -b) for x, y, u, v, r, b in rows]

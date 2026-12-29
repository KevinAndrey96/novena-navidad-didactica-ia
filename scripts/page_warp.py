#!/usr/bin/env python3
"""Warp typeset text onto the real curvature of a book page.

The clean spread has a blank left page framed by a floral border. The text-safe area is the
paper enclosed by that border: it is found by flood-filling the paper colour from a seed point
after the vines and flowers are closed into a wall. Its four edges are fitted with quadratic
curves (the top arches, the sides lean in perspective) and a Coons patch maps a flat text sheet
onto that curved quadrilateral, so every line follows the page instead of a rigid trapezoid.

Usage (debug overlay): .venv/bin/python scripts/page_warp.py BASE.png OUT.png [seedx seedy] [--regular]
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageFilter
from scipy import ndimage as ndi

DEFAULT_SEED = (520, 500)
SHEET_ASPECT = 1180 / 1340  # width / height of the flat text sheet


@dataclass(frozen=True)
class Patch:
    """Four fitted edges of the page: x = left(y), x = right(y), y = top(x), y = bottom(x)."""

    left: np.ndarray
    right: np.ndarray
    top: np.ndarray
    bottom: np.ndarray
    corners: np.ndarray  # TL, TR, BR, BL


def paper_region(base: np.ndarray, seed: tuple[int, int], thr: float, close: int) -> np.ndarray:
    sx, sy = seed
    paper = np.median(base[sy - 40:sy + 40, sx - 40:sx + 40].reshape(-1, 3), axis=0)
    dist = ndi.gaussian_filter(np.sqrt(((base - paper) ** 2).sum(-1)), 1.2)
    wall = ndi.binary_closing(dist > thr, structure=np.ones((3, 3)), iterations=close)
    labels, _ = ndi.label(~wall)
    return labels == labels[sy, sx]


def fit_edges(region: np.ndarray) -> Patch:
    ys, xs = np.nonzero(region)
    x_lo, x_hi, y_lo, y_hi = xs.min(), xs.max(), ys.min(), ys.max()
    h, w = region.shape

    def edge_samples(axis: int, first: bool) -> tuple[np.ndarray, np.ndarray]:
        pos, val = [], []
        if axis == 0:  # per row: leftmost / rightmost x
            for y in range(int(y_lo + 0.15 * (y_hi - y_lo)), int(y_hi - 0.15 * (y_hi - y_lo))):
                row = np.nonzero(region[y])[0]
                if row.size:
                    pos.append(y)
                    val.append(row.min() if first else row.max())
        else:  # per column: topmost / bottommost y
            for x in range(int(x_lo + 0.22 * (x_hi - x_lo)), int(x_hi - 0.12 * (x_hi - x_lo))):
                col = np.nonzero(region[:, x])[0]
                if col.size:
                    pos.append(x)
                    val.append(col.min() if first else col.max())
        return np.array(pos, float), np.array(val, float)

    def robust_fit(pos: np.ndarray, val: np.ndarray, first: bool, deg: int) -> np.ndarray:
        # gaps in the vine let the paper region leak outwards, so bin the edge samples, take the
        # value that hugs the inner edge of the border in each bin, then trim outliers around the fit
        bins = np.linspace(pos.min(), pos.max() + 1, 15)
        bx, bv = [], []
        for lo, hi in zip(bins[:-1], bins[1:]):
            sel = (pos >= lo) & (pos < hi)
            if sel.sum() >= 5:
                bx.append(pos[sel].mean())
                bv.append(np.percentile(val[sel], 70 if first else 30))
        coeffs = np.polyfit(bx, bv, deg)
        for _ in range(6):
            resid = val - np.polyval(coeffs, pos)
            keep = np.abs(resid) < 10
            if keep.sum() < 40:
                break
            coeffs = np.polyfit(pos[keep], val[keep], deg)
        return coeffs

    ly, lx = edge_samples(0, True)
    ry, rx = edge_samples(0, False)
    tx, ty = edge_samples(1, True)
    bx, by = edge_samples(1, False)
    left = robust_fit(ly, lx, True, 1)
    right = robust_fit(ry, rx, False, 1)
    top = robust_fit(tx, ty, True, 2)
    bottom = robust_fit(bx, by, False, 2)

    def corner(px: np.ndarray, py: np.ndarray, vert: np.ndarray, horiz: np.ndarray) -> tuple[float, float]:
        x, y = float(np.polyval(vert, (y_lo + y_hi) / 2)), float(np.polyval(horiz, (x_lo + x_hi) / 2))
        for _ in range(30):
            x = float(np.polyval(vert, y))
            y = float(np.polyval(horiz, x))
        return x, y

    corners = np.array([
        corner(0, 0, left, top), corner(0, 0, right, top),
        corner(0, 0, right, bottom), corner(0, 0, left, bottom),
    ])
    return Patch(left, right, top, bottom, corners)


ANCHOR_WINDOWS = {  # expected centre of the six border flowers on the tilted book spreads
    "tl": (170, 270, 100, 190), "tc": (500, 650, 40, 135), "tr": (860, 945, 75, 155),
    "bl": (105, 205, 835, 925), "bc": (475, 605, 825, 915), "br": (850, 935, 835, 915),
}


def flower_anchors(base: np.ndarray) -> dict[str, tuple[float, float]] | None:
    """Centres of the six red border flowers (corners and middle of top and bottom edges)."""
    r, g, b = base[..., 0], base[..., 1], base[..., 2]
    hsv = np.asarray(Image.fromarray(base.astype(np.uint8)).convert("HSV"), dtype=float)
    hue, sat, val = hsv[..., 0] * 360 / 255, hsv[..., 1], hsv[..., 2]
    red = ((hue < 18) | (hue > 340)) & (sat > 100) & (val > 120)
    found: dict[str, tuple[float, float]] = {}
    for name, (xa, xb, ya, yb) in ANCHOR_WINDOWS.items():
        win = np.zeros_like(red)
        win[ya:yb, xa:xb] = red[ya:yb, xa:xb]
        labels, n = ndi.label(ndi.binary_dilation(win, iterations=6))
        best = None
        for i in range(1, n + 1):
            yy, xx = np.nonzero((labels == i) & win)
            if len(xx) > 250 and (best is None or len(xx) > best[0]):
                best = (len(xx), xx.mean(), yy.mean())
        if best is None:
            return None
        found[name] = (best[1], best[2])
    return found


def has_border_flowers(base_path: Path) -> bool:
    return flower_anchors(np.asarray(Image.open(base_path).convert("RGB"), dtype=float)) is not None


def patch_from_anchors(a: dict[str, tuple[float, float]]) -> Patch:
    top = np.polyfit([a["tl"][0], a["tc"][0], a["tr"][0]], [a["tl"][1], a["tc"][1], a["tr"][1]], 2)
    bottom = np.polyfit([a["bl"][0], a["bc"][0], a["br"][0]], [a["bl"][1], a["bc"][1], a["br"][1]], 2)
    left = np.polyfit([a["tl"][1], a["bl"][1]], [a["tl"][0], a["bl"][0]], 1)
    right = np.polyfit([a["tr"][1], a["br"][1]], [a["tr"][0], a["br"][0]], 1)
    corners = np.array([a["tl"], a["tr"], a["br"], a["bl"]], dtype=float)
    return Patch(left, right, top, bottom, corners)


def outer_page(base: np.ndarray, seed: tuple[int, int]) -> np.ndarray:
    """Left page as seen on the table: bright paper component, cut at the dark gutter."""
    sx, sy = seed
    lum = base.mean(-1)
    paper = np.median(lum[sy - 40:sy + 40, sx - 40:sx + 40])
    # gutter = darkest column band between the two pages
    cols = lum[200:900].mean(0)
    lo, hi = 850, 1010
    gutter = lo + int(np.argmin(ndi.uniform_filter1d(cols[lo:hi], 9)))
    mask = lum > 0.78 * paper
    mask[:, gutter - 4:] = False
    mask = ndi.binary_opening(mask, structure=np.ones((3, 3)), iterations=6)
    labels, _ = ndi.label(mask)
    return labels == labels[sy, sx]


def detect_patch(base_path: Path, seed: tuple[int, int] = DEFAULT_SEED, thr: float = 26, close: int = 14
                 ) -> tuple[Patch, tuple[float, float, float]]:
    """Return the page patch and the margins (side, top, bottom) that keep text off the border."""
    base = np.asarray(Image.open(base_path).convert("RGB"), dtype=float)
    anchors = flower_anchors(base)
    if anchors is not None:
        return patch_from_anchors(anchors), (0.075, 0.075, 0.105)
    patch = fit_page_edges(outer_page(base, seed))
    return patch, PAGE_MARGINS.get(base_path.name, DEFAULT_PAGE_MARGINS)


def regular_patch(patch: Patch, top_weight: float = 0.35, arch: float = 10.0) -> Patch:
    """Same page, with top and bottom edges sharing one slope and a gentle arch.

    The painted vines often tilt more at the top than at the bottom; interpolating between them
    fans the text lines out. Prose reads better when every line keeps the same tilt and dome.
    """
    tl, tr, br, bl = patch.corners
    slope_top = (tr[1] - tl[1]) / (tr[0] - tl[0])
    slope_bottom = (br[1] - bl[1]) / (br[0] - bl[0])
    slope = top_weight * slope_top + (1 - top_weight) * slope_bottom
    x_mid = (tl[0] + tr[0] + bl[0] + br[0]) / 4
    half_w = ((tr[0] - tl[0]) + (br[0] - bl[0])) / 4

    def edge(y_ref: float, x_ref: float, rise: float) -> np.ndarray:
        # y = c + slope*(x - x_mid) - rise*(1 - ((x - x_mid)/half_w)^2)
        c = y_ref - slope * (x_ref - x_mid) + rise * (1 - ((x_ref - x_mid) / half_w) ** 2)
        a = rise / half_w ** 2
        return np.array([a, slope - 2 * a * x_mid, c - slope * x_mid + a * x_mid ** 2 - rise])

    top = edge((tl[1] + tr[1]) / 2, (tl[0] + tr[0]) / 2, arch)
    bottom = edge((bl[1] + br[1]) / 2, (bl[0] + br[0]) / 2, arch * 0.6)

    def corner(vert: np.ndarray, horiz: np.ndarray) -> tuple[float, float]:
        x, y = float(patch.corners[:, 0].mean()), float(patch.corners[:, 1].mean())
        for _ in range(40):
            x = float(np.polyval(vert, y))
            y = float(np.polyval(horiz, x))
        return x, y

    corners = np.array([
        corner(patch.left, top), corner(patch.right, top),
        corner(patch.right, bottom), corner(patch.left, bottom),
    ])
    return Patch(patch.left, patch.right, top, bottom, corners)


PAGE_MARGINS: dict[str, tuple[float, float, float]] = {}
DEFAULT_PAGE_MARGINS = (0.14, 0.12, 0.14)


def fit_page_edges(region: np.ndarray) -> Patch:
    ys, xs = np.nonzero(region)
    x_lo, x_hi, y_lo, y_hi = xs.min(), xs.max(), ys.min(), ys.max()
    w, h = x_hi - x_lo, y_hi - y_lo

    def trimmed(pos: np.ndarray, val: np.ndarray, deg: int) -> np.ndarray:
        coeffs = np.polyfit(pos, val, deg)
        for _ in range(8):
            keep = np.abs(val - np.polyval(coeffs, pos)) < 6
            if keep.sum() < 30:
                break
            coeffs = np.polyfit(pos[keep], val[keep], deg)
        return coeffs

    rows = np.arange(int(y_lo + 0.12 * h), int(y_hi - 0.12 * h))
    lefts = np.array([np.nonzero(region[r])[0].min() for r in rows], float)
    rights = np.array([np.nonzero(region[r])[0].max() for r in rows], float)
    cols = np.arange(int(x_lo + 0.12 * w), int(x_hi - 0.08 * w))
    tops = np.array([np.nonzero(region[:, c])[0].min() for c in cols], float)
    bots = np.array([np.nonzero(region[:, c])[0].max() for c in cols], float)
    left, right = trimmed(rows.astype(float), lefts, 1), trimmed(rows.astype(float), rights, 1)
    top, bottom = trimmed(cols.astype(float), tops, 2), trimmed(cols.astype(float), bots, 2)

    def corner(vert: np.ndarray, horiz: np.ndarray) -> tuple[float, float]:
        x, y = (x_lo + x_hi) / 2, (y_lo + y_hi) / 2
        for _ in range(40):
            x = float(np.polyval(vert, y))
            y = float(np.polyval(horiz, x))
        return x, y

    corners = np.array([corner(left, top), corner(right, top), corner(right, bottom), corner(left, bottom)])
    return Patch(left, right, top, bottom, corners)


def coons(patch: Patch, u: np.ndarray, v: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Map unit-square coordinates to image coordinates through the four fitted edges."""
    tl, tr, br, bl = patch.corners

    def top_pt(uu):
        x = tl[0] + uu * (tr[0] - tl[0])
        return x, np.polyval(patch.top, x)

    def bot_pt(uu):
        x = bl[0] + uu * (br[0] - bl[0])
        return x, np.polyval(patch.bottom, x)

    def left_pt(vv):
        y = tl[1] + vv * (bl[1] - tl[1])
        return np.polyval(patch.left, y), y

    def right_pt(vv):
        y = tr[1] + vv * (br[1] - tr[1])
        return np.polyval(patch.right, y), y

    tx, ty = top_pt(u)
    bx, by = bot_pt(u)
    lx, ly = left_pt(v)
    rx, ry = right_pt(v)
    bil_x = (1 - u) * (1 - v) * tl[0] + u * (1 - v) * tr[0] + u * v * br[0] + (1 - u) * v * bl[0]
    bil_y = (1 - u) * (1 - v) * tl[1] + u * (1 - v) * tr[1] + u * v * br[1] + (1 - u) * v * bl[1]
    x = (1 - v) * tx + v * bx + (1 - u) * lx + u * rx - bil_x
    y = (1 - v) * ty + v * by + (1 - u) * ly + u * ry - bil_y
    return x, y


def inverse_coons(patch: Patch, px: np.ndarray, py: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Newton solve of (u, v) for every image pixel (vectorised)."""
    tl, tr, br, bl = patch.corners
    u = (px - (tl[0] + bl[0]) / 2) / ((tr[0] + br[0]) / 2 - (tl[0] + bl[0]) / 2)
    v = (py - (tl[1] + tr[1]) / 2) / ((bl[1] + br[1]) / 2 - (tl[1] + tr[1]) / 2)
    eps = 1e-3
    for _ in range(12):
        x0, y0 = coons(patch, u, v)
        xu, yu = coons(patch, u + eps, v)
        xv, yv = coons(patch, u, v + eps)
        a, b = (xu - x0) / eps, (xv - x0) / eps
        c, d = (yu - y0) / eps, (yv - y0) / eps
        det = a * d - b * c
        det = np.where(np.abs(det) < 1e-9, 1e-9, det)
        du = (d * (px - x0) - b * (py - y0)) / det
        dv = (-c * (px - x0) + a * (py - y0)) / det
        u, v = u + du, v + dv
    return u, v


def patch_size(patch: Patch) -> tuple[float, float]:
    tl, tr, br, bl = patch.corners
    width = (np.hypot(*(tr - tl)) + np.hypot(*(br - bl))) / 2
    height = (np.hypot(*(bl - tl)) + np.hypot(*(br - tr))) / 2
    return width, height


def sheet_window(patch: Patch, margins: tuple[float, float, float], aspect: float = SHEET_ASPECT,
                 strict: bool = False) -> tuple[float, float, float, float]:
    """Unit-square window (u0, v0, width, height) that receives the flat text sheet.

    margins = (side, top, bottom) as fractions of the page. The window keeps the sheet aspect
    (within 5 %) so letters are not stretched, and is centred horizontally. With strict=True a
    page narrower than the sheet also gives up height instead of squeezing the letters.
    """
    side, top, bottom = margins
    width, height = patch_size(patch)
    win_h = 1 - top - bottom
    win_w = min(1 - 2 * side, win_h * height * aspect / width * 1.05)
    fit_h = win_w * width / (height * aspect) * 1.05
    if strict and fit_h < win_h:
        top += (win_h - fit_h) / 2
        win_h = fit_h
    return (1 - win_w) / 2, top, win_w, win_h


def window_aspect(base_path: Path, margins: tuple[float, float, float] | None = None, regular: bool = False) -> float:
    """Width / height of the text window on this page, for a sheet that fills it without distortion."""
    patch, auto_margin = detect_patch(base_path)
    if regular:
        patch = regular_patch(patch)
    side, top, bottom = margins or auto_margin
    width, height = patch_size(patch)
    return (1 - 2 * side) * width / ((1 - top - bottom) * height)


def warp_to_page(base_path: Path, out_path: Path, sheet: Image.Image,
                 seed: tuple[int, int] = DEFAULT_SEED,
                 margins: tuple[float, float, float] | None = None, regular: bool = False) -> Patch:
    patch, auto_margin = detect_patch(base_path, seed)
    if regular:
        patch = regular_patch(patch)
    u0, v0, uw, vh = sheet_window(patch, margins or auto_margin, sheet.width / sheet.height, strict=regular)
    base_img = Image.open(base_path).convert("RGB")
    w, h = base_img.size
    x0 = int(np.floor(patch.corners[:, 0].min() - 30))
    x1 = int(np.ceil(patch.corners[:, 0].max() + 30))
    y0 = int(np.floor(patch.corners[:, 1].min() - 80))
    y1 = int(np.ceil(patch.corners[:, 1].max() + 80))
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h)
    gx, gy = np.meshgrid(np.arange(x0, x1, dtype=float), np.arange(y0, y1, dtype=float))
    u, v = inverse_coons(patch, gx, gy)
    su = (u - u0) / uw * (sheet.width - 1)
    sv = (v - v0) / vh * (sheet.height - 1)
    soft = np.asarray(sheet.convert("RGB").filter(ImageFilter.GaussianBlur(0.7)), dtype=float)
    out = np.empty((y1 - y0, x1 - x0, 3))
    for c in range(3):
        out[..., c] = ndi.map_coordinates(soft[..., c], [sv, su], order=1, mode="constant", cval=255.0)
    warped = Image.new("RGB", base_img.size, (255, 255, 255))
    warped.paste(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), (x0, y0))
    result = ImageChops.multiply(base_img, warped)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    result.save(out_path, optimize=True)
    return patch


def debug_overlay(base_path: Path, out_path: Path, seed: tuple[int, int] = DEFAULT_SEED,
                  regular: bool = False) -> Patch:
    patch, margin = detect_patch(base_path, seed)
    if regular:
        patch = regular_patch(patch)
    img = Image.open(base_path).convert("RGB")
    arr = np.asarray(img).copy()
    u0, v0, uw, vh = sheet_window(patch, margin)
    for t in np.linspace(0, 1, 800):
        for (uu, vv) in [(u0 + t * uw, v0), (u0 + t * uw, v0 + vh), (u0, v0 + t * vh), (u0 + uw, v0 + t * vh),
                         (t, 0), (t, 1), (0, t), (1, t)]:
            x, y = coons(patch, np.array(uu), np.array(vv))
            xi, yi = int(round(float(x))), int(round(float(y)))
            if 0 <= xi < arr.shape[1] - 1 and 0 <= yi < arr.shape[0] - 1:
                arr[yi:yi + 2, xi:xi + 2] = (255, 0, 255) if uu in (0, 1) or vv in (0, 1) else (0, 160, 255)
    Image.fromarray(arr).save(out_path)
    return patch


if __name__ == "__main__":
    flags = [a for a in sys.argv[1:] if a.startswith("--")]
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seed = (int(args[2]), int(args[3])) if len(args) > 3 else DEFAULT_SEED
    p = debug_overlay(Path(args[0]), Path(args[1]), seed, regular="--regular" in flags)
    print(p.corners.round(1).tolist())

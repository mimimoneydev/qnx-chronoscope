#!/usr/bin/env python3
"""Render the Chronoscope roadmap infographic in the supplied style.

Output: docs/assets/chronoscope-roadmap.png (1164x1350).
The illustration is generated locally from the committed roadmap text so it
stays reproducible and all typography is crisp.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 2
W, H = 1164, 1350

BG = "#FFF6E8"
INK = "#151515"
MUTED = "#6C6A65"
CREAM = "#FFFDF8"
NAVY = "#0B1424"
GOLD = "#F2C879"
ORANGE = "#E8751A"
BLUE = "#2563EB"
PURPLE = "#7C3AED"
GREEN = "#16A34A"
TEAL = "#0F766E"
SOFT_GREEN = "#DDE8D3"
SHADOW = "#E8DDC9"
BORDER = "#E5DCCB"

SERIF = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
SERIF_REG = "/System/Library/Fonts/Supplemental/Georgia.ttf"
SANS = "/System/Library/Fonts/Supplemental/Arial.ttf"
SANS_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
MONO = "/System/Library/Fonts/Supplemental/Courier New.ttf"

OUT = Path(__file__).resolve().parent.parent / "docs" / "assets" / "chronoscope-roadmap.png"


def p(v: float) -> int:
    return int(round(v * S))


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size * S)


def text_w(d: ImageDraw.ImageDraw, text: str, f: ImageFont.FreeTypeFont) -> float:
    bb = d.textbbox((0, 0), text, font=f)
    return (bb[2] - bb[0]) / S


def wrap(d: ImageDraw.ImageDraw, text: str, f: ImageFont.FreeTypeFont, max_w: float) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for word in words:
        candidate = word if not cur else cur + " " + word
        if text_w(d, candidate, f) <= max_w:
            cur = candidate
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def rr(d: ImageDraw.ImageDraw, box, radius: float, fill=None, outline=None, width: int = 1) -> None:
    d.rounded_rectangle(tuple(p(v) for v in box), radius=p(radius), fill=fill, outline=outline, width=width * S)


def shadow_card(d: ImageDraw.ImageDraw, box, radius: float, fill: str) -> None:
    x1, y1, x2, y2 = box
    rr(d, (x1 + 4, y1 + 6, x2 + 4, y2 + 6), radius, SHADOW)
    rr(d, box, radius, fill)


def circle(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill=None, outline=None, width: int = 2) -> None:
    d.ellipse((p(cx - r), p(cy - r), p(cx + r), p(cy + r)), fill=fill, outline=outline, width=width * S)


def arrow_down(d: ImageDraw.ImageDraw, x: float, y1: float, y2: float, color: str) -> None:
    d.line([(p(x), p(y1)), (p(x), p(y2 - 10))], fill=color, width=5 * S)
    d.polygon([(p(x), p(y2)), (p(x - 7), p(y2 - 13)), (p(x + 7), p(y2 - 13))], fill=color)


def draw_icon(d: ImageDraw.ImageDraw, kind: str, cx: float, cy: float, color: str) -> None:
    if kind == "target":
        for r in (32, 22, 12):
            circle(d, cx, cy, r, outline=color, width=3)
        circle(d, cx, cy, 5, fill=color)
    elif kind == "code":
        d.line([(p(cx + 12), p(cy - 25)), (p(cx - 8), p(cy)), (p(cx + 12), p(cy + 25))], fill=color, width=5 * S)
        d.line([(p(cx + 22), p(cy - 25)), (p(cx + 42), p(cy)), (p(cx + 22), p(cy + 25))], fill=color, width=5 * S)
    elif kind == "check":
        circle(d, cx, cy, 34, outline=color, width=4)
        d.line([(p(cx - 16), p(cy + 2)), (p(cx - 4), p(cy + 14)), (p(cx + 18), p(cy - 14))], fill=color, width=6 * S)
    elif kind == "rules":
        for dx, dy in [(-18, -18), (18, -18), (-18, 18), (18, 18)]:
            circle(d, cx + dx, cy + dy, 7, fill=color)
        d.line([(p(cx - 18), p(cy - 18)), (p(cx + 18), p(cy + 18))], fill=color, width=3 * S)
        d.line([(p(cx + 18), p(cy - 18)), (p(cx - 18), p(cy + 18))], fill=color, width=3 * S)
        circle(d, cx, cy, 10, fill=CREAM, outline=color, width=3)
    elif kind == "network":
        pts = [(cx - 24, cy - 18), (cx + 22, cy - 22), (cx, cy + 24)]
        for a, b in [(0, 1), (1, 2), (2, 0)]:
            d.line([(p(pts[a][0]), p(pts[a][1])), (p(pts[b][0]), p(pts[b][1]))], fill=color, width=3 * S)
        for x, y in pts:
            circle(d, x, y, 9, fill=color)
    elif kind == "deploy":
        rr(d, (cx - 28, cy - 20, cx + 28, cy + 22), 8, outline=color, width=4)
        d.line([(p(cx), p(cy - 32)), (p(cx), p(cy - 8))], fill=color, width=5 * S)
        d.polygon([(p(cx), p(cy)), (p(cx - 9), p(cy - 11)), (p(cx + 9), p(cy - 11))], fill=color)


def phase_card(
    d: ImageDraw.ImageDraw,
    y: float,
    color: str,
    pill: str,
    icon: str,
    items: list[str],
) -> None:
    x, w, h = 490, 640, 176
    shadow_card(d, (x, y, x + w, y + h), 20, CREAM)
    circle(d, x + 58, y + 70, 46, fill=CREAM, outline=color, width=5)
    draw_icon(d, icon, x + 58, y + 70, color)

    tw = text_w(d, pill, font(SANS_BOLD, 16))
    rr(d, (x + 120, y + 18, x + 120 + tw + 32, y + 52), 17, color)
    d.text((p(x + 136), p(y + 25)), pill, font=font(SANS_BOLD, 16), fill="#FFFFFF")

    body_f = font(SANS, 15)
    yy = y + 66
    for i, item in enumerate(items, 1):
        circle(d, x + 136, yy + 11, 13, fill=color)
        d.text((p(x + 130), p(yy + 1)), str(i), font=font(SANS_BOLD, 12), fill="#FFFFFF")
        lines = wrap(d, item, body_f, 470)
        for line in lines:
            d.text((p(x + 160), p(yy)), line, font=body_f, fill=INK)
            yy += 20
        yy += 10


def build() -> Image.Image:
    im = Image.new("RGB", (W * S, H * S), BG)
    d = ImageDraw.Draw(im)

    # Soft editorial decorations.
    d.arc((p(-150), p(-170), p(250), p(130)), 200, 345, fill="#D9C7A7", width=8 * S)
    d.arc((p(930), p(-190), p(1330), p(110)), 200, 345, fill="#D9C7A7", width=8 * S)
    d.ellipse((p(-30), p(36), p(130), p(72)), fill=SOFT_GREEN)
    d.ellipse((p(1030), p(34), p(1190), p(70)), fill=SOFT_GREEN)
    circle(d, 168, 52, 7, fill=ORANGE)
    circle(d, 1000, 52, 7, fill=ORANGE)

    # Header.
    title1 = "CHRONOSCOPE"
    title2 = "ROADMAP"
    f1 = font(SERIF, 72)
    f2 = font(SERIF, 72)
    d.text((p(70), p(62)), title1, font=f1, fill=INK)
    x2 = 70 + text_w(d, title1, f1) + 18
    d.text((p(x2), p(62)), title2, font=f2, fill=ORANGE)
    d.rounded_rectangle((p(x2), p(150), p(x2 + 300), p(160)), radius=p(4), fill=ORANGE)
    d.text((p(72), p(178)), "From host-side proof to a shared QNX determinism practice", font=font(SERIF_REG, 22), fill=MUTED)

    # Left dark project panel.
    lx, ly, lw, lh = 34, 245, 430, 960
    rr(d, (lx + 7, ly + 9, lx + lw + 7, ly + lh + 9), 28, SHADOW)
    rr(d, (lx, ly, lx + lw, ly + lh), 28, NAVY, outline=ORANGE, width=4)
    d.text((p(lx + 28), p(ly + 26)), "CHRONOSCOPE", font=font(SERIF, 38), fill=GOLD)
    d.text((p(lx + 30), p(ly + 74)), "PROVE EXACTLY WHEN YOUR CODE RUNS", font=font(SANS_BOLD, 12), fill="#9FB3C8")

    # Model mini-card.
    my = ly + 110
    rr(d, (lx + 24, my, lx + lw - 24, my + 190), 16, "#12213A", outline="#28405E", width=2)
    rr(d, (lx + 42, my + 18, lx + 122, my + 48), 13, ORANGE)
    d.text((p(lx + 58), p(my + 25)), "MODEL", font=font(SANS_BOLD, 12), fill="#FFFFFF")
    d.text((p(lx + 42), p(my + 62)), "models/brake-by-wire.toml", font=font(MONO, 13), fill="#BFD4EF")
    for i, (label, color) in enumerate([("prio 50", BLUE), ("prio 30", ORANGE), ("prio 20", PURPLE)]):
        bx = lx + 42 + i * 122
        rr(d, (bx, my + 100, bx + 108, my + 140), 10, "#1B2D49", outline=color, width=2)
        d.text((p(bx + 12), p(my + 112)), label, font=font(SANS, 12), fill="#FFFFFF")
    d.text((p(lx + 42), p(my + 158)), "threads · channels · deadlines", font=font(SANS, 12), fill="#8FA6C0")

    # Audit mini-card.
    ay = my + 210
    rr(d, (lx + 24, ay, lx + lw - 24, ay + 190), 16, "#12213A", outline="#28405E", width=2)
    rr(d, (lx + 42, ay + 18, lx + 124, ay + 48), 13, ORANGE)
    d.text((p(lx + 58), p(ay + 25)), "AUDIT", font=font(SANS_BOLD, 12), fill="#FFFFFF")
    d.text((p(lx + 42), p(ay + 62)), "57/100", font=font(SERIF, 34), fill="#F08A8A")
    d.text((p(lx + 168), p(ay + 72)), ">", font=font(SERIF, 28), fill=GOLD)
    d.text((p(lx + 210), p(ay + 62)), "100/100", font=font(SERIF, 34), fill="#7EE2B8")
    for i, label in enumerate(["2 → 0 misses", "12 → 0 inversions", "18 patches · 1 kept"]):
        d.text((p(lx + 44), p(ay + 112 + i * 22)), "• " + label, font=font(SANS, 14), fill="#D7E3F2")

    # Proof mini-card with real report preview.
    py = ay + 210
    rr(d, (lx + 24, py, lx + lw - 24, py + 250), 16, "#12213A", outline="#28405E", width=2)
    rr(d, (lx + 42, py + 18, lx + 126, py + 48), 13, ORANGE)
    d.text((p(lx + 58), p(py + 25)), "PROOF", font=font(SANS_BOLD, 12), fill="#FFFFFF")
    preview = Image.open(OUT.parent / "report-preview.gif").convert("RGB")
    preview.thumbnail((350, 155), Image.Resampling.LANCZOS)
    im.paste(preview, (p(lx + 42), p(py + 62)))
    d.text((p(lx + 42), p(py + 224)), "standalone offline HTML evidence", font=font(SANS, 12), fill="#8FA6C0")

    d.text((p(lx + 32), p(ly + lh - 50)), "One reproducible loop.", font=font(SERIF, 22), fill=GOLD)
    d.text((p(lx + 32), p(ly + lh - 24)), "Five next moves.", font=font(SERIF, 22), fill=GOLD)

    # Phase cards.
    phases = [
        (248, BLUE, "PHASE 1 · CLOSE THE MEASUREMENT LOOP", "target", [
            "Nightly QEMU job captures traceprinter / .kev events.",
            "Commit real WCET drift instead of NO COMPARABLE DATA.",
        ]),
        (442, PURPLE, "PHASE 2 · SOURCE-TO-MODEL ADAPTER", "code", [
            "Draft TOML from C sources, mkifs buildfiles and Makefiles.",
            "Detect threads, channels, priorities and deadlines automatically.",
        ]),
        (636, ORANGE, "PHASE 3 · INLINE VERIFICATION", "check", [
            "VS Code audit / fix on save with verified patch preview.",
            "Underline risky fixed-priority channels and privileged calls.",
        ]),
        (830, GREEN, "PHASE 4 · DEEPER SCHEDULER FIDELITY", "rules", [
            "Add sporadic replenishment, APS budgets and SMP migration.",
            "Model interrupt nesting and priority ceilings; falsify on target.",
        ]),
        (1024, TEAL, "PHASE 5 · SHARED QNX PRACTICE", "network", [
            "Zero-install CLI, offline codelab and downloadable evidence viewer.",
            "Multi-node traces, Momentics importers and an open defect corpus.",
        ]),
    ]
    for i, (y, color, pill, icon, items) in enumerate(phases):
        phase_card(d, y, color, pill, icon, items)
        if i < len(phases) - 1:
            arrow_down(d, 810, y + 180, phases[i + 1][0] - 4, color)

    # Footer.
    d.line([(p(300), p(1250)), (p(864), p(1250))], fill="#B9A47F", width=4 * S)
    circle(d, 300, 1250, 6, fill=ORANGE)
    circle(d, 864, 1250, 6, fill=ORANGE)
    d.text((p(330), p(1266)), "Roadmap ideas, not shipped features.  ·  MIT licensed", font=font(SANS, 15), fill=MUTED)
    d.text((p(400), p(1296)), "github.com/mimimoneydev/qnx-chronoscope", font=font(MONO, 13), fill="#8B8377")

    return im.resize((W, H), Image.Resampling.LANCZOS)


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    build().save(OUT, optimize=True)
    print(f"wrote {OUT.name}  {OUT.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()

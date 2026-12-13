#!/usr/bin/env python3
"""Generate polished Chronoscope system-architecture and data-flow GIFs.

The visual language follows the supplied reference diagrams: light grid,
three-colour legend, rounded cards, progressive reveal, final green status bar.
Only the Python standard library and Pillow are required to author the assets;
the generated GIFs are committed, so end users do not need Pillow.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 2
W, H = 1400, 960

BG = "#FBFCFE"
GRID = "#E7ECF2"
INK = "#111827"
MUTED = "#6B7280"
ORANGE = "#E8751A"
PURPLE = "#7C3AED"
GREEN = "#15A34A"
BLUE = "#2563EB"
BORDER = "#D8DEE8"
WHITE = "#FFFFFF"

REG = "/System/Library/Fonts/Supplemental/Arial.ttf"
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

OUT = Path(__file__).resolve().parent.parent / "docs" / "assets"


def f(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(BOLD if bold else REG, size * S)


def p(v: float) -> int:
    return int(round(v * S))


def rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def base() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGB", (W * S, H * S), BG)
    d = ImageDraw.Draw(im)
    for x in range(0, W + 1, 40):
        d.line([(p(x), 0), (p(x), p(H))], fill=GRID, width=S)
    for y in range(0, H + 1, 40):
        d.line([(0, p(y)), (p(W), p(y))], fill=GRID, width=S)
    return im, d


def header(d: ImageDraw.ImageDraw, title: str, subtitle: str) -> None:
    d.text((p(60), p(28)), title, font=f(46, True), fill=INK)
    d.rounded_rectangle((p(60), p(88), p(500), p(97)), radius=p(4), fill=ORANGE)
    d.text((p(60), p(110)), subtitle, font=f(19), fill=MUTED)


def card(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    title: str,
    fill: str,
    border: str,
) -> None:
    d.rounded_rectangle(
        (p(x), p(y), p(x + w), p(y + h)),
        radius=p(18),
        fill=fill,
        outline=border,
        width=2 * S,
    )
    d.text((p(x + 20), p(y + 18)), title, font=f(18, True), fill=INK)


def node(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    badge: str,
    label: str,
    sub: str,
    accent: str,
) -> None:
    d.rounded_rectangle(
        (p(x), p(y), p(x + w), p(y + h)),
        radius=p(11),
        fill=WHITE,
        outline=BORDER,
        width=S,
    )
    cx, cy = x + 25, y + h / 2
    d.ellipse((p(cx - 13), p(cy - 13), p(cx + 13), p(cy + 13)), fill=accent)
    bb = d.textbbox((0, 0), badge, font=f(12, True))
    tw, th = (bb[2] - bb[0]) / S, (bb[3] - bb[1]) / S
    d.text((p(cx - tw / 2), p(cy - th / 2 - 1)), badge, font=f(12, True), fill=WHITE)
    d.text((p(x + 48), p(y + 13)), label, font=f(16, True), fill=INK)
    d.text((p(x + 48), p(y + 40)), sub, font=f(12), fill=MUTED)


def arrow(
    d: ImageDraw.ImageDraw,
    points: list[tuple[int, int]],
    color: str,
    dashed: bool = False,
    width: int = 3,
    label: str | None = None,
) -> None:
    pts = [(p(x), p(y)) for x, y in points]
    segments: list[tuple[tuple[int, int], tuple[int, int]]] = []
    if dashed:
        for a, b in zip(pts, pts[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            length = math.hypot(dx, dy)
            if length == 0:
                continue
            ux, uy = dx / length, dy / length
            pos = 0.0
            while pos < length:
                end = min(pos + 13 * S, length)
                segments.append(
                    (
                        (int(a[0] + ux * pos), int(a[1] + uy * pos)),
                        (int(a[0] + ux * end), int(a[1] + uy * end)),
                    )
                )
                pos = end + 8 * S
    else:
        segments = list(zip(pts, pts[1:]))

    for a, b in segments:
        d.line([a, b], fill=color, width=width * S)

    # Arrowhead at the final segment.
    tail = pts[-2]
    tip = pts[-1]
    dx, dy = tip[0] - tail[0], tip[1] - tail[1]
    length = math.hypot(dx, dy)
    if length:
        ux, uy = dx / length, dy / length
        nx, ny = -uy, ux
        size = 11 * S
        back = (tip[0] - ux * size, tip[1] - uy * size)
        poly = [
            tip,
            (back[0] + nx * size * 0.55, back[1] + ny * size * 0.55),
            (back[0] - nx * size * 0.55, back[1] - ny * size * 0.55),
        ]
        d.polygon(poly, fill=color)

    if label:
        mx, my = pts[len(pts) // 2]
        bb = d.textbbox((0, 0), label, font=f(11, True))
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        d.rounded_rectangle(
            (mx - tw / 2 - 8 * S, my - th / 2 - 5 * S, mx + tw / 2 + 8 * S, my + th / 2 + 5 * S),
            radius=p(5),
            fill=WHITE,
            outline=BORDER,
            width=S,
        )
        d.text((mx - tw / 2, my - th / 2 - 1), label, font=f(11, True), fill=color)


def legend(d: ImageDraw.ImageDraw, items: list[tuple[str, str, bool]]) -> None:
    x, y, w, h = 60, 885, 1280, 52
    d.rounded_rectangle(
        (p(x), p(y), p(x + w), p(y + h)),
        radius=p(14),
        fill=WHITE,
        outline=BORDER,
        width=S,
    )
    cursor = x + 24
    for color, text, dashed in items:
        d.ellipse((p(cursor), p(y + 21), p(cursor + 10), p(y + 31)), fill=color)
        d.text((p(cursor + 18), p(y + 14)), text, font=f(15), fill=INK)
        bb = d.textbbox((0, 0), text, font=f(15))
        cursor += 38 + (bb[2] - bb[0]) / S
        arrow(d, [(cursor, y + 26), (cursor + 70, y + 26)], color, dashed= dashed, width=3)
        cursor += 108


def status(d: ImageDraw.ImageDraw, text: str) -> None:
    d.rounded_rectangle((p(60), p(838), p(900), p(872)), radius=p(16), fill=GREEN)
    d.text((p(80), p(845)), text, font=f(15, True), fill=WHITE)


def save_gif(frames: list[Image.Image], path: Path, durations: list[int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
        disposal=2,
    )
    print(f"wrote {path.name}  {len(frames)} frames  {path.stat().st_size:,} bytes")


def finish(im: Image.Image) -> Image.Image:
    return im.resize((W, H), Image.Resampling.LANCZOS)


ARCH_COLS = [
    (
        60,
        "HOST WORKBENCH  ·  Python 3.11+",
        "#F2F7FE",
        "#BFD4F4",
        [
            ("M", "TOML MODEL", "models/*.toml", BLUE),
            ("S", "SIMULATE", "Neutrino 8.0 scheduler", BLUE),
            ("A", "AUDIT", "deadlines · WCET · inversions", ORANGE),
            ("F", "AUTOPILOT", "18 counterfactual patches", ORANGE),
            ("I", "IMPORT", "traceprinter · slog2 · pidin", PURPLE),
            ("R", "RECONCILE", "model vs target", PURPLE),
            ("H", "REPORT", "standalone offline HTML", GREEN),
        ],
    ),
    (
        500,
        "QNX 8.0 TARGET LAYER  ·  real SDP build",
        "#F7F4FE",
        "#D6CCF7",
        [
            ("Q", "BUILD", "qcc -Vgcc_ntox86_64 + mkifs", PURPLE),
            ("D", "RESOURCE MGR", "/dev/chronoscope · io_devctl", PURPLE),
            ("C", "MESSAGE PASSING", "ChannelCreate · MsgSend/Receive", PURPLE),
            ("P", "PRIVILEGES", "procmgr_ability(PRIORITY)", PURPLE),
            ("L", "SLOGGER2", "slog2f probe events", PURPLE),
            ("K", "KERNEL", "procnto-smp-instr -P 64", ORANGE),
            ("T", "TARGET RUN", "QEMU x86_64 · TCG", ORANGE),
        ],
    ),
    (
        940,
        "EVIDENCE & DELIVERY  ·  inspectable proof",
        "#F1FAF5",
        "#BFE6D0",
        [
            ("1", "BUILD LOG", "10-qcc-build.txt", PURPLE),
            ("2", "BOOT LOG", "qnx-boot.log", PURPLE),
            ("3", "TARGET LOG", "chronoscope.slog", PURPLE),
            ("4", "SNAPSHOT", "pidin.txt", PURPLE),
            ("5", "CI GATE", "71 tests · 3 OS matrix", GREEN),
            ("6", "FINAL VIDEO", "2:47.74 narrated cut", GREEN),
            ("7", "CODELAB", "11-step live tutorial", GREEN),
        ],
    ),
]


def render_architecture(step: int) -> Image.Image:
    im, d = base()
    header(
        d,
        "CHRONOSCOPE — SYSTEM ARCHITECTURE",
        "Host workbench → QNX 8.0 target → inspectable deterministic evidence",
    )
    for x, title, fill, border, nodes in ARCH_COLS:
        card(d, x, 155, 400, 665, title, fill, border)
        reveal = {
            0: 0,
            1: 4 if x == 60 else (2 if x == 500 else 0),
            2: 7 if x == 60 else (4 if x == 500 else 0),
            3: 7 if x == 60 else 7,
            4: 7,
            5: 7,
            6: 7,
            7: 7,
        }[step]
        for i, (badge, label, sub, accent) in enumerate(nodes[:reveal]):
            node(d, x + 18, 205 + i * 85, 364, 72, badge, label, sub, accent)

    if step >= 3:
        for a, b in [(0, 1), (1, 2), (2, 3), (3, 6)]:
            y1 = 205 + a * 85 + 72
            y2 = 205 + b * 85
            arrow(d, [(242, y1 + 3), (242, y2 - 3)], ORANGE, width=3)
    if step >= 4:
        arrow(
            d,
            [(882, 241), (910, 241), (910, 751), (882, 751)],
            ORANGE,
            label="build → boot → run",
        )
    if step >= 5:
        arrow(d, [(500, 581), (424, 581)], PURPLE, dashed=True, label="slog2 / pidin")
        arrow(d, [(864, 241), (940, 241)], PURPLE, dashed=True, label="boot / build")
        arrow(
            d,
            [(864, 751), (910, 751), (910, 411), (940, 411)],
            PURPLE,
            dashed=True,
            label="target proof",
        )
    if step >= 6:
        arrow(
            d,
            [(424, 751), (440, 812), (920, 812), (920, 581), (940, 581)],
            GREEN,
            label="offline reports",
        )
    legend(
        d,
        [
            (ORANGE, "Control / build flow", False),
            (PURPLE, "Target telemetry", True),
            (GREEN, "Evidence / delivery", False),
        ],
    )
    if step == 7:
        status(d, "MODEL  →  SIMULATE  →  AUDIT  →  VERIFY  →  RECONCILE  →  OFFLINE PROOF")
    return finish(im)


FLOW_NODES = [
    (90, 205, "1", "INIT", "starter TOML", BLUE),
    (340, 205, "2", "SIMULATE", "simulated.json", BLUE),
    (590, 205, "3", "AUDIT", "verdict + findings", ORANGE),
    (840, 205, "4", "FIX", "18 patches · 1 kept", ORANGE),
    (1090, 205, "5", "REPORT", "offline HTML", GREEN),
    (90, 395, "6", "ARTIFACTS", "qcc · boot · slog · pidin", PURPLE),
    (340, 395, "7", "IMPORT", "trace.json", PURPLE),
    (590, 395, "8", "RECONCILE", "NO COMPARABLE DATA", PURPLE),
    (840, 395, "9", "INSPECT", "mkifs buildfile lint", PURPLE),
    (1090, 395, "10", "VERIFY", "71 tests · 3 OS CI", GREEN),
    (340, 585, "11", "DEMO", "all artifacts", GREEN),
    (840, 585, "12", "LANDING", "codelab + proof GIF", GREEN),
]


def render_flow(step: int) -> Image.Image:
    im, d = base()
    header(
        d,
        "CHRONOSCOPE — LOCAL RUN & DATA FLOW",
        "From a clean checkout to a reproducible offline determinism proof",
    )
    card(d, 60, 155, 1280, 665, "LOCAL DETERMINISM & EVIDENCE PATH", "#F8FAFD", "#CBD5E5")

    reveal_by_step = {
        0: 0,
        1: 2,
        2: 3,
        3: 4,
        4: 5,
        5: 5,
        6: 9,
        7: 12,
        8: 12,
        9: 12,
    }
    for i, (x, y, badge, label, sub, accent) in enumerate(FLOW_NODES[: reveal_by_step[step]]):
        node(d, x, y, 220, 86, badge, label, sub, accent)

    if step >= 2:
        for a, b in [(0, 1), (1, 2)]:
            arrow(d, [(FLOW_NODES[a][0] + 224, 248), (FLOW_NODES[b][0] - 4, 248)], ORANGE)
    if step >= 3:
        arrow(d, [(810 + 4, 248), (840 - 4, 248)], ORANGE)
    if step >= 4:
        arrow(d, [(1060 + 4, 248), (1090 - 4, 248)], ORANGE)
    if step >= 6:
        for a, b in [(5, 6), (6, 7), (7, 8), (8, 9)]:
            arrow(d, [(FLOW_NODES[a][0] + 224, 438), (FLOW_NODES[b][0] - 4, 438)], PURPLE, dashed=True)
        arrow(d, [(1090 + 110, 481), (1090 + 110, 585)], GREEN, label="verified")
    if step >= 7:
        arrow(d, [(340 + 224, 628), (840 - 4, 628)], GREEN)
        arrow(d, [(840 + 110, 481), (840 + 110, 585)], GREEN)
        arrow(d, [(1200, 481), (1200, 628), (1060, 628)], GREEN, label="verified")
        arrow(
            d,
            [(1200, 291), (1325, 291), (1325, 700), (950, 700), (950, 671)],
            GREEN,
            label="proof",
        )
    legend(
        d,
        [
            (ORANGE, "Model / command path", False),
            (PURPLE, "Target artifact path", True),
            (GREEN, "Verified evidence path", False),
        ],
    )
    if step == 9:
        status(d, "CLEAN CHECKOUT  →  71 TESTS  →  3-OS CI  →  DETERMINISTIC REGEN  →  OFFLINE PROOF")
    return finish(im)


def main() -> None:
    arch_frames = [render_architecture(i) for i in range(8)]
    save_gif(
        arch_frames,
        OUT / "system-architecture.gif",
        [700] + [800] * 7,
    )

    flow_frames = [render_flow(i) for i in range(10)]
    save_gif(
        flow_frames,
        OUT / "local-data-flow.gif",
        [650] + [700] * 9,
    )


if __name__ == "__main__":
    main()

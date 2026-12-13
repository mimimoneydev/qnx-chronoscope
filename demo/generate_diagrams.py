#!/usr/bin/env python3
"""Generate direction-driven Chronoscope architecture and data-flow GIFs.

The visual language follows the supplied Example.gif: white canvas, black
directional arrows, small orange pill labels, restrained colour accents,
compact cards and a quiet legend. The reveal is progressive but not flashy.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 2
W, H = 1600, 1100

BG = "#FFFFFF"
INK = "#111827"
MUTED = "#6B7280"
ORANGE = "#E8751A"
ORANGE_TEXT = "#7A3E00"
PANEL = "#F8FAFC"
SHADOW = "#E5E7EB"
BORDER = "#D1D5DB"
DASH = "#4B5563"
BLUE = "#2563EB"
PURPLE = "#7C3AED"
TEAL = "#0F766E"
GREEN = "#15803D"

REG = "/System/Library/Fonts/Supplemental/Arial.ttf"
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

OUT = Path(__file__).resolve().parent.parent / "docs" / "assets"


def f(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(BOLD if bold else REG, size * S)


def p(v: float) -> int:
    return int(round(v * S))


def base() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    return Image.new("RGB", (W * S, H * S), BG), ImageDraw.Draw(Image.new("RGB", (1, 1)))


def new_canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGB", (W * S, H * S), BG)
    return im, ImageDraw.Draw(im)


def header(d: ImageDraw.ImageDraw, title: str, subtitle: str) -> None:
    d.text((p(70), p(30)), title, font=f(56, True), fill=INK)
    d.rounded_rectangle((p(70), p(104), p(700), p(116)), radius=p(5), fill=ORANGE)
    d.text((p(70), p(130)), subtitle, font=f(20), fill=MUTED)


def panel(d: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, title: str) -> None:
    d.rounded_rectangle(
        (p(x + 5), p(y + 5), p(x + w + 5), p(y + h + 5)),
        radius=p(14),
        fill=SHADOW,
    )
    d.rounded_rectangle(
        (p(x), p(y), p(x + w), p(y + h)),
        radius=p(14),
        fill=PANEL,
        outline=BORDER,
        width=2 * S,
    )
    d.text((p(x + 22), p(y + 16)), title, font=f(19, True), fill=INK)
    d.line([(p(x + 20), p(y + 52)), (p(x + w - 20), p(y + 52))], fill=BORDER, width=S)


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
    d.rounded_rectangle((p(x + 4), p(y + 4), p(x + w + 4), p(y + h + 4)), radius=p(10), fill=SHADOW)
    d.rounded_rectangle(
        (p(x), p(y), p(x + w), p(y + h)),
        radius=p(10),
        fill=BG,
        outline=BORDER,
        width=2 * S,
    )
    bx, by, bw, bh = x + 16, y + 18, 38, 38
    d.rounded_rectangle((p(bx), p(by), p(bx + bw), p(by + bh)), radius=p(9), fill=accent)
    bb = d.textbbox((0, 0), badge, font=f(16, True))
    tw, th = (bb[2] - bb[0]) / S, (bb[3] - bb[1]) / S
    d.text((p(bx + bw / 2 - tw / 2), p(by + bh / 2 - th / 2 - 1)), badge, font=f(16, True), fill=BG)
    d.text((p(x + 68), p(y + 17)), label, font=f(17, True), fill=INK)
    d.text((p(x + 68), p(y + 45)), sub, font=f(13), fill=MUTED)


def _midpoint(pts: list[tuple[int, int]]) -> tuple[float, float]:
    total = 0.0
    lengths = []
    for a, b in zip(pts, pts[1:]):
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        lengths.append(ln)
        total += ln
    if not lengths:
        return pts[0]
    target = total / 2
    acc = 0.0
    for (a, b), ln in zip(zip(pts, pts[1:]), lengths):
        if acc + ln >= target and ln:
            t = (target - acc) / ln
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        acc += ln
    return pts[-1]


def arrow(
    d: ImageDraw.ImageDraw,
    points: list[tuple[int, int]],
    color: str = INK,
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
            if not length:
                continue
            ux, uy = dx / length, dy / length
            pos = 0.0
            while pos < length:
                end = min(pos + 12 * S, length)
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

    tail, tip = pts[-2], pts[-1]
    dx, dy = tip[0] - tail[0], tip[1] - tail[1]
    length = math.hypot(dx, dy)
    if length:
        ux, uy = dx / length, dy / length
        nx, ny = -uy, ux
        size = 12 * S
        back = (tip[0] - ux * size, tip[1] - uy * size)
        d.polygon(
            [
                tip,
                (back[0] + nx * size * 0.55, back[1] + ny * size * 0.55),
                (back[0] - nx * size * 0.55, back[1] - ny * size * 0.55),
            ],
            fill=color,
        )

    if label:
        mx, my = _midpoint(pts)
        bb = d.textbbox((0, 0), label, font=f(12, True))
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        d.rounded_rectangle(
            (mx - tw / 2 - 9 * S, my - th / 2 - 6 * S, mx + tw / 2 + 9 * S, my + th / 2 + 6 * S),
            radius=p(6),
            fill=ORANGE,
        )
        d.text((mx - tw / 2, my - th / 2 - 1), label, font=f(12, True), fill=ORANGE_TEXT)


def footer(d: ImageDraw.ImageDraw, chips: list[str]) -> None:
    d.line([(p(60), p(900)), (p(1540), p(900))], fill=BORDER, width=S)
    x = 60
    for text in chips:
        w = 330
        d.rounded_rectangle((p(x), p(916), p(x + w), p(966)), radius=p(10), fill=PANEL, outline=BORDER, width=S)
        d.text((p(x + 16), p(930)), text, font=f(15, True), fill=INK)
        x += w + 20
    y = 1010
    arrow(d, [(70, y + 16), (160, y + 16)], INK, width=3)
    d.text((p(172), p(y + 5)), "Command / build path", font=f(15), fill=INK)
    arrow(d, [(470, y + 16), (560, y + 16)], DASH, dashed=True, width=3)
    d.text((p(572), p(y + 5)), "Control / telemetry", font=f(15), fill=INK)
    d.rounded_rectangle((p(900), p(y), p(986), p(y + 32)), radius=p(6), fill=ORANGE)
    d.text((p(910), p(y + 6)), "artifact", font=f(13, True), fill=ORANGE_TEXT)
    d.text((p(998), p(y + 5)), "Label on active edge", font=f(15), fill=INK)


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
    print(f"wrote {path.name}  {path.stat().st_size:,} bytes")


def finish(im: Image.Image) -> Image.Image:
    return im.resize((W, H), Image.Resampling.LANCZOS)


ARCH_COLS = [
    (
        60,
        "HOST WORKBENCH",
        [
            ("M", "TOML MODEL", "models/*.toml", BLUE),
            ("S", "SIMULATE", "Neutrino 8.0 scheduler", BLUE),
            ("A", "AUDIT", "deadlines · WCET · inversions", ORANGE),
            ("F", "AUTOPILOT", "18 counterfactual patches", ORANGE),
            ("R", "REPORT", "standalone offline HTML", TEAL),
            ("I", "IMPORT", "traceprinter · slog2 · pidin", PURPLE),
            ("C", "RECONCILE", "model vs target comparison", PURPLE),
        ],
    ),
    (
        560,
        "QNX 8.0 TARGET",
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
        1060,
        "EVIDENCE & DELIVERY",
        [
            ("1", "BUILD LOG", "10-qcc-build.txt", PURPLE),
            ("2", "BOOT LOG", "qnx-boot.log", PURPLE),
            ("3", "TARGET LOG", "chronoscope.slog", PURPLE),
            ("4", "SNAPSHOT", "pidin.txt", PURPLE),
            ("5", "CI GATE", "71 tests · 3 OS matrix", TEAL),
            ("6", "FINAL VIDEO", "2:47.74 narrated cut", GREEN),
            ("7", "CODELAB", "11-step live tutorial", GREEN),
        ],
    ),
]

ARCH_Y0 = 220
ARCH_STEP = 86
ARCH_H = 72


def arch_node_y(i: int) -> int:
    return ARCH_Y0 + i * ARCH_STEP


def render_architecture(step: int) -> Image.Image:
    im, d = new_canvas()
    header(d, "Chronoscope — System Architecture", "Host workbench → QNX 8.0 target → inspectable deterministic evidence")
    for x, title, nodes in ARCH_COLS:
        panel(d, x, 170, 440, 700, title)
        reveal = [0, 4, 7, 7, 7, 7, 7][step]
        for i, (badge, label, sub, accent) in enumerate(nodes[:reveal]):
            node(d, x + 16, arch_node_y(i), 408, ARCH_H, badge, label, sub, accent)

    if step >= 3:
        for a, b, label in [(0, 1, "TOML"), (1, 2, "trace"), (2, 3, "findings"), (3, 4, "verified fix")]:
            arrow(d, [(280, arch_node_y(a) + ARCH_H + 2), (280, arch_node_y(b) - 3)], label=label)
        arrow(
            d,
            [(280, arch_node_y(5) + ARCH_H + 2), (280, arch_node_y(6) - 3)],
            DASH,
            dashed=True,
            label="compare",
        )
    if step >= 4:
        arrow(d, [(780, arch_node_y(0) + 36), (1076, arch_node_y(0) + 36)], label="build log")
        arrow(
            d,
            [(968, arch_node_y(6) + 36), (1020, arch_node_y(6) + 36), (1020, arch_node_y(1) + 36), (1076, arch_node_y(1) + 36)],
            label="boot log",
        )
        arrow(
            d,
            [(968, arch_node_y(4) + 36), (1020, arch_node_y(4) + 36), (1020, arch_node_y(2) + 36), (1076, arch_node_y(2) + 36)],
            DASH,
            dashed=True,
        )
        arrow(
            d,
            [(968, arch_node_y(5) + 36), (1020, arch_node_y(5) + 36), (1020, arch_node_y(3) + 36), (1076, arch_node_y(3) + 36)],
            DASH,
            dashed=True,
        )
    if step >= 5:
        arrow(
            d,
            [
                (560, arch_node_y(4) + 36),
                (530, arch_node_y(4) + 36),
                (530, arch_node_y(5) + 36),
                (484, arch_node_y(5) + 36),
            ],
            DASH,
            dashed=True,
            label="slog / pidin",
        )
    if step >= 6:
        arrow(
            d,
            [(468, arch_node_y(4) + 36), (500, arch_node_y(4) + 36), (500, 882), (1080, 882), (1080, arch_node_y(4) + 36), (1076, arch_node_y(4) + 36)],
            label="offline proof",
        )
    footer(d, ["CLI COMMANDS", "QNX APIs & RTOS", "CAPTURED ARTIFACTS", "DELIVERY"])
    return finish(im)


FLOW_NODES = [
    ("MODEL PATH", [
        ("1", "INIT", "starter TOML", BLUE),
        ("2", "SIMULATE", "simulated.json", BLUE),
        ("3", "AUDIT", "verdict + findings", ORANGE),
        ("4", "FIX", "18 patches · 1 kept", ORANGE),
        ("5", "REPORT", "offline HTML", TEAL),
    ]),
    ("QNX TARGET PATH", [
        ("6", "BUILD", "qcc + mkifs", PURPLE),
        ("7", "BOOT", "QEMU x86_64", PURPLE),
        ("8", "SLOGGER2", "slog2f events", PURPLE),
        ("9", "IMPORT", "trace.json", PURPLE),
        ("10", "RECONCILE", "NO COMPARABLE DATA", PURPLE),
    ]),
    ("VERIFICATION & DELIVERY", [
        ("11", "INSPECT", "mkifs lint", TEAL),
        ("12", "VERIFY", "71 tests · 3 OS", TEAL),
        ("13", "DEMO", "all artifacts", TEAL),
        ("14", "VIDEO", "2:47.74 cut", GREEN),
        ("15", "CODELAB", "live tutorial", GREEN),
    ]),
]

FLOW_X = [95, 377, 659, 941, 1223]
FLOW_Y = [260, 450, 640]
FLOW_W = 250
FLOW_H = 88


def render_flow(step: int) -> Image.Image:
    im, d = new_canvas()
    header(d, "Chronoscope — Local Run & Data Flow", "From a clean checkout to a reproducible offline determinism proof")
    panel(d, 60, 170, 1480, 700, "LOCAL DETERMINISM & EVIDENCE PATH")

    row_reveal = [0, 1, 1, 2, 3, 3, 3, 3][step]
    for r, (row_title, nodes) in enumerate(FLOW_NODES):
        d.text((p(95), p(FLOW_Y[r] - 30)), row_title, font=f(15, True), fill=MUTED)
        if row_reveal > r:
            for i, (badge, label, sub, accent) in enumerate(nodes):
                node(d, FLOW_X[i], FLOW_Y[r], FLOW_W, FLOW_H, badge, label, sub, accent)

    if step >= 2:
        for i in range(4):
            arrow(
                d,
                [(FLOW_X[i] + FLOW_W + 4, FLOW_Y[0] + 44), (FLOW_X[i + 1] - 4, FLOW_Y[0] + 44)],
                label=["TOML", "trace", "findings", "patch"][i],
            )
    if step >= 3:
        for i in range(4):
            arrow(
                d,
                [(FLOW_X[i] + FLOW_W + 4, FLOW_Y[1] + 44), (FLOW_X[i + 1] - 4, FLOW_Y[1] + 44)],
                DASH,
                dashed=True,
                label=["qcc", "boot", "slog2", "import"][i],
            )
    if step >= 4:
        for i in range(4):
            arrow(
                d,
                [(FLOW_X[i] + FLOW_W + 4, FLOW_Y[2] + 44), (FLOW_X[i + 1] - 4, FLOW_Y[2] + 44)],
                label=["lint", "tests", "demo", "proof"][i],
            )
    if step >= 5:
        arrow(
            d,
            [(FLOW_X[4] + 125, FLOW_Y[1] - 3), (FLOW_X[4] + 125, FLOW_Y[0] + FLOW_H + 3)],
            DASH,
            dashed=True,
            label="compare",
        )
    if step >= 6:
        arrow(
            d,
            [
                (FLOW_X[3] + 125, FLOW_Y[2] - 3),
                (1520, FLOW_Y[2] - 3),
                (1520, FLOW_Y[0] + 44),
                (FLOW_X[4] + FLOW_W + 3, FLOW_Y[0] + 44),
            ],
            label="verified proof",
        )
    footer(d, ["CLI COMMANDS", "QNX TARGET ARTIFACTS", "VERIFICATION", "DELIVERY"])
    return finish(im)


def main() -> None:
    save_gif(
        [render_architecture(i) for i in range(7)],
        OUT / "system-architecture.gif",
        [750] + [850] * 6,
    )
    save_gif(
        [render_flow(i) for i in range(8)],
        OUT / "local-data-flow.gif",
        [700] + [800] * 7,
    )


if __name__ == "__main__":
    main()

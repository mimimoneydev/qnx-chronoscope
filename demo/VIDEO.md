# Demo video — upload pack

**Base file:** `demo/chronoscope-demo.mp4` (H.264 1920×1080 30 fps / AAC,
`00:02:14.63`). **Final upload file:** `evidence/chronoscope-final.mp4`
(`00:02:47.74`, under the Devpost 3-minute limit); see below.

**Final upload file:** `evidence/chronoscope-final.mp4` (167.74 s / 2:47.74,
1920×1080, 30 fps). This is the original narrated demo plus the real QNX 8.0
target evidence clip and a narrated evidence outro. Full text:
[`evidence/FINAL_VIDEO_TRANSCRIPT.txt`](../evidence/FINAL_VIDEO_TRANSCRIPT.txt).

**Published video:** https://www.youtube.com/watch?v=TApoF32CNp8 — public,
verified playable, and the URL to paste into the Devpost video field.

**YouTube thumbnail:** `docs/assets/chronoscope-youtube-thumbnail.png`
(1280×720, 16:9). Use it when publishing the video; the artwork uses the
project logo's blue/cyan/gold identity and contains no third-party marks.

The video is **original**: every terminal block is live CLI output captured at
build time, every report panel is a screenshot of the generated standalone
HTML, every code excerpt is copied from this repository, and the narration is
generated with the built-in macOS system voice. No third-party trademarks,
logos, stock footage, fonts or music. The QNX name appears only as plain text
to identify the target platform.

The two terminal demonstrations (slides 4 and 7) are **animated live-terminal
segments**: the captured CLI output streams into the terminal window line by
line with a cursor, instead of appearing as a static still. They are rendered
from `capture_all()` stdout by `animated_terminal_frames()` in
`demo/build_video.py` — real output, shown as it arrives, not a mockup. Note
that these are renderings of captured host-side CLI output; they are not a
screen recording of a QNX target.

Regenerate with `python3 demo/build_video.py` (see the header of that script for
the macOS/Chrome/ffmpeg prerequisites). The MP4 is checked in, so nobody needs
to run it.

---

## YouTube upload — completed

1. Published `evidence/chronoscope-final.mp4` to YouTube as **Public**.
2. Public URL: https://www.youtube.com/watch?v=TApoF32CNp8
3. Paste that URL into the Devpost **video** field.
4. Verified: `playabilityStatus: OK`, duration under 3 minutes, audio present.

The title and description used for the upload are retained below for reference.

### Title (≤ 100 characters)

```
Chronoscope for QNX 8.0 — Prove Exactly When Your Code Runs (Devpost Demo)
```

### Description

```
Chronoscope is a host-based determinism workbench for QNX Neutrino 8.0.
It models a real-time system in TOML, simulates the modelled QNX 8.0 scheduler,
audits every deadline, derives a configuration fix verified by counterfactual
re-simulation, imports traceprinter / slog2info / pidin artifacts and publishes
a standalone offline HTML timing report. The shipped trace samples are
synthetic, but genuine QNX 8.0 target artifacts were captured later in `evidence/`:
qcc/mkifs build logs, a boot log, slog2info and pidin captures, and a final
video segment that cites them. Measured WCET calibration remains open.

Demo (all terminal output is real, captured at build time):
  00:00  The problem and the reproducible loop
  00:32  Animated live terminal: audit a brake-by-wire ECU —
         NON-DETERMINISTIC, 57/100, 2 deadline misses, 12 priority inversions
  00:44  Offline interactive timing report
  00:53  Why _NTO_CHF_FIXED_PRIORITY disables QNX message-driven priority
         inheritance
  01:05  Animated live terminal: Determinism Autopilot — 18 QNX configurations
         re-simulated and re-audited, one patch kept
  01:16  Before/after proof: 57 → 100, 2 → 0 misses, 12 → 0 inversions
  01:31  QNX 8.0 target C code and the instrumented mkifs image
  01:43  Trace import, reconciliation and self-verification
  01:56  Codelab, CI, tests and MIT licence

Repository: https://github.com/mimimoneydev/qnx-chronoscope
Landing:    https://mimimoneydev.github.io/qnx-chronoscope/landing.html
Codelab:    https://mimimoneydev.github.io/qnx-chronoscope/
License:    MIT

Built for the QNX Global Hackathon 2026 — Developer Tooling & Host Tools.
Python 3.11+ standard library only; no pip install and no QNX licence are
needed to run the host tool. Try the 60-second quickstart in the README.

Note: the QNX target-side C sources require QNX SDP 8.0 to compile and a QNX
8.0 target to capture live traces. They were compiled with real SDP 8.0, and
QNX 8.0.0 was booted under QEMU on x86_64 Ubuntu; genuine slog2info/pidin
captures are in `evidence/`. target/README.md states exactly what was executed.
No measured model-vs-target WCET agreement is claimed: `reconcile` reports
NO COMPARABLE DATA.
```

### Tags

```
QNX, QNX 8.0, QNX Everywhere, real-time, RTOS, determinism, priority inversion,
traceprinter, slogger2, mkifs, embedded, automotive, DevOps, Devpost, hackathon
```

---

## Narration transcript (original, spoken by the system voice)

1. **Chronoscope for QNX 8.0.** Prove exactly when your code runs. A host-based
   determinism workbench for hard real-time systems.
2. On a hard real-time OS, a missed deadline is a defect, not a slowdown.
   Finding the cause today means reading kernel trace dumps by hand.
3. Describe the system in TOML. Chronoscope simulates the modelled Neutrino
   8.0 scheduler, audits every deadline, derives a fix verified by
   re-simulation, and reconciles against target traces.
4. Here is real output from the shipped brake-by-wire model.
   Non-deterministic, fifty-seven out of one hundred. Two missed deadlines,
   twelve priority inversions, and the blocking thread named.
5. The report is one offline HTML file with an interactive per-thread timeline,
   deadline markers, inversion shading and structured timing evidence.
6. The cause is a channel created with the fixed-priority flag, which disables
   QNX message-driven priority inheritance. A priority fifty client waits
   behind priority thirty logging.
7. The Determinism Autopilot does not guess. It generates eighteen valid QNX
   configurations, re-simulates and re-audits every one, and keeps only a
   measurable improvement.
8. One patch clears fixed priority on the brake channel. Score fifty-seven to
   one hundred, two deadline misses to zero, twelve inversions to zero, verified
   by re-simulation on the modelled scheduler. Target calibration is next.
9. The repository also ships QNX 8.0 target code: native message passing, a
   resource manager, slogger2 instrumentation, and an instrumented mkifs image.
10. The host importers close the loop for traceprinter, slog2info and pidin
    formats. Reconcile the model against a measured QNX target trace once a
    real capture is available; the shipped samples are synthetic.
11. Everything is reproducible: an eleven-step hands-on codelab, seventy-one
    tests, continuous integration, and an MIT licence.
12. Chronoscope for QNX 8.0. Prove exactly when your code runs. Clone the
    repository and try the sixty-second quickstart.

Post-production note: segments 1-12 are the original narration and predate the
VPS capture. In the final cut they are followed by a 20-second real QNX target
evidence clip and a narrated outro that explicitly names `qnx-boot.log`,
`chronoscope.slog` and `pidin.txt`. See `evidence/FINAL_VIDEO_TRANSCRIPT.txt`.

---

## Rule checks

| Rule | Status |
| --- | --- |
| Less than 3 minutes | PASS — duration printed by `build_video.py` and verifiable with `ffprobe` |
| Publicly visible on YouTube | **PASS** — https://www.youtube.com/watch?v=TApoF32CNp8 (public, playable) |
| Shows the project functioning | PASS — two animated live-terminal segments built from captured CLI output, plus real rendered reports |
| Functioning on the device for which it was built | PASS — the host tool runs on macOS (the eligible host-based path); the QNX 8.0 target layer is shown as source, buildfile and build commands. The animated terminals are renderings of captured host CLI output, not a QNX screen capture |
| No third-party trademarks / copyrighted music | PASS — original slides, original narration, plain-text platform references only |
| All materials in English | PASS |

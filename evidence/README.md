# Evidence — real QNX 8.0 target capture

This directory is the landing zone for artifacts produced on an **x86_64 Ubuntu
machine** with QNX SDP 8.0 and QEMU, following
[`LINUX_RUNBOOK.md`](../LINUX_RUNBOOK.md). It is empty of target captures at the
time of writing because the project was developed on an Apple M1 Mac, where
`qcc`, `mkifs` and QEMU are unavailable (QNX SDP 8.0 supports neither macOS nor
ARM hosts).

**Nothing here is fabricated.** The `examples/traces/` directory elsewhere in
this repo holds *synthetic* `traceprinter`-shaped exports of the Chronoscope
simulation, used for offline round-trip testing. Files in this directory, once
captured, come from a real QNX 8.0 target. Do not copy between the two.

## Expected files

| File | Produced by | What it is |
| --- | --- | --- |
| `00-host-environment.txt` | `linux/bootstrap.sh` | OS, arch, Python, QEMU, ffmpeg versions |
| `01-host-verify.txt` | `linux/bootstrap.sh`, `linux/capture_evidence.sh` | Self-verification test log |
| `02-*.txt` … `06-*` | `linux/capture_evidence.sh` | Real `audit` / `fix` / `inspect` / `demo` / `simulate` output |
| `10-qcc-build.txt` | `linux/capture_evidence.sh` | `qcc` + `mkifs` cross-build log |
| `11-qnx-binaries.txt` | `linux/capture_evidence.sh` | `file(1)` output for the QNX binaries |
| `qnx-kernel-trace.txt` | `traceprinter` on QNX 8.0 | Genuine instrumented-kernel trace |
| `chronoscope.slog` | `slog2info -b chronoscope` | Genuine probe log |
| `pidin.txt` | `pidin -F '%P %T %n %p %S'` | Thread priority/state snapshot |
| `20-*` … `23-*` | `linux/capture_evidence.sh` | Import and reconciliation transcripts |
| `reconcile.json` | `chronoscope reconcile --json` | Measured model-vs-target WCET drift |
| `qnx-boot.mp4` | `linux/record_video.sh` | ~20 s of the demo running on QNX 8.0 |
| `chronoscope-demo-qnx.mp4` | `linux/record_video.sh` | Demo video + QNX footage, `< 180 s` |
| `SUMMARY.md` | `linux/capture_evidence.sh` | Auto-generated status + measured verdict |

`SUMMARY.md` is generated from the files actually present and marks anything
not yet captured as `NOT YET CAPTURED`, so the repository can never silently
overclaim an on-target run.

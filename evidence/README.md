# Evidence — real QNX 8.0 target capture

This directory holds the evidence ledger for the project. Host-side logs come
from macOS/Linux/Windows with Python 3.11+; QNX-specific artifacts were built
and captured on **x86_64 Ubuntu** machines following
[`LINUX_RUNBOOK.md`](../LINUX_RUNBOOK.md).

**Nothing here is fabricated.** The `examples/traces/` directory elsewhere in
this repo holds *synthetic* `traceprinter`-shaped exports of the Chronoscope
simulation, used for offline round-trip testing. Files in this directory are
real command output from the host tool, a real SDP 8.0 cross-build, or a real
QNX 8.0 target. Do not copy between the two.

## What was actually captured

| Artifact | Produced by | What it proves |
| --- | --- | --- |
| `01-host-verify.txt` | `python3 -m chronoscope verify` | 71 tests, 0 failures on the host |
| `10-qcc-build.txt` | Real SDP 8.0 on x86_64 Ubuntu | `qcc -Vgcc_ntox86_64` compiled lib/demo/resmgr and `mkifs` built the IFS |
| `11-qnx-binaries.txt` | `file(1)` | QNX/ELF x86-64 binaries with `/usr/lib/ldqnx-64.so.2` |
| `qnx-target/` | GitHub Actions build artifact | Compiled binaries and IFS from the real SDP 8.0 build |
| `qnx-boot.log` | QEMU serial console on x86_64 Ubuntu | QNX 8.0.0 booted with `procnto-smp-instr` and reached `login:` |
| `qnx-demo-output.txt` | Compiled demo on the QNX target | Both demo runs: fixed-priority 2 misses/1543 us, inherit 1 miss/1843 us |
| `chronoscope.slog` | `slog2info -b chronoscope` on target | Genuine probe log; includes `PRIORITY_BOOST brake_server 20 -> 50` |
| `pidin.txt` | `pidin -F '%P %T %n %p %S'` on target | Genuine thread snapshot confirming `procnto-smp-instr` |
| `20-import-traceprinter.txt`, `21-import-slog2.txt`, `22-import-pidin.txt` | `chronoscope import` | Host importers parse real QNX-format artifacts |
| `reconcile.json` | `chronoscope reconcile` | `NO COMPARABLE DATA` — measured WCET drift is **not** claimed |
| `qnx-terminal-clip.mp4` | ffmpeg rendering of real console lines | 20 s target-output clip (not a graphical screen recording) |
| `chronoscope-demo-qnx.mp4` | Demo + QNX clip | 147.47 s extended video |
| `chronoscope-final.mp4` | Demo + QNX clip + narrated evidence outro | Final 167.74 s upload video |
| `FINAL_VIDEO_TRANSCRIPT.txt` | Manual transcript | Full text of the final video |
| `SUMMARY.md` | `linux/capture_evidence.sh` | Auto-generated status + current evidence verdict |

## Honest limits

- `qnx-kernel-trace.txt` is still absent: no clean `traceprinter` dump was
  captured, because the QEMU run under TCG did not yield a usable .kev dump.
- `evidence/reconcile.json` therefore reports **NO COMPARABLE DATA**. The
  genuine slog does not expose model job segments, so measured model-vs-target
  WCET drift remains unavailable.
- The `qnx-terminal-clip.mp4` is a rendered serial-console/log clip, not a
  graphical screen recording of the QNX desktop.
- `SUMMARY.md` is generated from files actually present and marks missing
  items as `NOT YET CAPTURED`, so the repository cannot silently overclaim.

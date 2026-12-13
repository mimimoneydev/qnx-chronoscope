# Devpost story answers — Chronoscope for QNX 8.0

Copy-paste each section below into the matching field of the Devpost
**Enter a Submission** form. Written in first person, in plain human voice.

---

## Inspiration

It started with a brake-by-wire ECU and a sentence nobody could really defend:
"the loop usually finishes in 2 ms." Usually isn't a number you can put in a
safety case. I spent the better part of three days scrolling a `traceprinter`
dump trying to answer one small question: which lower-priority thread was on
the CPU at the exact microsecond a high-priority job missed its deadline?

QNX 8.0 gives you an unusual amount of control over scheduling — 256 priority
levels, message-driven priority inheritance, sporadic servers, runmasks — but
that control is also what makes a system easy to misconfigure. The tooling
hands you a trace and wishes you luck. I wanted an answer I could attach to a
review: this job missed, by this much, because of this setting, and here is the
change that fixes it.

---

## What it does

Chronoscope is a host-side determinism workbench for QNX 8.0. I describe a
system in a small TOML file — threads, priorities, scheduling policies,
channels, deadlines — and it simulates the Neutrino scheduler and tells me
whether those deadlines actually hold.

`audit` gives a 0–100 determinism score, every deadline miss with its
magnitude, every priority inversion with the thread that caused it, and
worst-case response time. `fix` doesn't just offer advice; it searches QNX
configurations, re-simulates each candidate and keeps only the patch that
holds. On the brake-by-wire model, that meant 18 configurations evaluated and
one kept: clearing a fixed-priority channel took the system from 57/100 with 2
misses and 12 inversions to 100/100 with none.

It also imports `traceprinter`, `slog2info` and `pidin` output, lints `mkifs`
buildfiles, and writes a standalone HTML proof I can attach to a review. All
of that runs with Python and no QNX licence. I'm careful about the boundary:
the "verified fix" is verified by re-simulation on my model of the Neutrino
scheduler. Genuine QNX 8.0 target logs now prove that the compiled code ran
and that message-driven priority boosts happened, but they are not a WCET
measurement of `procnto`, and `reconcile` honestly reports `NO COMPARABLE DATA`
instead of inventing drift numbers.

---

## How we built it

The host engine is plain Python 3.11+ standard library, zero dependencies.
That was deliberate — a tool judges can't install is a tool nobody runs. The
scheduler encodes QNX 8.0 specifics rather than generic RTOS behaviour:
256 priorities, the `procnto -P` ceiling, `PROCMGR_AID_PRIORITY`,
message-driven priority inheritance, FIFO/RR/SPORADIC policies, adaptive
partitioning and SMP runmasks.

On the target side I wrote a small C probe library, a `/dev/chronoscope`
resource manager, an instrumented `mkifs` image and the brake-by-wire demo.
The compiled resource manager uses `resmgr_attach()`/`io_devctl()`; the demo
uses `ChannelCreate()`, `MsgSend()`/`MsgReceive()`/`MsgReply()`,
`procmgr_ability(PROCMGR_AID_PRIORITY)` and `slog2f()`/`slog2_register()`.
The loop is always the same: model → simulate → audit → fix verified by
counterfactual re-simulation → reconcile against a target trace → publish the
evidence.

71 tests pin the scheduler semantics, CI runs them across Linux, macOS and
Windows, and a drift gate fails the build if generated artifacts change. The
11-step codelab, the one-page landing view, two direction-driven GIF diagrams
and the 2:47.74 demo video were all produced from real output. The public demo
is at https://www.youtube.com/watch?v=TApoF32CNp8.

---

## Challenges we ran into

The hardest part was getting the semantics right. QNX priority inheritance is
driven by synchronous message passing, not the mutex-flavoured model I learned
first, and the docs are dense about privileged priorities and what happens at
254/255. I wrote tests for each rule so I would notice when my mental model
drifted.

The honest constraint was hardware. The project started on an Apple M1, and
QNX SDP 8.0 doesn't support macOS or ARM hosts. I refused to fake a target
trace, so I made the host side fully runnable and documented exactly what was
verified. Later I installed the free SDP 8.0 on a free x86_64 GitHub Actions
runner and compiled the real thing. That was worth the wait: the actual
`qcc -Vgcc_ntox86_64` build caught six QNX 7→8 API changes my host tests never
could — the variadic `procmgr_ability()` API, removed `SIGEV_PULSE_INIT` and
`SETIOV` helpers, pthread moving into libc, and changes to the `mkifs`
buildfile. All are fixed and the compiled binaries plus logs are in
`evidence/`.

I then booted QNX 8.0.0 under QEMU on an x86_64 Ubuntu server and ran the
compiled demo there. That setup was its own puzzle: no `/dev/kvm`, so QEMU ran
under TCG, plus QNX's launcher needed a bridge, an SSH identity path and a
headless graphics fix. I captured genuine `slog2info` output (including
`PRIORITY_BOOST brake_server 20 -> 50`) and a real `pidin` snapshot confirming
`procnto-smp-instr`. A clean `traceprinter` dump is still missing, and I say so
instead of claiming measured model-vs-target drift.

Smaller annoyances were real too. One CI push showed every test green but the
job red because `setup-python` tried to cache a pip directory this
zero-dependency project never creates.

---

## Accomplishments that we're proud of

The flagship result: one configuration flag, found by search rather than
guessed, that turns an unsafe brake-by-wire system into a deterministic one —
with the same before/after numbers in the CLI, the HTML proof and the video.

I'm also proud that the tool is boring to install. One clone, no pip packages,
71 tests green on three operating systems in public CI. Every HTML report is
standalone, so a judge can open it offline and see the exact failure and fix.
The 11-step codelab teaches someone else to find a priority inversion in about
40 minutes. The one-page landing view pulls it together: the logo, an animated
preview captured from the real generated HTML report, the QNX evidence strip
and a direct 60-second quickstart button.

And I'm proud of the real QNX evidence. It would have been easy to say "the C
should compile"; instead there are genuine QNX 8.0 binaries, a bootable IFS, a
real QNX 8.0.0 boot log, target `slog2info`/`pidin` captures, a final 2:47.74
video with a narrated evidence outro, a full transcript and two professional
architecture/data-flow GIFs. The compiler output, target logs and video are
all linked from the README and `evidence/`.

---

## What we learned

Determinism turned out to be a property of configuration, not just code. The
brake-by-wire model's C logic never changed; one channel flag moved it from 12
priority inversions to none. A code review won't catch that — a scheduling
review will.

I also learned that a plausible-sounding recommendation is nearly worthless
in a safety context. Early on the tool printed advice; it felt helpful and was
actually dangerous, so I replaced it with counterfactual verification:
simulate the change, show the score, keep it only if it holds. Compiling with
the real QNX toolchain taught me a second lesson: documentation and tests are
not the same as a compiler. The build found API breaks I had no way to see on
the host.

Booting the target taught me a third lesson: "we compiled it" and "we ran it"
are different claims, and only one of them survives scrutiny. The serial
console, `slog2info` and `pidin` gave me evidence I could commit to the repo.
The mundane lesson stuck too: if you want someone to trust a number, make it
reproducible from a clean checkout. That's why CI checks generated artifacts
for drift.

---

## What's next for QNX 8.0 Chronoscope

Near term, I want to close the measurement loop. QNX 8.0.0 already boots under
QEMU and produces genuine `slog2info` and `pidin` evidence, but a clean
`traceprinter` / `.kev` capture is still missing. The next build is a nightly
CI job that boots the instrumented image, runs the compiled demo, captures
kernel events, imports them and publishes a measured drift report. The result
would be a committed `evidence/reconcile.json` with real WCET deltas instead
of `NO COMPARABLE DATA`.

Next, I'll make the model easier to feed from real code. A source adapter would
read C sources, `mkifs` buildfiles and Makefiles, then draft a TOML skeleton
with threads, channels, priorities and deadlines. A VS Code extension could
run `audit` and `fix` on save, underline risky `_NTO_CHF_FIXED_PRIORITY`
channels or privileged calls, and apply a verified patch only after showing
the score change.

I'll also deepen scheduler fidelity: sporadic replenishment, adaptive
partition budgets and critical threads, SMP migration costs, interrupt
nesting and priority ceilings. Each new rule lands with a model-level test
and a target capture that can falsify it.

For deployment, I want a zero-install release bundle: a single static CLI, a
downloadable evidence viewer, and an offline copy of the codelab. The GitHub
Pages site will grow into a documentation hub with interactive examples and a
gallery of reproducible timing defects.

Longer term, I want a multi-node QNX determinism mode for distributed ECUs,
importers for Momentics / System Profiler exports, and an open corpus of
small, licence-clean QNX 8.0 timing defects. It's MIT licensed, and the goal
is to turn Chronoscope from a hackathon tool into a shared way to review
scheduling decisions.

---

## Notes for the entrant (not part of the submission)

* Every number above is reproducible from a clean checkout with
  `python3 -m chronoscope verify` and `python3 -m chronoscope fix
  models/brake-by-wire.toml --out fixed.toml --report proof.html`.
* Real compiler output: `evidence/10-qcc-build.txt` and
  `evidence/11-qnx-binaries.txt`; binaries in `evidence/qnx-target/`.
* Real target evidence: `evidence/qnx-boot.log`, `evidence/chronoscope.slog`,
  `evidence/pidin.txt` and `evidence/qnx-demo-output.txt`.
* Public demo: https://www.youtube.com/watch?v=TApoF32CNp8
  (2:47.74). Transcript: `evidence/FINAL_VIDEO_TRANSCRIPT.txt`.
* Diagrams: `docs/assets/system-architecture.gif` and
  `docs/assets/local-data-flow.gif`, generated by `demo/generate_diagrams.py`.
* The admission that no clean `traceprinter` dump and no measured model-vs-target
  drift exist yet is intentional. QNX engineers are the judges — a fabricated
  trace would be spotted immediately.

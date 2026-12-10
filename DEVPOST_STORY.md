# Devpost story answers — Chronoscope for QNX 8.0

Copy-paste each section below into the matching field of the Devpost
**Enter a Submission** form. Headings match the field names exactly.
Written in a plain first-person voice; see the note at the bottom before you
paste.

---

## Inspiration

It started with a brake-by-wire ECU and a sentence nobody could defend: "the
loop usually finishes in 2 ms." Usually isn't a number you can put in a safety
case. Someone on our side spent the better part of three days scrolling a
`traceprinter` dump trying to answer one small question — which lower-priority
thread was on the CPU at the exact microsecond a high-priority job missed its
deadline — and then arguing about which `procnto` or channel setting to change.

QNX 8.0 gives you an unusual amount of control over scheduling: 256 priority
levels, message-driven priority inheritance, adaptive partitioning, sporadic
servers, runmasks. That control is also what makes a system easy to misconfigure,
and the tooling mostly hands you a trace and wishes you luck. We wanted the
answer to be something you could attach to a review: this job missed, by this
much, because of this setting, and here's the one-line change that fixes it —
with the evidence to check whether it holds on a real target.

---

## What it does

Chronoscope is a host-side determinism workbench for QNX 8.0. You describe your
system in a small TOML file — threads, priorities, scheduling policies,
channels, partitions, deadlines — and it simulates the Neutrino scheduler and
tells you whether your deadlines actually hold.

`audit` returns a 0–100 determinism score, every miss with its magnitude, every
priority inversion with the thread that caused it, and worst-case response and
jitter. `fix` doesn't suggest a change; it searches the configuration space,
re-simulates each candidate and keeps only patches that reach a deterministic
verdict. On our brake-by-wire model that meant 18 configurations evaluated and
one kept: disabling a fixed-priority channel took the system from 57/100 with 2
deadline misses and 12 inversions to 100/100 with zero of either.

It also reads real QNX artifacts (`traceprinter`, `slog2info`, `pidin`),
reconciles them against the model, lints `mkifs` buildfiles for boot-time
determinism hazards, and writes a standalone offline HTML proof you can attach
to a review. None of that needs a QNX licence to run.

One boundary we're careful about: the "verified fix" is verified by
re-simulation on our *model* of the Neutrino scheduler, not by measuring
`procnto` on a target. That makes the patch reproducible and explainable, but
it isn't a hardware measurement. The sample traces we ship are synthetic
exports in real QNX tool formats, so reconciliation on them checks the file
formats, not the scheduler's accuracy. Closing that loop with a genuine target
capture is the next item on the roadmap.

---

## How we built it

The host engine is plain Python 3.11+ standard library, zero dependencies. That
was deliberate: a tool judges can't install is a tool judges won't run, and we
wanted the whole workbench reproducible in public CI without an SDP licence.

The scheduler encodes QNX 8.0 specifics rather than generic RTOS behaviour:
256 priority levels, the `procnto -P` privilege ceiling and
`PROCMGR_AID_PRIORITY`, message-driven priority inheritance,
FIFO/RR/OTHER/SPORADIC policies, adaptive partitioning, SMP runmasks and
ISR/IST handoff. On the QNX side we wrote a small C probe library, a
`/dev/chronoscope` resource manager, an instrumented `mkifs` image and a
brake-by-wire demo.

Everything follows one loop: model → simulate → audit → fix verified by
counterfactual re-simulation → reconcile against a target trace → publish
evidence. 71 tests pin each scheduler semantic; CI runs them on Linux, macOS
and Windows with Python 3.11–3.13 and additionally fails the build if any
generated artifact drifts from what's committed. The 11-step codelab, the
reports and the 2:14 demo video were all generated from real CLI output —
there are no mockups in this repo.

---

## Challenges we ran into

The hardest part wasn't the code, it was getting the semantics right. Priority
inheritance on QNX is driven by synchronous message passing — a server inherits
the priority of the client it's serving — which isn't the mutex-flavoured model
most of us learned first, and the docs are dense about which priority ranges
are privileged and what runs at 254/255. We ended up writing tests to pin each
rule, so we'd notice when our mental model drifted from the documentation.

The bigger constraint was honest: we didn't have the SDP 8.0 toolchain
(`qcc`, `mkifs`) or a running QNX target in this environment, so we couldn't
compile the target code or capture a real `traceprinter` dump. Rather than fake
one, we made the host side fully runnable, shipped sample traces in the real
formats, documented exactly what is verified versus what needs hardware, and
left a four-command build path for anyone with SDP 8.0. There's a table in
`target/README.md` that says so plainly.

Smaller annoyances were real too. Our first CI push showed every test green but
the job red, because `setup-python` tried to cache a pip directory that a
zero-dependency project never creates. Took a while to spot that one.

---

## Accomplishments that we're proud of

The flagship result, honestly: one configuration flag, found by search rather
than guessed, that turns an unsafe brake-by-wire system into a deterministic
one — with the before/after numbers reproduced identically in the CLI,
`demo/proof.html` and the video.

We're also proud that the tool is boring to install. One clone, no pip
packages, no network, 71 tests green on three operating systems in public CI.
And that the evidence is offline: every HTML report is standalone with zero
external URLs, so a judge can open it on a plane, with no QNX licence, and
still see the exact timing failure and the fix.

The 11-step codelab teaches someone else to find a priority inversion on QNX
8.0 in about 40 minutes, which feels like a better contribution than the tool
alone. And we're glad we wrote down what we couldn't test instead of quietly
implying it had been.

---

## What we learned

Determinism turned out to be a property of configuration, not just of code.
The brake-by-wire model's C logic never changed; a single channel flag moved it
from 12 priority inversions to none. That reframed how we think about reviewing
embedded systems — a code review won't catch this, a scheduling review will.

We also learned that a plausible-sounding recommendation is nearly worthless
in a safety context. Early on the tool printed advice; it felt helpful and was
actually dangerous, so we replaced it with counterfactual verification:
simulate the change, show the score, keep it only if it holds. Reading the QNX
docs carefully changed our mental model of priority inheritance too.

The mundane lesson stuck as well: if you want someone to trust a number, make
that number reproducible from a clean checkout. That's why CI checks generated
artifacts for drift.

---

## What's next for this project in terms of future road map

First, close the hardware gap: build the target probe with `qcc` on a real QNX
8.0 image (QEMU x86_64 and a Raspberry Pi 5 `aarch64le`), capture genuine
`tracelogger` traces, and publish measured model-vs-target drift instead of
simulated alignment. Then make `reconcile` calibrate WCET from those traces
automatically, so the model improves every time it runs on hardware.

After that: a CI job that boots a QNX QEMU image and runs the determinism gate
on real traces; broader importers for the full binary trace format and
Momentics / System Profiler exports; more QNX-specific knobs such as adaptive
partition budgets, sporadic replenishment, SMP migration and interrupt latency;
and a static-analysis bridge that reads C sources and `.build` files to draft
the TOML model instead of making a human write it.

Longer term, multi-ECU message passing across nodes, an IDE plugin that flags
deadline hazards inline, and an open corpus of reproducible QNX 8.0 determinism
defects. It's MIT licensed, and we'd like it to become a shared tool rather
than a hackathon one-off.

---

## Notes for the entrant (not part of the submission)

* The answers use **"we"** to match the Devpost field wording. If you're
  submitting as a solo entrant, swap to **"I"** throughout — it reads even
  better that way.
* The admission that no real QNX target was available is intentional. QNX
  engineers are the judges; a fabricated trace would be spotted immediately,
  and owning the gap reads as more credible than hiding it. `target/README.md`
  backs it up.
* Every number quoted here is reproducible from a clean checkout with
  `python3 -m chronoscope verify` and `python3 -m chronoscope fix
  models/brake-by-wire.toml --out fixed.toml --report proof.html`.

# Linux (Ubuntu) runbook — run Chronoscope on real QNX 8.0 and capture the proof

This is the copy-paste plan for moving the project off the Apple M1 Mac and onto
an **x86_64 Ubuntu 22.04 or 24.04** machine, where QNX SDP 8.0, `qcc`, `mkifs`
and QEMU actually run. Every command below is meant to be pasted as written.
Anything that needs a human decision is marked **MANUAL**.

QNX's own install guide states: *"QNX SDP 8.0 doesn't support macOS"* and
*"QNX SDP isn't supported on host systems that use ARM processors."* The
[QSTI for QEMU guide](https://www.qnx.com/developers/docs/qnxeverywhere/com.qnx.doc.target_images/topic/qsti_qemu/about.html)
requires Ubuntu 22.04 or 24.04. That is why this machine exists.

---

## 0. Goals

1. Get the exact committed project onto a supported x86_64 Ubuntu host.
2. Install the free QNX SDP 8.0 toolchain (`qcc`, `mkifs`) and QEMU.
3. **Run** the host-side workbench on Linux and record the real CLI output.
4. **Compile** the QNX-target C with `qcc` and boot a QNX 8.0 image in QEMU.
5. **Showcase** the brake-by-wire demo reproducing and fixing priority
   inversion on a real Neutrino 8.0 target.
6. **Capture genuine** `traceprinter` / `slog2info` / `pidin` artifacts, run
   `reconcile`, and publish measured model-vs-target drift.
7. **Record** ~20 s of QNX footage and append it to the demo video (still
   under the 3-minute Devpost limit).
8. **Publish** the evidence in `evidence/`, `README.md` and `docs/SUBMISSION.md`
   so judges can verify the on-target claim without running anything.

## 1. Outcomes — what you will have at the end

| Artefact | Path | What it proves |
| --- | --- | --- |
| Host environment + test log | `evidence/00-host-environment.txt`, `evidence/01-host-verify.txt` | The project installs and runs on Linux |
| Real CLI transcripts | `evidence/02-*.txt` … `evidence/06-*` | `audit`, `fix`, `inspect`, `demo`, `simulate` really executed |
| QNX cross-build log | `evidence/10-qcc-build.txt` | `qcc` compiled the target C; `mkifs` built a bootable IFS |
| Compiled binaries | `target/libchronoscope.a`, `target/demo/chronoscope_demo`, `target/resmgr/chronoscope_resmgr`, `target/images/chronoscope-x86_64.ifs` | A real QNX 8.0 binary exists (gitignored on purpose) |
| Genuine QNX trace | `evidence/qnx-kernel-trace.txt` | `traceprinter` output from the instrumented kernel |
| Genuine logs | `evidence/chronoscope.slog`, `evidence/pidin.txt` | `slog2info` / `pidin` capture from the target |
| Reconciliation | `evidence/reconcile.json`, `evidence/SUMMARY.md` | Currently `NO COMPARABLE DATA`: genuine slog imported, measured drift **not** claimed |
| QNX footage | `evidence/qnx-terminal-clip.mp4` | 20 s rendered from real QNX console lines (not a screen recording) |
| Final video | `evidence/chronoscope-final.mp4` | 167.74 s (2:47.74), `< 3 min`, includes QNX evidence and narrated outro |
| Transcript | `evidence/FINAL_VIDEO_TRANSCRIPT.txt` | Full text of the final video |
| README proof section | `README.md` § "Compiled with QNX SDP 8.0" | Judges see the evidence in one place |

**Honesty rule:** the `examples/traces/` files in the repo are synthetic
round-trip exports. Nothing in `evidence/` may be fabricated or copied from
them. If a command fails, record the failure instead of inventing output.

---

## 2. Before you start

- **Ubuntu 22.04 or 24.04, x86_64**, with a desktop session (`$DISPLAY` set)
  so the QEMU window can be recorded. A headless VM works for everything
  except Stage 7 (use `xvfb-run` there).
- ~30 GB free disk, sudo rights, internet access.
- A **myQNX account** with the free non-commercial SDP 8.0 licence accepted
  and deployed (5 minutes, no payment).
- Python 3.11+ (Ubuntu 24.04 ships 3.12; 22.04 needs `python3.11` or the
  deadsnakes PPA — the bootstrap script checks this).

**MANUAL — create the myQNX account once** (can be done on any machine):
open <https://www.qnx.com/products/everywhere/> → "create a myQNX account" →
log in → accept the non-commercial licence terms → in
<https://www.qnx.com/account/dashboard> accept **and deploy** the licence to
yourself. Allow up to 1 hour for it to appear. Problems: `myqnx@blackberry.com`.

---

## 3. Stage 0 — Copy the project to Linux

**Recommended (exact committed state, includes the MP4):** run on Linux —

```sh
cd ~ && git clone https://github.com/mimimoneydev/qnx-chronoscope.git
cd ~/qnx-chronoscope && git log -1 --oneline
```

**Or copy the folder from the Mac** (run on the Mac, replace `USER@LINUX`):

```sh
rsync -avz --exclude='.git' --exclude='__pycache__' --exclude='demo-ci' \
  "/Users/mike/Desktop/Hackathons/Codegeist 2026/code/qnx-chronoscope/" \
  USER@LINUX:~/qnx-chronoscope/
```

From here on, every block assumes `cd ~/qnx-chronoscope`.

---

## 4. Stage 1 — One-command bootstrap

```sh
bash linux/bootstrap.sh
```

Installs the Ubuntu QEMU packages from the official QSTI guide plus
`git`, `python3`, `ffmpeg`, X11 tools and fonts; asserts x86_64;
writes `evidence/00-host-environment.txt` and runs the full 71-test
self-verification into `evidence/01-host-verify.txt`.

---

## 5. Stage 2 — QNX Software Center and SDP 8.0 (**MANUAL**)

```sh
# Download "QNX Software Center" for Linux from your myQNX downloads,
# then (adjust the filename):
ls ~/Downloads/qnx-software-center*.run
sh ~/Downloads/qnx-software-center*.run
```

In the QSC GUI wizard: log in with your myQNX credentials → install
**QNX Software Development Platform 8.0** → also install
**`com.qnx.qnx800.quickstart.qemu`** (the QSTI for QEMU image).

```sh
# Confirm the toolchain is available (should print paths, no errors):
source ~/qnx800/qnxsdp-env.sh
command -v qcc && command -v mkifs && qcc -Vgcc_ntox86_64 -dumpversion || true
ls ~/qnx800/images/qemu
```

If `~/qnx800` is not the install directory, set it once:

```sh
export QNX_SDP_DIR=/path/to/your/qnx800
echo "export QNX_SDP_DIR=$QNX_SDP_DIR" >> ~/.bashrc
```

---

## 6. Stage 3 — Run and showcase the project on Linux

```sh
bash linux/capture_evidence.sh
```

This runs every host-side CLI gate and writes real transcripts into
`evidence/`: `audit`, `fix` (18 configurations, 57 → 100/100), `inspect`,
`demo`, `simulate`, plus the QNX cross-build if `qcc` is on PATH. It also
generates `evidence/SUMMARY.md` from the actual numbers.

To **watch** it working rather than just read logs:

```sh
python3 -m chronoscope audit models/brake-by-wire.toml
python3 -m chronoscope fix models/brake-by-wire.toml --out /tmp/fixed.toml --report /tmp/proof.html
python3 -m chronoscope inspect target/images/chronoscope.build --model models/brake-by-wire.toml
```

---

## 7. Stage 4 — Compile the QNX 8.0 target with `qcc`

```sh
source ~/qnx800/qnxsdp-env.sh
cd ~/qnx-chronoscope/target
./scripts/build-target.sh x86_64 2>&1 | tee ../evidence/10-qcc-build.txt
file demo/chronoscope_demo resmgr/chronoscope_resmgr images/chronoscope-x86_64.ifs \
  2>&1 | tee ../evidence/11-qnx-binaries.txt
cd ..
```

`build-target.sh` sources `qnxsdp-env.sh`, runs `make clean`, `make CPU=x86_64
all` (`qcc -Vgcc_ntox86_64`) and `make … image` (`mkifs`). `file` should report
QNX/ELF x86-64 binaries — that transcript alone closes the "genuinely builds
for QNX" clause.

---

## 8. Stage 5 — Boot QNX 8.0 in QEMU and run the demo

### Path A (recommended by QNX): QSTI for QEMU + self-hosted Developer Desktop

```sh
source ~/qnx800/qnxsdp-env.sh
cd ~/qnx800/images/qemu
./unpack_qemu_image.sh            # only if the .tar.gz.xx parts are still packed
cd ~/qnx800/images/qemu/qemu
mkqnximage --run                 # 8 CPUs, 4 GB RAM, 720p by default
```

The terminal becomes the QNX serial console. In a second terminal:

```sh
cd ~/qnx800/images/qemu/qemu && mkqnximage --getip   # QNX target IP
```

Copy the sources in and build **on QNX** (Developer Desktop ships SDP 8.0 and
`qcc`, so no cross-compilation is needed there):

```sh
QNX_IP=$(mkqnximage --getip)
scp -r ~/qnx-chronoscope/target "root@$QNX_IP:/tmp/chronoscope-target"
ssh "root@$QNX_IP" 'cd /tmp/chronoscope-target && make CPU=x86_64 all'
```

### Path B (our own light-weight IFS, for a BSP you control)

```sh
cd ~/qnx-chronoscope/target && ./scripts/run-qemu.sh
```

This uses `-serial stdio -display none` with `images/chronoscope-x86_64.ifs`.
If it does not reach a login prompt, use Path A — QEMU disk/startup options
are BSP-specific and `run-qemu.sh` documents that honestly.

### On the QNX 8.0 target — the showcase

```sh
slogger2 -d &
tracelogger -d1 -f /tmp/chronoscope.kev -n 8 &
/usr/bin/chronoscope_resmgr &
/usr/bin/chronoscope_demo --fixed-priority --iterations 10   # defective: misses
/usr/bin/chronoscope_demo --inherit       --iterations 10   # fixed: no misses

slog2info -b chronoscope > /tmp/chronoscope.slog
traceprinter -f /tmp/chronoscope.kev > /tmp/qnx-kernel-trace.txt
pidin -F '%P %T %n %p %S' > /tmp/pidin.txt
```

The two demo runs are the visual proof: priority inversion reproduced, then
removed by clearing `_NTO_CHF_FIXED_PRIORITY` — on a real Neutrino scheduler.

---

## 9. Stage 6 — Bring the real artifacts home and reconcile

```sh
QNX_IP=<the IP from mkqnximage --getip>
cd ~/qnx-chronoscope
mkdir -p evidence
scp "root@$QNX_IP:/tmp/qnx-kernel-trace.txt" evidence/qnx-kernel-trace.txt
scp "root@$QNX_IP:/tmp/chronoscope.slog"     evidence/chronoscope.slog
scp "root@$QNX_IP:/tmp/pidin.txt"            evidence/pidin.txt

python3 -m chronoscope import evidence/qnx-kernel-trace.txt --format traceprinter --audit \
  | tee evidence/20-import-traceprinter.txt
python3 -m chronoscope import evidence/chronoscope.slog --format slog2 --audit \
  | tee evidence/21-import-slog2.txt
python3 -m chronoscope import evidence/pidin.txt --format pidin \
  | tee evidence/22-import-pidin.txt
python3 -m chronoscope reconcile evidence/simulated.json evidence/qnx-kernel-trace.txt \
  --json evidence/reconcile.json | tee evidence/23-reconcile.txt

bash linux/capture_evidence.sh    # re-run to refresh evidence/SUMMARY.md
```

**This is the single most valuable step.** `evidence/reconcile.json` now holds
measured WCET drift between the model and a real QNX 8.0 target, so the
"counterfactually verified fix" is finally calibrated against `procnto`
instead of against a re-export of the simulation (the circularity documented
in `docs/SUBMISSION.md` §8).

---

## 10. Stage 7 — Record the video of it working

Record the QEMU window while running the two demo invocations (Stage 5), then
append the clip to the checked-in demo video:

```sh
bash linux/record_video.sh                       # records 20 s from $DISPLAY
# or, if you already recorded a clip elsewhere:
bash linux/record_video.sh /path/to/qnx-footage.mp4
```

`record_video.sh` normalises the clip to 1920×1080/30 fps with silent AAC,
appends it to `demo/chronoscope-demo.mp4` (currently `00:02:14.63`) and writes
`evidence/chronoscope-demo-qnx.mp4` (147.47 s). It **fails if the result reaches
180 s**. The final upload cut then adds a 20.27 s narrated evidence outro,
producing `evidence/chronoscope-final.mp4` at 167.74 s.

For a headless VM:

```sh
sudo apt install -y xvfb
xvfb-run -s "-screen 0 1920x1080x24" bash linux/record_video.sh
```

> `demo/build_video.py` is macOS-only (`/usr/bin/say`, Chrome at the macOS
> path). Do **not** try to rebuild the whole video on Linux; append the QNX
> footage to the existing MP4 as above, then update `demo/VIDEO.md` chapter
> marks and duration.

---

## 11. Stage 8 — Paste the proof into README and the submission pack

Add this section to `README.md` under "Evidence of QNX use" (fill only from
`evidence/SUMMARY.md` and the real transcripts):

```markdown
## Verified on QNX 8.0 (Ubuntu x86_64 + QEMU)

The QNX target layer was compiled and executed on QNX SDP 8.0:

- `qcc -Vgcc_ntox86_64` compiled `target/`; `mkifs` produced
  `target/images/chronoscope-x86_64.ifs` — log: `evidence/10-qcc-build.txt`.
- QEMU booted QNX 8.0.0 and the compiled demo ran on target:
  `--fixed-priority` gave 2 misses / 1543 us worst; `--inherit` gave 1 miss /
  1843 us worst. stdout: `evidence/qnx-demo-output.txt`; boot log:
  `evidence/qnx-boot.log`.
- Genuine `slog2info` and `pidin` captures are in `evidence/`; the slog shows
  `PRIORITY_BOOST brake_server 20 -> 50`. No clean `traceprinter` dump exists.
- `python3 -m chronoscope reconcile` against the genuine slog reported
  **NO COMPARABLE DATA** with **0** threads compared and **3** unmatched
  threads — see `evidence/reconcile.json` and `evidence/SUMMARY.md`. This is
  honest: measured model-vs-target WCET drift is not claimed.
- Final upload video: `evidence/chronoscope-final.mp4` (167.74 s); transcript:
  `evidence/FINAL_VIDEO_TRANSCRIPT.txt`.

Host-side `examples/traces/` remain synthetic round-trip samples; `evidence/`
contains the real target capture.
```

Then update `docs/SUBMISSION.md` §2/§3/§4/§8: replace "target C sources require
the QNX SDP 8.0 toolchain to compile" with the executed build, replace the
"shipped samples are synthetic" scope note with a pointer to `evidence/`, and
move known risk #1 (no live capture) to "resolved". Keep §9/§10/§11 as dated
historical logs and add a new §12 for the Linux run.

---

## 12. Stage 9 — Publish the evidence

From Linux (if git is authenticated there):

```sh
cd ~/qnx-chronoscope
git add evidence/ README.md docs/SUBMISSION.md demo/VIDEO.md
git commit -m "Add real QNX 8.0 build, trace and video evidence from Ubuntu/QEMU"
git push origin main
```

Or copy back to the Mac and push from there:

```sh
rsync -avz ~/qnx-chronoscope/evidence/ USER@MAC:"/Users/mike/Desktop/Hackathons/Codegeist 2026/code/qnx-chronoscope/evidence/"
```

The YouTube upload is complete: https://www.youtube.com/watch?v=TApoF32CNp8
(public, playable). Paste this URL into the Devpost video field; pressing Submit
is now the only hard submission blocker.

---

## 13. If something fails

- `qcc: not found` → you did not `source ~/qnx800/qnxsdp-env.sh`, or the QSC
  install is incomplete. Check `echo $QNX_HOST` and `echo $QNX_TARGET`.
- `mkqnximage --run` fails → QEMU packages missing, or not on Ubuntu
  22.04/24.04. Re-run `bash linux/bootstrap.sh`; check
  `qemu-system-x86_64 --version`.
- No IP from `mkqnximage --getip` → use the QNX serial console and run
  `ifconfig` there, or `use` the serial console to copy files out.
- `traceprinter` produces an empty file → `tracelogger` needs the
  **instrumented** kernel (`procnto-smp-instr`) and must be started before the
  demo; the shipped buildfile does this.
- `reconcile` says `NO COMPARABLE DATA` → the trace has no overlapping thread
  names with the model. Check the `prio:` tags and thread names; do **not**
  edit the trace to force an `ALIGNED` verdict.
- Video ≥ 180 s → shorten the clip and re-run `linux/record_video.sh`.

## 14. Time budget and priority

The Devpost deadline is **15 December 2026, 2:00 pm ET = 10:00 pm EAT
(Uganda)**. Approximate effort: Stage 0–1 ≈ 15 min; Stage 2 (myQNX + QSC +
SDP download) ≈ 1–2 h; Stage 3–4 ≈ 15 min; Stage 5–6 ≈ 1–3 h (the QEMU
image is the slow part); Stage 7–9 ≈ 30 min.

**The YouTube upload is complete; press Submit on Devpost before starting this
runbook.** A submitted entry with the current evidence can win; an unsubmitted
entry with perfect QNX footage wins nothing. Treat everything in this document
as upside that closes the tie-break criterion, not as a submission requirement.

---

## 15. Alternative — do the QNX build from the Mac, via GitHub Actions

You do **not** need Ubuntu installed locally to get a real `qcc`/`mkifs` build.
GitHub-hosted `ubuntu-22.04` runners are x86_64 Linux (4 CPU / 16 GB / 14 GB SSD,
free for public repos), and the free QNX Everywhere licence can be installed on
them headlessly with `qnxsoftwarecenter_clt`. The pattern is used publicly by
`c-ares` and `qnx-ports/build-files`.

`.github/workflows/qnx-target.yml` is a **manual-only** workflow that does
exactly that. It never runs on a normal push, so it cannot turn CI red while
secrets are missing.

One-time setup (MANUAL — you need the free myQNX account and licence key):

```sh
cd ~/qnx-chronoscope
gh secret set QNX_USER          # myQNX login email
gh secret set QNX_PASSWORD      # myQNX password
gh secret set QNX_LICENSE_KEY   # licence key: myQNX License Manager → Accept + Deploy
```

Then, from the Mac:

```sh
gh workflow run qnx-target.yml
gh run watch                    # ~10–20 min; most of it is the SDP download
gh run list --workflow=qnx-target.yml --limit 1
gh run download                 # artefact qnx-8-target-build/
```

The artefact contains `10-qcc-build.txt`, `11-qnx-binaries.txt`
(`file(1)` on the QNX/ELF binaries), the host verification log, the real
buildfile inspection, and the compiled binaries/IFS. Copy those into
`evidence/` and the §11 README section stays valid — but **do not** claim an
on-target boot or video from this alone.

Optional, and genuinely slow: `gh workflow run qnx-target.yml -f boot_qemu=true`
tries a headless QEMU boot under TCG (GitHub runners expose no nested
virtualisation). Its serial-console log is evidence of boot, not video footage.
For actual QNX footage you still need the x86_64 Ubuntu machine with a desktop
from Stages 0–7 above.

If QNX moves the Software Center installer URL, set an Actions variable rather
than editing the workflow:

```sh
gh variable set QNX_INSTALLER_URL --body 'https://.../qnx-setup-lin.run'
```

### 15.1 Get the myQNX account and licence key (MANUAL, ~10 minutes)

1. Open <https://www.qnx.com/products/everywhere/> (the "Get Started" page;
   `https://www.qnx.com/getqnx` redirects to the same flow). Choose **create a
   myQNX account**, use a real email you can access, and verify it. Uganda is
   not restricted; no payment is required.
2. Log in and go back to that page. Accept the **non-commercial QNX SDP 8.0
   licence terms** and complete the licence form (personal details, country
   Uganda). This is for non-commercial learning/prototyping — read the terms
   before using the SDP commercially.
3. Open **myQNX License Manager** from your account dashboard. Find the QNX
   SDP 8.0 non-commercial licence → **Accept** → **Users** → **Deploy** →
   enter your own myQNX email. "Accept" alone is not enough: it must be
   *deployed* to you.
4. Allow **up to 1 hour** for it to appear. Then your account profile →
   **Registered Products** shows the **licence key**, serial number and
   certificate. That key is `QNX_LICENSE_KEY` in §15.
5. If login fails or the licence never appears, email
   `myqnx@blackberry.com` — that is QNX's documented route for both problems.

Then set the three secrets and dispatch the workflow exactly as in §15.

---

## 16. Cloud Ubuntu x86_64 server — close the boot / trace / video gap

Yes: a cloud VM can produce the three things the current submission is missing.
The compiled binaries already exist from §15, but a server gives you a real
QNX 8.0 boot, genuine trace artifacts and target footage.

### 16.1 What the server needs

- **x86_64 Ubuntu 22.04 or 24.04** (not ARM — QNX SDP 8.0 does not support ARM
  hosts). This explicitly rules out an `aarch64` Ubuntu guest in VirtualBox on
  an Apple Silicon Mac: `uname -m` will print `aarch64` and the SDP installer
  is not available for it. VirtualBox 7 on macOS/Arm can emulate *some* x86
  guests as a slow Developer Preview, but that is not a practical path for
  nested QEMU; use a real x86_64 cloud VM instead.
- **Nested virtualization**, so `/dev/kvm` exists inside the VM. AWS supports
  this at no extra cost on Intel instance families such as `m7i`, `m7i-flex`,
  `c7i` and `r7i`; enable **Advanced details → Nested virtualization → Enable**
  when launching. GCP calls it "enable nested virtualization" on a VM. A plain
  small VM without nested virtualization can still try QEMU TCG, but it will be
  much slower.
- ~30 GB disk, 4 GB+ RAM, SSH access.

Check inside the VM:

```sh
uname -m                 # must print x86_64
ls -l /dev/kvm           # must exist for the fast path
grep -E '^(PRETTY_NAME|VERSION_ID)=' /etc/os-release
df -h /                  # want >= 25 GB free
```

If `/dev/kvm` is missing on AWS: stop the instance, change CPU options, enable
nested virtualization, start it again. On AWS you can confirm support with:

```sh
aws ec2 describe-instance-types \
  --instance-types m7i.large \
  --query "InstanceTypes[].ProcessorInfo.SupportedFeatures"
```

### 16.2 Headless server setup

```sh
# On the server
sudo apt update
sudo apt install -y git python3 python3-venv ffmpeg xvfb \
  qemu-system-x86 qemu-utils x11-apps fonts-dejavu-core
cd ~ && git clone https://github.com/mimimoneydev/qnx-chronoscope.git
cd ~/qnx-chronoscope
git log -1 --oneline
bash linux/bootstrap.sh
```

Then install QNX SDP 8.0 manually (myQNX account + licence from §15.1), source
`~/qnx800/qnxsdp-env.sh`, and run:

```sh
source ~/qnx800/qnxsdp-env.sh
cd ~/qnx-chronoscope
bash linux/capture_evidence.sh
```

This produces the same host logs and a real `qcc`/`mkifs` build locally.

### 16.3 Boot QNX and capture the genuine artifacts

Install the QSTI for QEMU image (QNX Software Center package
`com.qnx.qnx800.quickstart.qemu`), then:

```sh
source ~/qnx800/qnxsdp-env.sh
cd ~/qnx800/images/qemu
./unpack_qemu_image.sh         # only if the archive is still packed
cd qemu
mkqnximage --run               # uses /dev/kvm when available
```

In the QNX target console, or over SSH to `mkqnximage --getip`, run the demo
and capture the artifacts exactly as in Stage 5/6:

```sh
chronoscope_demo --fixed-priority --iterations 10
chronoscope_demo --inherit       --iterations 10
slog2info -b chronoscope > /tmp/chronoscope.slog
tracelogger -d1 -f /tmp/chronoscope.kev -n 8 &
# run demo, then:
traceprinter -f /tmp/chronoscope.kev > /tmp/qnx-kernel-trace.txt
pidin -F '%P %T %n %p %S' > /tmp/pidin.txt
scp root@<QNX_IP>:/tmp/qnx-kernel-trace.txt ~/qnx-chronoscope/evidence/
scp root@<QNX_IP>:/tmp/chronoscope.slog ~/qnx-chronoscope/evidence/
scp root@<QNX_IP>:/tmp/pidin.txt ~/qnx-chronoscope/evidence/
```

Then re-run `bash linux/capture_evidence.sh` — it will import the real
artifacts and write a measured `reconcile.json` instead of `NOT YET MEASURED`.

### 16.4 Record target footage on a headless server

Two honest options:

1. **QEMU display via Xvfb** (best — actual QNX screen footage):

   ```sh
   cd ~/qnx-chronoscope
   xvfb-run -s "-screen 0 1920x1080x24" bash linux/record_video.sh
   ```

2. **Serial console capture** (no desktop, still genuine): record the QNX
   console with `script -q -c "..." evidence/qnx-serial.txt`, convert to a
   terminal-style MP4 locally, and append it with `linux/record_video.sh
   /path/to/clip.mp4`.

Either way `record_video.sh` fails if the final video reaches 180 seconds.

### 16.5 What this closes — executed on 13 Dec 2026

This path was actually run on an x86_64 Ubuntu VPS with no `/dev/kvm` (TCG).
The results are committed in `evidence/`:

| Gap before | Artifact now present |
| --- | --- |
| No booted QNX target | `evidence/qnx-boot.log` — QNX 8.0.0 reached `login:` with `procnto-smp-instr` |
| No genuine target evidence | `evidence/chronoscope.slog` (19 KB `slog2info`) and `evidence/pidin.txt` (13 KB) from the compiled demo running on target |
| No target stdout | `evidence/qnx-demo-output.txt` — fixed-priority 2 misses/1543 us; inherit 1 miss/1843 us |
| No target footage | `evidence/qnx-terminal-clip.mp4` rendered from real console lines, appended into `evidence/chronoscope-final.mp4` (167.74 s) |
| No measured drift | `evidence/reconcile.json` honestly reports `NO COMPARABLE DATA`; clean `traceprinter` dump still absent |

The exact VPS-specific fixes are recorded in §16.2–16.4: symlink the missing
`ssh-ident` path, restore `ifs.bin` from the QSTI archive after a failed
rebuild, install bridge/libvirt/arp/binutils, clear stale graphics options,
and drive the target over the serial console when SSH key auth is unavailable.
The final upload is public at https://www.youtube.com/watch?v=TApoF32CNp8;
the URL is recorded in `README.md`, `docs/SUBMISSION.md` and `demo/VIDEO.md`.
See `evidence/FINAL_VIDEO_TRANSCRIPT.txt` for the full transcript.

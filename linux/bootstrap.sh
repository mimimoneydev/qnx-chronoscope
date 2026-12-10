#!/usr/bin/env bash
# Stage 1: prepare Ubuntu x86_64 and verify the host-side project.
# Usage: bash linux/bootstrap.sh
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EVIDENCE="$REPO/evidence"
mkdir -p "$EVIDENCE"

echo "== Checking host =="
ARCH="$(uname -m)"
if [ "$ARCH" != "x86_64" ]; then
  echo "ERROR: QNX SDP 8.0 requires an x86_64 host (found $ARCH)." >&2
  echo "       QNX's install guide: 'QNX SDP isn't supported on host systems" >&2
  echo "       that use ARM processors.' Use an x86_64 Ubuntu machine." >&2
  exit 2
fi
if [ ! -f /etc/os-release ]; then
  echo "ERROR: /etc/os-release missing; this script targets Ubuntu." >&2
  exit 2
fi
# shellcheck disable=SC1091
. /etc/os-release
UBU="${VERSION_ID:-}"
ID_LIKE="${ID:-}"
echo "  $PRETTY_NAME on $ARCH"
case "$UBU" in
  22.04|24.04) ;;
  *) echo "ERROR: the QSTI for QEMU guide supports Ubuntu 22.04 / 24.04 (found '$UBU', id=$ID_LIKE)." >&2
     exit 2 ;;
esac

PYMIN="$(python3 -c 'import sys; print(1 if sys.version_info >= (3,11) else 0)' 2>/dev/null || echo 0)"
if [ "$PYMIN" != "1" ]; then
  echo "ERROR: Python 3.11+ required (python3 --version: $(python3 --version 2>&1))." >&2
  echo "       On Ubuntu 22.04: sudo add-apt-repository ppa:deadsnakes/ppa" >&2
  echo "                        && sudo apt install python3.11" >&2
  exit 2
fi

echo "== Installing packages (sudo may prompt) =="
sudo apt update
case "$UBU" in
  22.04)
    sudo apt install -y qemu qemu-system-x86 qemu-kvm \
      libvirt-daemon-system libvirt-clients bridge-utils
    ;;
  24.04)
    sudo apt install -y qemu-system qemu-utils qemu-user qemu-user-binfmt \
      qemu-block-extra libvirt-daemon-system libvirt-clients \
      libguestfs-tools bridge-utils
    ;;
esac
sudo apt install -y git curl ca-certificates python3 ffmpeg \
  x11-apps fonts-dejavu-core

echo "== Recording host environment =="
{
  echo "Chronoscope — Linux host environment"
  echo "captured: $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
  echo
  uname -a
  grep -E '^(PRETTY_NAME|VERSION_ID|ID)=' /etc/os-release
  echo "python3: $(python3 --version 2>&1)"
  echo "qemu:    $(qemu-system-x86_64 --version 2>&1 | head -1)"
  echo "ffmpeg:  $(ffmpeg -version 2>&1 | head -1)"
  echo "git:     $(git --version 2>&1)"
  if [ -n "${QNX_HOST:-}" ]; then echo "QNX_HOST:   $QNX_HOST"; fi
  if [ -n "${QNX_TARGET:-}" ]; then echo "QNX_TARGET: $QNX_TARGET"; fi
} | tee "$EVIDENCE/00-host-environment.txt"

echo "== Running the self-verification suite =="
cd "$REPO"
if python3 -m chronoscope verify >"$EVIDENCE/01-host-verify.txt" 2>&1; then
  tail -4 "$EVIDENCE/01-host-verify.txt"
else
  echo "ERROR: self-verification failed:" >&2
  cat "$EVIDENCE/01-host-verify.txt" >&2
  exit 1
fi

echo
echo "Stage 1 complete. Next (MANUAL): QNX Software Center + SDP 8.0,"
echo "then: bash linux/capture_evidence.sh"

#!/usr/bin/env bash
set -euo pipefail
umask 077
BASE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
BIN="$BASE/work/bin/qoinweaver-engine"
[[ -x "$BIN" ]] || { echo "Build first with bash miner/build-qoinweaver.sh"; exit 1; }
case "${1:-}" in
 version) exec "$BIN" --version ;;
 benchmark)
  [[ $# -eq 1 ]] || exit 2
  command -v unshare >/dev/null || { echo "Network isolation unavailable"; exit 1; }
  command -v timeout >/dev/null || exit 1
  dir="$(mktemp -d)"
  trap 'rm -rf -- "$dir"' EXIT
  printf '%s\n' '{"autosave":false,"watch":false,"background":false,"pools":[],"donate-level":0,"http":{"enabled":false},"cpu":{"enabled":true,"yield":true},"randomx":{"rdmsr":false,"wrmsr":false},"opencl":false,"cuda":false}' > "$dir/config.json"
  echo "Offline RandomWOW benchmark; maximum 10 minutes, one CPU thread; no rewards."
  (cd "$dir" && timeout --signal=INT --kill-after=10s 600s unshare --user --map-root-user --net -- "$BIN" --config="$dir/config.json" --bench=1M --algo=rx/wow --threads=1)
  ;;
 *) echo "Usage: bash miner/qoinweaver.sh {version|benchmark}"; echo "Live mining is not implemented."; exit 2 ;;
esac

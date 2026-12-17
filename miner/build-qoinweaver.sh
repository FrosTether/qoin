#!/usr/bin/env bash
set -euo pipefail
umask 077
BASE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$BASE/work"
REV=2033dbc1f774418e8b7c52e222d5d7f889aa51d8
mkdir -p "$ROOT"
SRC="$ROOT/wowrig"
if [[ -e "$SRC" ]]; then
  echo "Existing source directory: $SRC. Move it aside before rebuilding." >&2
  exit 1
fi
git clone --no-checkout https://github.com/duggavo/wowrig.git "$SRC"
git -C "$SRC" checkout --detach "$REV"
test "$(git -C "$SRC" rev-parse HEAD)" = "$REV"
test -f "$SRC/LICENSE"
python3 - "$SRC" <<'PY'
from pathlib import Path
import sys, re, json
root=Path(sys.argv[1])
p=root/"src/version.h"
s=p.read_text()
for key,value in {"APP_ID":"qoinweaver","APP_NAME":"QoinWeaver","APP_DESC":"Finux Qoin development miner"}.items():
    s,n=re.subn(r'(?m)^(#define '+key+r'\s+)"[^"]+"',lambda m:m[1]+'"'+value+'"',s)
    assert n==1
p.write_text(s)
p=root/"src/donate.h"
s=p.read_text()
for key in ("kDefaultDonateLevel","kMinimumDonateLevel"):
    s,n=re.subn(r"("+key+r"\s*=\s*)\d+",lambda m:m[1]+"0",s)
    assert n==1
p.write_text(s)
p=root/"src/config.json"
c=json.loads(p.read_text())
c.update({"pools":[],"donate-level":0,"autosave":False,"background":False,"watch":False,"dmi":False})
c["http"]["enabled"]=False
c["randomx"].update({"rdmsr":False,"wrmsr":False})
c["cpu"].update({"max-threads-hint":50,"yield":True})
p.write_text(json.dumps(c,indent=2)+"\n")
PY
git -C "$SRC" diff > "$ROOT/qoinweaver.patch"
cmake -S "$SRC" -B "$ROOT/build" -DCMAKE_BUILD_TYPE=Release \
  -DWITH_OPENCL=OFF -DWITH_CUDA=OFF -DWITH_MSR=OFF -DWITH_DMI=OFF \
  -DWITH_SECURE_JIT=ON -DWITH_EMBEDDED_CONFIG=OFF -DWITH_BENCHMARK=ON
cmake --build "$ROOT/build" --parallel 2
mkdir -p "$ROOT/bin"
cp "$ROOT/build/xmrig" "$ROOT/bin/qoinweaver-engine"
"$ROOT/bin/qoinweaver-engine" --version
echo "QoinWeaver development engine built. No live QOIN endpoint is configured."
echo "Keep the checked-out source, LICENSE and qoinweaver.patch with any distributed binary."

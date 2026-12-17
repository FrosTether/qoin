# QoinWeaver — Finux Qoin mining engine

QoinWeaver is the sole official miner name, including its future GUI and CLI.
Qoiner and QoinWaver are retired product names. WOWRig is upstream source
attribution only. The separate offline SHA-256 laboratory is not a miner. This integration is experimental, not a released native
QOIN miner. QoinWeaver #001 is the owner's Ubuntu development workstation.

Upstream: https://github.com/duggavo/wowrig
Pinned revision: 2033dbc1f774418e8b7c52e222d5d7f889aa51d8
Upstream license: GPL-3.0 (individual source notices may permit later versions).
Retain all original copyright/license notices and distribute complete
corresponding source, modifications and build scripts when distributing
binaries. This subproject is not under the ERC-20 generator commercial license.
Source acquisition is explicit; the upstream tree is not vendored in this PR.

## Ubuntu build
Review build-qoinweaver.sh before executing. Install dependencies:
    sudo apt install git build-essential cmake libuv1-dev libssl-dev libhwloc-dev python3 util-linux
    bash miner/build-qoinweaver.sh
    bash miner/qoinweaver.sh version
    bash miner/qoinweaver.sh benchmark

The wrapper only supports version and an explicit foreground, time-bounded
single-thread RandomWOW benchmark in a separate network namespace. If the OS
disallows unprivileged namespaces, it fails rather than running online.
No automatic start, wallet secrets, configured pools, developer donation
hashing, MSR writes or GPU mining. Upstream copyright and donation notices
are retained; default and minimum donation levels are changed to zero.
The raw engine is an upstream-derived executable, not restricted by the
wrapper; do not launch it directly with third-party mining configuration.
No real funds are earned by the benchmark.

## Required before native mining
Resolve canonical consensus version with the imported Wownero tree in Finux.
Select and independently test the exact PoW algorithm and seed schedule, and
compare miner hashes against daemon test vectors; RandomWOW is an evaluation
candidate, not an activated QOIN rule. Implement a chain-ID-checked local job
interface and address validation, audited reward accounting, stale-job
cancellation, resource/thermal controls and explicit stop. Do not use WOW
network seeds, addresses, pool defaults or inherited mining job assumptions.
Post-quantum confidential spending is a mandatory mainnet gate. Audio receipts
are derived after accepted blocks and never replace proof of work.

No successful compilation, benchmark or native node connection has been
verified in this session.

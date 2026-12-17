# Native QOIN — design draft

The existing ERC-20 generator is not the native currency. Import a pinned, license-compatible Wownero source revision separately, preserving upstream notices. Do not deploy this prototype as a blockchain.

## Proposed consensus
- Independent genesis, network ID, address prefixes, ports and seed nodes.
- Retain upstream proof of work, difficulty adjustment, confidential transactions, one-time addresses, signature and double-spend validation. Audit upstream version and privacy limitations.
- Target 300 seconds per block; initial subsidy 13.375 QOIN.
- Hard cap: 33,000,000,082,419,910,000 atomic units = 33,000,000.08241991 QOIN (12 decimals). This is the project owner's exact fixed cap, not a multiple of Monero's supply. No premine proposed. Initial subsidy 13.375 QOIN; smooth remaining-supply decay with a 2.25 QOIN bounded tail (1.5 times Monero's per-minute tail, adjusted to 300-second blocks). Subsidy = min(remaining, max(tail, floor(initial * remaining / cap))). Once cap is reached, fees alone fund mining. This replaces calendar halvings and the 100M cap. Gross lifetime issuance must use checked wide arithmetic (at least 128 bits), including persistence and serialization, since cap exceeds uint64 atomic units. Integrate and audit upstream block-weight penalties and fee-only security before launch. Reference: https://github.com/monero-project/monero/blob/master/src/cryptonote_config.h
- No audio playback or listening required for mining or validation.

## Audio reward receipt
After accepting a block through ordinary consensus, derive a public five-minute audio receipt from its canonical block ID and height. [Receipt v3](docs/QOINWAVE.md) uses integer sine tables. The legacy mono v1 decoder stays separate. WAV containers are not consensus data. A receipt is not proof of mining, ownership, listening, energy expenditure or monetary backing. Never include wallet secrets or recipient metadata in public audio.

Optional content-addressed distribution can deliver WAV files; verify against locally regenerated PCM commitment. Do not put a hash of audio derived from the final block ID inside that same block (circular dependency). If an on-chain commitment is required later, derive it from a defined pre-commitment payload or commit a prior block's receipt. Avoid making expensive audio rendering part of consensus.

## Verification
Run python -m pip install -e ".[dev]" and python -m pytest -q. Tests cover roundtrip and tampering; add full-length golden vectors, cross-platform verification and upstream consensus integration tests before release.

No native node, wallet, miner, genesis or production network is implemented by this change.

## Wire lab v1

Isolated Python serialization fixture in src/qoin_maker/wire_lab.py. These
bytes cannot authorize a spend. Fixed-width unsigned integers are little
endian. Network is SHA3-256 of ASCII Finux-Qoin-wire-lab-only. All quoted
strings below are literal ASCII. A transaction is the concatenation of

    "QTXL" | version:u8=1 | suite_id:u16 | network:32 | height:u64
    nullifier:32 | payload_length:u32 | auth_length:u32 | proof_length:u32
    payload | auth | proof

The three byte lengths are positive with maxima 4096, 16384 and 65536.
Reject truncation, trailing data, unknown context and duplicate nullifiers.
Ordered block body has 1–256 frames, each delimited by its internal lengths.
The block header is

    "QBLL" | version:u8=1 | suite_id:u16 | network:32 | height:u64
    parent:32 | ordered_list_hash:32 | nonce:u64

IDs are SHA3-256 over a domain terminated by one zero byte followed by
the exact bytes. Domains QOIN/lab/tx/v1, QOIN/lab/list/v1 and
QOIN/lab/block/v1 precede the frame, concatenated ordered transaction IDs
and header respectively. Header parsing by itself cannot validate a body.
No wallet or peer should accept these fixtures. The native fork must pin
the genesis and PoW algorithm independently.

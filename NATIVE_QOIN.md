# Native QOIN — design draft

The existing ERC-20 generator is not the native currency. Import a pinned, license-compatible Wownero source revision separately, preserving upstream notices. Do not deploy this prototype as a blockchain.

## Proposed consensus
- Independent genesis, network ID, address prefixes, ports and seed nodes.
- Retain upstream proof of work, difficulty adjustment, confidential transactions, one-time addresses, signature and double-spend validation. Audit upstream version and privacy limitations.
- Target 300 seconds per block; initial subsidy 13.375 QOIN.
- Hard cap: floor(3 * (2^64 - 1) / 2) atomic units = 27,670,116.110564327422 QOIN (12 decimals). This scales Monero's original emission reference, not its uncapped circulating supply. No premine proposed. Initial subsidy 13.375 QOIN; smooth remaining-supply decay with a 2.25 QOIN bounded tail (1.5 times Monero's per-minute tail, adjusted to 300-second blocks). Subsidy = min(remaining, max(tail, floor(initial * remaining / cap))). Once cap is reached, fees alone fund mining. This replaces calendar halvings and the 100M cap. Gross lifetime issuance must use checked wide arithmetic (at least 128 bits), including persistence and serialization, since cap exceeds uint64 atomic units. Integrate and audit upstream block-weight penalties and fee-only security before launch. Reference: https://github.com/monero-project/monero/blob/master/src/cryptonote_config.h
- No audio playback or listening required for mining or validation.

## Audio reward receipt
After accepting a block through ordinary consensus, derive a public five-minute audio receipt from its canonical block ID and height. The prototype in src/qoin_maker/resonance.py uses integer triangle tones, not sine waves, to avoid floating-point disagreement. It hashes domain-separated block identity and canonical PCM with SHA-256. WAV containers are not consensus data. A receipt is not proof of mining, ownership, listening, energy expenditure or monetary backing. Never include wallet secrets or recipient metadata in public audio.

Optional content-addressed distribution can deliver WAV files; verify against locally regenerated PCM commitment. Do not put a hash of audio derived from the final block ID inside that same block (circular dependency). If an on-chain commitment is required later, derive it from a defined pre-commitment payload or commit a prior block's receipt. Avoid making expensive audio rendering part of consensus.

## Verification
Run python -m pip install -e ".[dev]" and python -m pytest -q. Tests cover roundtrip and tampering; add full-length golden vectors, cross-platform verification and upstream consensus integration tests before release.

No native node, wallet, miner, genesis or production network is implemented by this change.

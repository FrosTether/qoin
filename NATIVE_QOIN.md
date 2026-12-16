# Native QOIN — design draft

The existing ERC-20 generator is not the native currency. Import a pinned, license-compatible Wownero source revision separately, preserving upstream notices. Do not deploy this prototype as a blockchain.

## Proposed consensus
- Independent genesis, network ID, address prefixes, ports and seed nodes.
- Retain upstream proof of work, difficulty adjustment, confidential transactions, one-time addresses, signature and double-spend validation. Audit upstream version and privacy limitations.
- Target 300 seconds per block; initial subsidy 13.375 QOIN.
- Proposed cap 100 million QOIN, no premine; halve every 68 calendar months plus one day. These parameters conflict if the initial subsidy and target interval remain fixed: geometric issuance is only about 15.95 million QOIN. Decide whether cap is merely an upper bound or revise issuance before genesis. Specify deterministic height epochs, atomic units, rounding, genesis timestamp and fee-only security before implementation.
- No audio playback or listening required for mining or validation.

## Audio reward receipt
After accepting a block through ordinary consensus, derive a public five-minute audio receipt from its canonical block ID and height. The prototype in src/qoin_maker/resonance.py uses integer triangle tones, not sine waves, to avoid floating-point disagreement. It hashes domain-separated block identity and canonical PCM with SHA-256. WAV containers are not consensus data. A receipt is not proof of mining, ownership, listening, energy expenditure or monetary backing. Never include wallet secrets or recipient metadata in public audio.

Optional content-addressed distribution can deliver WAV files; verify against locally regenerated PCM commitment. Do not put a hash of audio derived from the final block ID inside that same block (circular dependency). If an on-chain commitment is required later, derive it from a defined pre-commitment payload or commit a prior block's receipt. Avoid making expensive audio rendering part of consensus.

## Verification
Run python -m pip install -e ".[dev]" and python -m pytest -q. Tests cover roundtrip and tampering; add full-length golden vectors, cross-platform verification and upstream consensus integration tests before release.

No native node, wallet, miner, genesis or production network is implemented by this change.

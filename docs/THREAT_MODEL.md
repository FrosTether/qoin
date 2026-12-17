# Release decision — mainnet blocked

Every row requires independent evidence on the same candidate revision.
No weighted score, override, legacy balance import or public-only fallback.

| Threat | Required evidence before launch |
|---|---|
| Forks and inflation | Native isolated genesis, checked 128-bit amounts, PoW and cumulative-work fork choice, daemon and QoinWeaver hash agreement |
| Quantum compromise | Independent cryptographic review of anonymous spend authorization, commitments, receiver privacy, key exchange and authentication |
| Double spend and forged value | Adversarial duplicate, rollback, replay, range and balance proof tests, including failed reorg atomicity |
| Metadata leakage | Supported Tor and I2P paths with no direct fallback, isolated music UI, public-only Ice Lynx RPC with no wallet methods |
| Malicious peers | Bounded decoders and queues, timeouts, downgrade rejection and sustained multi-host testnet reorg and malformed-peer trials |
| Hostile audio | Fuzz fixed-size WAV, QLC, truncation, appended bytes, corrupt framing and expansion budgets outside consensus |
| Wallet compromise | Independent cross-device recovery from backups, signing isolation, no browser bridge to secrets, sustained recovery tests |
| Build compromise | Independently reproduced binaries and verified signed development packages before listing, audited release process |

Require matching block IDs, transaction IDs, PCM SHA3-512 and rejection
outcomes on Ubuntu x86-64, Ubuntu ARM64 and Android ARM64. Run the wire
and audio tests on all three with Python, pytest and Node. Keep PCM
digests out of source until independently reproduced on native x86-64
and ARM64. CI on Ubuntu alone cannot clear the Android requirement.

Fuzz native serialization, any CBOR ingress, oversized fields, duplicate
tags, truncated PQ signatures, malformed KEM ciphertexts and invalid
range/balance proofs. Missing parsers, verifiers or independent review
leave the associated gate open. Lab indexing does not validate ownership.

# Finux Qoin (QOIN) — experimental architecture

**Design priority:** Privacy and post-quantum resistance come first; audio receipts, mining incentives and service nodes are secondary. Private spending and receiver discovery must pass independent cryptographic review before public launch. Ice Lynx must never request wallet secrets or expose confidential transaction data. No claim of quantum-proof money until the entire spend protocol is validated.

Project site https://qoin.finux.tech/ · [QoinWave Studio](docs/QOINWAVE.md)

Native Wownero/Monero-derived PoW chain, not an ERC-20. Independent genesis.
300-second target.

## Monetary policy
Hard cap: 33,000,000,082,419,910,000 atomic units = 33,000,000.08241991 QOIN (12 decimals). This is the project owner's exact fixed cap, not a multiple of Monero's supply. No premine proposed. Initial subsidy 13.375 QOIN; smooth remaining-supply decay with a 2.25 QOIN bounded tail (1.5 times Monero's per-minute tail, adjusted to 300-second blocks). Subsidy = min(remaining, max(tail, floor(initial * remaining / cap))). Once cap is reached, fees alone fund mining. This replaces calendar halvings and the 100M cap. Gross lifetime issuance must use checked wide arithmetic (at least 128 bits), including persistence and serialization, since cap exceeds uint64 atomic units. Integrate and audit upstream block-weight penalties and fee-only security before launch. Reference: https://github.com/monero-project/monero/blob/master/src/cryptonote_config.h

## Service nodes (proposed, not active consensus)
Ordinary full nodes and miners need no stake. Optional service nodes lock
1,000 QOIN, mature after 720 blocks and unlock after a 2,016-block exit delay.
These values are experimental. An eligible service node receives 20% of the
existing subsidy; miner receives 80% plus transaction fees. No eligible node:
miner receives 100%. No extra issuance, passive interest or guaranteed yield.
Launch PoW-only; activate payments only after registry and proof-of-service
rules are implemented, tested and independently reviewed.

Registry must enforce actual unspent bonded outputs, uniqueness, maturity,
exit rules, reorg rollback and key ownership. Select from a consensus-derived
eligible registry using a reviewed manipulation-resistant schedule.
Do not use tip hashes as unbiasable randomness. Public bond registration and
operator keys can leak identities; keep operator and private spending keys
separate. Do not publish ordinary wallet addresses with node metadata.
Service nodes relay blocks and distribute public audio receipts. Signed
challenges authenticate node statements but do not prove availability;
design objective service checks before payouts. No node voting override of
PoW and no discretionary slashing or trusted checkpoint administrator.

## Security maturity

Implemented in the lab — public audio regeneration and reversible nullifier indexing on synthetic frames. Hybrid node verification requires both supported backends.

Proposed — authenticated peer transport, private receiver discovery, spend authorization and confidential value proofs. None are audited or active. See [suites](docs/CRYPTO_SUITES.md) and [gates](docs/THREAT_MODEL.md).
Use ML-DSA-65 (NIST FIPS 204) plus Ed25519 for public operator attestations;
both signatures mandatory and missing backend fails closed. The prototype
uses cryptography 51.0.1, not a custom signature algorithm. Bind messages to
chain ID, height, block ID, audio receipt hash and fresh challenge. Registry
must bind both keys to one node, prevent replays and verify current chain state.
ML-KEM-768 (FIPS 203) with a reviewed hybrid authenticated transport is a
future networking requirement; no transport implementation yet.
Consider SHA3-512 for new public commitments with versioned formats; current
audio receipts retain SHA-256 compatibility.

Monero-family confidential transactions, key images, commitments, spending
authorization and stealth address mechanisms need separate quantum threat
analysis. A public ML-DSA signature appended to a ring spend can reveal the
real signer and is NOT a valid privacy-preserving migration. Require reviewed
post-quantum anonymous spend authorization, binding/hiding commitments,
range/balance proofs, unlinkable receiver discovery and double-spend tags
before claiming post-quantum private money. No production funds until an
independent audit and adversarial testnet validate these requirements.
Keep audio independent of all spend secrets and consensus validation.

## Test commands
```sh
python -m pip install -e ".[dev]"
python -m pytest -q
```
Tests cover allocation, cap, malformed signatures, hybrid verification and
tampering. This branch implements only standalone reference primitives,
not actual stake locking, payouts, node registry, native wallet, daemon,
or quantum-resistant confidential transactions.

References: https://csrc.nist.gov/pubs/fips/204/final
https://csrc.nist.gov/pubs/fips/203/final
https://www.getmonero.org/resources/research-lab/
https://docs.dash.org/en/stable/docs/user/masternodes/understanding.html

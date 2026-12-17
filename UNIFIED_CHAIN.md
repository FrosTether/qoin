# Finux Qoin — unified chain migration design

Goal: one native ledger and one QOIN denomination, with optional public
transfers and confidential transfers. My.Qoin (Android), Qoin.me (desktop), the shared Qoin CLI and QoinWeaver are the wallet
and miner clients. Ice Lynx is the read-only chain viewer. Legacy QNR is currently a public account-based
Frostchain, not a Monero fork. Do not claim the two networks are already merged.

## Security-first release policy
Post-quantum private spending is a launch requirement, not an optional later upgrade. Public transactions are explicitly opt-in. Ice Lynx exposes public chain facts only, not private wallet metadata. Audio is optional and cannot weaken consensus or privacy.

## Transaction model
Default to confidential transactions on the new protocol. Use audited
confidential spend authorization, hidden amounts, one-time receiver addresses,
range/balance proofs and double-spend prevention. Post-quantum anonymous
authorization remains a research gate.

Optional public mode: a separately versioned transaction format with explicit
public output addresses and amounts, and publicly verifiable authorization.
Require confirmation that disclosures are irreversible. Public balances and
private balances are pools of the same native asset, not independent currencies.

Private-to-public (unshield): prove ownership of private input and conservation
of value without revealing which prior private output was spent; publish only
the chosen public recipient and amount. Public-to-private (shield): publicly
authorize the source and amount entering the confidential pool; create a fresh
private output. Neither operation should reveal an entire wallet's history.
A public transfer from a private pool is not an anonymity guarantee: amounts,
timing and pool size can allow linkage. Keep view keys and spending keys private.

Optional payment disclosure: allow a payer to prove a specific private payment
to a recipient or auditor without publishing a wallet-wide view key. This is
distinct from a public on-chain transfer.

## Clean genesis (supersedes migration)
The project owner reports being the only legacy miner and authorizes a fresh
chain. No legacy QNR balances, names, signing keys or blocks carry over. Archive
legacy sources/history for reproducibility; never remotely wipe user devices.
New network ID, genesis transaction and block hash, address prefixes, peer ports,
wallet derivation domain and data directory must be distinct from legacy QNR.
Zero premine and zero reserved founder allocation. Starting issuance is zero.
Do not set a public launch timestamp or publish a release until the new native
consensus is actually implemented and audited.

QOIN cap: 33,000,000.08241991 (12 decimals); 300-second target and bounded
smooth emission. The cap exceeds uint64 atomic units, so checked wide integer
accounting is required throughout the native core. No migration accounting.

## Mining
Keep explicit opt-in CPU proof of work. Remove sensor/audio gating only as a
versioned consensus activation agreed by nodes; audio receipts are public
block fingerprints. Existing QNR clients must not reinterpret legacy blocks.
QNode subsidy splits require audited registry and activation rules.

## Release gates
Separate development/testnet from existing production IDs and balances.
Reject mixed-network spends; label public vs private sends explicitly.
Require genesis vectors, supply conservation and reorg/double-spend tests,
an independent privacy/cryptography review and reproducible signed APK.
No private pool, new native consensus fork or live activation is
implemented by this design document.

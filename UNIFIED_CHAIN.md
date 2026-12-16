# Finux Qoin — unified chain migration design

Goal: one native ledger and one QOIN denomination, with optional public
transfers and confidential transfers. Graysons Wallet/Frostoise are the client
and miner starting point. Legacy QNR is currently a public account-based
Frostchain, not a Monero fork. Do not claim the two networks are already merged.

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

## Legacy migration
Inventory and verify the existing canonical Frostchain QNR history, genesis,
gross lifetime minted amount and outstanding balances. Decide migration height
and unit conversion only after an auditable snapshot, testnet rehearsal and
community notice. Do not reuse legacy one-time LMS signing keys across chains.
Support proof of ownership with replay domain separation; no import of wallet
seeds into websites. Prevent duplicate claims and reconcile every claimed or
reserved atomic unit against the single QOIN cap. No silently reset balances,
no airdrop double counting, no extra founder allocation.

QOIN reference cap: 27,670,116.110564327422 (12 decimals), with 300-second
target and bounded smooth emission. Account for migrated issuance, not just
current circulating balances. Migration rate, treatment of burned funds and
activation heights remain undecided. A cap exceeding uint64 needs wider
integer accounting throughout the native core.

## Mining
Keep explicit opt-in CPU proof of work. Remove sensor/audio gating only as a
versioned consensus activation agreed by nodes; audio receipts are public
block fingerprints. Existing QNR clients must not reinterpret legacy blocks.
QNode subsidy splits require audited registry and activation rules.

## Release gates
Separate development/testnet from existing production IDs and balances.
Reject mixed-network spends; label public vs private sends explicitly.
Require migration vectors, supply conservation and reorg/double-spend tests,
an independent privacy/cryptography review and reproducible signed APK.
No private pool, migration, native consensus fork or live activation is
implemented by this design document.

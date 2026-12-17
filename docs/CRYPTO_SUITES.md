# Candidate suites and rejection rules

Only the lab uses height 1–99 for ID 1 and height 100 onward for ID 2.
No production activation exists. Candidate 1 uses authenticated hybrid
X25519 + ML-KEM-768 sessions, Ed25519 AND ML-DSA-65 for public operator
identity. Candidate 2 requires fresh sessions and Ed25519 AND ML-DSA-87
identity, with the same hybrid exchange. For offline release manifests
require independent SLH-DSA-SHAKE-192s signatures alongside ML-DSA-87.
These are proposals. Use audited implementations and protocol profiles.

Reject unknown, early or stale IDs. Bind network, version, capabilities,
suite, role, both keys and negotiated transcript to authentication. No
retry with weaker suites. Fail on missing implementations, malformed
encodings or either failed signature. Require successful authenticated
key confirmation after decapsulation. Never reuse peer identity or release
keys for payments. Public operator signatures cannot hide a spender.

No private transaction suite is enabled. Before activation, publish exact
serialized frames, public keys derived from a documented test-only seed,
proof bytes, IDs and expected results for valid and invalid cases. Exclude
production secrets. Opaque lab fields are deliberately not proof vectors.

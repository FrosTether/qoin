import pytest
from qoin_maker import service_nodes as s

def test_allocation():
    assert s.allocate(s.INITIAL_SUBSIDY, 0, True) == s.Allocation(10_700_000_000_000, 2_675_000_000_000)
    assert s.allocate(s.INITIAL_SUBSIDY, 0, False) == s.Allocation(s.INITIAL_SUBSIDY, 0)
    assert s.allocate(s.INITIAL_SUBSIDY, s.MAX_SUPPLY - 7, True) == s.Allocation(6, 1)
    assert s.allocate(s.INITIAL_SUBSIDY, s.MAX_SUPPLY, True) == s.Allocation(0, 0)
    with pytest.raises(ValueError):
        s.allocate(1, -1, True)

def test_message_and_invalid_signature():
    m = s.attestation_message(bytes(32), bytes(32), 1, bytes(32), bytes(32))
    assert m != s.attestation_message(bytes(32), bytes(32), 2, bytes(32), bytes(32))
    assert not s.verify_attestation(m, b"", b"", b"", b"")

def test_hybrid():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PrivateKey
    a, b = Ed25519PrivateKey.generate(), MLDSA65PrivateKey.generate()
    m = s.attestation_message(bytes(32), bytes(32), 1, bytes(32), bytes(32))
    pk1, pk2 = a.public_key().public_bytes_raw(), b.public_key().public_bytes_raw()
    sig1, sig2 = a.sign(m), b.sign(m)
    assert s.verify_attestation(m, pk1, pk2, sig1, sig2)
    altered = m[:-1] + bytes([m[-1] ^ 1])
    assert not s.verify_attestation(altered, pk1, pk2, sig1, sig2)
    assert not s.verify_attestation(m, pk1, pk2, bytes(64), sig2)
    assert not s.verify_attestation(m, pk1, pk2, sig1, bytes(3309))

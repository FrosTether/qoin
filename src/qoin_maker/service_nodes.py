"""Experimental QOIN service-node primitives; NOT blockchain consensus.

Callers must obtain eligibility and keys from a validated chain registry.
A signature does not prove that a node actually stores or serves data.
"""
from dataclasses import dataclass
import struct

ATOMIC = 10**12
INITIAL_SUBSIDY = 13_375_000_000_000
MAX_SUPPLY = 100_000_000 * ATOMIC
BOND = 1_000 * ATOMIC
BOND_MATURITY = 720
EXIT_DELAY = 2016
NODE_BPS = 2000

@dataclass(frozen=True)
class Allocation:
    miner: int
    node: int

def allocate(subsidy: int, issued: int, eligible_node: bool) -> Allocation:
    """Only split existing subsidy; fees are separate and not minted."""
    if type(subsidy) is not int or type(issued) is not int:
        raise TypeError("amounts must be integer atomic units")
    if not 0 <= issued <= MAX_SUPPLY or subsidy < 0:
        raise ValueError("invalid supply")
    total = min(subsidy, MAX_SUPPLY - issued)
    node = total * NODE_BPS // 10_000 if eligible_node else 0
    return Allocation(total - node, node)

def attestation_message(chain_id: bytes, block_id: bytes, height: int,
                        receipt_hash: bytes, challenge: bytes) -> bytes:
    fields = (chain_id, block_id, receipt_hash, challenge)
    if any(type(x) is not bytes or len(x) != 32 for x in fields):
        raise ValueError("expected four 32-byte fields")
    if type(height) is not int or not 0 <= height < 2**64:
        raise ValueError("invalid height")
    return (b"QOIN/service-attestation/v1\x00" + chain_id
            + struct.pack("<Q", height) + block_id + receipt_hash + challenge)

def verify_attestation(message: bytes, classical_key: bytes, pq_key: bytes,
                       classical_signature: bytes, pq_signature: bytes) -> bool:
    """Both signatures required. Missing PQ backend fails closed.
    Keys MUST belong to the same registered node; caller enforces this.
    Caller must validate message context, challenge freshness and replay state.
    """
    if len(message) != len(b"QOIN/service-attestation/v1\x00") + 136 or not message.startswith(b"QOIN/service-attestation/v1\x00"):
        return False
    if tuple(map(len, (classical_key, pq_key, classical_signature, pq_signature))) != (32, 1952, 64, 3309):
        return False
    try:
        from cryptography.exceptions import InvalidSignature, UnsupportedAlgorithm
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PublicKey
    except ImportError:
        return False
    try:
        Ed25519PublicKey.from_public_bytes(classical_key).verify(classical_signature, message)
        MLDSA65PublicKey.from_public_bytes(pq_key).verify(pq_signature, message)
    except (InvalidSignature, UnsupportedAlgorithm, ValueError):
        return False
    return True

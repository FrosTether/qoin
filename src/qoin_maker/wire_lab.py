"""Isolated framing/state test harness. No proof verifier or accepted money."""
from dataclasses import dataclass
from hashlib import sha3_256
from struct import Struct

TX = Struct("<4sBH32sQ32sIII")
BLOCK = Struct("<4sBH32sQ32s32sQ")
NETWORK = sha3_256(b"Finux-Qoin-wire-lab-only").digest()
LIMITS = (4096, 16384, 65536)


def suite_at(height):
    if type(height) is not int or not 1 <= height < 2**64:
        raise ValueError("height")
    return 1 if height < 100 else 2


def check_suite(height, suite):
    if type(suite) is not int or suite != suite_at(height):
        raise ValueError("wrong suite")


def require_hybrid(classical, pq):
    if classical is not True or pq is not True:
        raise ValueError("both verifiers must succeed")


@dataclass(frozen=True)
class Frame:
    tag: bytes
    payload: bytes
    auth: bytes
    proof: bytes

    def pack(self, height):
        fields = self.payload, self.auth, self.proof
        if type(self.tag) is not bytes or len(self.tag) != 32 or any(
            type(f) is not bytes or not 1 <= len(f) <= n for f, n in zip(fields, LIMITS)
        ):
            raise ValueError("field size")
        return TX.pack(b"QTXL", 1, suite_at(height), NETWORK, height, self.tag,
                       *map(len, fields)) + b"".join(fields)


def unpack(raw, height):
    if type(raw) is not bytes or not TX.size <= len(raw) <= TX.size + sum(LIMITS):
        raise ValueError("frame length")
    magic, version, suite, net, h, tag, a, b, c = TX.unpack_from(raw)
    check_suite(height, suite)
    if (magic, version, net, h) != (b"QTXL", 1, NETWORK, height):
        raise ValueError("context")
    if TX.size + a + b + c != len(raw):
        raise ValueError("length mismatch")
    p = TX.size
    frame = Frame(tag, raw[p:p+a], raw[p+a:p+a+b], raw[p+a+b:])
    if frame.pack(height) != raw:
        raise ValueError("noncanonical")
    return frame


def txid(raw, height):
    unpack(raw, height)
    return sha3_256(b"QOIN/lab/tx/v1\x00" + raw).digest()


def header(height, parent, transactions, nonce):
    if type(parent) is not bytes or len(parent) != 32 or not 1 <= len(transactions) <= 256:
        raise ValueError("header")
    ids = [txid(t, height) for t in transactions]
    root = sha3_256(b"QOIN/lab/list/v1\x00" + b"".join(ids)).digest()
    return BLOCK.pack(b"QBLL", 1, suite_at(height), NETWORK, height, parent, root, nonce)


def block_id(raw):
    if type(raw) is not bytes or len(raw) != BLOCK.size:
        raise ValueError("header length")
    magic, version, suite, net, h, *_ = BLOCK.unpack(raw)
    check_suite(h, suite)
    if (magic, version, net) != (b"QBLL", 1, NETWORK):
        raise ValueError("context")
    return sha3_256(b"QOIN/lab/block/v1\x00" + raw).digest()


class TagIndex:
    """Reversible index for externally selected branches. No fork choice."""
    def __init__(self):
        self.history = []
        self.spent = set()

    def replace_suffix(self, keep, blocks):
        if type(keep) is not int or not 0 <= keep <= len(self.history):
            raise ValueError("fork height")
        history = self.history[:keep]
        spent = set().union(*history)
        for txs in blocks:
            if not 1 <= len(txs) <= 256:
                raise ValueError("block size")
            tags = [unpack(t, len(history)+1).tag for t in txs]
            if len(set(tags)) != len(tags) or spent.intersection(tags):
                raise ValueError("duplicate nullifier")
            history.append(frozenset(tags))
            spent.update(tags)
        self.history, self.spent = history, spent

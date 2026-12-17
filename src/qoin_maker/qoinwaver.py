"""Legacy Omega SHA-256 receipt laboratory; not QoinWeaver or a native miner.
Historical receipt identifiers are intentionally unchanged for verification.
"""
import argparse
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import struct
import tempfile
from . import resonance

DOMAIN = b"FINUX/QOINWAVER/local-lab/v1\x00"
LIMIT = 2_000_000
TARGET = 1 << 240

def work(challenge, nonce):
    return hashlib.sha256(DOMAIN + challenge + struct.pack("<Q", nonce)).digest()

def mine(root):
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    challenge = secrets.token_bytes(32)
    for nonce in range(LIMIT):
        block = work(challenge, nonce)
        if int.from_bytes(block, "big") < TARGET:
            break
    else:
        raise RuntimeError("Bounded test exhausted; retry explicitly")
    session = Path(tempfile.mkdtemp(prefix="waver-", dir=root))
    commitment = resonance.write_receipt(session / "receipt.wav", block, 0)
    record = dict(protocol="qoinwaver-local-lab-v1", operator="QoinWaver #001",
                  challenge=challenge.hex(), nonce=nonce, work_hash=block.hex(),
                  audio_hash=commitment, spendable_qoin=0)
    with (session / "receipt.json").open("x", encoding="utf-8") as out:
        json.dump(record, out, indent=2)
    if not verify(session):
        raise RuntimeError("Self-verification failed")
    return session

def verify(session):
    try:
        with (session / "receipt.json").open("rb") as f:
            raw = f.read(4097)
        if len(raw) > 4096:
            return False
        r = json.loads(raw)
        if not isinstance(r, dict) or r.get("protocol") != "qoinwaver-local-lab-v1":
            return False
        if r.get("operator") != "QoinWaver #001" or type(r.get("spendable_qoin")) is not int or r["spendable_qoin"] != 0:
            return False
        nonce = r["nonce"]
        if type(nonce) is not int or not 0 <= nonce < LIMIT:
            return False
        challenge = bytes.fromhex(r["challenge"])
        if len(challenge) != 32:
            return False
        block = work(challenge, nonce)
        if int.from_bytes(block, "big") >= TARGET or not hmac.compare_digest(block.hex(), r["work_hash"]):
            return False
        if not hmac.compare_digest(resonance.commitment(block, 0), r["audio_hash"]):
            return False
        return resonance.verify_receipt(session / "receipt.wav", block, 0)
    except (OSError, ValueError, TypeError, KeyError, OverflowError):
        return False

def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    m = sub.add_parser("generate-test-receipt")
    m.add_argument("--directory", type=Path, default=Path.home()/".local/share/finux/qoinwaver-001")
    v = sub.add_parser("verify")
    v.add_argument("session", type=Path)
    args = parser.parse_args()
    if args.command == "generate-test-receipt":
        session = mine(args.directory)
        print("OMEGA LAB: VERIFIED LOCAL TEST — zero spendable QOIN")
        print(session)
        print("Audio:", session / "receipt.wav")
    else:
        ok = verify(args.session)
        print("VERIFIED LOCAL TEST" if ok else "REJECTED")
        raise SystemExit(0 if ok else 1)

if __name__ == "__main__":
    main()

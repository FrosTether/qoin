"""Experimental QOIN block audio receipt. Not a consensus or mining engine."""
import hashlib
import hmac
import struct
import wave

RATE = 8000
SECONDS = 300
TONES = (174, 285, 396, 417, 528, 639, 741, 852, 963)
DOMAIN = b"QOIN/audio/v1\x00"

def seed(block_id: bytes, height: int) -> bytes:
    if len(block_id) != 32 or not 0 <= height < 2**64:
        raise ValueError("invalid block ID or height")
    return hashlib.sha256(DOMAIN + struct.pack("<Q", height) + block_id).digest()

def pcm_chunks(block_id: bytes, height: int):
    """Canonical signed 16-bit LE mono PCM; integer triangle waveform.
    No platform-dependent floating point or audio hardware required."""
    digest = seed(block_id, height)
    phase = 0
    for second in range(SECONDS):
        frequency = TONES[digest[second % 32] % len(TONES)]
        step = (frequency << 32) // RATE
        chunk = bytearray(RATE * 2)
        for i in range(RATE):
            p = phase >> 16
            triangle = p if p < 32768 else 65535 - p
            sample = (triangle - 16384) // 8
            struct.pack_into("<h", chunk, i * 2, sample)
            phase = (phase + step) & 0xffffffff
        yield bytes(chunk)

def commitment(block_id: bytes, height: int) -> str:
    # Bind the full block identity, even if two audio patterns collide.
    digest = hashlib.sha256(DOMAIN + seed(block_id, height))
    for chunk in pcm_chunks(block_id, height):
        digest.update(chunk)
    return digest.hexdigest()

def write_receipt(path, block_id: bytes, height: int) -> str:
    digest = hashlib.sha256(DOMAIN + seed(block_id, height))
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        for chunk in pcm_chunks(block_id, height):
            digest.update(chunk)
            out.writeframesraw(chunk)
    return digest.hexdigest()

def verify_receipt(path, block_id: bytes, height: int) -> bool:
    expected = commitment(block_id, height)
    digest = hashlib.sha256(DOMAIN + seed(block_id, height))
    try:
        with wave.open(str(path), "rb") as source:
            if (source.getnchannels(), source.getsampwidth(), source.getframerate(),
                source.getnframes(), source.getcomptype()) != (1, 2, RATE, RATE * SECONDS, "NONE"):
                return False
            for _ in range(SECONDS):
                chunk = source.readframes(RATE)
                if len(chunk) != RATE * 2:
                    return False
                digest.update(chunk)
    except (OSError, EOFError, wave.Error):
        return False
    return hmac.compare_digest(expected, digest.hexdigest())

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

# V3 is a separate namespace. Keep v1 verification byte-compatible.
import zlib
from functools import lru_cache

V3_RATE = 48000
V3_DOMAIN = b"FINUX-QOIN-WAVE-v1"
V3_SECONDS = 300
SEGMENT = 30
PCM_SIZE = V3_RATE * V3_SECONDS * 4
HEADER = struct.pack("<4sI4s4sIHHIIHH4sI", b"RIFF", PCM_SIZE+36, b"WAVE",
                     b"fmt ", 16, 1, 2, V3_RATE, V3_RATE*4, 4, 16, b"data", PCM_SIZE)
# Finux Omega's quarter wave, integers in [0, 8192].
QUARTER = (0,50,101,151,201,251,302,352,402,452,502,553,603,653,703,753,803,853,903,953,1003,1053,1102,1152,1202,1252,1301,1351,1401,1450,1499,1549,1598,1647,1697,1746,1795,1844,1893,1942,1990,2039,2088,2136,2185,2233,2282,2330,2378,2426,2474,2522,2570,2617,2665,2712,2760,2807,2854,2901,2948,2995,3042,3088,3135,3181,3228,3274,3320,3366,3411,3457,3503,3548,3593,3638,3683,3728,3773,3817,3862,3906,3950,3994,4038,4081,4125,4168,4212,4255,4297,4340,4383,4425,4467,4509,4551,4593,4634,4676,4717,4758,4799,4840,4880,4920,4960,5000,5040,5080,5119,5158,5197,5236,5274,5313,5351,5389,5427,5464,5501,5539,5575,5612,5649,5685,5721,5757,5793,5828,5863,5898,5933,5968,6002,6036,6070,6104,6137,6170,6203,6236,6268,6300,6333,6364,6396,6427,6458,6489,6519,6550,6580,6610,6639,6669,6698,6726,6755,6783,6811,6839,6867,6894,6921,6948,6974,7001,7027,7052,7078,7103,7128,7152,7177,7201,7225,7248,7272,7295,7317,7340,7362,7384,7405,7427,7448,7469,7489,7509,7529,7549,7568,7588,7606,7625,7643,7661,7679,7696,7713,7730,7746,7763,7779,7794,7809,7825,7839,7854,7868,7882,7895,7909,7921,7934,7946,7959,7970,7982,7993,8004,8014,8025,8035,8044,8054,8063,8071,8080,8088,8096,8103,8111,8117,8124,8130,8136,8142,8147,8153,8157,8162,8166,8170,8173,8177,8180,8182,8184,8186,8188,8190,8191,8191,8192,8192)
_HALF = QUARTER[:-1] + QUARTER[:0:-1]
SINE = _HALF + tuple(-x for x in _HALF)


def encode_qlc(block, height):
    if type(block) is not bytes or len(block) != 32:
        raise ValueError("expected a 32-byte public block ID")
    if type(height) is not int or not 0 <= height < 2**64:
        raise ValueError("invalid height")
    body = b"QLC2" + struct.pack("<Q", height) + block
    return body + struct.pack("<I", zlib.crc32(body))


def decode_qlc(raw):
    if type(raw) is not bytes or len(raw) != 48:
        raise ValueError("expected exactly 48 bytes")
    height = int.from_bytes(raw[4:12], "little")
    block = raw[12:44]
    if not hmac.compare_digest(raw, encode_qlc(block, height)):
        raise ValueError("unknown codec or damaged recipe")
    return block, height


def score(raw):
    decode_qlc(raw)
    stream = hashlib.shake_256(V3_DOMAIN + raw[:44]).digest(136)
    notes = [TONES[b % 9] for b in stream if b < 252][:20]
    if len(notes) != 20:
        raise ValueError("insufficient tone stream")
    return list(zip(notes[::2], notes[1::2]))


@lru_cache(maxsize=24)
def _second(left, right):
    # Integer-Hz carriers restart at zero exactly once per second.
    return b"".join(struct.pack("<hh", SINE[i*left*1024//V3_RATE % 1024],
                                SINE[i*right*1024//V3_RATE % 1024])
                    for i in range(V3_RATE))


def pcm_v3(raw):
    for segment, pair in enumerate(score(raw)):
        second = _second(*pair)
        if segment == 0:
            first = bytearray(second)
            for i in range(48*8*3):
                bit = (raw[i//24] >> ((i//3) % 8)) & 1
                first[4*i] = (first[4*i] & 254) | bit
            yield bytes(first)
        for _ in range(SEGMENT - (segment == 0)):
            yield second


def recover_recipe(prefix, trusted_block, trusted_height):
    """Recover the tripled header only. The caller supplies a trusted anchor."""
    if len(prefix) != 4608:
        raise ValueError("invalid prefix")
    out = bytearray(48)
    for i in range(384):
        ones = sum(prefix[12*i+j] & 1 for j in (0, 4, 8))
        out[i//8] |= int(ones >= 2) << (i % 8)
    if not hmac.compare_digest(out, encode_qlc(trusted_block, trusted_height)):
        raise ValueError("receipt does not match trusted identity")
    return bytes(out)


def render_v3(out, raw):
    decode_qlc(raw)
    out.write(HEADER)
    digest = hashlib.sha3_512()
    for chunk in pcm_v3(raw):
        out.write(chunk)
        digest.update(chunk)
    return digest.hexdigest()


def verify_v3(source, trusted_block, trusted_height):
    expected = encode_qlc(trusted_block, trusted_height)
    if source.read(44) != HEADER:
        return False
    for chunk in pcm_v3(expected):
        if not hmac.compare_digest(source.read(len(chunk)), chunk):
            return False
    return not source.read(1)


# Personal listening edition. No effects on wallet keys, PoW or consensus.
BEATS_CHZ = (400, 1111, 783)


def listening_recipe(block, height, carrier):
    if type(carrier) is not int or carrier not in TONES:
        raise ValueError("unknown carrier")
    body = b"QLC3" + encode_qlc(block, height)[4:44] + bytes([TONES.index(carrier)])
    return body + struct.pack("<I", zlib.crc32(body))


def listening_fields(raw):
    if type(raw) is not bytes or len(raw) != 49 or raw[44] >= len(TONES):
        raise ValueError("invalid listening recipe")
    fields = raw[12:44], int.from_bytes(raw[4:12], "little"), TONES[raw[44]]
    if not hmac.compare_digest(raw, listening_recipe(*fields)):
        raise ValueError("damaged listening recipe")
    return fields


def listening_pcm(raw):
    _, _, carrier = listening_fields(raw)
    period = V3_RATE * 100
    # Linear interpolation of the shared 1024-entry table at 1/256-index steps.
    lut = [(SINE[i]*(256-k) + SINE[(i+1) % 1024]*k)//256
           for i in range(1024) for k in range(256)]
    left = [lut[(i*carrier*262144//V3_RATE) % 262144] for i in range(V3_RATE)]
    pack = struct.Struct("<hh").pack_into
    for second in range(300):
        buf = bytearray(4 * V3_RATE)
        step = (carrier * 100 + BEATS_CHZ[second//100]) * 262144
        start = (second % 100) * V3_RATE
        for i, l in enumerate(left):
            r = lut[((start+i)*step//period) % 262144]
            if second == 0 or second == 299:
                gain = i if second == 0 else V3_RATE-1-i
                l, r = l*gain//V3_RATE, r*gain//V3_RATE
            if second == 0 and i < 1176:
                l = (l & ~1) | ((raw[i//24] >> (i//3 % 8)) & 1)
            pack(buf, 4*i, l, r)
        yield bytes(buf)


def render_listening(out, raw):
    listening_fields(raw)
    out.write(HEADER)
    digest = hashlib.sha3_512()
    for data in listening_pcm(raw):
        digest.update(data)
        out.write(data)
    return digest.hexdigest()


def verify_listening(source, raw):
    listening_fields(raw)
    return (source.read(44) == HEADER
            and all(hmac.compare_digest(source.read(len(b)), b) for b in listening_pcm(raw))
            and not source.read(1))

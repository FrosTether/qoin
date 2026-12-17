import hashlib
import io
import json
import subprocess
from pathlib import Path

import pytest
from qoin_maker import resonance as r


@pytest.mark.parametrize("block,height", [(bytes(32), 1), (b"\xff"*32, 2**64-1)])
def test_full_pcm(block, height):
    raw = r.encode_qlc(block, height)
    assert r.decode_qlc(raw) == (block, height)
    js = """
    const c=require('./site/codec.js'), crypto=require('node:crypto');
    const raw=c.recipe(process.argv[1], process.argv[2]), wav=c.render(raw);
    const stream=crypto.createHash('shake256',{outputLength:136})
      .update('FINUX-QOIN-WAVE-v1').update(raw.slice(0,44)).digest();
    if(!stream.equals(c.shake(raw))) throw Error('XOF mismatch');
    console.log(JSON.stringify([Buffer.from(raw).toString('hex'),
      Buffer.from(wav.slice(0,44)).toString('hex'),
      crypto.createHash('sha3-512').update(wav.slice(44)).digest('hex')]));
    """
    other = json.loads(subprocess.check_output(
        ["node", "-e", js, block.hex(), str(height)], cwd=Path(__file__).parents[1]))
    h = hashlib.sha3_512()
    count = 0
    for chunk in r.pcm_v3(raw):
        h.update(chunk)
        count += len(chunk)
    assert count == 57600000
    assert [raw.hex(), r.HEADER.hex(), h.hexdigest()] == other
    # Independently generated on Ubuntu x86-64 and ARM64, Actions run 49993486392.
    assert h.hexdigest() == {
        1: "28d3209319351a7d70c7a333aea2f64dd26d64fba774c1d3882eb223d12ecf94ced35ef2ef2c88be8373e4cc7a3a6208c9a695403fa89883e871fa23eb22b8b2",
        2**64-1: "e5ea7c84e77d8e75fc3747535fbc826f17f894b592153aae6e120f63b9b47468a5a1c55cf9dc8b85051422ef1e36691ffd28720050f209bf4d7055e714b34a13",
    }[height]
    print(height, h.hexdigest())


def test_framing_and_damage():
    block = bytes(32)
    raw = r.encode_qlc(block, 1)
    for bad in (raw[:-1], raw+b'x', bytes(48), b'QLC1'+raw[4:]):
        with pytest.raises(ValueError):
            r.decode_qlc(bad)
    prefix = bytearray(next(r.pcm_v3(raw))[:4608])
    prefix[0] ^= 1
    assert r.recover_recipe(prefix, block, 1) == raw
    prefix[4] ^= 1
    with pytest.raises(ValueError):
        r.recover_recipe(prefix, block, 1)
    for bad in (b'', b'RIFF'+b'\xff'*40, r.HEADER+prefix, r.HEADER+b'x'*192000):
        assert not r.verify_v3(io.BytesIO(bad), block, 1)

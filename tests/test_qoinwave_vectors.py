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

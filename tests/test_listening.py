import hashlib
import json
import subprocess
from pathlib import Path
import pytest
from qoin_maker import resonance as r

def test_carriers_and_crc():
    for tone in r.TONES:
        args = (bytes(32), 0, tone)
        recipe = r.listening_recipe(*args)
        assert r.listening_fields(recipe)==args
        for bad in (recipe[:-1],recipe+b'X',recipe[:44]+bytes([255])+recipe[45:],
                    bytes([recipe[0]^1])+recipe[1:]):
            with pytest.raises(ValueError):
                r.listening_fields(bad)
    with pytest.raises(ValueError):
        r.listening_recipe(bytes(32), 1, 123)

def test_listening_full():
    recipe = r.listening_recipe(bytes(32), 0, 963)
    js = """
    const c=require('./site/codec.js'),crypto=require('crypto');
    const raw=c.recipe('0'.repeat(64),'0',963);
    const wave=c.render(raw);
    console.log(JSON.stringify([Buffer.from(raw).toString('hex'),wave.length,
      crypto.createHash('sha3-512').update(wave.slice(44)).digest('hex')]));
    """
    other = json.loads(subprocess.check_output(
        ["node","-e",js],cwd=Path(__file__).parents[1]))
    digest = hashlib.sha3_512()
    size = 44
    crossings = [0]*3
    import array, sys
    previous = 0
    for i,chunk in enumerate(r.listening_pcm(recipe)):
        size += len(chunk)
        digest.update(chunk)
        samples = array.array('h',chunk)
        if sys.byteorder!='little':
            samples.byteswap()
        right = samples[1::2]
        crossings[i//100] += sum(a<=0<b for a,b in zip([previous]+right.tolist(),right))
        previous = right[-1]
    assert crossings == [96700,97411,97083]
    assert size == 57600044
    assert [recipe.hex(),size,digest.hexdigest()]==other

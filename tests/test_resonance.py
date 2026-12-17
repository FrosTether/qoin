import wave
from qoin_maker import resonance as r

def test_receipt(tmp_path, monkeypatch):
    monkeypatch.setattr(r, "SECONDS", 2)
    block = bytes(range(32))
    path = tmp_path / "receipt.wav"
    assert r.write_receipt(path, block, 1) == r.commitment(block, 1)
    assert r.verify_receipt(path, block, 1)
    assert not r.verify_receipt(path, block, 2)
    assert not r.verify_receipt(path, bytes(32), 1)
    with wave.open(str(path), "rb") as f:
        params = f.getparams()
        data = bytearray(f.readframes(f.getnframes()))
    data[0] ^= 1
    with wave.open(str(path), "wb") as f:
        f.setparams(params)
        f.writeframes(data)
    assert not r.verify_receipt(path, block, 1)

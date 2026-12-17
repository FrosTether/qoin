import pytest
from qoin_maker import wire_lab as w


def test_bytes():
    f = w.Frame(bytes(32), b'a', b'b', b'c')
    raw = f.pack(1)
    assert raw == (b'QTXL\x01\x01\x00'+w.NETWORK+b'\1'+bytes(39)+b'\1\0\0\0'*3+b'abc')
    assert w.unpack(raw, 1) == f
    head = w.header(1, bytes(32), [raw], 0)
    print(raw.hex(), w.txid(raw, 1).hex(), head.hex(), w.block_id(head).hex())
    for bad in (head[:-1], head+b'0', bytes(len(head))):
        with pytest.raises(ValueError):
            w.block_id(bad)
    for bad in [raw[:i] for i in range(len(raw))]+[raw+b'x', bytes(100000),
                raw[:79]+b'\xff'*4+raw[83:], bytes(len(raw))]:
        with pytest.raises(ValueError):
            w.unpack(bad, 1)

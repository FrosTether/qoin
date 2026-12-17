import pytest
from qoin_maker.wire_lab import Frame, TagIndex


def test_reorg():
    state = TagIndex()
    def tx(n,h):
        return Frame(bytes([n])*32, b'x', b'y', b'z').pack(h)
    state.replace_suffix(0, [[tx(1,1)], [tx(2,2)]])
    old = state.spent.copy()
    for branch in ([[tx(1,2)]], [[tx(3,2), tx(3,2)]], [[tx(4,2)], [tx(4,3)]]):
        with pytest.raises(ValueError):
            state.replace_suffix(1, branch)
        assert state.spent == old and len(state.history) == 2
    state.replace_suffix(1, [[tx(3,2)]])
    assert bytes([2])*32 not in state.spent
    state.replace_suffix(2, [[tx(2,3)]])
    assert len(state.spent) == 3

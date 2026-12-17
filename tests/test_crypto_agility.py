import pytest
from qoin_maker import wire_lab as w


def test_activation():
    w.check_suite(99, 1)
    w.check_suite(100, 2)
    for h, suite in [(99,2),(100,1),(1,0),(100,65535),(0,1)]:
        with pytest.raises(ValueError):
            w.check_suite(h, suite)
    for pair in [(True,False),(False,True),(None,True),(1,True)]:
        with pytest.raises(ValueError):
            w.require_hybrid(*pair)

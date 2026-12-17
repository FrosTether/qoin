import pytest
from qoin_maker import emission as e
from qoin_maker import service_nodes as s

def test_cap_and_curve():
    assert e.MAX_SUPPLY == 33_000_000_082_419_910_000
    assert e.block_subsidy(0) == e.INITIAL_SUBSIDY
    assert e.block_subsidy(e.MAX_SUPPLY // 2) == 6_687_500_000_000
    assert e.block_subsidy(e.MAX_SUPPLY * 9 // 10) == e.TAIL_SUBSIDY
    assert e.block_subsidy(e.MAX_SUPPLY - 1) == 1
    assert e.block_subsidy(e.MAX_SUPPLY) == 0
    assert s.allocate(e.INITIAL_SUBSIDY, e.MAX_SUPPLY * 9 // 10, True) == s.Allocation(1_800_000_000_000, 450_000_000_000)

@pytest.mark.parametrize("issued", [-1, e.MAX_SUPPLY + 1, 0.5, True])
def test_invalid_issuance(issued):
    with pytest.raises(ValueError):
        e.block_subsidy(issued)

"""Finux Qoin proposed monetary rules; reference implementation, not consensus."""
ATOMIC = 10**12
MONERO_REFERENCE = (1 << 64) - 1
MAX_SUPPLY = MONERO_REFERENCE * 3 // 2
INITIAL_SUBSIDY = 13_375_000_000_000
BLOCK_SECONDS = 300
TAIL_SUBSIDY = 2_250_000_000_000

def block_subsidy(issued: int) -> int:
    """Gross lifetime issuance (not circulating supply), in atomic units.
    Smooth proportional decay with a bounded tail; fees do not mint coins.
    """
    if type(issued) is not int or not 0 <= issued <= MAX_SUPPLY:
        raise ValueError("invalid lifetime issuance")
    remaining = MAX_SUPPLY - issued
    return min(remaining, max(TAIL_SUBSIDY, INITIAL_SUBSIDY * remaining // MAX_SUPPLY))

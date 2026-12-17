"""Finux Qoin proposed monetary rules; reference implementation, not consensus."""
ATOMIC = 10**12
MAX_SUPPLY = 33_000_000_082_419_910_000  # exact owner-specified cap, 12 decimals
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

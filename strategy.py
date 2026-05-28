# 2-deck basic strategy (dealer stands soft 17, DAS, re-split aces, late surrender)
# Actions: H=Hit, S=Stand, D=Double(else Hit), Ds=Double(else Stand), P=Split, R=Surrender(else Hit), Rs=Surrender(else Stand), Rp=Surrender(else Split)

# Dealer upcards index: 2,3,4,5,6,7,8,9,10,A
UPCARDS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'A']

# Hard totals 8–17 vs dealer upcard
# Row = player hard total, Col = dealer upcard (2..A)
# 2-deck S17 deviations from 6-deck: H8 vs 5/6 → D; H9 vs 2 → D; H11 vs A → D
HARD = {
     8: ['H', 'H', 'H', 'D', 'D', 'H', 'H', 'H', 'H', 'H'],
     9: ['D', 'D', 'D', 'D', 'D', 'H', 'H', 'H', 'H', 'H'],
    10: ['D', 'D', 'D', 'D', 'D', 'D', 'D', 'D', 'H', 'H'],
    11: ['D', 'D', 'D', 'D', 'D', 'D', 'D', 'D', 'D', 'D'],
    12: ['H', 'H', 'S', 'S', 'S', 'H', 'H', 'H', 'H', 'H'],
    13: ['S', 'S', 'S', 'S', 'S', 'H', 'H', 'H', 'H', 'H'],
    14: ['S', 'S', 'S', 'S', 'S', 'H', 'H', 'H', 'H', 'H'],
    15: ['S', 'S', 'S', 'S', 'S', 'H', 'H', 'H', 'R', 'R'],
    16: ['S', 'S', 'S', 'S', 'S', 'H', 'H', 'R', 'R', 'R'],
    17: ['S', 'S', 'S', 'S', 'S', 'S', 'S', 'S', 'S', 'S'],
}

# Soft totals
# 2-deck S17 deviation: A6 vs 2 → D (was H in 6-deck)
SOFT = {
    13: ['H', 'H', 'H', 'D', 'D', 'H', 'H', 'H', 'H', 'H'],   # A2
    14: ['H', 'H', 'H', 'D', 'D', 'H', 'H', 'H', 'H', 'H'],   # A3
    15: ['H', 'H', 'D', 'D', 'D', 'H', 'H', 'H', 'H', 'H'],   # A4
    16: ['H', 'H', 'D', 'D', 'D', 'H', 'H', 'H', 'H', 'H'],   # A5
    17: ['D', 'D', 'D', 'D', 'D', 'H', 'H', 'H', 'H', 'H'],   # A6  ← 2-deck: D vs 2
    18: ['Ds','Ds','Ds','Ds','Ds','S', 'S', 'H', 'H', 'H'],    # A7
    19: ['S', 'S', 'S', 'S', 'S', 'S', 'S', 'S', 'S', 'S'],   # A8
    20: ['S', 'S', 'S', 'S', 'S', 'S', 'S', 'S', 'S', 'S'],   # A9
}

# Pairs: key = rank ('2'..'A', '10' for 10/J/Q/K)
PAIRS = {
    '2':  ['P', 'P', 'P', 'P', 'P', 'P', 'H', 'H', 'H', 'H'],
    '3':  ['P', 'P', 'P', 'P', 'P', 'P', 'H', 'H', 'H', 'H'],
    '4':  ['H', 'H', 'H', 'P', 'P', 'H', 'H', 'H', 'H', 'H'],
    '5':  ['D', 'D', 'D', 'D', 'D', 'D', 'D', 'D', 'H', 'H'],
    '6':  ['P', 'P', 'P', 'P', 'P', 'H', 'H', 'H', 'H', 'H'],
    '7':  ['P', 'P', 'P', 'P', 'P', 'P', 'H', 'H', 'H', 'H'],
    '8':  ['P', 'P', 'P', 'P', 'P', 'P', 'P', 'P', 'P', 'Rp'],
    '9':  ['P', 'P', 'P', 'P', 'P', 'S', 'P', 'P', 'S', 'S'],
    '10': ['S', 'S', 'S', 'S', 'S', 'S', 'S', 'S', 'S', 'S'],
    'A':  ['P', 'P', 'P', 'P', 'P', 'P', 'P', 'P', 'P', 'P'],
}


def _upcard_idx(upcard: str) -> int:
    return UPCARDS.index(upcard)


def get_action(hand, dealer_upcard: str, can_split: bool, can_double: bool, can_surrender: bool) -> str:
    """
    Return the basic strategy action for the given hand state.
    Returns one of: 'H', 'S', 'D', 'P', 'R'
    """
    idx = _upcard_idx(dealer_upcard)

    # Check pairs first (only when splitting is allowed)
    if can_split and hand.is_pair():
        raw = PAIRS[hand.pair_rank()][idx]
        return _resolve(raw, can_double, can_split, can_surrender)

    total = hand.total()

    # Blackjack / 21 always stand
    if total >= 21:
        return 'S'

    if hand.is_soft():
        raw = SOFT.get(total)
        if raw is None:
            return 'S'  # soft 21+ → stand
        return _resolve(raw[idx], can_double, can_split, can_surrender)

    # Hard totals
    if total <= 8:
        return 'H'
    if total >= 17:
        return 'S'
    raw = HARD[total][idx]
    return _resolve(raw, can_double, can_split, can_surrender)


def _resolve(raw: str, can_double: bool, can_split: bool, can_surrender: bool) -> str:
    """Resolve a raw strategy code into a concrete action given available options."""
    if raw == 'D':
        return 'D' if can_double else 'H'
    if raw == 'Ds':
        return 'D' if can_double else 'S'
    if raw == 'R':
        return 'R' if can_surrender else 'H'
    if raw == 'Rs':
        return 'R' if can_surrender else 'S'
    if raw == 'Rp':
        return 'R' if can_surrender else ('P' if can_split else 'H')
    if raw == 'P':
        return 'P' if can_split else 'H'
    return raw  # H or S

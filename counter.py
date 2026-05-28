# Hi-Lo card counting system
# 2-6: +1 (low cards favour the dealer → player's count rises)
# 7-9:  0 (neutral)
# T/J/Q/K/A: -1 (high cards favour the player → count falls as they leave)

HI_LO: dict[str, int] = {
    '2': +1, '3': +1, '4': +1, '5': +1, '6': +1,
    '7':  0, '8':  0, '9':  0,
    '10': -1, 'J': -1, 'Q': -1, 'K': -1, 'A': -1,
}


class HiLoCounter:
    def __init__(self, num_decks: int = 1):
        self.num_decks = num_decks
        self.running_count: int = 0
        self.reshuffles: int = 0

    # ── Count maintenance ──────────────────────────────────────────

    def update(self, card: str) -> None:
        self.running_count += HI_LO.get(card, 0)

    def reset(self) -> None:
        """Called automatically whenever the shoe is reshuffled."""
        self.running_count = 0
        self.reshuffles += 1

    def true_count(self, cards_remaining: int) -> float:
        """True count = running count / decks remaining."""
        decks_remaining = max(cards_remaining / 52.0, 0.25)
        return self.running_count / decks_remaining

    # ── Betting decisions ──────────────────────────────────────────

    def bet_units(self, tc: float) -> int:
        """
        Kelly-inspired 1-12 unit spread.
        At negative/neutral counts play the table minimum (1 unit).
        Scale up aggressively as the count rises.
        """
        if tc <= 1:
            return 1
        elif tc <= 2:
            return 2
        elif tc <= 3:
            return 4
        elif tc <= 4:
            return 8
        else:
            return 12

    def num_hands(self, tc: float) -> int:
        """
        Spread across multiple simultaneous hands to extract more EV
        when the count is strongly positive.
        """
        if tc >= 4:
            return 3
        elif tc >= 2:
            return 2
        return 1

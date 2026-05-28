from shoe import card_value


class Hand:
    def __init__(self, cards: list[str] = None, bet: float = 1.0):
        self.cards: list[str] = cards or []
        self.bet = bet
        self.doubled = False
        self.surrendered = False
        self.split_from_aces = False

    def add(self, card: str) -> None:
        self.cards.append(card)

    def total(self) -> int:
        val = sum(card_value(c) for c in self.cards)
        aces = self.cards.count('A')
        while val > 21 and aces:
            val -= 10
            aces -= 1
        return val

    def is_soft(self) -> bool:
        val = sum(card_value(c) for c in self.cards)
        aces = self.cards.count('A')
        while val > 21 and aces:
            val -= 10
            aces -= 1
        # soft if at least one ace still counts as 11
        return aces > 0 and val <= 21

    def is_bust(self) -> bool:
        return self.total() > 21

    def is_blackjack(self) -> bool:
        return (len(self.cards) == 2
                and self.total() == 21
                and not self.split_from_aces)

    def is_pair(self) -> bool:
        if len(self.cards) != 2:
            return False
        # treat 10, J, Q, K as the same value for splitting
        return card_value(self.cards[0]) == card_value(self.cards[1])

    def pair_rank(self) -> str:
        """Return canonical pair rank for strategy lookup."""
        c = self.cards[0]
        if c in ('10', 'J', 'Q', 'K'):
            return '10'
        return c

    def __repr__(self) -> str:
        return f"Hand({self.cards}, total={self.total()}, bet={self.bet})"

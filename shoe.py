import random
from typing import Callable, Optional

RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
SUITS = ['♠', '♥', '♦', '♣']


def card_value(rank: str) -> int:
    if rank in ('J', 'Q', 'K'):
        return 10
    if rank == 'A':
        return 11
    return int(rank)


class Shoe:
    def __init__(self, num_decks: int = 2, on_reshuffle: Optional[Callable] = None):
        self.num_decks = num_decks
        self.on_reshuffle = on_reshuffle
        self._pen = 0.725          # overwritten on every reshuffle
        self.cards: list[str] = []
        self.reshuffle()

    def reshuffle(self) -> None:
        deck = [rank for rank in RANKS for _ in SUITS]
        self.cards = deck * self.num_decks
        random.shuffle(self.cards)
        # Randomise cut between 70 % and 75 % penetration each shoe
        self._pen = random.uniform(0.70, 0.75)
        if self.on_reshuffle:
            self.on_reshuffle()

    def deal(self) -> str:
        if not self.cards:
            self.reshuffle()
        return self.cards.pop()

    @property
    def needs_reshuffle(self) -> bool:
        return len(self.cards) < self.num_decks * 52 * (1 - self._pen)

    @property
    def cards_remaining(self) -> int:
        return len(self.cards)

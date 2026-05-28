from shoe import Shoe
from hand import Hand
from strategy import get_action
from counter import HiLoCounter
from dataclasses import dataclass
from typing import Optional


@dataclass
class HandResult:
    outcome: str    # 'win', 'loss', 'push', 'blackjack', 'surrender'
    bet: float
    pnl: float      # net profit/loss (positive = player wins)


def _upcard_key(card: str) -> str:
    return '10' if card in ('J', 'Q', 'K') else card


class Game:
    def __init__(self, shoe: Shoe, counter: Optional[HiLoCounter] = None):
        self.shoe = shoe
        self.counter = counter

    # ── Card dealing (updates counter on every card seen) ──────────

    def _deal(self) -> str:
        card = self.shoe.deal()
        if self.counter is not None:
            self.counter.update(card)
        return card

    # ── Public API ─────────────────────────────────────────────────

    def play_round(
        self,
        num_player_hands: int = 1,
        base_bet: float = 1.0,
    ) -> list[HandResult]:
        """
        Play one round with num_player_hands simultaneous seats.
        Dealer peeks for blackjack before any player action (American rules).
        Dealer only draws if at least one player hand survives.
        """
        # Deal: P1 P2 … PN  Dealer  P1 P2 … PN  Dealer
        player_hands = [Hand(bet=base_bet) for _ in range(num_player_hands)]
        dealer_hand = Hand()

        for h in player_hands:
            h.add(self._deal())
        dealer_hand.add(self._deal())
        for h in player_hands:
            h.add(self._deal())
        dealer_hand.add(self._deal())

        dealer_up_key = _upcard_key(dealer_hand.cards[0])
        dealer_bj = dealer_hand.is_blackjack()

        results: list[HandResult] = []
        live_hands: list[Hand] = []   # non-BJ hands that need full play

        for hand in player_hands:
            if hand.is_blackjack():
                if dealer_bj:
                    results.append(HandResult('push', base_bet, 0.0))
                else:
                    results.append(HandResult('blackjack', base_bet, base_bet * 1.5))
            elif dealer_bj:
                results.append(HandResult('loss', base_bet, -base_bet))
            else:
                live_hands.append(hand)

        if not live_hands:
            return results

        # Play each live hand (handles splits internally)
        split_count = [0]
        queue = list(live_hands)
        completed: list[Hand] = []

        while queue:
            hand = queue.pop(0)
            self._play_hand(hand, dealer_up_key, queue, split_count, base_bet)
            completed.append(hand)

        # Dealer draws only if at least one hand can still beat/push dealer
        any_alive = any(not h.is_bust() and not h.surrendered for h in completed)
        if any_alive:
            self._play_dealer(dealer_hand)

        dealer_total = dealer_hand.total()
        dealer_bust = dealer_hand.is_bust()

        for hand in completed:
            results.append(self._settle(hand, dealer_total, dealer_bust))

        return results

    # ── Hand play ──────────────────────────────────────────────────

    def _play_hand(
        self,
        hand: Hand,
        dealer_up_key: str,
        queue: list[Hand],
        split_count: list[int],
        base_bet: float,
    ) -> None:
        while True:
            if hand.is_bust() or hand.surrendered:
                break
            if hand.total() >= 21:
                break

            # Hands from a split-ace: one card only.
            # The only exception is re-splitting if the dealt card was another Ace.
            if hand.split_from_aces:
                if hand.is_pair() and split_count[0] < 3:
                    action = 'P'   # A,A again — re-split
                else:
                    break          # stand with the single card received
            else:
                can_surrender = len(hand.cards) == 2
                can_double = len(hand.cards) == 2
                can_split = hand.is_pair() and split_count[0] < 3
                action = get_action(hand, dealer_up_key, can_split, can_double, can_surrender)

            if action == 'S':
                break

            elif action == 'H':
                hand.add(self._deal())

            elif action == 'D':
                hand.bet *= 2
                hand.doubled = True
                hand.add(self._deal())
                break

            elif action == 'R':
                hand.surrendered = True
                break

            elif action == 'P':
                split_count[0] += 1
                is_aces = hand.pair_rank() == 'A'

                split_card = hand.cards.pop()
                new_hand = Hand(bet=base_bet)
                new_hand.add(split_card)
                new_hand.add(self._deal())
                hand.add(self._deal())

                if is_aces:
                    hand.split_from_aces = True
                    new_hand.split_from_aces = True
                    queue.insert(0, new_hand)
                    break  # aces: one card only per split hand
                else:
                    queue.insert(0, new_hand)

    def _play_dealer(self, dealer_hand: Hand) -> None:
        # Dealer stands on all 17s (single-deck Vegas: H17 is common,
        # but Vegas Strip standard is S17 — kept as S17 here)
        while dealer_hand.total() < 17:
            dealer_hand.add(self._deal())

    # ── Settlement ─────────────────────────────────────────────────

    def _settle(self, hand: Hand, dealer_total: int, dealer_bust: bool) -> HandResult:
        bet = hand.bet

        if hand.surrendered:
            return HandResult('surrender', bet, -bet / 2)

        player_total = hand.total()

        if hand.is_bust():
            return HandResult('loss', bet, -bet)

        if dealer_bust or player_total > dealer_total:
            return HandResult('win', bet, bet)

        if player_total < dealer_total:
            return HandResult('loss', bet, -bet)

        return HandResult('push', bet, 0.0)

from dataclasses import dataclass, field
from typing import Optional, Callable
from shoe import Shoe
from game import Game, HandResult
from counter import HiLoCounter

TC_BUCKETS = ['<= 0', '  1 ', '  2 ', '  3 ', '  4 ', '>= 5']


def _tc_label(tc: float) -> str:
    if tc <= 0:  return '<= 0'
    if tc < 2:   return '  1 '
    if tc < 3:   return '  2 '
    if tc < 4:   return '  3 '
    if tc < 5:   return '  4 '
    return '>= 5'


@dataclass
class BucketStats:
    rounds: int = 0
    wager: float = 0.0
    pnl: float = 0.0

    @property
    def edge(self) -> float:
        return (-self.pnl / self.wager * 100) if self.wager else 0.0


@dataclass
class SimStats:
    hands: int = 0
    wins: int = 0
    losses: int = 0
    pushes: int = 0
    blackjacks: int = 0
    surrenders: int = 0

    gross_wagered: float = 0.0
    gross_won: float = 0.0
    gross_lost: float = 0.0

    pnl_series: list = field(default_factory=list)

    current_win_streak: int = 0
    current_loss_streak: int = 0
    longest_win_streak: int = 0
    longest_loss_streak: int = 0

    max_round_wager: float = 0.0
    reshuffles: int = 0
    tc_buckets: dict = field(default_factory=dict)

    _running_pnl: float = 0.0
    _rounds: int = 0

    def record(self, results: list[HandResult], tc: float = 0.0) -> None:
        round_pnl = 0.0
        round_wager = 0.0

        for r in results:
            self.hands += 1
            self.gross_wagered += r.bet
            round_wager += r.bet

            if r.outcome == 'win':
                self.wins += 1
                self.gross_won += r.pnl
            elif r.outcome == 'blackjack':
                self.blackjacks += 1
                self.gross_won += r.pnl
            elif r.outcome == 'loss':
                self.losses += 1
                self.gross_lost += abs(r.pnl)
            elif r.outcome == 'push':
                self.pushes += 1
            elif r.outcome == 'surrender':
                self.surrenders += 1
                self.gross_lost += abs(r.pnl)

            round_pnl += r.pnl

        self.max_round_wager = max(self.max_round_wager, round_wager)

        label = _tc_label(tc)
        if label not in self.tc_buckets:
            self.tc_buckets[label] = BucketStats()
        b = self.tc_buckets[label]
        b.rounds += 1
        b.wager += round_wager
        b.pnl += round_pnl

        if round_pnl > 0:
            self.current_win_streak += 1
            self.current_loss_streak = 0
            self.longest_win_streak = max(self.longest_win_streak, self.current_win_streak)
        elif round_pnl < 0:
            self.current_loss_streak += 1
            self.current_win_streak = 0
            self.longest_loss_streak = max(self.longest_loss_streak, self.current_loss_streak)
        else:
            self.current_win_streak = 0
            self.current_loss_streak = 0

        self._running_pnl += round_pnl
        self._rounds += 1
        # Downsample the P&L series: record every 100th round to cap memory at ~1.3M/100 = 13k points
        if self._rounds % 100 == 0:
            self.pnl_series.append(self._running_pnl)

    @property
    def net_pnl(self) -> float:
        return self.gross_won - self.gross_lost

    @property
    def house_edge_pct(self) -> float:
        if self.gross_wagered == 0:
            return 0.0
        return (-self.net_pnl / self.gross_wagered) * 100


def run_simulation(
    num_hands: int = 10_000_000,
    base_bet: float = 1.0,
    on_progress: Optional[Callable] = None,
    progress_interval: int = 25_000,
) -> SimStats:
    stats = SimStats()
    counter = HiLoCounter(num_decks=2)
    shoe = Shoe(num_decks=2, on_reshuffle=counter.reset)
    game = Game(shoe, counter=counter)

    _last_cb = 0
    tc = 0.0

    while stats.hands < num_hands:
        if shoe.needs_reshuffle:
            shoe.reshuffle()

        tc = counter.true_count(shoe.cards_remaining)
        bet = base_bet * counter.bet_units(tc)
        n_hands = counter.num_hands(tc)

        results = game.play_round(num_player_hands=n_hands, base_bet=bet)
        stats.record(results, tc=tc)

        if on_progress and stats.hands - _last_cb >= progress_interval:
            on_progress(stats, counter, tc)
            _last_cb = stats.hands

    stats.reshuffles = counter.reshuffles
    return stats

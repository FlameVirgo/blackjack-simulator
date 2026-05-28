import sys
import time

_SPINNERS = '⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏'
_HIDE = '\033[?25l'
_SHOW = '\033[?25h'
W = 60   # inner box width (total line = W+2 with borders)


def _bar(pct: float) -> str:
    filled = int((W - 4) * min(pct, 1.0))
    empty = (W - 4) - filled
    return '█' * filled + '░' * empty


def _pct(n, total) -> str:
    return f'{n / total * 100:.1f}%' if total else '0.0%'


def _row(*parts) -> str:
    text = ''.join(str(p) for p in parts)
    return f'║  {text:<{W - 4}}║'


_SEP = '╠' + '═' * W + '╣'
_TOP = '╔' + '═' * W + '╗'
_BOT = '╚' + '═' * W + '╝'


class LiveUI:
    def __init__(self, total_hands: int):
        self.total = total_hands
        self.t0 = time.perf_counter()
        self._spin = 0
        self._prev_lines = 0
        sys.stdout.write(_HIDE)
        sys.stdout.flush()

    def render(self, stats, counter=None, tc: float = 0.0) -> None:
        h = stats.hands
        elapsed = time.perf_counter() - self.t0 or 1e-9
        hps = h / elapsed
        eta = max(0.0, (self.total - h) / hps) if hps else 0.0
        pct = h / self.total

        spin = _SPINNERS[self._spin % len(_SPINNERS)]
        self._spin += 1

        rc = counter.running_count if counter else 0
        bu = counter.bet_units(tc) if counter else 1
        reshuffles = counter.reshuffles if counter else stats.reshuffles

        done = h >= self.total
        status = 'DONE' if done else f'{spin}  running'

        lines = [
            _TOP,
            f'║{"BLACKJACK  ·  Hi-Lo Card Counting  ·  2-Deck":^{W}}║',
            _SEP,
            _row(f'{status}   {h:>13,} / {self.total:,}   ETA {eta:.1f}s'),
            _row(_bar(pct)),
            _row(f'{pct * 100:5.1f}% complete     {hps:>12,.0f} hands/sec'),
            _SEP,
            _row('OUTCOMES'),
            _row(f'  Wins       {stats.wins:>13,}   {_pct(stats.wins, h):>6}'),
            _row(f'  Losses     {stats.losses:>13,}   {_pct(stats.losses, h):>6}'),
            _row(f'  Pushes     {stats.pushes:>13,}   {_pct(stats.pushes, h):>6}'),
            _row(f'  Blackjacks {stats.blackjacks:>13,}   {_pct(stats.blackjacks, h):>6}'),
            _row(f'  Surrenders {stats.surrenders:>13,}   {_pct(stats.surrenders, h):>6}'),
            _SEP,
            _row(f'{"FINANCIALS":<30}COUNTING'),
            _row(f'  Wagered  ${stats.gross_wagered:>12,.0f}      RC  {rc:>+4}'),
            _row(f'  Net P&L  ${stats.net_pnl:>+12,.2f}      TC  {tc:>+6.2f}'),
            _row(f'  Edge     {stats.house_edge_pct:>+11.4f}%     Bet  {bu}×'),
            _row(f'  Reshuffles {reshuffles:>8,}     Max ${stats.max_round_wager:>6,.0f}/round'),
            _SEP,
            _row(f'STREAKS   Win: {stats.longest_win_streak:<6,}   Loss: {stats.longest_loss_streak:<6,}'),
            _BOT,
        ]

        if self._prev_lines:
            sys.stdout.write(f'\033[{self._prev_lines}A\033[J')
        output = '\n'.join(lines) + '\n'
        sys.stdout.write(output)
        sys.stdout.flush()
        self._prev_lines = len(lines)

    def close(self) -> None:
        sys.stdout.write(_SHOW)
        sys.stdout.flush()

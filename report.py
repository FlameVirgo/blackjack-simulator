import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from simulator import SimStats, TC_BUCKETS

THEORETICAL_EDGE = 0.40  # % house edge, single-deck S17 basic strategy


def _pct(n, total) -> str:
    if total == 0:
        return '0.00%'
    return f'{n / total * 100:.2f}%'


def build_report(stats: SimStats) -> str:
    h = stats.hands
    lines = [
        '=' * 64,
        '       BLACKJACK SIMULATOR — RESULTS',
        '=' * 64,
        '',
        f'  Total hands played  : {h:,}',
        '',
        '  OUTCOMES',
        f'    Wins              : {stats.wins:>8,}  ({_pct(stats.wins, h)})',
        f'    Losses            : {stats.losses:>8,}  ({_pct(stats.losses, h)})',
        f'    Pushes            : {stats.pushes:>8,}  ({_pct(stats.pushes, h)})',
        f'    Blackjacks        : {stats.blackjacks:>8,}  ({_pct(stats.blackjacks, h)})',
        f'    Surrenders        : {stats.surrenders:>8,}  ({_pct(stats.surrenders, h)})',
        '',
        '  FINANCIALS',
        f'    Gross wagered     : ${stats.gross_wagered:>12,.2f}',
        f'    Gross won         : ${stats.gross_won:>12,.2f}',
        f'    Gross lost        : ${stats.gross_lost:>12,.2f}',
        f'    Net P&L           : ${stats.net_pnl:>12,.2f}',
        '',
        '  HOUSE EDGE  (positive = casino advantage)',
        f'    Simulated         :   {stats.house_edge_pct:+.4f}%',
        f'    Theoretical       :   +{THEORETICAL_EDGE:.4f}%',
        f'    Difference        :   {stats.house_edge_pct - THEORETICAL_EDGE:+.4f}%',
        '',
        '  STREAKS',
        f'    Longest win streak  : {stats.longest_win_streak:,} rounds',
        f'    Longest loss streak : {stats.longest_loss_streak:,} rounds',
    ]

    if stats.tc_buckets:
        total_rounds = sum(b.rounds for b in stats.tc_buckets.values())
        lines += [
            '',
            '  CARD COUNTING — Hi-Lo (2-deck)',
            f'    Reshuffles          : {stats.reshuffles:,}',
            f'    Max single-round wager : ${stats.max_round_wager:,.2f}',
            '',
            f'  {"True Count":<10} {"Rounds":>8} {"Share":>7} {"Wagered":>12} {"Net P&L":>10} {"Edge":>8}',
            '  ' + '-' * 58,
        ]
        for label in TC_BUCKETS:
            b = stats.tc_buckets.get(label)
            if b is None or b.rounds == 0:
                continue
            share = _pct(b.rounds, total_rounds)
            lines.append(
                f'  TC {label}    {b.rounds:>8,}  {share:>7}'
                f'  ${b.wager:>10,.2f}  ${b.pnl:>8,.2f}  {-b.edge:>+7.2f}%'
            )

    lines += ['', '  Chart saved to results.png', '=' * 64]
    return '\n'.join(lines)


def save_chart(stats: SimStats, out_path: str = 'results.png') -> None:
    series = stats.pnl_series

    if stats.tc_buckets:
        fig, (ax_pnl, ax_bet) = plt.subplots(2, 1, figsize=(14, 9),
                                               gridspec_kw={'height_ratios': [3, 1]})
    else:
        fig, ax_pnl = plt.subplots(figsize=(14, 6))
        ax_bet = None

    n = len(series)

    # ── P&L curve ──
    ax_pnl.plot(range(1, n + 1), series, linewidth=0.5, color='steelblue', alpha=0.8)
    ax_pnl.axhline(0, color='red', linewidth=0.8, linestyle='--', label='Break-even')

    window = max(1, n // 100)
    smoothed = [
        sum(series[max(0, i - window):i + 1]) / min(i + 1, window + 1)
        for i in range(n)
    ]
    ax_pnl.plot(range(1, n + 1), smoothed, linewidth=1.4, color='darkorange',
                alpha=0.9, label=f'Rolling avg ({window}-sample window)')

    ax_pnl.set_title('Blackjack Simulator — Cumulative P&L  [Hi-Lo card counting]',
                     fontsize=13, fontweight='bold')
    ax_pnl.set_ylabel('Cumulative P&L ($)', fontsize=10)
    ax_pnl.legend(fontsize=9)
    ax_pnl.grid(True, alpha=0.3)

    final_pnl = series[-1] if series else 0
    ax_pnl.annotate(
        f'Final: ${final_pnl:,.2f}',
        xy=(n, final_pnl),
        xytext=(-80, 20),
        textcoords='offset points',
        fontsize=9,
        arrowprops=dict(arrowstyle='->', color='gray'),
    )

    # ── Bet-size distribution bar (counting mode only) ──
    if ax_bet is not None and stats.tc_buckets:
        labels, edges = [], []
        for label in TC_BUCKETS:
            b = stats.tc_buckets.get(label)
            if b and b.rounds:
                labels.append(f'TC {label.strip()}')
                edges.append(-b.edge)
        colors = ['#d73027' if e < 0 else '#1a9850' for e in edges]
        bars = ax_bet.bar(labels, edges, color=colors, alpha=0.8, edgecolor='white')
        ax_bet.axhline(0, color='black', linewidth=0.6)
        ax_bet.set_ylabel('Player edge (%)', fontsize=9)
        ax_bet.set_title('Player edge by true count', fontsize=10)
        ax_bet.grid(True, alpha=0.2, axis='y')
        for bar, val in zip(bars, edges):
            ax_bet.text(bar.get_x() + bar.get_width() / 2, val,
                        f'{val:+.2f}%', ha='center',
                        va='bottom' if val >= 0 else 'top', fontsize=8)

    if ax_bet:
        ax_pnl.set_xlabel('')
        ax_bet.set_xlabel('True Count bucket', fontsize=10)
    else:
        ax_pnl.set_xlabel('Round', fontsize=10)

    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def write_results(stats: SimStats, output_dir: str = '.') -> None:
    report_text = build_report(stats)
    print(report_text)

    txt_path = os.path.join(output_dir, 'results.txt')
    with open(txt_path, 'w') as f:
        f.write(report_text + '\n')

    chart_path = os.path.join(output_dir, 'results.png')
    save_chart(stats, chart_path)
    print(f'\n  Full report → {txt_path}')
    print(f'  Chart       → {chart_path}')

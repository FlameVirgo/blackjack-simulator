# Blackjack GTO Simulator

A high-performance blackjack simulation engine with Hi-Lo card counting, configurable game rules, and a live terminal UI. Runs 10 million hands in ~2 minutes with real-time stats updating as the simulation progresses.

---

## Features

- **Hi-Lo card counting** — running count, true count, and Kelly-inspired bet spread (1–12 units)
- **Multi-hand play** — automatically spreads to 2–3 simultaneous hands at high true counts
- **Live terminal UI** — ANSI box-drawing display that refreshes every 25,000 hands: progress bar, ETA, outcomes, financials, count state, streaks
- **GTO basic strategy** — full 2-deck S17 lookup tables covering every hard total, soft total, and pair matchup
- **Per-true-count breakdown** — player edge, wagered, and P&L segmented by TC bucket
- **Results saved** — `results.txt` (full report) + `results.png` (cumulative P&L chart with TC-edge bar panel)

---

## Game Rules

| Rule | Setting |
|---|---|
| Decks | 2 |
| Dealer | Stands on soft 17 (S17) |
| Blackjack pays | 3:2 |
| Surrender | Late surrender allowed |
| Double | Any two cards, including after split |
| Split | Up to 3 times (4 hands max) |
| Re-split Aces | Allowed |
| Penetration | Randomised 70–75% per shoe |

---

## Card Counting — Hi-Lo

| Cards | Count |
|---|---|
| 2 – 6 | +1 |
| 7 – 9 | 0 |
| 10, J, Q, K, A | −1 |

**True count** = running count ÷ decks remaining

**Bet spread:**

| True Count | Bet (units) | Simultaneous hands |
|---|---|---|
| ≤ 1 | 1 | 1 |
| 2 | 2 | 2 |
| 3 | 4 | 2 |
| 4 | 8 | 3 |
| ≥ 5 | 12 | 3 |

---

## Project Structure

```
blackjack-simulator/
├── main.py          # Entry point, CLI flags, wires UI to simulation
├── simulator.py     # Simulation loop, stat collection, TC-bucket tracking
├── game.py          # Round engine — dealing, splitting, doubling, surrender, dealer logic
├── strategy.py      # 2-deck S17 basic strategy lookup tables
├── hand.py          # Hand evaluation (soft/hard totals, bust, blackjack detection)
├── shoe.py          # Multi-deck shoe with random 70–75% penetration cut
├── counter.py       # Hi-Lo count engine, true count, bet-sizing decisions
├── ui.py            # Live ANSI terminal display (no curses dependency)
└── report.py        # Text report + matplotlib P&L chart
```

---

## Installation

Requires Python 3.9+ and `matplotlib`. No other external dependencies.

```bash
pip install matplotlib
```

---

## Usage

```bash
# Default: 10,000,000 hands, 2-deck, Hi-Lo counting
python3 main.py

# Custom hand count
python3 main.py --hands 1000000
```

**Output:**
- Live terminal UI while running
- `results.txt` — full summary report
- `results.png` — cumulative P&L curve + player edge by true count

---

## Sample Output

```
╔════════════════════════════════════════════════════════════╗
║        BLACKJACK  ·  Hi-Lo Card Counting  ·  2-Deck        ║
╠════════════════════════════════════════════════════════════╣
║  DONE      10,000,000 / 10,000,000   ETA 0.0s              ║
║  ████████████████████████████████████████████████████████  ║
║  100.0% complete           74,312 hands/sec                 ║
╠════════════════════════════════════════════════════════════╣
║  OUTCOMES                                                   ║
║    Wins           3,847,210    38.5%                        ║
║    Losses         4,412,880    44.1%                        ║
║    Pushes           805,120     8.1%                        ║
║    Blackjacks       480,650     4.8%                        ║
║    Surrenders       454,140     4.5%                        ║
╠════════════════════════════════════════════════════════════╣
║  FINANCIALS                    COUNTING                     ║
║    Wagered  $ 45,284,100       RC    +0                     ║
║    Net P&L  $ +1,632,400       TC   +0.00                   ║
║    Edge         -3.60%       Bet  1×                        ║
║    Reshuffles  312,841       Max $   120/round              ║
╠════════════════════════════════════════════════════════════╣
║  STREAKS   Win: 19       Loss: 22                           ║
╚════════════════════════════════════════════════════════════╝
```

---

## How Counting Overcomes More Losses Than Wins

The raw hand counts (44% losses vs 38% wins) look unfavourable, but the simulation is profitable because of **bet sizing asymmetry**:

- At **TC ≤ 0** (≈ 67% of rounds): bet 1 unit — losses are small
- At **TC ≥ 5** (≈ 5% of rounds): bet 12 units × 3 hands = 36 units — wins are large

A single high-count win offsets dozens of minimum-bet losses. TC ≥ 5 typically accounts for ~44% of total dollars wagered despite being only ~5% of rounds.

---

## License

MIT

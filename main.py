import argparse
import os
import sys


def main():
    parser = argparse.ArgumentParser(
        description='Blackjack Simulator — single-deck Hi-Lo card counting'
    )
    parser.add_argument(
        '--hands', type=int, default=10_000_000,
        help='Number of hands to simulate (default: 10,000,000)'
    )
    args = parser.parse_args()

    if args.hands < 1:
        print('Error: --hands must be at least 1', file=sys.stderr)
        sys.exit(1)

    from simulator import run_simulation
    from report import write_results
    from ui import LiveUI

    ui = LiveUI(total_hands=args.hands)
    try:
        def on_progress(stats, counter, tc):
            ui.render(stats, counter=counter, tc=tc)

        stats = run_simulation(
            num_hands=args.hands,
            on_progress=on_progress,
            progress_interval=25_000,
        )
        ui.render(stats)  # final render with 100% progress
    finally:
        ui.close()

    print('\nSaving report...')
    out_dir = os.path.dirname(os.path.abspath(__file__))
    write_results(stats, output_dir=out_dir)


if __name__ == '__main__':
    main()

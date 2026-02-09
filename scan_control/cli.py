"""CLI entrypoint for running scans."""

from __future__ import annotations

import argparse

from .instruments import ScanPlan, VisaSession
from .scan import format_results, run_scan


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run 6221/2182A scan.")
    parser.add_argument("--source", required=True, help="VISA resource for 6221")
    parser.add_argument("--meter", required=True, help="VISA resource for 2182A")
    parser.add_argument(
        "--currents",
        type=float,
        nargs="+",
        required=True,
        help="List of currents in amps",
    )
    parser.add_argument("--nplc", type=float, default=1.0, help="NPLC setting")
    parser.add_argument("--delay", type=float, default=0.0, help="Delay between steps")
    parser.add_argument("--dry-run", action="store_true", help="Skip instrument I/O")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    plan = ScanPlan(currents=args.currents, nplc=args.nplc, delay_s=args.delay)

    if args.dry_run:
        print("current,voltage")
        for current in plan.currents:
            print(f"{current},0.0")
        return

    session = VisaSession(source_name=args.source, meter_name=args.meter)
    source, meter, manager = session.open()
    try:
        results = run_scan(source, meter, plan)
        print(format_results(results))
    finally:
        source.resource.close()
        meter.resource.close()
        manager.close()


if __name__ == "__main__":
    main()

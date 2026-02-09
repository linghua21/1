"""Scan routines for the 6221 and 2182A instruments."""

from __future__ import annotations

import time
from typing import Iterable, List

from .instruments import Keithley2182A, Keithley6221, ScanPlan, ScanResult


def run_scan(
    source: Keithley6221,
    meter: Keithley2182A,
    plan: ScanPlan,
) -> List[ScanResult]:
    """Run a scan by stepping current and measuring voltage."""

    results: List[ScanResult] = []
    source.setup_source()
    meter.setup_meter(plan.nplc)

    for current in plan.currents:
        source.set_current(current)
        if plan.delay_s > 0:
            time.sleep(plan.delay_s)
        voltage = meter.read_voltage()
        results.append(ScanResult(current=current, voltage=voltage))

    source.output_off()
    return results


def format_results(results: Iterable[ScanResult]) -> str:
    """Format scan results as CSV."""

    lines = ["current,voltage"]
    for result in results:
        lines.append(f"{result.current},{result.voltage}")
    return "\n".join(lines)

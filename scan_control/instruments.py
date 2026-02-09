"""Instrument abstractions for Keithley 6221 and 2182A."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Protocol

import pyvisa


class VisaResource(Protocol):
    """Protocol for the VISA resource interface used by this project."""

    def write(self, command: str) -> None: ...

    def query(self, command: str) -> str: ...

    def close(self) -> None: ...


@dataclass
class Keithley6221:
    """Keithley 6221 current source helper."""

    resource: VisaResource

    def setup_source(self) -> None:
        self.resource.write("*RST")
        self.resource.write("SOUR:FUNC CURR")
        self.resource.write("SOUR:CURR:MODE FIX")

    def set_current(self, amps: float) -> None:
        self.resource.write(f"SOUR:CURR {amps}")
        self.resource.write("OUTP ON")

    def output_off(self) -> None:
        self.resource.write("OUTP OFF")


@dataclass
class Keithley2182A:
    """Keithley 2182A nanovoltmeter helper."""

    resource: VisaResource

    def setup_meter(self, nplc: float) -> None:
        self.resource.write("*RST")
        self.resource.write("SENS:FUNC 'VOLT:DC'")
        self.resource.write(f"SENS:VOLT:NPLC {nplc}")

    def read_voltage(self) -> float:
        return float(self.resource.query("READ?"))


@dataclass
class VisaSession:
    """Context manager to open VISA instruments."""

    source_name: str
    meter_name: str

    def open(self) -> tuple[Keithley6221, Keithley2182A, pyvisa.ResourceManager]:
        manager = pyvisa.ResourceManager()
        source = manager.open_resource(self.source_name)
        meter = manager.open_resource(self.meter_name)
        return Keithley6221(source), Keithley2182A(meter), manager


@dataclass
class ScanResult:
    current: float
    voltage: float


@dataclass
class ScanPlan:
    currents: Iterable[float]
    nplc: float
    delay_s: float

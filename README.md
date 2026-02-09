# Scan Control for Keithley 6221 + 2182A

This project provides a Python CLI and GUI to coordinate scans using a Keithley 6221 current source and a Keithley 2182A nanovoltmeter.

## Features

- Configure VISA resource names for both instruments.
- Run a current sweep with synchronized measurements.
- Dry-run mode for validating scan plans without hardware.
- Lightweight Tkinter GUI for lab bench use.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .

scan-control --source GPIB0::12::INSTR --meter GPIB0::7::INSTR \
  --currents -10e-6 0 10e-6 --nplc 1 --delay 0.1
```

## GUI

Launch the GUI with:

```bash
scan-control-gui
```

Enter VISA resource names, current list, and scan settings, then click **Run scan** to collect data.

## Notes

- This tool uses PyVISA; ensure your VISA backend (e.g. NI-VISA) is installed.
- The scan sequence can be extended in `scan_control/scan.py`.

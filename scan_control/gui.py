"""Tkinter GUI for 6221/2182A scan control."""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, ttk

from .instruments import ScanPlan, VisaSession
from .scan import format_results, run_scan


class ScanApp(tk.Tk):
    """Simple GUI for running scans."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Scan Control")
        self.resizable(False, False)
        self._build_ui()

    def _build_ui(self) -> None:
        container = ttk.Frame(self, padding=12)
        container.grid(row=0, column=0, sticky="nsew")

        ttk.Label(container, text="6221 VISA Resource").grid(row=0, column=0, sticky="w")
        self.source_entry = ttk.Entry(container, width=40)
        self.source_entry.grid(row=0, column=1, sticky="ew", pady=2)

        ttk.Label(container, text="2182A VISA Resource").grid(row=1, column=0, sticky="w")
        self.meter_entry = ttk.Entry(container, width=40)
        self.meter_entry.grid(row=1, column=1, sticky="ew", pady=2)

        ttk.Label(container, text="Currents (A, comma-separated)").grid(
            row=2, column=0, sticky="w"
        )
        self.currents_entry = ttk.Entry(container, width=40)
        self.currents_entry.grid(row=2, column=1, sticky="ew", pady=2)
        self.currents_entry.insert(0, "-1e-6, 0, 1e-6")

        ttk.Label(container, text="NPLC").grid(row=3, column=0, sticky="w")
        self.nplc_entry = ttk.Entry(container, width=12)
        self.nplc_entry.grid(row=3, column=1, sticky="w", pady=2)
        self.nplc_entry.insert(0, "1.0")

        ttk.Label(container, text="Delay (s)").grid(row=4, column=0, sticky="w")
        self.delay_entry = ttk.Entry(container, width=12)
        self.delay_entry.grid(row=4, column=1, sticky="w", pady=2)
        self.delay_entry.insert(0, "0.1")

        self.dry_run_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(container, text="Dry run", variable=self.dry_run_var).grid(
            row=5, column=1, sticky="w", pady=4
        )

        self.run_button = ttk.Button(container, text="Run scan", command=self._run_scan)
        self.run_button.grid(row=6, column=1, sticky="e", pady=6)

        ttk.Label(container, text="Results").grid(row=7, column=0, sticky="w")
        self.output = tk.Text(container, width=60, height=10)
        self.output.grid(row=8, column=0, columnspan=2, pady=4)

    def _parse_currents(self) -> list[float]:
        raw = self.currents_entry.get()
        if not raw.strip():
            raise ValueError("Currents list cannot be empty.")
        return [float(value.strip()) for value in raw.split(",") if value.strip()]

    def _set_output(self, text: str) -> None:
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, text)

    def _run_scan(self) -> None:
        try:
            currents = self._parse_currents()
            nplc = float(self.nplc_entry.get())
            delay = float(self.delay_entry.get())
        except ValueError as exc:
            messagebox.showerror("Invalid input", str(exc))
            return

        plan = ScanPlan(currents=currents, nplc=nplc, delay_s=delay)
        dry_run = self.dry_run_var.get()
        source_name = self.source_entry.get().strip()
        meter_name = self.meter_entry.get().strip()

        if not dry_run and (not source_name or not meter_name):
            messagebox.showerror("Missing input", "Provide both VISA resource names.")
            return

        self.run_button.config(state=tk.DISABLED)
        self._set_output("Running scan...\n")

        thread = threading.Thread(
            target=self._execute_scan,
            args=(plan, dry_run, source_name, meter_name),
            daemon=True,
        )
        thread.start()

    def _execute_scan(
        self,
        plan: ScanPlan,
        dry_run: bool,
        source_name: str,
        meter_name: str,
    ) -> None:
        try:
            if dry_run:
                results_text = "current,voltage\n" + "\n".join(
                    f"{current},0.0" for current in plan.currents
                )
            else:
                session = VisaSession(source_name=source_name, meter_name=meter_name)
                source, meter, manager = session.open()
                try:
                    results = run_scan(source, meter, plan)
                    results_text = format_results(results)
                finally:
                    source.resource.close()
                    meter.resource.close()
                    manager.close()
        except Exception as exc:  # pylint: disable=broad-except
            results_text = f"Scan failed: {exc}"

        self.after(0, self._finish_scan, results_text)

    def _finish_scan(self, results_text: str) -> None:
        self._set_output(results_text)
        self.run_button.config(state=tk.NORMAL)


def main() -> None:
    app = ScanApp()
    app.mainloop()

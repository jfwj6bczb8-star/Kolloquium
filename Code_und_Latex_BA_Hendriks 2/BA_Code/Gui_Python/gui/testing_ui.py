#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import queue
import signal
import subprocess
import sys
import threading
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk


PYTHON_BIN = os.environ.get("WFCLUST_PYTHON_BIN") or sys.executable or "python3"
SOURCE_FILE = Path(os.environ.get("WFCLUST_GUI_SOURCE_SCRIPT", __file__)).resolve()
GUI_DIR = SOURCE_FILE.parent
GUI_PYTHON_ROOT = GUI_DIR.parent
BA_CODE_ROOT = GUI_PYTHON_ROOT.parent

RUNNER = GUI_DIR / "run.py"
VISUALIZER = GUI_DIR / "visualize.py"
INPUT_CONFIG_PATH = BA_CODE_ROOT / "Input" / "solver-config.json"
OUTPUT_DIR = BA_CODE_ROOT / "Output"
JAVA_LOG_PATH = OUTPUT_DIR / "java_stdout.log"


def zahl(text: str, name: str) -> float:
    try:
        return float(text.replace(",", ".").strip())
    except ValueError as exc:
        raise ValueError(f"{name} muss eine Zahl sein.") from exc


def ganze_zahl(text: str, name: str) -> int:
    cleaned = text.strip()
    try:
        return int(cleaned)
    except ValueError as exc:
        raise ValueError(f"{name} muss eine ganze Zahl sein.") from exc


def optional_zahl(text: str, name: str) -> float | None:
    cleaned = text.replace(",", ".").strip()
    if not cleaned:
        return None
    return zahl(cleaned, name)


def anzeige_wert(value, fallback: str) -> str:
    if value is None:
        return fallback
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


class MeSolverGui(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("ME Solver GUI")
        self.geometry("980x720")
        self.minsize(860, 620)

        self.current_process: subprocess.Popen[str] | None = None
        self.messages: queue.Queue[tuple[str, str]] = queue.Queue()
        self.last_html: Path | None = None
        self.log_lines: list[str] = []
        self.live_log_path = JAVA_LOG_PATH
        self.live_log_position = 0

        start_config = self.read_start_config()
        self.time_limit = tk.StringVar(value=anzeige_wert(start_config.get("timeLimitSeconds"), "180"))
        self.max_x = tk.StringVar(value=anzeige_wert(start_config.get("maxClusterWidthX"), "250"))
        self.max_y = tk.StringVar(value=anzeige_wert(start_config.get("maxClusterWidthY"), "250"))
        self.max_z = tk.StringVar(value=anzeige_wert(start_config.get("maxClusterWidthZ"), "250"))
        self.material_weight = tk.StringVar(value=anzeige_wert(start_config.get("materialWeight"), "25"))
        self.cluster_weight = tk.StringVar(value=anzeige_wert(start_config.get("clusterWeight"), "400"))
        self.bbox_weight = tk.StringVar(value=anzeige_wert(start_config.get("betaBoundingBox"), "1"))
        self.mip_focus = tk.StringVar(value=anzeige_wert(start_config.get("mipFocus"), "1"))
        self.heuristics = tk.StringVar(value=anzeige_wert(start_config.get("heuristics"), "0.5"))
        self.no_rel_heur_time = tk.StringVar(value=anzeige_wert(start_config.get("noRelHeurTime"), "60"))
        self.status = tk.StringVar(value="Bereit.")
        self.project_path = tk.StringVar(value=str(BA_CODE_ROOT))

        self._build_ui()
        self.after(150, self._drain_messages)

    def read_start_config(self) -> dict:
        if not INPUT_CONFIG_PATH.exists():
            return {}
        try:
            return json.loads(INPUT_CONFIG_PATH.read_text(encoding="utf-8"))
        except Exception:
            return {}

    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=14)
        root.grid(row=0, column=0, sticky="nsew")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(2, weight=1)

        tabs = ttk.Notebook(root)
        tabs.grid(row=0, column=0, sticky="ew")
        lauf_tab = ttk.Frame(tabs, padding=12)
        gurobi_tab = ttk.Frame(tabs, padding=12)
        tabs.add(lauf_tab, text="Lauf")
        tabs.add(gurobi_tab, text="Gurobi")
        lauf_tab.columnconfigure(0, weight=1)
        gurobi_tab.columnconfigure(0, weight=1)

        algo = ttk.LabelFrame(lauf_tab, text="Algorithm Config", padding=12)
        algo.grid(row=0, column=0, sticky="ew")
        algo.columnconfigure(1, weight=1)
        ttk.Label(algo, text="TimeLimit [s]").grid(row=0, column=0, sticky="w", padx=(0, 10))
        ttk.Entry(algo, textvariable=self.time_limit, width=16).grid(row=0, column=1, sticky="w")

        ziel = ttk.LabelFrame(lauf_tab, text="Zielfunktion", padding=12)
        ziel.grid(row=1, column=0, sticky="ew", pady=(12, 0))
        for column in range(6):
            ziel.columnconfigure(column, weight=1)
        self._field(ziel, 0, 0, "Max Box X [mm]", self.max_x)
        self._field(ziel, 0, 2, "Max Box Y [mm]", self.max_y)
        self._field(ziel, 0, 4, "Max Box Z [mm]", self.max_z)
        self._field(ziel, 1, 0, "Materialgewicht", self.material_weight)
        self._field(ziel, 1, 2, "Clustergewicht", self.cluster_weight)
        self._field(ziel, 1, 4, "BB Gewicht", self.bbox_weight)

        setup = ttk.LabelFrame(lauf_tab, text="Run Setup", padding=12)
        setup.grid(row=2, column=0, sticky="ew", pady=(12, 0))
        setup.columnconfigure(1, weight=1)
        ttk.Label(setup, text="Projekt & Pfad").grid(row=0, column=0, sticky="w", padx=(0, 10))
        ttk.Entry(setup, textvariable=self.project_path, state="readonly").grid(row=0, column=1, sticky="ew")

        gurobi = ttk.LabelFrame(gurobi_tab, text="Gurobi Einstellungen", padding=12)
        gurobi.grid(row=0, column=0, sticky="ew")
        for column in range(6):
            gurobi.columnconfigure(column, weight=1)
        self._field(gurobi, 0, 0, "MIPFocus", self.mip_focus)
        self._field(gurobi, 0, 2, "Heuristics", self.heuristics)
        self._field(gurobi, 0, 4, "NoRelHeurTime [s]", self.no_rel_heur_time)

        buttons = ttk.LabelFrame(root, text="Ausfuehrung", padding=12)
        buttons.grid(row=1, column=0, sticky="ew", pady=(12, 0))
        for column in range(3):
            buttons.columnconfigure(column, weight=1)
        ttk.Button(buttons, text="Solve", command=self.solve).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ttk.Button(buttons, text="Visualize", command=self.visualize).grid(row=0, column=1, sticky="ew", padx=8)
        ttk.Button(buttons, text="Stop Current Run", command=self.stop_current_run).grid(
            row=0, column=2, sticky="ew", padx=(8, 0)
        )
        ttk.Label(buttons, textvariable=self.status).grid(row=1, column=0, columnspan=3, sticky="w", pady=(10, 0))

        terminal_frame = ttk.LabelFrame(root, text="Terminal", padding=12)
        terminal_frame.grid(row=2, column=0, sticky="nsew", pady=(12, 0))
        terminal_frame.columnconfigure(0, weight=1)
        terminal_frame.rowconfigure(0, weight=1)
        self.terminal = tk.Text(
            terminal_frame,
            height=16,
            wrap="word",
            bg="#111111",
            fg="#e8e8e8",
            insertbackground="#e8e8e8",
            font=("Menlo", 11),
        )
        self.terminal.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(terminal_frame, command=self.terminal.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.terminal.configure(yscrollcommand=scrollbar.set)
        self._set_terminal_text("Terminal bereit.")

    def _field(self, parent: ttk.Frame, row: int, column: int, label: str, variable: tk.StringVar) -> None:
        ttk.Label(parent, text=label).grid(row=row, column=column, sticky="w", padx=(0, 8), pady=5)
        ttk.Entry(parent, textvariable=variable, width=14).grid(row=row, column=column + 1, sticky="ew", pady=5)

    def _set_terminal_text(self, text: str) -> None:
        self.terminal.configure(state="normal")
        self.terminal.delete("1.0", "end")
        self.terminal.insert("1.0", text)
        self.terminal.configure(state="disabled")

    def _append_terminal_line(self, text: str) -> None:
        self.log_lines.append(text)
        self.log_lines = self.log_lines[-250:]
        self.terminal.configure(state="normal")
        self.terminal.delete("1.0", "end")
        self.terminal.insert("1.0", "\n".join(self.log_lines))
        self.terminal.see("end")
        self.terminal.configure(state="disabled")

    def solver_config(self, time_limit: float) -> dict:
        config = {}
        if INPUT_CONFIG_PATH.exists():
            config = json.loads(INPUT_CONFIG_PATH.read_text(encoding="utf-8"))
        mip_focus = ganze_zahl(self.mip_focus.get(), "MIPFocus")
        heuristics = zahl(self.heuristics.get(), "Heuristics")
        if heuristics < 0.0 or heuristics > 1.0:
            raise ValueError("Heuristics muss zwischen 0 und 1 liegen.")
        no_rel_heur_time = optional_zahl(self.no_rel_heur_time.get(), "NoRelHeurTime")
        config.update({
            "minWfsPerCluster": 2,
            "materialWeight": zahl(self.material_weight.get(), "Materialgewicht"),
            "clusterWeight": zahl(self.cluster_weight.get(), "Clustergewicht"),
            "betaBoundingBox": zahl(self.bbox_weight.get(), "BB Gewicht"),
            "maxClusterWidthX": optional_zahl(self.max_x.get(), "Max Box X"),
            "maxClusterWidthY": optional_zahl(self.max_y.get(), "Max Box Y"),
            "maxClusterWidthZ": optional_zahl(self.max_z.get(), "Max Box Z"),
            "enableSymmetryBreaking": True,
            "enableSizeOrdering": False,
            "enableRepresentativeOrdering": False,
            "addMaterialDerivedCannotLinkConstraints": False,
            "enableMaterialCoverCuts": True,
            "enableGlobalMaterialLowerBound": True,
            "enableUsageLinkingCuts": True,
            "branchPriorityMaterialsAndClusters": True,
            "nutzeGemeinsameVerschiebegruppen": True,
            "timeLimitSeconds": time_limit,
            "mipFocus": mip_focus,
            "heuristics": heuristics,
            "noRelHeurTime": no_rel_heur_time,
            "exportModelLp": False,
        })
        return config

    def solve(self) -> None:
        if self.current_process is not None:
            messagebox.showinfo("ME Solver GUI", "Es laeuft bereits ein Solve.")
            return
        try:
            time_limit = zahl(self.time_limit.get(), "TimeLimit")
            config = self.solver_config(time_limit)
        except ValueError as exc:
            messagebox.showerror("Eingabefehler", str(exc))
            return

        INPUT_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        INPUT_CONFIG_PATH.write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")
        self.log_lines = ["Solve laeuft...", "Java/Gurobi wird gestartet. Die Ausgabe erscheint gleich hier."]
        self.live_log_position = 0
        self._set_terminal_text("\n".join(self.log_lines))
        self.status.set("Solve laeuft...")
        thread = threading.Thread(target=self._run_solve_thread, daemon=True)
        thread.start()

    def _run_solve_thread(self) -> None:
        command = [PYTHON_BIN, "-u", str(RUNNER)]
        env = os.environ.copy()
        env["PYTHONUNBUFFERED"] = "1"
        env["WFCLUST_ME_GUROBI_JAR"] = str(BA_CODE_ROOT / "lib" / "gurobi.jar")
        env["WFCLUST_ME_EXTRA_CLASSPATH"] = str(BA_CODE_ROOT / "lib" / "gson.jar")
        java_home = Path("/opt/homebrew/opt/openjdk/libexec/openjdk.jdk/Contents/Home")
        java_bin = Path("/opt/homebrew/opt/openjdk/bin")
        if java_home.exists() and java_bin.exists():
            env["JAVA_HOME"] = str(java_home)
            env["PATH"] = f"{java_bin}:{env.get('PATH', '')}"
        try:
            self.current_process = subprocess.Popen(
                command,
                cwd=str(BA_CODE_ROOT),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                env=env,
                start_new_session=True,
                bufsize=1,
            )
            assert self.current_process.stdout is not None
            for line in self.current_process.stdout:
                print(line, end="", flush=True)
                self.messages.put(("log", line.rstrip()))
            return_code = self.current_process.wait()
            if return_code == 0:
                self.messages.put(("done", "Solve fertig."))
            else:
                self.messages.put(("error", f"Solve mit Fehlercode {return_code} beendet."))
        except Exception as exc:
            self.messages.put(("error", str(exc)))
        finally:
            self.current_process = None

    def _drain_messages(self) -> None:
        while True:
            try:
                kind, text = self.messages.get_nowait()
            except queue.Empty:
                break
            if kind == "log":
                if text:
                    self.status.set(text[:160])
                    self._append_terminal_line(text)
            elif kind == "done":
                self.status.set(text)
                self._append_terminal_line(text)
                self._refresh_latest_html()
            elif kind == "error":
                self.status.set(text)
                self._append_terminal_line(text)
                self._refresh_latest_html()
        self.after(150, self._drain_messages)

    def _poll_live_log(self) -> None:
        if self.live_log_path.exists():
            size = self.live_log_path.stat().st_size
            if size < self.live_log_position:
                self.live_log_position = 0
            with self.live_log_path.open("r", encoding="utf-8", errors="replace") as log_file:
                log_file.seek(self.live_log_position)
                chunk = log_file.read()
                self.live_log_position = log_file.tell()
            for line in chunk.splitlines():
                if line.strip():
                    print(line, flush=True)
                    self.status.set(line[:160])
                    self._append_terminal_line(line)
        if self.current_process is not None:
            self.after(1000, self._poll_live_log)

    def _refresh_latest_html(self) -> None:
        html_candidates = sorted(OUTPUT_DIR.rglob("cluster_3d.html"), key=lambda path: path.stat().st_mtime)
        self.last_html = html_candidates[-1] if html_candidates else None

    def visualize(self) -> None:
        self.status.set("Visualisierung wird erstellt...")
        self._append_terminal_line("Visualisierung wird erstellt...")
        command = [PYTHON_BIN, "-u", str(VISUALIZER)]
        env = os.environ.copy()
        env["PYTHONUNBUFFERED"] = "1"
        result = subprocess.run(
            command,
            cwd=str(BA_CODE_ROOT),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            env=env,
            check=False,
        )
        html_path = None
        for line in result.stdout.splitlines():
            self._append_terminal_line(line)
            if line.startswith("HTML:"):
                html_path = Path(line.split("HTML:", 1)[1].strip())
        if result.returncode != 0:
            self.status.set("Visualisierung fehlgeschlagen.")
            messagebox.showerror("Visualisierung", result.stdout.strip() or "Visualisierung fehlgeschlagen.")
            return
        if html_path is not None and html_path.exists():
            self.last_html = html_path
        else:
            self._refresh_latest_html()
        if self.last_html is None:
            messagebox.showinfo("ME Solver GUI", "Keine 3D-HTML erzeugt. Bitte zuerst Solve ausfuehren.")
            return
        self.status.set("Visualisierung geoeffnet.")
        subprocess.run(["open", str(self.last_html)], check=False)

    def stop_current_run(self) -> None:
        if self.current_process is None:
            self.status.set("Kein aktiver Run.")
            return
        try:
            os.killpg(os.getpgid(self.current_process.pid), signal.SIGTERM)
        except Exception:
            self.current_process.terminate()
        self.status.set("Stop-Signal gesendet.")
        self._append_terminal_line("Stop-Signal gesendet.")


if __name__ == "__main__":
    app = MeSolverGui()
    app.mainloop()

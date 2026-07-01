#!/usr/bin/env python3
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
JAVA_DIR = ROOT / "Java"
INPUT_DIR = ROOT / "Input"
OUTPUT_DIR = ROOT / "Output"
LIB_DIR = ROOT / "lib"

INSTANCE = INPUT_DIR / "data.json"
SOLVER_CONFIG = INPUT_DIR / "solver-config.json"
SOLUTION = OUTPUT_DIR / "solution.json"
JAVA_LOG = OUTPUT_DIR / "java_stdout.log"
GUROBI_LOG = OUTPUT_DIR / "optimization.log"


def main() -> int:
    pruefe_eingaben()
    bereite_output_ordner_vor()

    with tempfile.TemporaryDirectory(prefix="ba_code_java_") as build_tmp:
        classes_dir = Path(build_tmp) / "classes"
        classes_dir.mkdir(parents=True, exist_ok=True)
        classpath = baue_classpath(classes_dir)
        kompiliere_java(classes_dir)
        return fuehre_java_aus(classpath)


def pruefe_eingaben() -> None:
    fehlend = [
        pfad for pfad in [INSTANCE, SOLVER_CONFIG, LIB_DIR / "gurobi.jar", LIB_DIR / "gson.jar"]
        if not pfad.exists()
    ]
    if fehlend:
        print("Fehlende Dateien:")
        for pfad in fehlend:
            print(f"  {pfad}")
        print("\nErwartet werden mindestens:")
        print("  Input/data.json")
        print("  Input/solver-config.json")
        raise SystemExit(1)


def bereite_output_ordner_vor() -> None:
    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def baue_classpath(classes_dir: Path) -> str:
    teile = [
        str(classes_dir),
        str(LIB_DIR / "gurobi.jar"),
        str(LIB_DIR / "gson.jar"),
    ]
    return os.pathsep.join(teile)


def kompiliere_java(classes_dir: Path) -> None:
    java_dateien = sorted(str(pfad) for pfad in JAVA_DIR.glob("*.java"))
    befehl = [
        "javac",
        "-encoding",
        "UTF-8",
        "-cp",
        baue_classpath(classes_dir),
        "-d",
        str(classes_dir),
        *java_dateien,
    ]
    subprocess.run(befehl, check=True, cwd=str(ROOT), env=java_env())


def fuehre_java_aus(classpath: str) -> int:
    befehl = [
        "java",
        "-cp",
        classpath,
        "Standalone.Best.ME.Main",
        str(INSTANCE),
        str(SOLVER_CONFIG),
        "--output-json",
        str(SOLUTION),
    ]

    with JAVA_LOG.open("w", encoding="utf-8", buffering=1) as log:
        process = subprocess.Popen(
            befehl,
            cwd=str(ROOT),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            env=java_env(),
            bufsize=1,
        )
        assert process.stdout is not None
        for zeile in process.stdout:
            print(zeile, end="", flush=True)
            log.write(zeile)
            log.flush()
        return_code = process.wait()

    print(f"\nJava-Log: {JAVA_LOG}")
    print(f"Solution: {SOLUTION}")
    if GUROBI_LOG.exists():
        print(f"Gurobi-Log: {GUROBI_LOG}")
    return return_code


def java_env() -> dict[str, str]:
    env = os.environ.copy()
    java_home = Path("/opt/homebrew/opt/openjdk/libexec/openjdk.jdk/Contents/Home")
    java_bin = Path("/opt/homebrew/opt/openjdk/bin")
    if java_home.exists() and java_bin.exists():
        env["JAVA_HOME"] = str(java_home)
        env["PATH"] = f"{java_bin}{os.pathsep}{env.get('PATH', '')}"
    return env


if __name__ == "__main__":
    sys.exit(main())

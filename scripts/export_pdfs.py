#!/usr/bin/env python3
from __future__ import annotations

import argparse
import dataclasses
import html.parser
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

from PIL import Image


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DESKTOP = Path.home() / "Desktop"
PORT = 5174
BASE_URL = f"http://127.0.0.1:{PORT}"
CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]


@dataclasses.dataclass
class SectionNode:
    attrs: dict[str, str]
    children: list["SectionNode"]

    @property
    def classes(self) -> set[str]:
        return set(self.attrs.get("class", "").split())

    @property
    def is_backup(self) -> bool:
        return "ba-backup" in self.classes


class SectionParser(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.roots: list[SectionNode] = []
        self.stack: list[SectionNode] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "section":
            return

        node = SectionNode(
            attrs={key: value or "" for key, value in attrs},
            children=[],
        )

        if self.stack:
            self.stack[-1].children.append(node)
        else:
            self.roots.append(node)

        self.stack.append(node)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "section" and self.stack:
            self.stack.pop()


def parse_sections(path: Path) -> list[SectionNode]:
    parser = SectionParser()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser.roots


def slide_routes(include_backups: bool) -> list[str]:
    routes = ["#/0"]
    h = 1

    for node in parse_sections(PROJECT_ROOT / "slides" / "ba-deck.html"):
        if node.children:
            visible_children = [
                child for child in node.children if include_backups or not child.is_backup
            ]
            if not visible_children:
                if include_backups:
                    h += 1
                continue
            for v, _child in enumerate(visible_children):
                routes.append(f"#/{h}/{v}")
            h += 1
            continue

        if include_backups or not node.is_backup:
            routes.append(f"#/{h}")
            h += 1
        elif include_backups:
            h += 1

    return routes


def is_port_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.25)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def wait_for_server(timeout_seconds: int = 30) -> None:
    deadline = time.time() + timeout_seconds
    last_error: Exception | None = None

    while time.time() < deadline:
        try:
            with urlopen(BASE_URL, timeout=1) as response:
                if response.status < 500:
                    return
        except Exception as exc:  # noqa: BLE001 - short-lived local readiness probe
            last_error = exc
        time.sleep(0.4)

    raise RuntimeError(f"Vite server not reachable at {BASE_URL}: {last_error}")


def start_vite_if_needed() -> subprocess.Popen[str] | None:
    if is_port_open(PORT):
        wait_for_server()
        return None

    process = subprocess.Popen(
        ["npm", "run", "dev", "--", "--port", str(PORT)],
        cwd=PROJECT_ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )

    try:
        wait_for_server()
    except Exception:
        output = ""
        if process.stdout:
            try:
                output = process.stdout.read()
            except Exception:  # noqa: BLE001
                output = ""
        process.terminate()
        raise RuntimeError(f"Could not start Vite.\n{output}")

    return process


def find_chrome() -> str:
    for path in CHROME_CANDIDATES:
        if Path(path).exists():
            return path

    for command in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        found = shutil.which(command)
        if found:
            return found

    raise RuntimeError("Chrome/Chromium wurde nicht gefunden.")


def run_chrome_screenshot(chrome: str, url: str, output: Path) -> None:
    command = [
        chrome,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--run-all-compositor-stages-before-draw",
        "--window-size=1280,720",
        "--force-device-scale-factor=2",
        f"--screenshot={output}",
        url,
    ]

    result = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )

    if result.returncode != 0 or not output.exists():
        raise RuntimeError(f"Chrome screenshot failed for {url}\n{result.stdout}")


def images_to_pdf(images: list[Path], output_pdf: Path) -> None:
    pil_images: list[Image.Image] = []

    try:
        for image_path in images:
            image = Image.open(image_path).convert("RGB")
            pil_images.append(image)

        first, rest = pil_images[0], pil_images[1:]
        first.save(
            output_pdf,
            "PDF",
            save_all=True,
            append_images=rest,
            resolution=192.0,
        )
    finally:
        for image in pil_images:
            image.close()


def export_deck(chrome: str, name: str, include_backups: bool) -> Path:
    routes = slide_routes(include_backups=include_backups)
    query = "screenshot-export"

    if not include_backups:
        query += "&main-pdf"

    export_dir = PROJECT_ROOT / "tmp" / "pdf-export" / name
    if export_dir.exists():
        shutil.rmtree(export_dir)
    export_dir.mkdir(parents=True, exist_ok=True)

    screenshots: list[Path] = []
    for index, route in enumerate(routes, start=1):
        screenshot = export_dir / f"slide-{index:03d}.png"
        url = f"{BASE_URL}/?{query}{route}"
        print(f"  {name}: Folie {index}/{len(routes)}")
        run_chrome_screenshot(chrome, url, screenshot)
        screenshots.append(screenshot)

    suffix = "_inkl_Backup" if include_backups else ""
    output_pdf = DESKTOP / f"Kolloquium_Jan_Michael_Hendriks{suffix}.pdf"
    images_to_pdf(screenshots, output_pdf)
    return output_pdf


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--keep-server",
        action="store_true",
        help="Vite nach dem Export weiterlaufen lassen.",
    )
    args = parser.parse_args()

    print("Starte PDF-Export fuer das Kolloquium...")
    vite_process = start_vite_if_needed()
    chrome = find_chrome()

    try:
        main_pdf = export_deck(chrome, "Hauptpraesentation", include_backups=False)
        full_pdf = export_deck(chrome, "Inklusive_Backup", include_backups=True)
    finally:
        if vite_process is not None and not args.keep_server:
            vite_process.terminate()
            try:
                vite_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                vite_process.kill()

    print("")
    print("Fertig. Gespeichert auf dem Desktop:")
    print(f"- {main_pdf}")
    print(f"- {full_pdf}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001 - user-facing command wrapper
        print("")
        print(f"FEHLER: {exc}")
        raise SystemExit(1)

#!/usr/bin/env python3
"""Render captured demo logs into terminal-style screenshots for the report.

Reads plain-text logs produced by code/run_demo.sh and writes styled PNG
images into evidence/screenshots/.
"""

import os
import re
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
LOG_DIR = os.path.join(BASE, "evidence", "logs")
SHOT_DIR = os.path.join(BASE, "evidence", "screenshots")
os.makedirs(SHOT_DIR, exist_ok=True)

FONT_PATH = r"C:\Windows\Fonts\consola.ttf"
FONT_BOLD_PATH = r"C:\Windows\Fonts\consolab.ttf"
FONT_SIZE = 14
LINE_HEIGHT = 20
MARGIN = 18
TITLE_BAR = 34
CHARS_PER_LINE = 96

COLORS = {
    "bg": "#101316",
    "title_bar": "#1f2933",
    "fg": "#d7dce2",
    "cmd": "#569cd6",
    "prompt": "#4ec9b0",
    "ok": "#6aeb92",
    "heading": "#dcdcaa",
    "dim": "#8a919c",
}

SHOTS = [
    {
        "log": "01_versions.log",
        "out": "01_versions.png",
        "title": "Environment - installed tool versions",
        "command": "john  |  hashcat --version  |  hydra -h  |  hashid --version  |  crunch -v",
    },
    {
        "log": "02_hashid.log",
        "out": "02_hashid.png",
        "title": "hashID - hash algorithm identification",
        "command": "hashid -m <sample-hash>",
    },
    {
        "log": "03_crunch.log",
        "out": "03_crunch.png",
        "title": "Crunch - candidate password generation",
        "command": "crunch 7 7 -t pass%%% -o data/crunch_list.txt",
    },
    {
        "log": "04_john.log",
        "out": "04_john.png",
        "title": "John the Ripper - dictionary attack on shadow file",
        "command": "john --wordlist=data/dictionary.txt data/shadow.txt && john --show data/shadow.txt",
    },
    {
        "log": "05_hashcat_md5.log",
        "out": "05_hashcat_md5.png",
        "title": "Hashcat - dictionary attack against MD5 hashes (mode 0)",
        "command": "hashcat -m 0 -a 0 hashes_md5.txt dictionary.txt",
    },
    {
        "log": "05b_hashcat_sha1.log",
        "out": "05b_hashcat_sha1.png",
        "title": "Hashcat - dictionary attack against SHA-1 hashes (mode 100)",
        "command": "hashcat -m 100 -a 0 hashes_sha1.txt dictionary.txt",
    },
    {
        "log": "05c_hashcat_sha256.log",
        "out": "05c_hashcat_sha256.png",
        "title": "Hashcat - dictionary attack against SHA-256 hashes (mode 1400)",
        "command": "hashcat -m 1400 -a 0 hashes_sha256.txt dictionary.txt",
    },
    {
        "log": "06_hashcat_mask.log",
        "out": "06_hashcat_mask.png",
        "title": "Hashcat - mask attack against NTLM hashes (mode 1000)",
        "command": "hashcat -m 1000 -a 3 hashes_ntlm.txt '?d?d?d?d'",
    },
    {
        "log": "08_hydra.log",
        "out": "08_hydra.png",
        "title": "THC-Hydra - online dictionary attack against local HTTP target",
        "command": "hydra -L data/users.txt -P data/dictionary.txt -f 127.0.0.1 -s 8080 http-get /",
    },
]

CRACKED_RE = re.compile(r"^[0-9a-fA-F]{16,}:|^[a-z]+:|login:|password:|cracked|valid pair|valid password", re.I)


def classify(line: str) -> str:
    stripped = line.strip()
    if stripped.startswith("###") or stripped.startswith("[*]"):
        return "heading"
    if CRACKED_RE.search(stripped):
        return "ok"
    if stripped.startswith("Crunch will") or stripped.startswith("Use the") or stripped.startswith("Press"):
        return "dim"
    return "fg"


def wrap(line: str) -> list[str]:
    if len(line) <= CHARS_PER_LINE:
        return [line]
    chunks = []
    while line:
        chunks.append(line[:CHARS_PER_LINE])
        line = line[CHARS_PER_LINE:]
    return chunks


def render(shot: dict) -> None:
    log_path = os.path.join(LOG_DIR, shot["log"])
    with open(log_path, "r", encoding="utf-8") as handle:
        raw_lines = handle.read().splitlines()

    display_lines: list[tuple[str, str]] = []
    display_lines.append(("cmd", "$ " + shot["command"]))
    for raw in raw_lines:
        for chunk in wrap(raw):
            display_lines.append((classify(raw), chunk if chunk else " "))

    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    font_bold = ImageFont.truetype(FONT_BOLD_PATH, FONT_SIZE)
    char_w = font.getlength("0")
    img_w = int(MARGIN * 2 + CHARS_PER_LINE * char_w)
    img_h = TITLE_BAR + MARGIN + len(display_lines) * LINE_HEIGHT + MARGIN

    image = Image.new("RGB", (img_w, img_h), COLORS["bg"])
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, 0, img_w, TITLE_BAR], fill=COLORS["title_bar"])
    draw.text((MARGIN, 9), shot["title"], font=font_bold, fill="#f0f4f8")

    y = TITLE_BAR + MARGIN
    for kind, text in display_lines:
        if kind == "cmd":
            draw.text((MARGIN, y), "$ ", font=font_bold, fill=COLORS["prompt"])
            draw.text((MARGIN + font_bold.getlength("$ "), y), text[2:], font=font, fill=COLORS["cmd"])
        else:
            draw.text((MARGIN, y), text, font=font, fill=COLORS[kind])
        y += LINE_HEIGHT

    out_path = os.path.join(SHOT_DIR, shot["out"])
    image.save(out_path)
    print(f"[rendered] {out_path}")


def main() -> None:
    for shot in SHOTS:
        render(shot)


if __name__ == "__main__":
    main()

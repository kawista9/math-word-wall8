#!/usr/bin/env python3
"""Replace ScreenPal links across a built Word Wall asset directory."""
import argparse
import json
import re
from pathlib import Path

VIDEO_LINK = re.compile(
    r'https?://(?:(?:go\.)?screenpal\.com/(?:watch|player)/|'
    r'(?:www\.)?screencast-o-matic\.com/(?:watch|player)/|'
    r'(?:www\.)?somup\.com/)(?P<id>[A-Za-z0-9]+)'
    r'''(?:\?[^\s"'<>\\`)]*)?(?:#[^\s"'<>\\`)]*)?''',
    re.IGNORECASE,
)

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("assets", type=Path, help="Built site directory to check")
parser.add_argument("--write", action="store_true", help="Apply the verified replacements")
args = parser.parse_args()
if not args.assets.is_dir():
    parser.error("The asset directory does not exist")

ids = json.loads(Path(__file__).with_name("video-map.json").read_text())
pending = {}
missing = set()
files_used = set()
replacements = 0

def replace(match):
    global replacements
    original_id = match["id"]
    if original_id not in ids:
        missing.add(match[0])
        return match[0]
    file_id = ids[original_id]
    files_used.add(file_id)
    replacements += 1
    return f"./lesson-videos/{file_id}"

for path in sorted(args.assets.rglob("*")):
    if path.suffix.lower() not in {".js", ".mjs", ".html", ".json", ".css"}:
        continue
    if set(path.relative_to(args.assets).parts) & {"node_modules", ".git"}:
        continue
    original = path.read_bytes()
    updated = VIDEO_LINK.sub(replace, original.decode("utf-8")).encode("utf-8")
    if updated != original:
        pending[path] = updated

if missing:
    parser.exit(1, "Missing MP4 mappings:\n" + "\n".join(sorted(missing)) + "\n")
if args.write:
    for path, updated in pending.items():
        path.write_bytes(updated)
print(f"{replacements} video references, {len(files_used)} MP4s, {len(pending)} asset files")

"""Build reproducible HACS and manual-install ZIPs from integration files only."""

import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "mypolaris"
SOURCE = ROOT / "custom_components" / DOMAIN
VERSION = json.loads((SOURCE / "manifest.json").read_text())["version"]
OUTPUT = ROOT / "dist"
OUTPUT.mkdir(exist_ok=True)
files = sorted(
    path for path in SOURCE.rglob("*")
    if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"
)
for filename, base in [(f"{DOMAIN}.zip", SOURCE), (f"{DOMAIN}-{VERSION}.zip", ROOT)]:
    hashes = {}
    with ZipFile(OUTPUT / filename, "w", ZIP_DEFLATED) as archive:
        for path in files:
            name = path.relative_to(base).as_posix()
            content = path.read_bytes()
            info = ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content)
            hashes[name] = hashlib.sha256(content).hexdigest()
    (OUTPUT / filename.replace(".zip", ".sha256.json")).write_text(
        json.dumps(hashes, indent=2) + "\n"
    )
    print(f"Built {filename} with {len(files)} integration files")

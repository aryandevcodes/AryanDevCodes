#!/usr/bin/env python3
"""Checks SVG XML, GIF and PNG validity, README references and sizes."""
import re, sys, xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
root = Path(__file__).resolve().parent.parent
bad = []
for p in root.rglob("*.svg"):
    try: ET.parse(p)
    except ET.ParseError as e: bad.append(f"{p}: {e}")
    if re.search(r"<(script|style|foreignObject|animate|filter)", p.read_text()): bad.append(f"{p}: unsupported element")
for p in root.rglob("*.gif"):
    g = Image.open(p)
    for i in range(g.n_frames): g.seek(i); g.load()
    print(f"gif {p.relative_to(root)}: {g.size} {g.n_frames} frames, loop={g.info.get('loop')}, {p.stat().st_size//1024} KB")
for p in root.rglob("*.png"): Image.open(p).verify()
refs = re.findall(r'(?:src|srcset)="(\./[^"]+)"', (root / "README.md").read_text())
bad += [f"missing: {r}" for r in refs if not (root / r).is_file()]
size = sum((root / r).stat().st_size for r in set(refs) if r.endswith(".gif"))
print(f"{len(refs)} references; animated payload {size//1024} KB; "
      f"all assets {sum(p.stat().st_size for p in (root/'assets').rglob('*') if p.is_file())//1024} KB")
print("\n".join(bad) or "OK: no problems found")
sys.exit(bool(bad))

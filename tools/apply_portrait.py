#!/usr/bin/env python3
"""Put your portrait into every scene.  python3 tools/apply_portrait.py my-pixel-portrait.png

Best input: art you have ALREADY turned into pixel art (8:9 ratio, e.g. 64x72 or 640x720).
A raw photo only gets cropped, downsampled and limited to 24 colours; that is not hand-drawn art.
"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageOps

if len(sys.argv) != 2:
    sys.exit(__doc__)
root = Path(__file__).resolve().parent.parent
img = ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB")
img = ImageOps.fit(img, (64, 72), Image.LANCZOS, centering=(0.5, 0.35))
img.quantize(24, dither=Image.Dither.NONE).convert("RGB").save(root / "assets/character/portrait.png")
subprocess.run([sys.executable, str(root / "tools/build.py")], check=True)

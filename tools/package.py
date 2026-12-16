"""Package the tracked kit and standalone downloads from a clean release tree."""
from pathlib import Path
import hashlib
import shutil
import subprocess
import sys
import zipfile

root = Path(__file__).resolve().parents[1]
out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else root / "release"
out.mkdir(exist_ok=True, parents=True)
subprocess.run([sys.executable, root / "tools/verify.py"], check=True)
files = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
assets = []
for title, fmt in (("Complete", None), ("3MF", "3mf"), ("STL", "stl")):
    target = out / f"Redox-1u-2.2.0-{title}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(filter(None, files)):
            path = root / name
            if name.startswith(("LICENSE", "ATTRIBUTION")) or (not fmt and not name.startswith(".")):
                z.write(path, name)
            if name.startswith("hardware/3mf/") and fmt != "stl" or (fmt == "stl" and name.startswith("hardware/stl/")):
                group = "03_Samples" if path.stem.startswith("Test") else ("01_Left" if path.stem.endswith("L") else "02_Right")
                z.write(path, f"{path.suffix[1:].upper()}/{group}/{path.name}")
    assets.append(target)
for path in [*root.glob("docs/*/*.pdf"), *root.glob("firmware/dist/*.uf2")]:
    assets.append(Path(shutil.copy2(path, out)))
assets.extend(out.glob("*-Firmware-Source.zip"))
with (out / "SHA256SUMS").open("w") as sums:
    for asset in sorted(assets):
        digest = hashlib.sha256(asset.read_bytes()).hexdigest()
        print(digest, asset.name, sep="  ", file=sums)

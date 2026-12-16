"""Verify the checked-in assets using Python 3 and qpdf."""
from pathlib import Path
import re
import struct
import subprocess
import xml.etree.ElementTree as ET
import zipfile

root = Path(__file__).resolve().parents[1]
if not __debug__:
    raise SystemExit("Run without -O")

parts = set("BaseL BaseR PlateL PlateR CarrierL CarrierR TestCarrier TestM3 "
            "TestPlate TestTRRS TestTRRSTop TestUSB TestUSBTop".split())
for fmt in ("3mf", "stl"):
    folder = root / "hardware" / fmt
    assert {p.stem for p in folder.glob("*." + fmt)} == parts, fmt
for name in parts:
    stl = root / "hardware/stl" / (name + ".stl")
    count = struct.unpack_from("<I", stl.read_bytes(), 80)[0]
    assert count > 0 and stl.stat().st_size == 84 + 50 * count, name
    with zipfile.ZipFile(root / "hardware/3mf" / (name + ".3mf")) as archive:
        assert archive.testzip() is None, name
        model = ET.fromstring(archive.read("3D/3dmodel.model"))
        assert model.get("unit", "millimeter") == "millimeter", name
        assert model.find(".//{*}triangle") is not None, name

for lang in ("en", "ru"):
    for title, pages in (("Manual", 22), ("Cable-Management", 9)):
        pdf = root / "docs" / lang / f"Redox-1u-22-{title}-{lang.upper()}.pdf"
        subprocess.run(["qpdf", "--check", pdf], check=True, stdout=subprocess.DEVNULL)
        assert int(subprocess.check_output(["qpdf", "--show-npages", pdf])) == pages, pdf
for doc in root.rglob("*.md"):
    for link in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
        if "://" not in link:
            assert (doc.parent / link.split("#")[0]).exists(), (doc, link)
subprocess.run(["sha256sum", "-c", "SHA256SUMS"], cwd=root / "firmware/dist", check=True)
print("13 pairs, 4 PDFs, local Markdown paths and firmware digest OK")

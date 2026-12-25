"""Extract only pinned board files. Never run code from the reference image."""
import hashlib
import json
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

LOCK = json.loads((Path(__file__).resolve().parents[1] / "config/x50/lock.json").read_text())
DEVICE = "tplink_deco-x50-v1"


def checked(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("X50 input digest mismatch")
    return data


def extract(image, destination=None):
    if destination:
        checked(image.read_bytes(), LOCK["sysupgrade_sha256"])
    with tempfile.TemporaryDirectory() as tmp, tarfile.open(image, "r:") as archive:
        for name in ("kernel", "root"):
            member = archive.getmember(f"sysupgrade-{DEVICE}/{name}")
            if not member.isfile() or not 0 < member.size <= 42 * 1024**2:
                raise ValueError(f"invalid {name}")
        root = Path(tmp) / "root.squashfs"
        root.write_bytes(archive.extractfile(member).read())
        for chip, digest in LOCK["boards"].items():
            path = f"lib/firmware/ath11k/{chip}/hw1.0/board-2.bin"
            data = subprocess.check_output(["unsquashfs", "-cat", str(root), path])
            checked(data, digest)
            if destination:
                destination.mkdir(parents=True, exist_ok=True)
                (destination / f"board-{DEVICE}.{chip.lower()}").write_bytes(data)
            print(f"{chip} verified {digest}")


if __name__ == "__main__":
    extract(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) == 3 else None)

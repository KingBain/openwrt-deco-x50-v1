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


def check_feeds(contents, release):
    base = f"https://downloads.openwrt.org/releases/{release}/"
    urls = [line.strip() for line in contents.splitlines()
            if line.strip() and not line.lstrip().startswith("#")]
    if not urls or any(not url.startswith(base) for url in urls):
        raise ValueError(f"expected only release APK repositories under {base}")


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
        if destination is None:
            stable = Path(__file__).resolve().parents[1] / "upstream.json"
            feeds = subprocess.check_output(["unsquashfs", "-cat", str(root),
                                             "etc/apk/repositories.d/distfeeds.list"], text=True)
            check_feeds(feeds, json.loads(stable.read_text())["release"][1:])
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

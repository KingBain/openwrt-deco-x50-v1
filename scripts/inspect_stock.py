"""Offline evidence for the pinned Canadian X50 archives. Never run vendor code."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import zipfile

MANIFEST = Path(__file__).resolve().parents[1] / "docs/stock-sources.json"


def verify(stream, entry):
    digest = hashlib.sha256()
    size = 0
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(chunk)
        size += len(chunk)
    if size != entry["bytes"] or digest.hexdigest() != entry["sha256"]:
        raise ValueError("archive size or SHA-256 mismatch")


def read_image(stream, entry):
    with zipfile.ZipFile(stream) as archive:
        member = archive.getinfo(entry["member"])
        if member.file_size != entry["image_bytes"]:
            raise ValueError("unexpected member size")
        data = archive.read(member)
    if hashlib.sha256(data).hexdigest() != entry["image_sha256"]:
        raise ValueError("firmware SHA-256 mismatch")
    return data


def inspect(data):
    markers = {"UBI": b"UBI#", "SquashFS": b"hsqs", "FDT": bytes.fromhex("d00dfeed"),
               "support-list": b"support-list", "partition-table": b"partition-table"}
    result = {"cloud_header": data[20:34] == b"fw-type:Cloud\n",
              "first_marker_offsets": {k: data.find(v) for k, v in markers.items()},
              "x50_ca_entry": b"product_name:X50,product_ver:1.0.0,special_id:43410000" in data}
    return result


def recovery_layout(data):
    # Specific to the hash-pinned recovery archive. All positions are file-relative.
    start, stride = 0x1814, 0x20000
    counts = {}
    for index in range(246):
        pos = start + index * stride
        vid, payload = struct.unpack_from(">II", data, pos + 16)
        if (data[pos:pos+4] != b"UBI#" or (vid, payload) != (2048, 4096)
                or data[pos+vid:pos+vid+4] != b"UBI!"):
            raise ValueError("unexpected UBI block")
        volume, logical = struct.unpack_from(">II", data, pos + vid + 8)
        if logical != counts.get(volume, 0):
            raise ValueError("unexpected logical block order")
        counts[volume] = logical + 1
    volumes = []
    for number in (0, 1):
        record = start + 4096 + number * 172
        name = data[record+16:record+144].split(b"\0", 1)[0].decode("ascii")
        reserved = struct.unpack_from(">I", data, record)[0]
        volumes.append(dict(name=name, reserved=reserved, present=counts[number]))
    return volumes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=["stock", "recovery", "gpl"])
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path, help="new local .bin file for a verified ZIP")
    args = parser.parse_args()
    if args.kind == "gpl" and args.output:
        parser.error("GPL archive supports verification only")
    entry = json.loads(MANIFEST.read_text())[args.kind]
    with args.archive.open("rb") as stream:
        verify(stream, entry)
        report = {"kind": args.kind, "verified_sha256": entry["sha256"]}
        if args.kind != "gpl":
            data = read_image(stream, entry)
            report.update(inspect(data))
            if args.kind == "recovery":
                report["volumes"] = recovery_layout(data)
            if args.output:
                with args.output.open("xb") as destination:
                    destination.write(data)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        raise SystemExit(str(error)) from error

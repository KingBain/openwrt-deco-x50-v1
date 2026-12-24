"""Check the OpenWrt release and feed lock without executing upstream code."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REMOTE = "https://github.com/openwrt/openwrt.git"


def git(*args, cwd=None):
    return subprocess.check_output(["git", *args], cwd=cwd, text=True).strip()


def version(tag):
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise ValueError(f"Invalid release tag {tag}")
    return tuple(map(int, tag[1:].split(".")))


def validate(lock):
    version(lock["release"])
    if set(lock["feeds"]) != {"packages", "luci", "routing", "telephony", "video"}:
        raise ValueError("Review change in upstream feed set")
    for sha in [lock["commit"], *lock["feeds"].values()]:
        if not re.fullmatch("[a-f0-9]{40}", sha):
            raise ValueError("Expected a full commit SHA")


def verify(lock, tree):
    sha = lock["commit"]
    if git("rev-parse", "HEAD", cwd=tree) != sha:
        raise ValueError("Wrong OpenWrt commit")
    if git("rev-parse", f"refs/tags/{lock['release']}^{{commit}}", cwd=tree) != sha:
        raise ValueError("Release tag mismatch")
    feeds = {}
    for line in git("show", "HEAD:feeds.conf.default", cwd=tree).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        kind, name, source = line.split()
        if kind != "src-git" or name in feeds or "^" not in source:
            raise ValueError(f"Unexpected feed: {line}")
        feeds[name] = source.rsplit("^", 1)[1]
    if feeds != lock["feeds"]:
        raise ValueError("Feed revisions differ from lock")
    profiles = git("show", "HEAD:target/linux/qualcommax/image/ipq50xx.mk", cwd=tree)
    if "tplink_deco-x50-v1" in profiles:
        raise ValueError("Review newly available X50 profile before porting")
    if "ipq5018" not in profiles:
        raise ValueError("IPQ5018 reference profiles missing")
    print(f"Verified {lock['release']} {sha} and {len(feeds)} feed pins. No image built.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tree", type=Path, help="Existing tagged checkout for offline checks")
    parser.add_argument("--check-updates", action="store_true")
    args = parser.parse_args()
    lock = json.loads((ROOT / "upstream.json").read_text())
    validate(lock)
    if args.tree:
        verify(lock, args.tree)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            git("clone", "--depth=1", "--no-checkout", "--branch", lock["release"], REMOTE, tmp)
            verify(lock, tmp)
    if args.check_updates:
        refs = git("ls-remote", "--tags", "--refs", REMOTE, "v*")
        tags = [line.split("/")[-1] for line in refs.splitlines()]
        latest = max((t for t in tags if re.fullmatch(r"v\d+\.\d+\.\d+", t)), key=version)
        if version(latest) > version(lock["release"]):
            raise SystemExit(f"New release {latest}: review upstream.json and port compatibility")


if __name__ == "__main__":
    main()

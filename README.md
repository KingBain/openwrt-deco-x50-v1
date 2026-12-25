# OpenWrt for TP-Link Deco X50 v1.0 (Canada)

Experimental port for a wired Wi-Fi 6 access point behind an existing OpenWrt router. The goal is local LuCI management, VLAN-backed SSIDs and client isolation.

**Experimental OpenWrt 25.12.7 port.** Both image profiles use the stable release and feeds in [upstream.json](upstream.json). The operator reported a backup, persistent
installation and SSH login on one Canadian v1 with the earlier PR #12 build.
The [new full build](config/x50/README.md#mesh-capable-ap-defaults-for-the-full-build)
includes full wpad and fresh-install bridged AP defaults. This revision still
needs hardware testing. Keep the remaining units on stock pending review.

## Where we are

The photos match the IPQ5018 and flash family. The exact RTL8367S variant
remains open. See the [comparison](docs/hardware-comparison.md) and
[operator checklist](docs/hardware.md).

See the [Canadian stock firmware analysis](docs/firmware-analysis.md), [image layout](docs/partition-layout.md) and [recovery constraints](docs/recovery.md). Recovery remains unverified.

## Check the stable release baseline

On Linux with Git and Python 3.10 or newer, run from the repository root.

```sh
python3 -m unittest discover -s tests -v
python3 scripts/preflight.py --check-updates
```

Preflight downloads a temporary shallow copy of the OpenWrt release, verifies the tag, commit and five feed pins, and checks the candidate IPQ50xx profile list. It does not download feed contents or compile firmware. For an offline check, use `python3 scripts/preflight.py --tree /path/to/tagged/openwrt` with the release checked out. The check reads committed files only.

## Maintenance

Track and build stable releases in [upstream.json](upstream.json), review patches separately and aim to upstream board support. Pull requests and main run preflight. A Monday check also fails when a newer stable tag appears. Review security notices as they arrive.

For a release bump, verify the official release and tag, update the commit and feed SHAs from that revision’s feeds.conf.default in one PR, rerun preflight and repeat the patch comparison. Review major series changes before the current series loses support. For promotion, require a clean build and repeat the hardware matrix on the spare before promoting changes. No automatic deployment.

[Roadmap](ROADMAP.md) · [Plan](PLAN.md) · [Issues](https://github.com/KingBain/openwrt-deco-x50-v1/issues)

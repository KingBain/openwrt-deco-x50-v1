# OpenWrt for TP-Link Deco X50 v1.0 (Canada)

Experimental port for a wired Wi-Fi 6 access point behind an existing OpenWrt router. The goal is local LuCI management, VLAN-backed SSIDs and client isolation.

**Research only. No Canadian image has been built or tested.** Keep the stock firmware installed. The first milestone is an OpenWrt serial login on one spare device without changing flash.

## Where we are

There is a [community v1 port](docs/references.md), but two reports describe different Realtek switches. The PoE v2 project uses MediaTek. We need to identify the Canadian board before adapting the Qualcomm port. See the [comparison](docs/hardware-comparison.md) and [operator checklist](docs/hardware.md).

See the [Canadian stock firmware analysis](docs/firmware-analysis.md), [image layout](docs/partition-layout.md) and [recovery constraints](docs/recovery.md). Recovery remains unverified.

## Check the source baseline

On Linux with Git and Python 3.10 or newer, run from the repository root.

```sh
python3 -m unittest discover -s tests -v
python3 scripts/preflight.py --check-updates
```

Preflight downloads a temporary shallow copy of the OpenWrt release, verifies the tag, commit and five feed pins, and checks the candidate IPQ50xx profile list. It does not download feed contents or compile firmware. For an offline check, use `python3 scripts/preflight.py --tree /path/to/tagged/openwrt` with the release checked out. The check reads committed files only.

## Maintenance

Keep this repository small. Track OpenWrt in [upstream.json](upstream.json), review patches separately and aim to upstream board support. Pull requests and main run preflight. A Monday check also fails when a newer stable tag appears. Review security notices as they arrive.

For a release bump, verify the official release and tag, update the commit and feed SHAs from that revision’s feeds.conf.default in one PR, rerun preflight and repeat the patch comparison. Review major series changes before the current series loses support. Once builds exist, require a clean build and repeat the hardware matrix on the spare before promoting changes. No automatic deployment.

[Roadmap](ROADMAP.md) · [Plan](PLAN.md) · [Issues](https://github.com/KingBain/openwrt-deco-x50-v1/issues)

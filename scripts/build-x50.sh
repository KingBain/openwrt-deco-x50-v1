#!/usr/bin/env bash
# Run from the repository root with a fresh pinned OpenWrt checkout.
set -euo pipefail
tree=$(realpath "${1:?provide a clean OpenWrt checkout}")
lock=$(realpath config/x50/lock.json)
patch=$(mktemp)
trap 'rm -f "$patch"' EXIT
revision=$(jq -er .oein "$lock")
curl --fail --silent --show-error --location --retry 3 \
    "https://raw.githubusercontent.com/Oein/Deco-X50-Firmware-Unpack/$revision/openwrt/0001-qualcommax-ipq50xx-add-TP-Link-Deco-X50-v1.patch" -o "$patch"
python3 scripts/prepare_x50.py "$tree" "$patch"
cp config/x50/seed "$tree/.config"
cd "$tree"
./scripts/feeds update -a
while read -r name pin; do
    test "$(git -C "feeds/$name" rev-parse HEAD)" = "$pin"
done < <(jq -r '.feeds | to_entries[] | [.key, .value] | @tsv' "$lock")
./scripts/feeds install -a
make defconfig
for pkg in luci swconfig kmod-switch-rtl8367b; do
    grep -Fx "CONFIG_PACKAGE_${pkg}=y" .config
done
grep -Fx 'CONFIG_TARGET_qualcommax_ipq50xx_DEVICE_tplink_deco-x50-v1=y' .config
grep -Fx 'CONFIG_TARGET_ROOTFS_INITRAMFS=y' .config
if grep -E '^CONFIG_TARGET_ROOTFS_(SQUASHFS|EXT4FS|UBIFS|TARGZ)=y' .config; then
    echo "Unexpected persistent filesystem enabled" >&2
    exit 1
fi
jobs=${JOBS:-$(nproc)}
make -j"$jobs" download
make -j"$jobs" world || make -j1 V=s world
out=bin/targets/qualcommax/ipq50xx
shopt -s nullglob
images=("$out"/*-tplink_deco-x50-v1-initramfs-uImage.itb)
test "${#images[@]}" -eq 1
test -s "${images[0]}"
test -z "$(find "$out" -maxdepth 1 \( -name '*factory*' -o -name '*sysupgrade*' \) -print)"
mkdir x50-report
cp .config x50-report/build.config
cp "$lock" x50-report/x50-inputs.json
cp "$out"/*.manifest x50-report/
sha256sum "${images[0]}" > x50-report/SHA256SUMS
stat -c '%n %s bytes' "${images[0]}" | tee x50-report/size.txt
cat x50-report/SHA256SUMS

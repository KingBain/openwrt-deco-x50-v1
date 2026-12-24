#!/usr/bin/env bash
# Run from the repository root with a fresh pinned OpenWrt checkout.
set -euo pipefail
tree=$(realpath "${1:?provide a clean OpenWrt checkout}")
python3 scripts/preflight.py --tree "$tree"
test -z "$(git -C "$tree" status --porcelain)"
target="$tree/target/linux/qualcommax"
cp config/x50/ipq5018-deco-x50-v1.dts "$target/files/arch/arm64/boot/dts/qcom/"
cat config/x50/profile.mk >> "$target/image/ipq50xx.mk"
cp config/x50/seed "$tree/.config"
cp upstream.json "$tree/x50-inputs.json"
cd "$tree"
make defconfig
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
cp x50-inputs.json x50-report/
cp "$out"/*.manifest x50-report/
sha256sum "${images[0]}" > x50-report/SHA256SUMS
stat -c '%n %s bytes' "${images[0]}" | tee x50-report/size.txt
cat x50-report/SHA256SUMS

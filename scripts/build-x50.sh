#!/usr/bin/env bash
# Run from the repository root with a fresh pinned OpenWrt checkout.
set -euo pipefail
tree=$(realpath "${1:?provide a clean OpenWrt checkout}")
lock=$(realpath config/x50/lock.json)
stable=$(realpath upstream.json)
inputs=${X50_INPUTS_DIR:-}
mode=${2:-ram}
case "$mode" in
    ram) seed=config/x50/seed ;;
    full) seed=config/x50/seed-full ;;
    *) echo "expected ram or full" >&2; exit 2 ;;
esac
radio=$(realpath scripts/x50_radio.py)
patch=$(mktemp)
trap 'rm -f "$patch" "$patch.bin"' EXIT
revision=$(jq -er .oein "$lock")
if [[ -n "$inputs" ]]; then
    cp "$inputs/oein.patch" "$patch"
else
    curl -fsSL --retry 3 \
        "https://raw.githubusercontent.com/Oein/Deco-X50-Firmware-Unpack/$revision/openwrt/0001-qualcommax-ipq50xx-add-TP-Link-Deco-X50-v1.patch" -o "$patch"
fi
python3 scripts/prepare_x50.py "$tree" "$patch" "$mode"
if [[ "$mode" == full ]]; then
    python3 patches/x50/q6.py "$tree" "$inputs"
    tag=$(jq -er .release "$lock")
    asset=openwrt-qualcommax-ipq50xx-tplink_deco-x50-v1-squashfs-sysupgrade.bin
    if [[ -n "$inputs" ]]; then
        cp "$inputs/$asset" "$patch.bin"
    else
        curl -fsSL --retry 3 "https://github.com/Oein/Deco-X50-Firmware-Unpack/releases/download/$tag/$asset" -o "$patch.bin"
    fi
    python3 "$radio" "$patch.bin" "$tree/package/firmware/ipq-wifi/files"
fi
seed=$(realpath "$seed")
cd "$tree"
./scripts/feeds update -a
while read -r name pin; do
    test "$(git -C "feeds/$name" rev-parse HEAD)" = "$pin"
done < <(jq -r '.feeds | to_entries[] | [.key, .value] | @tsv' "$stable")
# Feed operations may regenerate an existing .config before LuCI is available.
./scripts/feeds install luci
cp "$seed" .config
make defconfig
ethernet=(swconfig kmod-switch-rtl8367b kmod-qca-ssdk kmod-qca-nss-dp)
for pkg in luci "${ethernet[@]}"; do
    grep -Fx "CONFIG_PACKAGE_${pkg}=y" .config || { echo "Missing required package: $pkg" >&2; exit 1; }
done
grep -Fx 'CONFIG_TARGET_qualcommax_ipq50xx_DEVICE_tplink_deco-x50-v1=y' .config
grep -Fx 'CONFIG_TARGET_ROOTFS_INITRAMFS=y' .config
if [[ "$mode" == full ]]; then
    grep -Fx 'CONFIG_TARGET_ROOTFS_SQUASHFS=y' .config
    for pkg in uboot-envtools kmod-ath11k-ahb dropbear wpad-mbedtls ath11k-firmware-ipq5018-qcn6122 ipq-wifi-tplink_deco-x50-v1; do
        grep -Fx "CONFIG_PACKAGE_${pkg}=y" .config || { echo "Missing required package: $pkg" >&2; exit 1; }
    done
elif grep -E '^CONFIG_TARGET_ROOTFS_(SQUASHFS|EXT4FS|UBIFS|TARGZ)=y' .config; then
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
mkdir x50-report
if [[ "$mode" == full ]]; then
    # Verify the actual backports source used by the full image.
    peers=(build_dir/target-*/linux-*/{,mac80211-*/}backports-*/drivers/net/wireless/ath/ath11k/peer.c)
    test "${#peers[@]}" -eq 1
    grep -F 'if (peer->pdev_idx == ar->pdev_idx)' "${peers[0]}" | tee x50-report/ath11k-peer-check.txt
    test -s "${peers[0]%.c}.o"
    manifests=("$out"/*.manifest)
    test "${#manifests[@]}" -eq 1
    for pkg in "${ethernet[@]}"; do
        grep -q "^$pkg " "${manifests[0]}" || { echo "Missing Ethernet package: $pkg" >&2; exit 1; }
    done
    awk '$1 ~ /^wpad($|-)/ { count++; pkg=$1 }
         END { exit !(count == 1 && pkg == "wpad-mbedtls") }' "${manifests[0]}" ||
        { echo "Expected only wpad-mbedtls in the full image manifest" >&2; exit 1; }
    prefix="$out/openwrt-qualcommax-ipq50xx-tplink_deco-x50-v1-squashfs"
    factory="$prefix-factory.ubi"
    upgrade="$prefix-sysupgrade.bin"
    for file in "$factory" "$upgrade"; do
        test -s "$file" && test ! -L "$file" || exit 1
        test "$(stat -c %s "$file")" -le $((42 * 1024 * 1024))
    done
    test "$(head -c4 "$factory")" = 'UBI#'
    staging_dir/host/bin/fwtool -i x50-report/metadata.json "$upgrade"
    jq -e '.supported_devices == ["tplink,deco-x50-v1"] and .version.target == "qualcommax/ipq50xx"' x50-report/metadata.json
    jq -e --arg release "$(jq -r '.release[1:]' "$stable")" '.version.version == $release' x50-report/metadata.json
    python3 "$radio" "$upgrade"
    images+=("$factory" "$upgrade")
else
    test -z "$(find "$out" -maxdepth 1 \( -name '*factory*' -o -name '*sysupgrade*' \) -print)"
fi
cp .config x50-report/build.config
cp "$stable" x50-report/upstream.json
cp "$lock" x50-report/x50-inputs.json
cp "$out"/*.manifest x50-report/
sha256sum "${images[@]}" > x50-report/SHA256SUMS
stat -c '%n %s bytes' "${images[@]}" | tee x50-report/size.txt
cat x50-report/SHA256SUMS

"""Stage only the GPL-2.0 Q6 recovery series for the full Deco X50 image."""
import hashlib
import io
import subprocess
import sys
import tarfile
from pathlib import Path

# ADCDS issue 15 and the subsequent user-PD respawn fixes on the Linux 6.12 branch.
REV = "492a85d13569cf73f049db4f0a1d00b3e946910b"
URL = f"https://codeload.github.com/ADCDS/openwrt-xiaomi-ax3000t-rd03v2/tar.gz/{REV}"
KERNEL = "target/linux/qualcommax/patches-6.12"
WIFI = "package/kernel/mac80211/patches/ath11k"
HASHES = {
    "950": "69efc5e6008065ed275a6b905991e61747da06afdafdec56c2d3881b1ca541f1",
    "953": "a3547d9b0991268943baad3ed3b47bda3394d4eafdbb2bd8f8e37520fa3d2a73",
    "954": "91d0343497e21e8463308310be7cf81f4cc2690d9b8cfa23c53a33f911816654",
    "955": "934c8a8cc6f6370b0cb4786dd1f65d038374f8cb789029f90723421a6dc3f590",
    "956": "014aae6e4a423665f15a18b64358bb5aefc3f16b9051517e6f50b800c2ce3af5",
    "957": "29de0ddce3fe874189b5c1a417b7a78e5e81c7e43f710c2aad0f283a7091b1b5",
    "958": "b24cff4084833f3eb86fe1d175a02eb4c73c08af06482828a952c1b956443093",
    "959": "23d442ab3aeb4f9605c0a64b05072ce9543213856a4a2e7e7f31942532761ef9",
    "960": "554182fa341b76df0ba81fdc6b47d5b27b1707d71e50f41fd8f64148160815d4",
    "961": "90ac3c300cef0090945047d7287f9d3d1078ab71bbb0c7411b5704ddc47632b6",
    "962": "126f49013fd3617eed634d0fe5d583f397225258ec1167e28242603bbdb12e97",
    "963": "1b4dc0a183f131ad83a06b656cc96b66a1e5660c2aef9dfaf192272518fe73ba",
    "0819": "b413859ee0eae0c4dff73d1dda3aa635c4a0595b4e2f6e046d16c05bb0b6266b",
    "0821": "244593caa91bdee915b04bf4d90f259209e8858bbb6908ae07261ad1ec1b2ae0",
    "0822": "e1502a34666e16b0d0e3ac70446733910aa5a619d44129a8eaba195da3709fb6",
    "0823": "e355911a3511b02f4aa1ae403756a213060abafa43ee910f80780f9276a854dd",
    "0824": "f1a086be202a5c494a7ba94f8a40b2eb220af578cf3cfcf3de48d14f7efb888b",
    "0825": "76335452d16e1965b58e69efe9b58d2ce35cda2718cca9bd7953a61511122e0d",
    "0918": "0dccb5d1814ae0b19e6b71733a715fd7a2be89580e2a5b32546ae19793626926",
}


def adapt(number, data):
    if number == "0823":
        # Stable has already resolved desc before allocating the rproc.
        old = b"wcss->desc = of_device_get_match_data(&pdev->dev);"
        if data.count(old) != 1:
            raise ValueError("unexpected Q6 probe")
        return data.replace(old, b"wcss->desc = desc;")
    if number == "953":
        # 6.18.67 disables both IRQ groups before thermal unregister.
        # Keep that order but guard against a second disable on reset.
        return data.split(b"@@ ", 1)[0] + b"""@@ -2391,5 +2391,7 @@
 \tmutex_lock(&ab->core_lock);
-\tath11k_hif_irq_disable(ab);
-\tath11k_hif_ce_irq_disable(ab);
+\tif (!ab->is_reset) {
+\t\tath11k_hif_irq_disable(ab);
+\t\tath11k_hif_ce_irq_disable(ab);
+\t}
 \tath11k_thermal_unregister(ab);
 \tath11k_dp_pdev_free(ab);
"""
    if number == "961":
        # dp_free already clears tx_status in the pinned backports.
        return data.split(b"--- a/drivers/net/wireless/ath/ath11k/dp.c\n", 1)[0]
    return data


def stage(tree, archive):
    pending = {}
    with tarfile.open(fileobj=archive, mode="r:gz") as src:
        for item in src:
            if not item.isfile() or not item.name.endswith(".patch"):
                continue
            path = Path(item.name)
            number = path.name.split("-", 1)[0]
            if number not in HASHES:
                continue
            folder = KERNEL if number.startswith("0") else WIFI
            if path.parent.parts[1:] != ("files", *Path(folder).parts):
                continue
            raw = src.extractfile(item).read()
            if number in pending or hashlib.sha256(raw).hexdigest() != HASHES[number]:
                raise ValueError(f"unexpected recovery patch {number}")
            pending[number] = (tree / folder / path.name, adapt(number, raw))
    if pending.keys() != HASHES.keys():
        raise ValueError(f"missing patches: {HASHES.keys() - pending.keys()}")
    for path, data in pending.values():
        with path.open("xb") as out:
            out.write(data)
    dts = tree / "target/linux/qualcommax/files/arch/arm64/boot/dts/qcom/ipq5018-deco-x50-v1.dts"
    if "q6_wcss_pd3" not in dts.read_text():
        raise ValueError("expected X50 PD3 mapping")
    with dts.open("a") as out:
        out.write("\n&wcss_smp2p_out {\n\tqcom,smp2p-feature-ssr-ack;\n};\n")
    print(f"Staged {len(pending)} recovery patches from ADCDS {REV}")


if __name__ == "__main__":
    archive = Path(sys.argv[2]) / "q6.tar.gz" if sys.argv[2] else None
    if archive and archive.exists():
        with archive.open("rb") as src:
            stage(Path(sys.argv[1]), src)
    else:
        stage(Path(sys.argv[1]), io.BytesIO(subprocess.check_output(
            ["curl", "-fsSL", "--retry", "3", URL])))

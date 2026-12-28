# X50 patch ownership

Maintain the stable port here. The Git history records each change to the
board and the pinned stable release. Apply patches in the order specified in
[scripts/x50_stable.py](../scripts/x50_stable.py).

| Input | Used by | Purpose |
| --- | --- | --- |
| [010-board.patch](x50/010-board.patch) | Both | Device profile, ipq-wifi packaging, installer switch layout |
| [ipq5018-deco-x50-v1.dts](x50/ipq5018-deco-x50-v1.dts) | Both | Board description including stable ESS mapping |
| [020-persistent.patch](x50/020-persistent.patch) | Full | Factory MAC, ART calibration, boot environment mapping |
| [ath11k peer guard](x50/999-x50-ath11k-peer-per-radio.patch) | Full | Backport the per-radio station check to mac80211 backports |
| [Local hooks and seeds](../config/x50/) | Profile specific | Factory mount, upgrade, AP behaviour and package choices |

## Provenance

The local DTS and board integration adapt [Oein's Build 2 port](https://github.com/Oein/Deco-X50-Firmware-Unpack/tree/7e5e423d26c5c22109693451f7c20bdd22b55eb7/openwrt)
for [OpenWrt 25.12.7](https://github.com/openwrt/openwrt/tree/9b2171e9c4934faed2e074f9075c26686b55b505).
The DTS retains its original SPDX notice. Its ESS section follows the GPL
[IPQ5018 reference](https://github.com/openwrt/openwrt/blob/9b2171e9c4934faed2e074f9075c26686b55b505/target/linux/qualcommax/files/arch/arm64/boot/dts/qcom/ipq5018-gl-b3000.dts).
The factory and inactive-slot hooks adapt the GPL OpenWrt
[IPQ50xx base files](https://github.com/openwrt/openwrt/tree/b3d6d595fff76fd42be7333f0e6dba2ffa1295d2/target/linux/qualcommax/ipq50xx/base-files).
Review upstream changes per release and retire local changes as official support lands.

## Remaining external inputs

The only external patch hunks applied are for rtl8367.h and rtl8367b.c.
Their Realtek SDK provenance still needs licensing review. The full profile
also extracts two verified ath11k board files from Oein's reference image.
Keep these third-party inputs private pending redistribution review.

By default CI fetches the originals. To build without Oein's repository or
release service, set X50_INPUTS_DIR to a private directory outside Git
containing the following original files. The same SHA-256 checks in
[lock.json](../config/x50/lock.json) apply. Missing or altered files stop
the build without a network fallback.

- `oein.patch` — the original Build 2 patch, renamed without changing its contents.
- `openwrt-qualcommax-ipq50xx-tplink_deco-x50-v1-squashfs-sysupgrade.bin` — full profile only.

This option still needs OpenWrt sources, feeds and package downloads.
The repository does not automatically archive those inputs.

## X50 wireless stability trial

The IPQ5018 reported two firmware assertions in ar_wal_peer.c during
provisioning, followed by suppressed radio recovery. Peer creation failed
near the first assertion. This is consistent with a duplicate station but
the log does not prove two simultaneous records. The respawn limits remain unchanged.

The full profile stages Remi Pommarel's one-line change to ath11k peer.c
(BSD-3-Clause-Clear, existing source notices retained) in OpenWrt's
mac80211 ath11k patch queue. The RAM profile omits ath11k. The pinned
25.12.7 mac80211 package uses backports 6.18.67. Check for an equivalent
upstream fix before refreshing the pin and retire this local patch when
covered. A stock replacement wireless module can supersede this change.

- [Remi Pommarel, July 23](https://lore.kernel.org/linux-wireless/1316ed692b84f1d956e4854d9e974569a3961795.1784792420.git.repk@triplefau.lt/)
  rejects a second peer on the same physical radio before sending the
  firmware command. Tested upstream by the author on QCN9074.
- [Patrick Lawler, October 1](https://lore.kernel.org/linux-wireless/20261001164139.370144-1-patricktlawler@gmail.com/)
  enforces station uniqueness earlier in mac80211 on IPQ9574. This is an
  alternative to the driver check. Avoid changing both layers in one trial.
- [John Macias, October 26](https://lore.kernel.org/linux-wireless/20261026040302.2635133-1-dencity7@gmail.com/)
  guards a different assertion on IPQ8074 during cross-radio migration.
  The [review-only RFC](x50/review/macias-cross-radio.diff) snapshots
  the old radio index before unlocking. It can block ordinary band changes
  and is excluded from the build. The cited separate hostapd change was
  not available as a verified patch.

After separate installation approval, use one isolated spare with the
full profile. Record the build SHA and baseline fatal counter, complete
one normal IoT onboarding, and verify the client gets a lease, both bands
remain usable, and the fatal counter stays unchanged. Check subsequent
band migration and mesh connectivity. Record the result in
[the test record](../docs/test-record.md). A client may need to retry
until the previous association clears. Hardware validation is pending.

## Recovery series

Full builds stage [the local queue](x50/ath11k/) through [q6.py](x50/q6.py).
The RAM build and firmware blobs are unchanged.

- 964 imports Jiale Yao's management RX length check (9e15ccad0877c4a748bf2b817811a23f2d71bd92).
- 971–985 follow [the v5 submissions](https://lore.kernel.org/lkml/20261222215457.2646267-1-julius@bairaktaris.de/)
  in order. Backports 6.18.67 already depends on RPMSG, so 977 is absent.
  Preserve the existing AHB power reference, omit missing CFR context and
  use the pinned QMI service constant and allocation API. The original
  sign-offs and test reports refer to the upstream submissions.
- Drop ADCDS 953 because the pinned driver disables IRQs before teardown.
  Replace 959 and 961–963 with the v5 radio, ring, IRQ and send guards.
  The X50 still uses ADCDS multi-PD recovery. The v5 shutdown notifier
  remains IPQ8074-only. Its direct AHB interrupt operations cannot be
  assumed safe for QCN6122, which uses PCIC. Verify recovery separately.
- The second 999 patch follows the existing peer guard. A per-call flag
  identifies only a same-radio duplicate. The station path emits one MAC
  debug event and preserves the error and cleanup. Other errors, including
  unrelated EINVAL returns, still warn. Repeated client attempts can
  continue. The old warnings alone do not identify the error.

On the spare, check whether the MAC debug event replaces the warning pair
during normal onboarding. Verify association, DHCP and VLAN traffic, then
check dual-band roaming, both mesh peers and the Q6 fatal counters.

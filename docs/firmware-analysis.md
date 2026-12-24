# Canadian Deco X50 V1 stock evidence

On 2026-12-24 the owner confirmed [the installed build](hardware.md). The
[Canadian V1 download page](https://www.tp-link.com/ca/support/download/deco-x50/v1/)
lists 1.11.1 Build 26081714, published 2026-10-13. The ZIP member name also
matches release 32981. This identifies the vendor update for analysis. We
have no dump of the running device to compare byte for byte.

## Reproduce offline

Download the three URLs in [stock-sources.json](stock-sources.json) separately
as stock.zip, recovery.zip and gpl.tar.gz under the ignored private/ directory.
Use curl -g for the literal brackets in the stock URL. The manifest records
observed SHA-256 values and byte lengths. They detect changed inputs and do
not establish vendor signature validity. Keep all binaries outside Git.

From the repository root with Python 3.10+ and a POSIX shell, run

~~~sh
scripts/extract-stock-firmware.sh stock private/stock.zip --output private/stock.bin
scripts/extract-stock-firmware.sh recovery private/recovery.zip
scripts/extract-stock-firmware.sh gpl private/gpl.tar.gz
tar -xOzf private/gpl.tar.gz GPL_X55/.config | grep '^CONFIG_TARGET_'
~~~

Omit --output for inspection only. A ZIP must match both archive and member
hashes. The script reads the pinned member, never executes it and refuses
existing output files. GPL mode verifies the archive only. No network or
device access is required for the inspection.

## Observations

Both binaries have a Cloud header at byte 20. The stock member is 37,887,728
bytes. Scanning it found none of the five literal markers reported by the
script (-1 means absent). The current inner format, kernel, filesystem,
protection mechanism and installation policy remain unresolved. This scan
cannot establish whether a particular component is present inside a wrapper.

The [older recovery candidate](recovery.md) exposes a [UBI layout](partition-layout.md).
Keep its results separate from the installed release.

TP-Link links GPL_X55.tar.gz under Deco X50_V1_GPL. Its 2022 URL predates
the 2026 build. GPL_X55/.config selects ipq50xx_64, QSDK_512, FIT, SquashFS
and UBIFS. The tree includes IPQ5018 device trees under
GPL_X55/qca/src/linux-4.4/arch/arm64/boot/dts/qcom/. These are platform
leads. Ask TP-Link for corresponding source for the exact CA build and
confirm the board independently before selecting a device tree.

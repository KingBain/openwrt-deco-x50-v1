# Canadian X50 v1 compile test

Use a disposable fresh checkout of the release in upstream.json. From the
project root run `bash scripts/build-x50.sh /path/to/openwrt`. The script
modifies that checkout. It verifies the pinned commit and feed declarations,
uses core packages only and builds a gzip FIT with an embedded initramfs.
The workflow retains the manifest, configuration, size, hashes and input pins.
The image stays on the disposable runner pending review.

The IPQ5018 profile uses the existing qualcommax FIT recipe. The serial alias
and candidate config@mp03.3 name follow the [Oein reference](../../docs/references.md).
No community patch, switch driver, firmware or board data was imported.
No board-specific pinmux, flash, Ethernet, radio or upgrade definitions are enabled.
The profile clears inherited install images. Compilation cannot establish safe boot.

Before distributing an image, review serial routing, RAM limits, FIT acceptance,
boot arguments, inherited peripherals and startup writes against stock evidence.
Resolve the RTL8367S variant before adding networking. Keep radios disabled until
calibration and Canadian settings are verified. Add first-install and sysupgrade
recipes only after the separate installation review.

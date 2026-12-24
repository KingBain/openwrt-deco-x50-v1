
define Device/tplink_deco-x50-v1
	$(call Device/FitImage)
	DEVICE_VENDOR := TP-Link
	DEVICE_MODEL := Deco X50
	DEVICE_VARIANT := v1 CA compile test
	SOC := ipq5018
	DEVICE_DTS_CONFIG := config@mp03.3
	IMAGES :=
endef
TARGET_DEVICES += tplink_deco-x50-v1

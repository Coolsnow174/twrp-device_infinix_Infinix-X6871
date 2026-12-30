#
# Copyright (C) 2022 The LineageOS Project
#
# SPDX-License-Identifier: Apache-2.0
#

DEVICE_PATH := device/infinix/Infinix-X6871

# Inherit from mt6895-common
include device/transsion/mt6895-common/BoardConfigCommon.mk

# Assert
TARGET_OTA_ASSERT_DEVICE := Infinix-X6871

# Init
TARGET_INIT_VENDOR_LIB := libinit_Infinix-X6871
TARGET_RECOVERY_DEVICE_MODULES += libinit_Infinix-X6871

# TWRP Configs
TW_DEVICE_VERSION := X6871
TW_THEME := portrait_hdpi
TARGET_SCREEN_WIDTH := 1080
TARGET_SCREEN_HEIGHT := 2436
TW_NO_SCREEN_BLANK := true
TW_MAX_BRIGHTNESS := 4095

# SELinux
SYSTEM_EXT_PRIVATE_SEPOLICY_DIRS += $(DEVICE_PATH)/sepolicy/private

# OrangeFox
OF_MAINTAINER := shr174
OF_DEFAULT_KEYMASTER_VERSION := 4.1
OF_USE_DMCTL := 1
OF_ENABLE_LPTOOLS := 1
OF_USE_NANO_EDITOR := 1
OF_SCREEN_H := 2436
OF_STATUS_H := 116
OF_STATUS_INDENT_LEFT := 48
OF_STATUS_INDENT_RIGHT := 48
OF_CLOCK_POS := 1
OF_USE_GREEN_LED := 0
OF_FLASHLIGHT_ENABLE := 1
# Created by recovery/root/init.device.rc
OF_FL_PATH1 := /dev/fox_torch
OF_QUICK_BACKUP_LIST := /boot;/vendor_boot;/dtbo;/data;
FOX_BUILD_DEVICE := Infinix-X6871
FOX_VIRTUAL_AB_DEVICE := 1

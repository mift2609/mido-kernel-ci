#!/usr/bin/env python3
"""Aktifkan panel mido (R63350 EBBG FHD).

Identitas panel dibaca dari cmdline aboot pada unit uji (boot TWRP, adb):
  mdss_mdp.panel=1:dsi:0:qcom,mdss_dsi_r63350_ebbg_fhd_video:1:none:cfg:single_dsi

Upstream msm8953-mainline sudah punya driver `panel-xiaomi-ebbg-r63350.c`
(compatible "xiaomi,ebbg-r63350", config DRM_PANEL_XIAOMI_EBBG_R63350), tetapi
msm8953-xiaomi-mido.dts masih memasang compatible placeholder "xiaomi,mido-panel"
yang tak cocok driver mana pun -> panel tak pernah di-probe (layar tetap gelap).
"""
import pathlib

DTS = pathlib.Path("arch/arm64/boot/dts/qcom/msm8953-xiaomi-mido.dts")
OLD = 'compatible = "xiaomi,mido-panel";'
NEW = 'compatible = "xiaomi,ebbg-r63350";'

t = DTS.read_text()
if NEW in t:
    print("sudah dipatch, lewati")
elif OLD not in t:
    raise SystemExit(f"GAGAL: '{OLD}' tak ada di {DTS}")
else:
    DTS.write_text(t.replace(OLD, NEW))
    print(f"panel mido: {OLD} -> {NEW}")

# verifikasi
assert 'compatible = "xiaomi,ebbg-r63350";' in DTS.read_text()
print("terverifikasi di", DTS)

#!/usr/bin/env python3
"""Aktifkan panel + touch mido.

Panel: identitas dibaca dari cmdline aboot unit uji (boot TWRP, adb):
  mdss_mdp.panel=1:dsi:0:qcom,mdss_dsi_r63350_ebbg_fhd_video:1:none:cfg:single_dsi
Upstream punya driver `panel-xiaomi-ebbg-r63350.c`; mido.dts masih pakai placeholder
"xiaomi,mido-panel" yang tak cocok driver mana pun -> panel tak di-probe (layar gelap).

Touch: mido.dts punya dua node siap pakai yang masih `disabled`:
  &ft5406_ts  (edt-ft5x06, addr 0x38) dan &gt917d_ts (goodix, addr 0x5d).
Android DTB unit uji memasang BEBERAPA kandidat touch sekaligus (synaptics/focaltech/
imagis/goodix) dan membiarkan driver yang cocok menang — addr beda-beda, jadi aman.
Kita tiru: nyalakan keduanya, IC yang tak ada akan gagal probe sendiri.
"""
import pathlib
import re

DTS = pathlib.Path("arch/arm64/boot/dts/qcom/msm8953-xiaomi-mido.dts")
PANEL_OLD = 'compatible = "xiaomi,mido-panel";'
PANEL_NEW = 'compatible = "xiaomi,ebbg-r63350";'

t = DTS.read_text()
n_panel = 0

# --- panel ---
if PANEL_NEW in t:
    print("panel: sudah dipatch")
else:
    if PANEL_OLD not in t:
        raise SystemExit(f"GAGAL: '{PANEL_OLD}' tak ada di {DTS}")
    t = t.replace(PANEL_OLD, PANEL_NEW)
    n_panel = 1
    print(f"panel: {PANEL_OLD} -> {PANEL_NEW}")

# --- touch ---
for label in ("ft5406_ts", "gt917d_ts"):
    pat = re.compile(r'(&' + label + r'\s*\{\s*\n\s*status = )"disabled"(;)')
    if re.search(r'&' + label + r'\s*\{[^}]*status = "okay"', t):
        print(f"touch {label}: sudah okay")
        continue
    t, n = pat.subn(r'\1"okay"\2', t, count=1)
    print(f"touch {label}: status -> okay" if n else f"GAGAL: pola {label} tak ditemukan")

DTS.write_text(t)
after = DTS.read_text()
assert 'compatible = "xiaomi,ebbg-r63350";' in after
for label in ("ft5406_ts", "gt917d_ts"):
    assert re.search(r'&' + label + r'\s*\{[^}]*status = "okay"', after), label
print("terverifikasi di", DTS)

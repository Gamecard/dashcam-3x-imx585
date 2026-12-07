#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Nahansichten der verlegten Hauptplatine nach pcb/hauptplatine/ausgabe/ (Layout-Koordinaten = KiCad − (50, 76)).
# Aufruf: werkzeuge/pruefen/ansichten.sh – danach jedes Bild ansehen. Fenster und Netze: Stand Entwurf 6 (07.12.2026).
W=$(cd "$(dirname "$0")" && pwd); D=$(cd "$W/../.." && pwd)
. "$D/pcb/hauptplatine/werkzeuge/umg.sh" >/dev/null 2>&1          # setzt KiCad-Python, wechselt den Ordner
B=$D/pcb/hauptplatine/dashcam-haupt.kicad_pcb
A=$D/pcb/hauptplatine/ausgabe
T=$(mktemp -d)
bild() { python3 "$W/ansicht.py" "$B" "$@" 2>&1 | grep -v Debug | tail -1; }
bild "$T/w_u6.png" 70 35 87 46 "5V_SYS,SW_M2,BST_M2,SS_M2,FB_M2,3V3_M2"
bild "$T/w_u8.png" 78 47 93 59 "5V_SYS,SW_3V3,FB_3V3,3V3_SYS"
bild "$T/w_u7.png" 78 74 93 86 "5V_SYS,SW_WLAN,FB_WLAN,3V3_WLAN,WLAN_PWREN"
bild "$A/ansicht_poc_wandler.png" 50 7 72 22 "POC_12V,POC_SW,POC_VIN,POC_FB,POC_COMP,POC_SS,5V_SYS"
bild "$A/ansicht_mikrofon.png" 88 -26 116 6 "MIC_BUCHSE,MIC_RING,MIC_BIAS,MIC_L,MIC_R"
bild "$A/ansicht_max96724.png" 22 28 45 46 "1V0_GMSL,1V8_GMSL,FB_1V0,FB_1V8G"
bild "$A/ansicht_ssd_speisung.png" 64 34 92 52 "3V3_M2,FB_M2"
# Entwurf 6 (ESD, USB 2.0 an J12)
bild "$A/ansicht_esd_usbc_j12.png" 26 -21 40 5 "USB_H1_DP,USB_H1_DM,CAM2_B_P,CAM2_B_N,CAM2_C_P,CAM2_C_N,CAM2_VBUS,CAM2_ID"
bild "$A/ansicht_esd_koax_k2.png" 17 9 28 22 "CAM2_KOAX_SIG,CAM2_KOAX_ABS,CAM2_KOAX,CAM2_A_P,CAM2_A_N"
bild "$A/ansicht_usb_h1.png" 28 -22 58 76 "USB_H1_DP,USB_H1_DM"
bild "$A/ansicht_esd_mikrofon_j8.png" 92 -20 106 -4 "MIC_BUCHSE,MIC_RING,MIC_BIAS"
bild "$A/ansicht_tvs_service_j4.png" 6 26 20 36 "USB2_VBUS"
python3 - "$T" "$A" <<'PY'
import sys
from PIL import Image, ImageDraw
T, A = sys.argv[1], sys.argv[2]
bilder = [Image.open(f"{T}/w_{n}.png").convert("RGB") for n in ("u6", "u8", "u7")]
titel = ["U6 TPS62933 -> 3V3_M2 (SSD)", "U8 TLV62569 -> 3V3_SYS", "U7 TLV62569 -> 3V3_WLAN"]
ges = Image.new("RGB", (sum(b.width for b in bilder) + 40, max(b.height for b in bilder) + 40), "white")
d, x = ImageDraw.Draw(ges), 0
for b, t in zip(bilder, titel):
    ges.paste(b, (x, 40)); d.text((x + 20, 10), t, fill="black"); x += b.width + 20
ges.save(f"{A}/ansicht_wandler_3v3.png")
print("ok", f"{A}/ansicht_wandler_3v3.png", ges.size)
PY
rm -rf "$T"

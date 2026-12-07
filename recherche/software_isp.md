# Software/ISP-Recherche: 3x IMX585 über GMSL2 an Radxa CM5 (RK3588S)

Stand: 05.12.2026. Methode: Websuche, GitHub-API-Abfragen (Verzeichnislisten der Kernel-/rkaiq-Repos), Datenblatt-Auszüge Dritter.
Kennzeichnung: **[verifiziert]** = in Quelle gesehen, **[Annahme]** = eigene Schlussfolgerung.

## 1. Kerneltreiber IMX585 für Rockchip
**Befund**
- Mainline: IMX585-Treiber von Will Whang (`drivers/media/i2c/imx585.c`) liegt als Patchserie (v3, Aug. 2025) auf linux-media, noch in Review, getestet nur auf Raspberry Pi 4/5. [verifiziert]
- Out-of-tree: `will127534/imx585-v4l2-driver` (Branch 6.12.y). [verifiziert über Verweis im README unten]
- Es gibt ein **Community-Portierungsprojekt für Rockchip**: `iN1PE/imx585-zero3w`. Radxa Zero 3W (RK3566, nicht RK3588!), Armbian mit Rockchip-6.1-Vendorkernel, Treiber per DKMS, Anpassung an rkisp-Erwartungen (Crop-Bounds 16x8-ausgerichtet, `rockchip,camera-module-name`/`-lens-name` im DT). Erreicht 4K-HEVC mit ca. 20,8 fps (ISP war der Engpass, ISP-Takt musste auf 594 MHz), 2 oder 4 Lanes. Offen laut README: Farben/AWB/CCM/LSC, AE endet bei ca. 31x Gain, kein ClearHDR, keine Langzeitläufe. [verifiziert]
- In den Rockchip-Vendorkernels (`rockchip-linux/kernel` develop-6.1, `armbian/linux-rockchip` rk-6.1-rkr5.1, `radxa/kernel` linux-6.1-stan-rkr5.1) liegt in `drivers/media/i2c/` **kein** imx585.c (vorhanden: imx412, imx415, imx464, imx492, imx498, imx678). [verifiziert per GitHub-API]

**Quellen**
- https://patchew.org/linux/20250816055432.131912-1-will@willwhang.com
- https://github.com/iN1PE/imx585-zero3w (README.md, NOTES.md)
- https://github.com/rockchip-linux/kernel/tree/develop-6.1/drivers/media/i2c

**Bewertung: gelb.** Treiberbasis existiert und ist bereits einmal an rkisp gebunden worden, aber nur auf RK3566 und mit Eigenbau-Aufwand (Anpassung an GMSL-Wrapper kommt dazu).

**Unklar:** Läuft der Port auf RK3588 (ISP3.x statt ISP2.x) ohne Änderung? Lauf über rkcif/Virtual Channel mit GMSL? Qualität des RAW12-Modus.

## 2. rkaiq-IQ-Datei (json/xml) für IMX585
**Befund**
- In `Firefly-rk-linux-utils/external-camera_engine_rkaiq` (113 IQ-JSONs) und `mixtile-rockchip/mixtile-sdk-linux-external-camera_engine_rkaiq` (68 JSONs) gibt es **keine** Datei mit imx585 (auch nicht imx678/imx482/imx664/imx485). [verifiziert per Baumabfrage]
- Das Zero3W-Projekt hat ein Tuning gebaut: Firefly-IMX415-ISP21-Datei als Vorlage, per `tuning/convert.py` angepasst, Farbdaten aus dem Raspberry-Pi-libcamera-Tuning von Will Whang entlehnt; ausdrücklich ohne AWB/CCM/LSC-Kalibrierung, feste WB-Gains. [verifiziert]
- Dateiname, den rkaiq lädt, entsteht aus `rockchip,camera-module-name` und `-lens-name` (z. B. `imx585_imx585_default.json`). [verifiziert, NOTES.md]
- Eigene Kalibrierung: bräuchte Rockchips Tuning-Tool (RKISP2.x Tuner/„AIQ Tool“) samt Kalibrierzielen (ColorChecker, Lichtkasten/Lichtquellen mit mehreren Farbtemperaturen, Graukeil/Rauschkalibrierung bei mehreren Gains, Lens-Shading-Chart, ggf. Dunkelbild). [Annahme aus allgemeinem Wissen; Verfügbarkeit des Tools für Hobbyisten und Lizenz wurden **nicht** verifiziert, Rockchip gibt es meist nur über NDA/Support oder Distributoren]
- Für Nachtqualität (Kennzeichen) relevant sind Rauschmodelle für 2DNR/3DNR (bayer/YNR/CNR) je Gain; ohne Kalibrierung sind Defaults der IMX415-Vorlage ungeeignet. [Annahme]

**Quellen**
- https://github.com/Firefly-rk-linux-utils/external-camera_engine_rkaiq
- https://github.com/mixtile-rockchip/mixtile-sdk-linux-external-camera_engine_rkaiq
- https://github.com/iN1PE/imx585-zero3w/blob/main/NOTES.md

**Bewertung: rot (Nachtqualität) / gelb (nur „Bild kommt“).** Ein brauchbares Grundtuning ist per Vorlage machbar, ein gutes Nachttuning ist ohne Tuner-Tool nur Handarbeit am JSON.

**Unklar:** Existiert intern bei Radxa/Rockchip/Soho/Framos ein IMX585-IQ? Ist das Tuner-Tool beschaffbar? Alternative: Rohdaten (RAW) aufnehmen und Tuning/Entrauschen offline.

## 3. RK3588/RK3588S-ISP-Durchsatz
**Befund**
- Datenblatt-Zeile (RK3588): „48MP (2x 24MP) ISP with HDR and 3D NR support; multi-camera input“. [verifiziert, cnx-software; RK3588S-Modulspec Firefly: „Integrated 48MP ISP with HDR&3DNR“]
- Forlinx-Tabelle: „48M: 8064x6048@15 dual ISP“, „32M: 6528x4898@30 dual ISP“, „16M: 4672x3504@30 single ISP“. [verifiziert] Damit schafft ein einzelner ISP-Kern rechnerisch 16 MP x 30 = ca. 480 MP/s. 3x 8 MP (3856x2176) x 30 = ca. 250 MP/s gesamt (nur 3856x2176 = 8,4 MP je Sensor), also deutlich darunter; die Breite 3856 liegt unter dem Single-ISP-Limit 4672. [Rechnung: verifiziert/Annahme für Übertragung auf Echtbetrieb]
- Zwei ISP-Kerne, drei Kameras: Collabora bestätigt, dass VICAP Rohbilder in den Speicher schreiben kann und der ISP sie von dort holt, was mehrere Kameras pro ISP im Zeitmultiplex erlaubt (mit höherem Speicherbandbreitenbedarf und höherer Latenz). [verifiziert] Rockchip-Vendorkernel nutzt dafür `rkisp_vir0..n`/Readback. [Annahme/Wissen, hier nicht per Dokument belegt]
- Eingänge: Plattform kann 2x D-/C-PHY-Combo (4 Lane D-PHY 4,5 Gbps/Lane) + 4x 2-Lane D-PHY (2,5 Gbps/Lane) [verifiziert, Forlinx/cnx]. Drei Streams RAW12 4K30 = ca. 3 Gbit/s je Sensor, ca. 9 Gbit/s zusammen; auf einem 4-Lane-Combo-Port ca. 2,3 Gbps/Lane, machbar (D-PHY v2.0 4,5 Gbps/Lane). Die 2,5-Gbps-CSI-Ports wären zu knapp. [Rechnung]
- RK3588S vs. RK3588: Gleiche ISP-Angabe im Datenblatt; **S** hat weniger herausgeführte Interfaces (Firefly-Modul 3588SJD4: nur „1x MIPI CSI (4 Lane) oder 2x MIPI CSI (2 Lane)“ am Modul, plus 2x DC-PHY). Ob der CM5-Steckverbinder (Radxa) den DC-PHY-RX herausführt, ist hier **nicht** geprüft. [verifiziert für Firefly-Modul; CM5 Annahme offen]
- Echte Hinweise zu Grenzen: Auf dem RK3566-Port ist der ISP bei 4K ca. 21 fps die Grenze gewesen (ISP-Takt-Abhängigkeit); das ist ein anderer ISP (v2), aber zeigt, dass der Durchsatz taktabhängig ist. [verifiziert, anderer Chip]

**Quellen**
- https://www.cnx-software.com/2021/12/16/rockchip-rk3588-datasheet-sbc-coming-soon/
- https://www.forlinx.net/article_view_447.html
- https://planetcom.co.uk/firefly/specs/Core-3588SJD4%20-%20Specification.pdf
- https://www.collabora.com/news-and-blog/news-and-events/mainline-video-capture-and-camera-support-for-rockchip-rk3588.html
- https://www.forlinx.net/article_view_833.html (Multi-Kamera-Planung D-PHY/CSI2/RKCIF/ISP-Virtual-Node)

**Bewertung: gelb.** Rechnerisch ausreichend, aber 3 Kameras auf 2 Kernen mit HDR/3DNR sind nirgends als 3x 8MP30 belegt; Speicherbandbreite (RAW-Rückschreiben + NV12 + Encoder) muss gemessen werden. Das amtliche TRM/Camera Driver Guide wurde nicht gelesen (nicht öffentlich auffindbar; Rockchip-PDF-Link lieferte nichts).

**Unklar:** Wirklicher Max-Durchsatz im Zeitmultiplex; ob 3DNR bei 3 Streams noch läuft; Kernzuweisung; CM5-Pinbelegung der Kamera-PHYs.

## 4. MAX96724/MAX96712 und MAX96717 unter Rockchip-Kerneln
**Befund**
- Rockchip-BSP (`rockchip-linux/kernel` develop-6.1, identisch in Armbian/Radxa-Kernel): `drivers/media/i2c/maxim/local/maxim4c/` (Quad-Deserializer-Framework, Chip-IDs **MAX96712 und MAX96722**, kein MAX96724 im Treibercode) und `drivers/media/i2c/maxim/remote/` mit `max96717.c`, `max9295.c`, `max96715.c` plus mit den Serializern gekoppelten Sensortreibern (os04a10, ox03c10, ox01f10, sc320at u. a.). Zusätzlich `max96712.c`, `max96722.c`, `max96714.c`, `max96756.c`, `max9286.c`. [verifiziert per GitHub-API]
- Wichtig: Sensortreiber im Rockchip-GMSL-Design rufen selbst `remote_ser->ser_ops->ser_module_init()` auf, d. h. ein IMX585 braucht eine **Serializer-gekoppelte Variante** des Treibers. [verifiziert in os04a10.c; Folgerung für IMX585 ist Annahme]
- MAX96724 ist registernah zu MAX96712, aber im Rockchip-Code nicht eingetragen. [Annahme: Anpassung der Chip-ID/ggf. Register nötig; nicht getestet. Einfacher: MAX96712 verwenden, falls Platinenwahl noch offen]
- Mainline: Serie „media: i2c: add Maxim GMSL2/3 serializer and deserializer drivers“ von Cosmin Tanislav (v17, Sept. 2026) mit `maxim-serdes`, MAX96724-Treiber (deckt MAX96712/96724(F/R)) und MAX96717; noch nicht gemergt/unter Review. [verifiziert über Listenarchive] Mainline-rkisp3/RK3588-ISP fehlt aber weitgehend (Collabora: stripped-down Treiber für Upstreaming), daher Vendorkernel nötig. [verifiziert]
- Fertige RK3588+GMSL2-Produkte: **nicht gefunden** (Suche nach Firefly/Forlinx/e-con/Leopard/Seeed erfolgte ohne Treffer zu RK3588+GMSL2). Rockchip selbst liefert Referenzcode im BSP (siehe oben). [verifiziert: Suche ergebnislos; nicht ausgeschlossen, dass es nicht-indexierte gibt]

**Quellen**
- https://github.com/rockchip-linux/kernel/tree/develop-6.1/drivers/media/i2c/maxim
- https://github.com/rockchip-linux/kernel/blob/develop-6.1/drivers/media/i2c/maxim/local/maxim4c/maxim4c_drv.c
- https://github.com/rockchip-linux/kernel/blob/develop-6.1/drivers/media/i2c/maxim/remote/max96717.c
- https://lkml.iu.edu/2605.2/11114.html (MAX96724-Mainline-Patch v12), https://ratatoskr.run/lkml/2026/09/17538546/t (v17)

**Bewertung: gelb.** Framework und MAX96717-Serializer vorhanden (starker Pluspunkt), aber MAX96724 nicht eingetragen und IMX585 nicht als Remote-Sensor.

**Unklar:** Ob maxim4c mit 3 Sensoren über Virtual Channels auf einem 4-Lane-Port und rkcif-Zuordnung sauber läuft; Synchronisation (Frame-Sync); MAX96717 mit RAW12-Pixelpfad bei 4K30 (Bandbreite 6-Gbps-Link).

## 5. VPU-Encoder RK3588S
**Befund**
- „Real-time 8Kp30 encoding with H.265/H.264; multi-channel encoding supported at lower resolutions“ (RK3588) [verifiziert, cnx-software]; Forlinx: „Support up to 8K@30fps“, „Multi-channel encoder in parallel for less resolution“ [verifiziert]; Firefly-RK3588S-Modul: „8K@30fps encoding, support H.265 / H.264“ [verifiziert]. 3x 4K30 = 3x 8,3 MP x 30 ≈ 750 MP/s, was weniger als 8K30 (ca. 1000 MP/s) ist. [Rechnung] Zwei Encoder-Kerne (Annahme; hier nicht per Quelle bestätigt).

**Quellen**: oben (cnx-software, forlinx.net article_view_447, Firefly-Spec).

**Bewertung: grün** (Gesamtlast rechnerisch unter 8K30; nur Speicherbandbreite und MPP-Zero-Copy beachten, siehe Zero3W-Notiz zu DMA-BUF-Export).

**Unklar:** Echter 3x-4K30-Mehrkanalbetrieb mit Bitraten für Nachtbilder (hoher Rauschanteil).

## Gesamtrisiko
**Hoch (gelb-rot).** Hardware-Seite (ISP-Durchsatz, VPU, Lane-Bandbreite) wirkt tragfähig. Die großen Risiken sind Software: kein IMX585-Treiber im Rockchip-BSP (nur RK3566-Community-Port), kein IMX585-IQ-File (Nachtbild/Kennzeichen = Kalibrierung nötig, Tuner-Tool ungewiss), MAX96724 nicht im Rockchip-maxim4c (MAX96712/96722 ja) und IMX585-Treiber muss an die Rockchip-Serializer-Schnittstelle angepasst werden. Empfehlung: früh Fallback planen (RAW-Aufnahme mit Offline-Entrauschung, bzw. MAX96712 statt 96724) und per Tuner-Tool/Lieferantenanfrage klären.

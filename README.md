# Brother Firmware Watch – automatische Prüfung

Home-Assistant-Integration für Brother MFC-L2710DW. Sie prüft regelmäßig die offizielle Brother-Downloadseite und zeigt den dort veröffentlichten Firmware-Updater-Stand (Datum/Versionskennung) an.

**Wichtige Einschränkung:** Brother veröffentlicht in der Downloadübersicht nicht zwingend die tatsächliche Firmware-Buildnummer des Druckers. Die Integration kann daher automatisch Änderungen am offiziellen Firmware-Download erkennen, aber nicht zuverlässig bestätigen, dass die installierte Drucker-Firmware älter ist als die Firmware, die der Updater nach einer Geräteprüfung anbietet. Die Integration lädt keine Firmware herunter und installiert sie nicht.

## Installation
1. ZIP entpacken.
2. Ordner `custom_components/brother_firmware_watch` nach `/config/custom_components/brother_firmware_watch` kopieren.
3. Home Assistant neu starten.
4. Einstellungen → Geräte & Dienste → Integration hinzufügen → **Brother Firmware Watch**.
5. Modell auswählen: MFC-L2710DW. Standardmäßig wird die offizielle Brother-Downloadseite für die USA verwendet, weil die Seite dort einen Firmware-Updater-Stand anzeigt. Du kannst die Region/URL bei Bedarf ändern.

## Quellen
- Deutschland: https://support.brother.com/g/b/downloadlist.aspx?c=de&lang=de&os=10018&prod=mfcl2710dw_us_eu_as
- USA: https://support.brother.com/g/b/downloadlist.aspx?c=us&lang=en&os=134&prod=mfcl2710dw_us_eu_as

## Entitäten
- `sensor.brother_mfc_l2710dw_firmware_download` – erkannter Firmware-Updater-Stand
- `sensor.brother_mfc_l2710dw_firmware_release_date` – Veröffentlichungsdatum
- `update.brother_mfc_l2710dw_firmware` – Update-Entität; meldet neue Veröffentlichungen gegenüber dem zuletzt gespeicherten Stand. Das ist **keine bestätigte Prüfung gegen die installierte Drucker-Firmware**.

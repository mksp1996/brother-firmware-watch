# Brother Firmware Watch

Home-Assistant-/HACS-Integration für den Brother MFC-L2710DW. Die Integration prüft alle 24 Stunden den tatsächlichen MAIN-Firmware-Stand beim Brother-Firmware-Dienst. Sie verwendet **keine Downloadseiten-HTML-Abfrage** und lädt oder installiert keine Firmware.

## v0.3.0 – Wechsel des Abfragedienstes

Version 0.2.0 konnte auf der Brother-Downloadseite mit HTTP 403 scheitern und kannte nur den Veröffentlichungsstand des Updateprogramms. Version 0.3.0 verwendet den vom Brother-Updateprogramm bekannten Firmware-Metadatendienst `firmverup.brother.co.jp`. Diese Schnittstelle ist nicht öffentlich dokumentiert. Sie kann sich ändern oder bestimmte Modellauskünfte ablehnen.

- Neueste MAIN-Firmware als Sensor
- Installierte MAIN-Firmware und Update-Status als Home-Assistant-Update-Entität
- Diagnose-Sensor für Abfragefehler und letzte Prüfung
- Fehlgeschlagene Anfragen blockieren die Einrichtung nicht; bei Fehler ist der Update-Status nicht verfügbar, statt fälschlich aktuell zu melden.

## Installation über HACS

1. HACS > Benutzerdefinierte Repositories öffnen.
2. `https://github.com/mksp1996/brother-firmware-watch` hinzufügen; Kategorie **Integration**.
3. Brother Firmware Watch herunterladen und Home Assistant neu starten.
4. Einstellungen > Geräte & Dienste > Integration hinzufügen > Brother Firmware Watch.

**Upgrade von v0.2.0:** In HACS bei Brother Firmware Watch erneut herunterladen, die neueste Version (ggf. `main`) auswählen und Home Assistant neu starten. Der bestehende Eintrag bleibt gültig. Die alte URL wird ignoriert. Der vorherige Veröffentlichungsdatum-Sensor ist nicht mehr relevant und kann gegebenenfalls aus der Entitätsverwaltung entfernt werden.

## Konfiguration

- Modell: `MFC-L2710DW`.
- Regionscode (SPEC): `0A03` (Deutschland). Andere Regionen und Modelle können abweichen; nur die korrekte regionale Gerätevariante verwenden.
- Installierte Firmware: Feld leer lassen, wenn bereits die native Brother-Integration eingerichtet ist. Brother Firmware Watch liest den Firmware-Stand aus dem Home-Assistant-Geräteregister, sofern genau ein passendes Brother-Gerät eine vollständige MAIN-Buildnummer liefert.
- Wenn die installierte Version nicht automatisch verfügbar ist, die vollständige Buildnummer über die Optionen der Integration eintragen. Das Feld nach Firmware-Updates ggf. aktualisieren oder wieder leeren. Bei automatischer Erkennung muss die native Brother-Integration die Firmware-Angabe aktuell halten.

Ohne installierte Firmware versucht die Integration die neueste Version zu ermitteln, meldet jedoch keinen bestätigten Update-Status. Bei vorhandener Firmware wertet sie die Antwort des Brother-Diensts aus, statt die Buildstrings lexikografisch zu vergleichen.

## Manuell neu prüfen

Integration neu laden oder in den Entwicklerwerkzeugen die Aktion `homeassistant.update_entity` für den Firmware-Prüfstatus ausführen.

## Datenschutz und Grenzen

Die Anfrage an den Brother-Dienst enthält Druckermodell, Regionscode und die installierte Firmware-Buildnummer (oder eine generische Vergleichsversion), aber weder Drucker-IP noch Seriennummer, Zugangsdaten oder Druckinhalte. TLS-Zertifikate werden geprüft; Weiterleitungen werden nicht verfolgt. Es werden ausschließlich Metadaten abgefragt. Keine Firmware-Dateien werden heruntergeladen oder installiert.

Das Protokoll wurde mit lokalen Testantworten geprüft. Ein Live-Test mit einem echten Drucker und dem Brother-Dienst steht noch aus.

## Quellen

- [Offizielle Brother-Supportseite](https://support.brother.com/g/b/producttop.aspx?c=de&lang=de&prod=mfcl2710dw_us_eu_as)
- [Beobachtetes Protokoll für MFC-L2710DW](https://mroach.com/2021/10/changing-brother-mfc-language/)
- [Unabhängige Implementierung und Statuscodes](https://github.com/CauldronDevelopmentLLC/oh-brother)

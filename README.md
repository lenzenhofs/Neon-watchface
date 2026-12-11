# Neon Pulse – Watchface für die Pixel Watch 4

Digitales Watchface im offiziellen **Watch Face Format** (WFF v2). Die Pixel Watch 4 läuft mit Wear OS 6 und nimmt nur noch Watchfaces in diesem Format an. Es läuft auch auf der Pixel Watch 2 und 3, sobald dort Wear OS 5 installiert ist.

![Vorschau](watchface/src/main/res/drawable-nodpi/preview.png)

## Was drauf ist

| Bereich | Anzeige | Antippen öffnet |
|---|---|---|
| Außenring | Sekunden: die Striche leuchten nacheinander auf, dazu ein Punkt | – |
| Oben | Datum (z. B. FR. 11. DEZ.) | **Kalender-App deiner Wahl**, z. B. Business Kalender (ab Werk: Standard-Kalender) |
| Darunter | Wetter: Icon, aktuelle Temperatur, Höchst-/Tiefstwert | **Wetter-App** (einmalig einstellen, siehe unten) |
| Mitte | Uhrzeit groß, **Sekunden** in der Akzentfarbe | – |
| Kreis links | **Puls** (Komplikation, Standard: Herzfrequenz) | Pulsmessung |
| Kreis Mitte | **Schritte** mit Ring für den Fortschritt zum Tagesziel | Schritte-App (Fitbit) |
| Kreis rechts | **Akku** in %, Ring grün, gelb mit Blitz beim Laden, rot ab 20 % | Akkustatus |
| Unten links | Shortcut, frei wählbar (Standard: Sonnenauf-/untergang) | gewählte App |
| Unten Mitte | Shortcut, frei wählbar (Standard: App-Verknüpfung, z. B. Fitbit/Health) | gewählte App |
| Unten rechts | Shortcut, frei wählbar (Standard: ungelesene Mitteilungen) | gewählte App |

**Anpassen auf der Uhr:** Zifferblatt lange drücken → *Anpassen*:
- **Akzentfarbe:** Cyan, Limette, Orange, Magenta, Eisweiß
- **Wetter antippen** (einmalig): Im Editor das Feld auf der Wetterzeile auswählen („Wetter (Tippen öffnet App)“) und dort die Komplikation **„Wetter“ der Wetter-App** wählen. Die Wetteranzeige bleibt gleich, Antippen öffnet danach die Wetter-App.
- **Kalender-App fürs Datum** (einmalig): Im Editor das Feld auf dem Datum auswählen („Datum (Tippen öffnet Kalender-App)“) und eine Komplikation von **Business Kalender** wählen. Das Datum sieht weiterhin gleich aus, Antippen öffnet dann Business Kalender. Ab Werk steht dort „Nächster Termin“ des Systems, der den Standard-Kalender öffnet.
- **Komplikationen:** Puls, Schritte und die beiden Shortcuts lassen sich auf jede App und jede Komplikation umstellen, z. B. Wetter, Timer, Stoppuhr, Google Wallet oder Spotify.

> **Hinweis:** Auf der Pixel Watch 4 (Wear OS 6) lässt sich *Anpassen* bei selbst installierten Zifferblättern nicht benutzen. Das betrifft auch Googles offizielles Beispiel-Zifferblatt, vorinstallierte Zifferblätter funktionieren. Die Einstellungen werden deshalb fest in `tools/build_watchface.py` (`DEFAULTS`) gesetzt: aktuell Eisweiß und Warp-Animation.

**Weitere Einstellungen im Editor** (Zifferblatt lange drücken → *Anpassen*):

| Einstellung | Optionen |
|---|---|
| Bewegungseffekt | **Ring dreht und lädt auf** (Handgelenk drehen dreht den äußeren Ring bis 20° mit; bei schnellen Bewegungen und starkem Drehen leuchtet der Ring in der Akzentfarbe auf) · **Ring dreht mit** · **Parallax** (Ring und Uhrzeit verschieben sich gegeneinander, Lichtschein wandert übers Glas) · **Parallax stark** · **Aus** |
| Weck-Animation | **Cockpit** (Sekundenstriche leuchten reihum auf wie beim Tacho-Selbsttest) · **Warp** (Lichtstreifen schießen aus der Mitte) · **Aus** |
| Always-on: Uhrzeit | **Gedimmt** · **Umriss** (nur die Kontur, besonders stromsparend) · **Akzentfarbe** |
| Always-on: Anzeige | **Uhrzeit und Datum** · **Plus Akku und Wetter** · **Nur Uhrzeit** |
| Always-on: Minutenring | an / aus |

Im Always-on-Modus werden Sekunden, Kreise und Shortcuts immer ausgeblendet; Sekunden zeigt Wear OS im Ruhemodus ohnehin nicht an. Die Animation läuft beim Aufwachen etwa 0,7 Sekunden in der Akzentfarbe, die Frames erzeugt `tools/make_icons.py`.

Jede Einstellung und jede Option hat ein eigenes Symbol (`opt_*.png`, ebenfalls aus `tools/make_icons.py`). Ohne Symbole rendert der Editor für jede Option eine komplette Vorschau des Zifferblatts und blieb dabei auf „Wird geladen“ hängen.

## Installation (einmalig etwa 20 Minuten)

Ein Watchface ist eine kleine App. Ohne Play Store kommt sie per **Android Studio** und WLAN-Debugging auf die Uhr.

1. **Android Studio** installieren: <https://developer.android.com/studio>.
2. In Android Studio *Open* wählen und diesen Ordner `NeonPulseWatchFace` öffnen. Gradle lädt beim ersten Mal SDK und Plugins (das dauert ein paar Minuten). Wenn nach einem fehlenden SDK gefragt wird, auf *Install* klicken.
3. **Auf der Uhr die Entwickleroptionen einschalten:** *Einstellungen → System → Info → Versionen* und **7× auf „Build-Nummer“ tippen**.
4. *Einstellungen → Entwickleroptionen*: **ADB-Debugging** und **Debugging über WLAN** einschalten. Uhr und Computer müssen im selben WLAN sein.
5. *Debugging über WLAN → Neues Gerät koppeln*: Die Uhr zeigt einen Code sowie IP und Port an.
6. In Android Studio *Device Manager → Pair Devices Using Wi-Fi → Pair using pairing code*. Alternativ im Terminal:
   ```bash
   adb pair 192.168.x.x:PORT          # Port und Code vom Kopplungsbildschirm
   adb connect 192.168.x.x:PORT       # Port vom Hauptbildschirm "Debugging über WLAN"
   ```
7. Installieren: oben in Android Studio die Run-Konfiguration **watchface** und die Uhr auswählen, dann ▶ drücken. Oder im Terminal:
   ```bash
   ./gradlew :watchface:installDebug
   ```
   Falls Android Studio „Default Activity not found“ meldet: *Edit Configurations → Launch: Nothing*. Ein Watchface hat keine Activity, das ist normal.
8. Auf der Uhr das Zifferblatt lange drücken, nach rechts wischen, **„+“** antippen und **Neon Pulse** auswählen.

Beim ersten Start fragt die Uhr eventuell nach dem Zugriff auf Puls- und Aktivitätsdaten. Hier bitte **Erlauben** wählen.

## Updates

Jede Version auf GitHub (Release „latest“, Datei `NeonPulse.apk`) ist mit demselben festen Schlüssel (`watchface/neonpulse.keystore`) signiert und hat eine höhere Versionsnummer. Neue Versionen lassen sich deshalb **einfach drüber installieren**, z. B. mit Bugjaeger oder Wear Installer 2, ohne vorher zu deinstallieren. Die Einstellungen bleiben dabei erhalten.

Nur **einmalig** beim Wechsel von einer älteren Version (vor dem festen Schlüssel) muss die alte Version deinstalliert werden: `pm uninstall de.neonpulse.watchface`.

Das Repo ist öffentlich, der Schlüssel ist also nicht geheim. Für ein privat installiertes Zifferblatt ist das unkritisch, da eine fremde Version trotzdem erst per ADB auf die Uhr gebracht werden müsste.

## Selbst ändern

Die Datei `watchface/src/main/res/raw/watchface.xml` wird erzeugt. Änderungen bitte im Skript vornehmen:

```bash
python3 tools/make_icons.py         # Icons neu zeichnen (braucht Pillow)
python3 tools/build_watchface.py    # watchface.xml neu erzeugen
python3 preview/build_preview.py    # Vorschau-Seite preview/index.html neu bauen
```

- Farben der Themes: `THEMES` oben in `tools/build_watchface.py`
- Standard-Apps der Shortcuts: die Aufrufe von `slot(3, …)` und `slot(4, …)` in `build()`. Möglich sind z. B. `NEXT_EVENT`, `WORLD_CLOCK`, `SUNRISE_SUNSET`, `UNREAD_NOTIFICATION_COUNT`, `DAY_OF_WEEK` und `APP_SHORTCUT`.
- `preview/index.html` im Browser öffnen: Live-Vorschau mit Farbwahl und Always-on-Modus.

## Gut zu wissen

- **Warum die Wetter-App über eine Komplikation geöffnet wird:** Das Watch Face Format kann direkt nur feste System-Apps öffnen (Kalender, Wecker, Akku, Puls, Telefon, Nachrichten, Musik, Einstellungen). Eine Komplikation öffnet beim Antippen dagegen immer die App, von der sie stammt. Eine Voreinstellung ab Werk ginge nur mit dem genauen internen Namen der Wetter-Komplikation. Den kannst du mit `adb shell pm list packages | grep -i weather` herausfinden. Danach lässt er sich in `weather_slot()` bzw. `date_slot()` als `primaryProvider` eintragen.
- **Wetter** kommt vom Wetterdienst des Systems. Bleibt die Anzeige bei „--°“, einmal die Wetter-App auf der Uhr öffnen und den Standortzugriff erlauben.
- **Schritte-Ring:** Wenn die Schritte-Komplikation keinen eigenen Fortschritt mitliefert, zeigt der Ring den Tageszielwert des Systems (`STEP_PERCENT`). Stellst du den mittleren Kreis auf etwas anderes als Schritte um, zeigt der Ring in diesem Fall trotzdem den Schritte-Fortschritt.
- Die XML-Datei wurde gegen die offiziellen WFF-Schemas von Google geprüft. Ein Test auf einer echten Uhr steht noch aus. Sollte etwas verrutscht aussehen, lassen sich die Positionen in `tools/build_watchface.py` leicht anpassen.

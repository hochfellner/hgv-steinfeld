# Webseite Heimgartenverein Steinfeld

Statische Webseite: reines HTML/CSS/JS, ohne Baukasten und ohne Datenbank.
Sie läuft auf jedem Webspace und kostenlos auf **GitHub Pages**.

## Inhalt

| Datei / Ordner | Zweck |
|---|---|
| `index.html` | Startseite (Anlage, Gartenjahr, Termine, Feste, Chronik, Vorstand, Kontakt) |
| `mitglied-werden.html` | Online-Aufnahmeansuchen |
| `impressum.html`, `datenschutz.html`, `404.html` | Rechtliches und Fehlerseite |
| `assets/js/termine.js` | **Termine pflegen** (siehe unten) |
| `assets/img/` | optimierte Bilder (WebP), Logo als SVG |
| `assets/docs/` | Statuten und Gartenordnung als PDF |
| `mitglied_werden/`, `willkommen/` | Weiterleitungen von den alten ClubDesk-Adressen |
| `CNAME` | Domain für GitHub Pages |
| `_werkzeuge/bilder-erzeugen.sh` | erzeugt die Webbilder aus den Originalfotos neu (wird nicht veröffentlicht) |

## Lokal ansehen

```bash
cd neue-website
python3 -m http.server 8000
# dann im Browser: http://localhost:8000
```
(Bitte über den Server öffnen, nicht per Doppelklick: sonst zeigt der Browser das Logo nicht an.)

## Termine und Vorstand: kommen automatisch aus ClubDesk

Eine GitHub Action (`.github/workflows/clubdesk.yml`, Skript `_werkzeuge/clubdesk_abruf.py`) läuft **täglich** und
- übernimmt die **Termine** aus dem ClubDesk-Kalender (iCal-Feed) nach `assets/js/termine.js`.
  Titel, Zeit, Ort und **Beschreibung** werden in ClubDesk gepflegt. Ohne Ort steht „Vereinshaus, Eckertstraße 9“.
- übernimmt den **Vorstand** (Kontaktliste auf der ClubDesk-Startseite) in `index.html`,
  zwischen `<!-- CLUBDESK:VORSTAND -->` und `<!-- /CLUBDESK:VORSTAND -->`. Die Funktionsbezeichnungen kommen so, wie sie in ClubDesk stehen.
  Die **Vereins-E-Mail** (`vorname.nachname@hgv-steinfeld.at`) wird mitübernommen, wenn sie im ClubDesk-Block „Kontakt-Liste“
  als Feld „E-Mail Verein“ angezeigt wird. Übernommen werden nur Adressen mit `@hgv-steinfeld.at`, nie private Adressen.
- prüft, ob das **ClubDesk-Aufnahmeformular** noch dieselben Felder hat, an die `mitglied-werden.html` sendet.

Schlägt etwas fehl, schickt GitHub eine E-Mail. Dann sind die alten Daten weiter online, es wird nichts gelöscht.
Sofort ausführen: im Repository unter **Actions → ClubDesk-Abgleich → Run workflow**.
Die ClubDesk-Adresse ist `https://hgvsteinfeld.clubdesk.com`. Abweichend lässt sie sich unter
**Settings → Secrets and variables → Actions → Variables** als `CLUBDESK_URL` setzen.

## Veröffentlichen auf GitHub Pages

1. Auf github.com ein neues, öffentliches Repository anlegen, z. B. `hgv-steinfeld`.
2. Den Inhalt dieses Ordners hochladen:
   ```bash
   cd neue-website
   git init && git add . && git commit -m "Neue Webseite"
   git branch -M main
   git remote add origin https://github.com/hochfellner/hgv-steinfeld.git
   git push -u origin main
   ```
3. Im Repository unter **Settings → Pages**: Source „GitHub Actions“. Der Workflow `.github/workflows/clubdesk.yml`
   veröffentlicht die Seite bei jeder Änderung und täglich nach dem ClubDesk-Abgleich (ohne `_werkzeuge/` und README).
4. **Keine** Custom domain eintragen (siehe „Domain: bleibt bei ClubDesk“).

## Domain: bleibt bei ClubDesk

**Entscheid (9. 12. 2026):** Die Vereinsseite unter `hgv-steinfeld.at` bleibt bei **ClubDesk**. Sie bekommt dort
das neue Aussehen (Nachbau: `_werkzeuge/clubdesk_nachbau.py`, `_werkzeuge/clubdesk-design.css`). Domain, DNS (Nameserver `ns1–3.dns-zonen.ch`)
und E-Mail bleiben unverändert bei ClubDesk, eine DNS-Umstellung ist nicht nötig (ClubDesk-Ticket 265361).

Diese GitHub-Seite läuft nur unter `https://hochfellner.github.io/hgv-steinfeld/` und dient als Vorlage für den
ClubDesk-Nachbau. **Unter Settings → Pages keine Custom domain eintragen:** Die Domain zeigt auf ClubDesk.

Falls die Seite doch einmal zu GitHub umziehen soll, liefert ClubDesk die E-Mail-Einträge
(MX `mx0`/`mx1.clubdesk.com`, SPF, DKIM `cd0`/`cd1._domainkey`, DMARC). Dann alle Einträge zuerst beim Registrar anlegen,
danach die Nameserver umstellen. ClubDesk entfernt die alte Zone erst einen Tag später, damit keine Mails verloren gehen.

## Aufnahmeansuchen

`mitglied-werden.html` erklärt den Ablauf. Der Knopf „Zum Online-Ansuchen“ führt zum **ClubDesk-Formular**
`https://hgvsteinfeld.clubdesk.com/mitglied_werden`. Die Ansuchen landen in ClubDesk unter
**Dokumente → Vorstand → Aufnahmeansuchen** (Tabelle „aufnahmeansuchen“). Diese Tabelle sieht nur der Vorstand.

Ein eigenes Formular, das direkt an ClubDesk sendet, ist nicht möglich: ClubDesk schützt das Formular mit einem Captcha (ALTCHA),
das nur auf der ClubDesk-Seite selbst funktioniert. Der fertige Entwurf liegt in `_werkzeuge/formular-direkt-zu-clubdesk.html`,
falls ClubDesk das einmal erlaubt.

### Design der ClubDesk-Seiten
Damit die ClubDesk-Seiten wie die neue Webseite aussehen, erzeugt `_werkzeuge/clubdesk_nachbau.py` zwei Stylesheets,
die in ClubDesk unter **Web-Dateien** hochgeladen werden (gleichnamige Datei ersetzen):
- `_werkzeuge/clubdesk-nachbau/hgv.css` – Grunddesign der neuen Seite (aus `assets/css/style.css`)
- `_werkzeuge/clubdesk-nachbau/custom.css` – Anpassungen an ClubDesk (aus `_werkzeuge/clubdesk-design.css`, nur dort ändern)

Dazu kommt `_werkzeuge/clubdesk-nachbau/hgv.js` (Diashow, Kopfzeile, Login im Handy-Menü, Formularhilfen), eingebunden im
Code-Fragment **BODY-Ende**.

Im Code-Fragment **Webseite → Einstellungen → Optionen → Code-Fragmente → HEAD-Ende** stehen nur noch die Verweise
darauf, Beschreibung/Vorschaudaten für Suchmaschinen und WhatsApp sowie das Vereins-Favicon (`_werkzeuge/clubdesk-nachbau/head-ende.html`). Dank `?v={{lastWwwFilesChange}}`
laden Browser nach jedem Hochladen automatisch die neue Fassung – das HEAD-Ende muss dafür nicht mehr geändert werden.
Sicherung des Stands vor dem Logo-/Favicon-Update: `_werkzeuge/clubdesk-nachbau/sicherung-head-ende-2026-12-10.html`.
Die Schriften lädt die ClubDesk-Seite aus den ClubDesk-Web-Dateien (`/clubdesk/wwwfiles/`).

## Bilder austauschen oder ergänzen

Neue Fotos in `_werkzeuge/bilder-erzeugen.sh` eintragen und das Skript ausführen (benötigt ImageMagick).
Das Skript erzeugt verkleinerte WebP-Dateien in `assets/img/`. Danach den Bildnamen in `index.html` verwenden.

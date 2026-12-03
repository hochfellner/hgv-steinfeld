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
4. Unter **Custom domain** `hgv-steinfeld.at` eintragen. Bei Veröffentlichung über GitHub Actions reicht die Datei `CNAME` dafür nicht.
   Nach der DNS-Umstellung **Enforce HTTPS** aktivieren.

## Domain: Webseite bei GitHub, E-Mail weiter über ClubDesk

Webseite und E-Mail laufen über **getrennte DNS-Einträge**:

| Typ | Name | Wert | Wofür |
|---|---|---|---|
| A | `@` | 185.199.108.153 | Webseite (GitHub) |
| A | `@` | 185.199.109.153 | Webseite (GitHub) |
| A | `@` | 185.199.110.153 | Webseite (GitHub) |
| A | `@` | 185.199.111.153 | Webseite (GitHub) |
| CNAME | `www` | `hochfellner.github.io` | Webseite (GitHub) |
| MX / TXT | `@` | **unverändert lassen** | E-Mail über ClubDesk |

So gehen Sie vor:
1. In ClubDesk die eigene Domain **nur noch für E-Mail** verwenden und die Webseite dort abmelden.
   ClubDesk bietet „nur Webseite“, „nur E-Mail“ oder beides an.
2. Beim **Domain-Registrar** (wo hgv-steinfeld.at gekauft wurde) die bisherigen A- und CNAME-Einträge
   der Webseite durch die Werte oben ersetzen. **MX- und TXT-Einträge (SPF/DKIM) nicht anfassen.**
3. Die Umstellung kann bis zu 24–48 Stunden dauern. Danach eine Test-Mail an die Vereinsadresse schicken.

Tipp: Vor der Umstellung einen Screenshot der bestehenden DNS-Einträge machen.

**Ist-Stand (geprüft am 2. 12. 2026):** Die Nameserver der Domain sind `ns1–3.dns-zonen.ch`, also die von ClubDesk.
Die DNS-Einträge werden deshalb **in ClubDesk** geändert, nicht beim Registrar. Es sei denn, man wechselt die Nameserver.

| Typ | Name | Wert heute |
|---|---|---|
| A | `@` | 5.148.169.160 (ClubDesk-Webseite) → wird ersetzt |
| CNAME | `www` | hgv-steinfeld.at → wird `hochfellner.github.io` |
| MX | `@` | 1 mx0.clubdesk.com, 1 mx1.clubdesk.com → **bleibt** |
| TXT | `@` | v=spf1 redirect=_spf.clubdesk.com → **bleibt** |

## Aufnahmeansuchen

`mitglied-werden.html` erklärt den Ablauf. Der Knopf „Zum Online-Ansuchen“ führt zum **ClubDesk-Formular**
`https://hgvsteinfeld.clubdesk.com/mitglied_werden`. Die Ansuchen landen in ClubDesk unter
**Dokumente → Vorstand → Aufnahmeansuchen** (Tabelle „aufnahmeansuchen“). Diese Tabelle sieht nur der Vorstand.

Ein eigenes Formular, das direkt an ClubDesk sendet, ist nicht möglich: ClubDesk schützt das Formular mit einem Captcha (ALTCHA),
das nur auf der ClubDesk-Seite selbst funktioniert. Der fertige Entwurf liegt in `_werkzeuge/formular-direkt-zu-clubdesk.html`,
falls ClubDesk das einmal erlaubt.

### Design der ClubDesk-Seiten
Damit die ClubDesk-Seiten wie die neue Webseite aussehen, steht in ClubDesk unter
**Webseite → Einstellungen → Optionen → Code-Fragmente → HEAD-Ende** der Inhalt von
`_werkzeuge/clubdesk-design.css`, eingefasst in `<style>` und `</style>`. Bei Änderungen dort ersetzen.
Die Schriften lädt die ClubDesk-Seite von `hgv-steinfeld.at`. Bis die Domain auf GitHub zeigt, erscheinen Ersatzschriften.

## Bilder austauschen oder ergänzen

Neue Fotos in `_werkzeuge/bilder-erzeugen.sh` eintragen und das Skript ausführen (benötigt ImageMagick).
Das Skript erzeugt verkleinerte WebP-Dateien in `assets/img/`. Danach den Bildnamen in `index.html` verwenden.

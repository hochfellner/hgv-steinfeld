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
| `assets/docs/` | Statuten, Gartenordnung und Aufnahmeansuchen als PDF |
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

## Termine pflegen

In `assets/js/termine.js` einen Block kopieren und Datum/Text anpassen.
Vergangene Termine blendet die Seite automatisch aus. Jeder Termin hat einen Knopf „In den Kalender“.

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
3. Im Repository unter **Settings → Pages**: Source „Deploy from a branch“, Branch `main`, Ordner `/ (root)`.
4. Unter **Custom domain** steht dann `hgv-steinfeld.at` (aus der Datei `CNAME`). Nach der DNS-Umstellung **Enforce HTTPS** aktivieren.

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

## Aufnahmeansuchen: Versand

Standardmäßig öffnet „Ansuchen absenden“ das E-Mail-Programm der Bewerberin bzw. des Bewerbers.
Die Mail ist an hgv-steinfeld@gmx.at adressiert und bereits ausgefüllt.
Dafür ist kein Fremddienst nötig.

Wenn die Formulare direkt (ohne E-Mail-Programm) ankommen sollen:
1. Ein kostenloses Konto bei einem Formular-Dienst anlegen, z. B. [Formspree](https://formspree.io).
   Die Formulare an hgv-steinfeld@gmx.at weiterleiten lassen.
2. Die Formular-Adresse in `mitglied-werden.html` bei `data-endpoint="…"` eintragen.
3. Den Dienst in `datenschutz.html` unter „Aufnahmeansuchen“ ergänzen.

## Bilder austauschen oder ergänzen

Neue Fotos in `_werkzeuge/bilder-erzeugen.sh` eintragen und das Skript ausführen (benötigt ImageMagick).
Das Skript erzeugt verkleinerte WebP-Dateien in `assets/img/`. Danach den Bildnamen in `index.html` verwenden.

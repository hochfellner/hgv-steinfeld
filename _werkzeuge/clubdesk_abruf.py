#!/usr/bin/env python3
"""
Täglicher Abgleich mit ClubDesk (läuft als GitHub Action, siehe .github/workflows/clubdesk.yml).

1. Termine:   holt den öffentlichen iCal-Kalender von ClubDesk  -> assets/js/termine.js
2. Vorstand:  liest die Kontaktliste der ClubDesk-Seite          -> Block in index.html
3. Formular:  prüft, ob die ClubDesk-Seite „Mitglied werden“ erreichbar ist (dorthin führt der Knopf
              auf mitglied-werden.html). Wenn nicht: Fehler -> GitHub schickt eine E-Mail.

Nur Python-Standardbibliothek. Lokal testen:  python3 _werkzeuge/clubdesk_abruf.py
"""
import html
import json
import os
import re
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CLUBDESK_URL = os.environ.get("CLUBDESK_URL", "https://hgvsteinfeld.clubdesk.com").rstrip("/")
VORSTAND_PFAD = os.environ.get("VORSTAND_PFAD", "/")
FORMULAR_PFAD = "/mitglied_werden"
ICAL_URL = os.environ.get(
    "ICAL_URL",
    "https://calendar.clubdesk.com/clubdesk/ical/57093/1000014/"
    "djEtrrq2VTda20p3E5MmucxPWaOEwA69c68sxgIhNAURoik=/basic.ics",
)
STANDARD_ORT = "Vereinshaus, Eckertstraße 9"

fehler = []


def laden(url):
    req = urllib.request.Request(url, headers={"User-Agent": "hgv-steinfeld-website-sync"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def schreiben(pfad, inhalt):
    alt = pfad.read_text(encoding="utf-8") if pfad.exists() else None
    if alt != inhalt:
        pfad.write_text(inhalt, encoding="utf-8")
        print(f"  aktualisiert: {pfad.relative_to(ROOT)}")
    else:
        print(f"  unverändert:  {pfad.relative_to(ROOT)}")


# --------------------------------------------------------------------------- Termine
def ical_text(s):
    return (s.replace("\\n", "\n").replace("\\N", "\n").replace("\\,", ",")
             .replace("\\;", ";").replace("\\\\", "\\")).strip()


def ical_zeit(wert):
    wert = wert.rstrip("Z")
    if "T" in wert:
        return datetime.strptime(wert[:15], "%Y%m%dT%H%M%S").strftime("%Y-%m-%dT%H:%M")
    return datetime.strptime(wert[:8], "%Y%m%d").strftime("%Y-%m-%dT00:00")


def termine():
    print("Termine …")
    roh = laden(ICAL_URL)
    if "BEGIN:VCALENDAR" not in roh:
        raise RuntimeError("Kalender-Feed liefert keinen iCal-Inhalt")
    roh = re.sub(r"\r?\n[ \t]", "", roh)  # gefaltete Zeilen zusammenfügen
    liste = []
    for block in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", roh, re.S):
        f = {}
        for zeile in block.strip().splitlines():
            if ":" not in zeile:
                continue
            k, v = zeile.split(":", 1)
            f[k.split(";")[0].upper()] = v
        if "DTSTART" not in f:
            continue
        start = ical_zeit(f["DTSTART"])
        liste.append({
            "titel": ical_text(f.get("SUMMARY", "Termin")),
            "start": start,
            "ende": ical_zeit(f["DTEND"]) if "DTEND" in f else start,
            "ort": ical_text(f.get("LOCATION", "")) or STANDARD_ORT,
            "text": ical_text(f.get("DESCRIPTION", "")),
        })
    liste.sort(key=lambda t: t["start"])
    js = ("/* Automatisch erzeugt aus dem ClubDesk-Kalender – NICHT VON HAND ÄNDERN.\n"
          "   Termine bitte in ClubDesk pflegen (Titel, Zeit, Ort, Beschreibung).\n"
          "   Die Webseite übernimmt sie einmal täglich. */\n\n"
          "window.HGV_TERMINE = " + json.dumps(liste, ensure_ascii=False, indent=2) + ";\n")
    schreiben(ROOT / "assets/js/termine.js", js)


# --------------------------------------------------------------------------- Vorstand
def schoener_name(n):
    # "Ernst ZECHNER" -> "Ernst Zechner" (auch Doppelnamen mit Bindestrich)
    return " ".join("-".join(t.capitalize() if t.isupper() and len(t) > 1 else t for t in w.split("-"))
                    for w in n.split())


# Vereins-E-Mail-Adressen (ClubDesk-Feld „E-Mail Verein“, leitet an die private Adresse weiter).
# Die öffentliche ClubDesk-Seite zeigt sie nicht, daher stehen sie hier.
# Neues Vorstandsmitglied: Zeile ergänzen (Name so, wie er auf der Webseite steht).
# Fehlt jemand, erscheint bei ihm einfach keine Adresse.
VEREINS_MAIL = {
    "Ernst Zechner": "ernst.zechner@hgv-steinfeld.at",
    "Stefan Peserl": "stefan.peserl@hgv-steinfeld.at",
    "Heimo Scheikl": "heimo.scheikl@hgv-steinfeld.at",
    "Renate Braunegg": "renate.braunegg@hgv-steinfeld.at",
    "Wolfgang Horvath": "wolfgang.horvath@hgv-steinfeld.at",
    "Claudia Zechner": "claudia.zechner@hgv-steinfeld.at",
    "Walter Hochfellner": "walter.hochfellner@hgv-steinfeld.at",
    "Christian Skaper": "christian.skaper@hgv-steinfeld.at",
}


def vorstand():
    print("Vorstand …")
    seite = laden(CLUBDESK_URL + VORSTAND_PFAD)
    namen = re.findall(r'cd-tile-v-main-heading">(.*?)</div>', seite, re.S)
    rollen = re.findall(r'cd-tile-v-main-subheading">(.*?)</div>', seite, re.S)
    if not namen or len(namen) != len(rollen):
        raise RuntimeError(f"Vorstandsliste nicht gefunden auf {CLUBDESK_URL + VORSTAND_PFAD}")
    zeilen = []
    for n, r in zip(namen, rollen):
        name = schoener_name(html.unescape(re.sub("<[^>]+>", "", n)).strip())
        rolle = html.unescape(re.sub("<[^>]+>", "", r)).strip()
        rolle = re.sub(r"\s*\(Vorstand\)\s*$", "", rolle)
        kuerzel = "".join(w[0] for w in name.split()[:1] + name.split()[-1:]).upper()
        zeilen.append(
            f'      <div class="person"><div class="person__avatar" aria-hidden="true">{html.escape(kuerzel)}</div>'
            f'<div><div class="person__name">{html.escape(name)}</div>'
            f'<div class="person__role">{html.escape(rolle)}</div>'
            + (f'<a class="person__mail" href="mailto:{mail}">{mail}</a>' if (mail := VEREINS_MAIL.get(name, "")) else "")
            + '</div></div>')
    datei = ROOT / "index.html"
    alt = datei.read_text(encoding="utf-8")
    muster = re.compile(r"(<!-- CLUBDESK:VORSTAND -->\n).*?(\n\s*<!-- /CLUBDESK:VORSTAND -->)", re.S)
    if not muster.search(alt):
        raise RuntimeError("Markierung <!-- CLUBDESK:VORSTAND --> fehlt in index.html")
    schreiben(datei, muster.sub(lambda m: m.group(1) + "\n".join(zeilen) + m.group(2), alt))


# --------------------------------------------------------------------------- Formular
def formular():
    print("Aufnahmeformular …")
    seite = laden(CLUBDESK_URL + FORMULAR_PFAD)
    if "FORM_SUBMIT" not in seite:
        raise RuntimeError(f"Kein Formular auf {CLUBDESK_URL + FORMULAR_PFAD} – der Knopf auf mitglied-werden.html führt ins Leere!")
    print("  Formularseite erreichbar.")


for schritt in (termine, vorstand, formular):
    try:
        schritt()
    except Exception as e:  # weitermachen, am Ende melden
        print(f"  FEHLER: {e}", file=sys.stderr)
        fehler.append(f"{schritt.__name__}: {e}")

if fehler:
    print("\n".join(["", "Probleme:"] + fehler), file=sys.stderr)
    sys.exit(1)

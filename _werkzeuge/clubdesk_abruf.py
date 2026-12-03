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


VEREINS_DOMAIN = "hgv-steinfeld.at"


def vorstand():
    print("Vorstand …")
    seite = laden(CLUBDESK_URL + VORSTAND_PFAD)
    # Jede Kachel einzeln: Name, Funktion und (falls angezeigt) die Vereins-E-Mail.
    kacheln = re.split(r'class="cd-tile-v-box', seite)[1:]
    zeilen = []
    for k in kacheln:
        n = re.search(r'cd-tile-v-main-heading">(.*?)</div>', k, re.S)
        r = re.search(r'cd-tile-v-main-subheading">(.*?)</div>', k, re.S)
        if not n or not r:
            continue
        name = schoener_name(html.unescape(re.sub("<[^>]+>", "", n.group(1))).strip())
        rolle = html.unescape(re.sub("<[^>]+>", "", r.group(1))).strip()
        # ClubDesk hängt die Gruppen in Klammern an: "Kassier (Vorstand)", "Rechnungsprüfer (Vorstand, …)"
        rolle = re.sub(r"\s*\([^()]*\)\s*$", "", rolle)
        # Nur Vereinsadressen übernehmen, niemals private Adressen.
        m = re.search(r"mailto:([A-Za-z0-9._%+-]+@" + re.escape(VEREINS_DOMAIN) + r")\b", k)
        mail = m.group(1).lower() if m else ""
        kuerzel = "".join(w[0] for w in name.split()[:1] + name.split()[-1:]).upper()
        zeilen.append(
            f'      <div class="person"><div class="person__avatar" aria-hidden="true">{html.escape(kuerzel)}</div>'
            f'<div><div class="person__name">{html.escape(name)}</div>'
            f'<div class="person__role">{html.escape(rolle)}</div>'
            + (f'<a class="person__mail" href="mailto:{mail}">{mail}</a>' if mail else "")
            + '</div></div>')
    if not zeilen:
        raise RuntimeError(f"Vorstandsliste nicht gefunden auf {CLUBDESK_URL + VORSTAND_PFAD}")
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

#!/usr/bin/env python3
"""Erzeugt aus der neuen Webseite die Bausteine für den Nachbau auf der ClubDesk-Seite.

Ausgabe in _werkzeuge/clubdesk-nachbau/:
  teil-*.html   HTML-Blöcke für die ClubDesk-Seite „Willkommen“ (Reihenfolge = Dateiname)
  hgv.css       Design der neuen Seite, eingeschlossen in .hgv (stört ClubDesk-eigene Seiten nicht)
  hgv.js        Diashow, Einblenden, Jahreszeiten, Lightbox, Karte
  body-ende.html Fußzeile und Lightbox, kommt mit hgv.js in das Code-Fragment „BODY-Ende“
  custom.css    Anpassungen an ClubDesk (aus clubdesk-design.css), als Web-Datei hochladen
  head-ende.html  komplettes Code-Fragment „HEAD-Ende“ (nur Verweise auf hgv.css, custom.css, Favicons)
  upload.txt    Dateien, die in ClubDesk unter Web-Dateien hochgeladen werden müssen

ClubDesk liefert hochgeladene Web-Dateien unter /clubdesk/wwwfiles/<name> aus.
Aufruf:  python3 _werkzeuge/clubdesk_nachbau.py
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_werkzeuge", "clubdesk-nachbau")
WWW = "/clubdesk/wwwfiles/"
FAVICONS = ["favicon.svg", "favicon.ico", "apple-touch-icon.png"]   # liegen im Hauptordner   # ClubDesk-Seiten haben <base href="/clubdesk/">

# Teile der Startseite: (Dateiname, Abschnitts-IDs bzw. Klassen in index.html)
TEILE = [
    ("teil-1-start.html",   ["hero", "stats", "anlage", "heimgaerten", "gartenjahr", "band"]),
    ("teil-2-termine.html", ["termine"]),      # nur Überschrift, danach folgt der ClubDesk-Terminblock
    ("teil-3-verein.html",  ["feste", "auszeichnungen", "chronik"]),
    ("teil-4-vorstand.html",["verein"]),       # nur Überschrift, danach folgt die ClubDesk-Kontaktliste
    ("teil-5-kontakt.html", ["mitglied", "kontakt"]),
]

LINKS = {
    "mitglied-werden.html": "/mitglied_werden",
    "datenschutz.html#karte": "/datenschutz",
    "datenschutz.html": "/datenschutz",
    "impressum.html": "/impressum",
}

def lesen(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()

dateien = set()

def pfade(html):
    def asset(m):
        dateien.add(m.group(1) + "/" + m.group(2))
        return WWW + m.group(2)
    html = re.sub(r"assets/(img|docs|fonts)/([\w.\-]+)", asset, html)
    for alt, neu in LINKS.items():
        html = html.replace(f'href="{alt}"', f'href="{neu}"')
    return html

def abschnitte(index):
    """Liefert {schlüssel: html} für alle <section> der Startseite."""
    main = index[index.index("<main"):index.index("</main>")]
    out = {}
    for m in re.finditer(r"<section\b[^>]*>.*?</section>", main, re.S):
        s = m.group(0)
        tag = s[:s.index(">")]
        idm = re.search(r'id="([^"]+)"', tag)
        cls = re.search(r'class="([^" ]+)', tag)
        key = idm.group(1) if idm else (cls.group(1) if cls else None)
        out[key] = s
    return out

def nur_kopf(section):
    """Abschnitt ohne Inhalt nach dem section-head (dort sitzt in ClubDesk ein eigener Block)."""
    kopf = re.search(r'<div class="section-head[^"]*">.*?</div>', section, re.S).group(0)
    tag = section[:section.index(">") + 1]
    tag = tag.replace('class="section', 'class="section hgv-kopf', 1)
    wrap = "wrap-narrow" if "wrap-narrow" in section else "wrap"
    return f'{tag}\n  <div class="{wrap}">\n    {kopf}\n  </div>\n</section>'

# --------------------------------------------------------------------------- CSS
def css_scopen(css):
    """Setzt vor jede Regel .hgv – rekursiv durch @media/@supports, ohne @font-face/@keyframes."""
    out, i, n = [], 0, len(css)
    while i < n:
        j = css.find("{", i)
        if j < 0:
            out.append(css[i:]); break
        sel = css[i:j]
        # Ende des Blocks suchen (Klammern zählen)
        tiefe, k = 1, j + 1
        while tiefe and k < n:
            if css[k] == "{": tiefe += 1
            elif css[k] == "}": tiefe -= 1
            k += 1
        body = css[j + 1:k - 1]
        s = sel.strip()
        kommentar = re.match(r"(\s*(?:/\*.*?\*/\s*)*)", sel, re.S).group(1)
        s = sel[len(kommentar):].strip()
        if s.startswith("@media") or s.startswith("@supports"):
            out.append(f"{kommentar}{s} {{{css_scopen(body)}}}")
        elif s.startswith("@"):
            out.append(f"{kommentar}{s} {{{body}}}")
        else:
            neu = []
            for teil in s.split(","):
                t = teil.strip()
                if not t: continue
                if t in (":root",):
                    neu.append(".hgv"); continue
                if t.startswith(".no-js"):
                    continue
                if t in ("html", "body"):
                    neu.append(".hgv"); continue
                if t.startswith("html "):
                    t = t[5:]
                if t.startswith(".reveal"):
                    neu.append("html.hgv-js .hgv " + t); continue
                neu.append(".hgv " + t)
            if neu:
                out.append(f"{kommentar}{', '.join(neu)} {{{body}}}")
        i = k
    return "\n".join(out)

def css_bauen():
    css = lesen("assets/css/style.css")
    # Kopf, Navigation, Fußzeile und Formular der neuen Seite werden in ClubDesk nicht gebraucht
    css = re.sub(r"url\(\"\.\./fonts/([^\"]+)\"\)", lambda m: (dateien.add("fonts/" + m.group(1)) or f'url("{WWW}{m.group(1)}")'), css)
    fontface = "\n".join(re.findall(r"@font-face\s*\{.*?\}", css, re.S))
    rest = re.sub(r"@font-face\s*\{.*?\}", "", css, flags=re.S)
    scoped = css_scopen(rest)
    anpassung = """
/* ---------- Anpassung an ClubDesk ---------------------------------------- */
html { overflow-x: clip; }
.hgv { --header-h: 0px; font-family: var(--sans); color: var(--ink); line-height: 1.65; font-size: 1.0625rem; background: transparent; }
/* ClubDesk-Blöcke und -Abschnitte schneiden sonst die volle Breite ab */
.cd-block:has(> .cd-block-content > .hgv), .cd-section:has(.hgv) { overflow: visible !important; }
.cd-section:has(.hgv) { overflow-x: clip !important; }
/* volle Breite: Abschnitte brechen aus der ClubDesk-Spalte aus */
.hgv > section, .hgv > footer { width: 100vw; margin-left: calc(50% - 50vw); margin-right: calc(50% - 50vw); }
/* eigene Fußzeile (aus BODY-Ende) statt der ClubDesk-Fußzeile */
body:has(.hgv > .site-footer) .main > footer { display: none !important; }
.hgv > .site-footer { margin-top: 0; }
.hgv .hero { min-height: min(86svh, 860px); }
.hgv .hero__content { padding-top: 5rem; }
.hgv .polaroids { top: 6rem; }
/* ClubDesk-Abstände rund um die Bausteine entfernen */
.cd-section:has(.hgv) { padding: 0 !important; }
.cd-section:has(.hgv) .cd-section-content, .cd-section:has(.hgv) .cd-row, .cd-section:has(.hgv) .cd-col,
.cd-section:has(.hgv) .cd-block, .cd-section:has(.hgv) .cd-block-content { padding-top: 0 !important; padding-bottom: 0 !important; margin-top: 0 !important; margin-bottom: 0 !important; }
.cd-block-content .hgv h1, .cd-block-content .hgv h2, .cd-block-content .hgv h3 { font-family: var(--serif) !important; }
.cd-block-content .hgv h1 { color: #fff !important; }
.cd-block-content .hgv .section--dark h2, .cd-block-content .hgv .cta h2, .cd-block-content .hgv .band blockquote { color: #fff !important; }
.cd-block-content .hgv .stat__num { font-family: var(--serif) !important; }
.cd-block-content .hgv .eyebrow, .cd-block-content .hgv .hero__kicker { font-family: var(--sans) !important; }
/* Abschnitte, deren Inhalt ein ClubDesk-Block ist (Termine, Vorstand): Hintergrund für die ganze ClubDesk-Sektion */
.hgv .hgv-kopf { padding-bottom: 0; }
.hgv .hgv-kopf .section-head { margin-bottom: 1.5rem; }
"""
    return "/* Automatisch erzeugt aus assets/css/style.css – Quelle: _werkzeuge/clubdesk_nachbau.py */\n" + \
        fontface + "\n" + RESET + "\n" + scoped + "\n" + anpassung + "\n" + LISTEN_CSS

# ClubDesk setzt .cd-light div/p/h1…/a { color: … } – die neue Seite verlässt sich aber auf Vererbung.
# Steht vor allen anderen Regeln, damit gleich spezifische Regeln der neuen Seite gewinnen.
RESET = """/* ClubDesk-Textfarben zurücksetzen */
.hgv :is(div, p, td, li, span, a, h1, h2, h3, h4, h5, h6, blockquote, cite, figcaption, small, strong, em, b) { color: inherit; }
.cd-block-content > .hgv { color: var(--ink); }
"""

# Die Terminliste und die Kontaktliste (Vorstand) sind ClubDesk-eigene Blöcke und kommen live aus
# der Vereinsverwaltung. Sie werden hier nur so gestaltet wie die Karten der neuen Seite.
LISTEN_CSS = """
/* ---------- ClubDesk-Terminliste wie die Terminkarten ------------------- */
.cd-section:has(.hgv #termine) { background: #e3eedb !important; }
.cd-section:has(.hgv #termine) .hgv .section--leaf { background: transparent; }
.cd-section:has(.hgv #termine) .cd-block:not(:has(.hgv)) { width: min(780px, 100% - 2.5rem); margin: 0 auto !important; float: none; }
.event-list .cd-tile-container { display: grid !important; gap: 1rem; }
.event-list .cd-tile-h-box {
  display: grid !important; grid-template-columns: auto 1fr; column-gap: 1.6rem; align-items: center;
  width: auto !important; margin: 0 !important; border: 0 !important; float: none !important;
  background: #fbf8f2 !important; border-radius: 28px; padding: 1.3rem 1.6rem 1.3rem 1.3rem !important;
  box-shadow: 0 1px 2px rgba(21,48,31,.06), 0 8px 24px rgba(21,48,31,.08);
  transition: transform .3s cubic-bezier(.2,.7,.2,1), box-shadow .3s; font-family: "Inter", system-ui, sans-serif;
}
.event-list .cd-tile-h-box:hover { transform: translateX(4px); box-shadow: 0 2px 6px rgba(21,48,31,.08), 0 24px 60px rgba(21,48,31,.16); }
.event-list .hgv-datum {
  grid-column: 1; grid-row: 1 / span 2; width: 92px; height: 92px; border-radius: 20px; background: #15301f; color: #fff;
  display: flex; flex-direction: column; align-items: center; justify-content: center; line-height: 1;
}
.event-list .hgv-datum .d { font-family: "Fraunces", Georgia, serif; font-size: 2.3rem; font-weight: 500; color: #fff; }
.event-list .hgv-datum .m { font-size: .75rem; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; margin-top: .3rem; color: #f2b632; }
.event-list .hgv-datum .y { font-size: .7rem; opacity: .7; margin-top: .2rem; color: #fff; }
.event-list .cd-tile-h-main-area, .event-list .cd-tile-h-detail-area { grid-column: 2; background: transparent !important; padding: 0 !important; margin: 0 !important; width: auto !important; border: 0 !important; }
.event-list .cd-tile-h-main-content { padding: 0 !important; }
.event-list .cd-tile-h-main-heading { font-family: "Fraunces", Georgia, serif !important; font-size: 1.35rem !important; font-weight: 600 !important; color: #1b2620 !important; line-height: 1.25; margin-bottom: .25rem; }
.event-list .cd-tile-h-main-subheading { color: #5b6a60 !important; font-size: .93rem !important; }
.event-list .cd-tile-h-detail-col, .event-list .cd-tile-h-detail-area ul { padding: 0 !important; margin: 0 !important; width: auto !important; }
.event-list .cd-tile-h-detail-area li { display: flex; gap: .35rem; margin: .2rem 0 0 !important; padding: 0 !important; color: #5b6a60; font-size: .93rem; }
.event-list .cd-tile-h-detail-label { display: none !important; }
.event-list .cd-tile-h-detail-value { color: #5b6a60 !important; font-size: .93rem !important; }
.event-list .cd-tile-h-detail-value::before { content: "📍 "; }
.cd-section:has(.hgv #termine) .cd-block:not(:has(.hgv)) a { color: #00783a !important; font-weight: 600; }
.cd-section:has(.hgv #termine) .cd-block:last-child { padding-bottom: 5rem !important; }
@media (max-width: 640px) {
  .event-list .cd-tile-h-box { column-gap: 1rem; padding: 1rem !important; }
  .event-list .hgv-datum { width: 70px; height: 70px; border-radius: 16px; }
  .event-list .hgv-datum .d { font-size: 1.7rem; }
}

/* ---------- ClubDesk-Kontaktliste (Vorstand) wie die Personenkarten ----- */
.cd-section:has(.hgv #verein) .cd-block:not(:has(.hgv)) { width: min(1200px, 100% - 2.5rem); margin: 0 auto !important; float: none; padding-bottom: 6rem !important; }
.cd-contactlist-tile-v .cd-tile-container { display: grid !important; grid-template-columns: repeat(4, 1fr); gap: 1rem; }
@media (max-width: 960px) { .cd-contactlist-tile-v .cd-tile-container { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 460px) { .cd-contactlist-tile-v .cd-tile-container { grid-template-columns: 1fr; } }
.cd-contactlist-tile-v .cd-tile-v-box {
  display: grid !important; grid-template-columns: 54px 1fr; column-gap: 1rem; align-items: center;
  width: auto !important; margin: 0 !important; border: 0 !important; float: none !important; min-width: 0;
  background: #fbf8f2 !important; border-radius: 18px; padding: 1.3rem !important;
  box-shadow: 0 1px 2px rgba(21,48,31,.06), 0 8px 24px rgba(21,48,31,.08); font-family: "Inter", system-ui, sans-serif; text-align: left !important;
}
.cd-contactlist-tile-v .hgv-avatar {
  grid-column: 1; grid-row: 1 / span 2; width: 54px; height: 54px; border-radius: 50%; display: grid; place-items: center;
  font-family: "Fraunces", Georgia, serif; font-weight: 600; font-size: 1.15rem; color: #15301f; background: #e3eedb;
}
.cd-contactlist-tile-v .cd-tile-v-box:nth-child(4n+2) .hgv-avatar { background: #fbe7b4; }
.cd-contactlist-tile-v .cd-tile-v-box:nth-child(4n+3) .hgv-avatar { background: #e8dfd0; }
.cd-contactlist-tile-v .cd-tile-v-box:nth-child(4n+4) .hgv-avatar { background: #d8ebe5; }
.cd-contactlist-tile-v .cd-tile-v-main-area, .cd-contactlist-tile-v .cd-tile-v-detail-area { grid-column: 2; min-width: 0; background: transparent !important; padding: 0 !important; margin: 0 !important; border: 0 !important; text-align: left !important; }
.cd-contactlist-tile-v .cd-tile-v-main-heading { font-weight: 600 !important; font-size: 1rem !important; line-height: 1.25; color: #1b2620 !important; font-family: "Inter", system-ui, sans-serif !important; }
.cd-contactlist-tile-v .cd-tile-v-main-subheading { font-size: .88rem !important; color: #5b6a60 !important; }
.cd-contactlist-tile-v .cd-tile-v-box * { text-align: left !important; }
.cd-contactlist-tile-v .cd-tile-v-main-heading, .cd-contactlist-tile-v .cd-tile-v-main-subheading { white-space: normal !important; overflow: visible !important; text-overflow: clip !important; overflow-wrap: anywhere; }
.cd-contactlist-tile-v .cd-tile-v-detail-area ul { padding: 0 !important; margin: 0 !important; }
.cd-contactlist-tile-v .cd-tile-v-detail-area li { margin: .15rem 0 0 !important; padding: 0 !important; }
.cd-contactlist-tile-v .cd-tile-v-detail-label { display: none !important; }
.cd-contactlist-tile-v .cd-tile-v-detail-value, .cd-contactlist-tile-v .cd-tile-v-detail-value a { font-size: .85rem !important; color: #00783a !important; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; display: block; text-decoration: none; }
"""

KOPF_JS = r"""
/* ClubDesk-Kopfzeile: Logo der neuen Seite statt des ClubDesk-Bilds; beim Scrollen html.hgv-solid (CSS im HEAD-Ende) */
document.addEventListener("DOMContentLoaded", () => {
  const vorlage = document.querySelector(".hgv .site-footer .brand__logo");
  if (vorlage) document.querySelectorAll("img.cd-club-logo").forEach(img => {
    const svg = vorlage.cloneNode(true);
    svg.setAttribute("class", "hgv-logo");
    const link = img.closest("a");
    if (link) link.setAttribute("aria-label", "Heimgartenverein Steinfeld – Startseite");
    img.replaceWith(svg);
  });
  /* Feste Leisten von ClubDesk (erscheinen beim Scrollen) haben kein Logo: Logo + Name links einfügen */
  if (vorlage) document.querySelectorAll(".menu-bar-fixed .menu-bar-content, .mobile-menu-bar-fixed .cd-mobile-menu-bar-content").forEach(leiste => {
    const a = document.createElement("a");
    a.className = "hgv-fix-brand";
    a.href = "/";
    a.setAttribute("aria-label", "Heimgartenverein Steinfeld – Startseite");
    const svg = vorlage.cloneNode(true);
    svg.setAttribute("class", "hgv-logo");
    const name = document.createElement("span");
    name.textContent = "Heimgartenverein Steinfeld";
    a.append(svg, name);
    leiste.prepend(a);
  });
  const root = document.documentElement;
  const onScroll = () => root.classList.toggle("hgv-solid", scrollY > 40);
  onScroll();
  addEventListener("scroll", onScroll, { passive: true });
});
"""

LISTEN_JS = r"""
/* Datumskästchen für die ClubDesk-Terminliste, Initialen für die Kontaktliste */
document.addEventListener("DOMContentLoaded", () => {
  /* ClubDesk setzt <base href="/clubdesk/">: "#anlage" würde sonst zu /clubdesk/#anlage springen */
  document.querySelectorAll('a[href^="#"]').forEach(a => {
    const id = a.getAttribute("href").slice(1);
    if (!id || !document.getElementById(id)) return;
    a.href = location.pathname + location.search + "#" + id;
    a.addEventListener("click", e => {
      e.preventDefault();
      document.getElementById(id).scrollIntoView({ behavior: "smooth", block: "start" });
      history.replaceState(null, "", a.href);
    });
  });
  const MON = ["Jän", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"];
  document.querySelectorAll(".event-list .cd-tile-h-box").forEach(box => {
    if (box.querySelector(".hgv-datum")) return;
    const sub = box.querySelector(".cd-tile-h-main-subheading");
    const m = sub && sub.textContent.match(/(\d{1,2})\.(\d{1,2})\.(\d{4})/);
    if (!m) return;
    const d = document.createElement("div");
    d.className = "hgv-datum"; d.setAttribute("aria-hidden", "true");
    d.innerHTML = `<span class="d">${+m[1]}</span><span class="m">${MON[+m[2] - 1]}</span><span class="y">${m[3]}</span>`;
    box.prepend(d);
  });
  document.querySelectorAll(".cd-contactlist-tile-v .cd-tile-v-box").forEach(box => {
    if (box.querySelector(".hgv-avatar")) return;
    const name = (box.querySelector(".cd-tile-v-main-heading") || {}).textContent || "";
    const teile = name.trim().split(/\s+/).filter(Boolean);
    if (!teile.length) return;
    const a = document.createElement("div");
    a.className = "hgv-avatar"; a.setAttribute("aria-hidden", "true");
    a.textContent = (teile[0][0] + (teile.length > 1 ? teile[teile.length - 1][0] : "")).toUpperCase();
    box.prepend(a);
    /* ClubDesk hängt die Gruppe an: „Rechnungsprüfer (Rechnungsprüfer)“ -> „Rechnungsprüfer“ */
    const rolle = box.querySelector(".cd-tile-v-main-subheading");
    if (rolle && !rolle.children.length) rolle.textContent = rolle.textContent.replace(/\s*\([^()]*\)\s*$/, "");
    /* Lange Adressen nur nach Punkt oder @ umbrechen, nicht mitten in „hgv-steinfeld“ */
    const mail = box.querySelector('.cd-tile-v-detail-value a[href^="mailto:"]');
    const m = mail && !mail.children.length && mail.textContent.trim().match(/^([^@\s]+@)([^@\s]+)$/);
    if (m) {
      const teil = t => { const s = document.createElement("span"); s.style.whiteSpace = "nowrap"; s.textContent = t; return s; };
      mail.replaceChildren();
      [...m[1].split(/(?<=\.)/), m[2]].forEach((t, n) => { if (n) mail.append(document.createElement("wbr")); mail.append(teil(t)); });
    }
  });
});
"""

EXTRA_JS = r"""
/* Login ins Handy-Menü; Formularfelder besser bedienbar (Beschriftung, Tastatur, Autofill) */
document.addEventListener("DOMContentLoaded", () => {
  /* Startseite: aussagekräftiger Titel statt „Willkommen - …“ (ClubDesk nimmt den Seitennamen) */
  if (document.querySelector(".hgv .hero")) document.title = "Heimgartenverein Steinfeld – Heimgarten in Graz-Eggenberg";
  /* Der ClubDesk-Editor fügt zwischen „(“ und Link einen Umbruch ein, sichtbar als „( Datenschutz)“ */
  document.querySelectorAll(".hgv .osm__hinweis a").forEach(a => {
    const t = a.previousSibling;
    if (t && t.nodeType === 3) t.nodeValue = t.nodeValue.replace(/\(\s+$/, "(");
  });
  const login = document.querySelector(".cd-login-link-desktop a.cd-link-login");
  const menue = document.querySelector(".cd-mobile-menu-level-1 > ul");
  if (login && menue && !menue.querySelector(".hgv-login")) {
    const li = document.createElement("li"), a = document.createElement("a"), i = document.createElement("i");
    a.className = "cd-menu-item hgv-login";
    a.href = login.getAttribute("href");
    i.className = "fas fa-sign-in-alt"; i.setAttribute("aria-hidden", "true");
    a.append(i, login.textContent.trim());
    li.append(a); menue.append(li);
  }
  /* ClubDesk verknüpft Auswahlfelder nicht mit ihrer Beschriftung */
  document.querySelectorAll(".cd-form-item select:not([id])").forEach(f => {
    const l = f.closest(".cd-form-item").querySelector("label[for]");
    if (l && !document.getElementById(l.htmlFor)) f.id = l.htmlFor;
  });
  document.querySelectorAll(".cd-form-checkbox-container").forEach(c => {
    const box = c.querySelector("input[type=checkbox]"), text = c.querySelector("span");
    if (box && text && !box.hasAttribute("aria-label")) box.setAttribute("aria-label", text.textContent.trim());
  });
  const AUTOFILL = [[/^Vorname/, "given-name"], [/^Nachname/, "family-name"], [/^Geburtsdatum/, "bday"],
    [/^Adresse/, "address-line1"], [/^E-Mail/, "email"], [/^Telefon/, "tel"]];
  document.querySelectorAll("label.cd-data-label[for]").forEach(l => {
    const f = document.getElementById(l.htmlFor), treffer = AUTOFILL.find(([r]) => r.test(l.textContent.trim()));
    if (!f || !treffer) return;
    f.autocomplete = treffer[1];
    if (treffer[1] === "tel" && f.type === "text") f.type = "tel";
  });
});
"""

# Suchmaschinen: Hauptadresse (Canonical), eigene Beschreibung je Seite, Vereinsdaten (JSON-LD aus index.html).
# Nur für die bekannten Seiten; Login, Fehlerseite usw. bekommen nichts davon.
SEO_JS = r"""
/* Suchmaschinen: Hauptadresse, Beschreibung je Seite, Vereinsdaten */
document.addEventListener("DOMContentLoaded", () => {
  const SEITEN = {
    "/": "",
    "/mitglied_werden": "Aufnahmeansuchen für eine Parzelle im Heimgartenverein Steinfeld in Graz-Eggenberg: online ausfüllen. Mit Gartenordnung, Statuten und Hinweis zur Wartezeit.",
    "/impressum": "Impressum des Heimgartenvereins Steinfeld, Eckertstraße 9, 8020 Graz: Medieninhaber, Kontakt, Vereinszweck und Bildnachweis.",
    "/datenschutz": "Datenschutzerklärung des Heimgartenvereins Steinfeld: Aufnahmeansuchen, Mitgliederdaten, Cookies, Karten und Ihre Rechte."
  };
  let pfad = location.pathname.replace(/\/+$/, "") || "/";
  if (pfad === "/willkommen") pfad = "/";
  /* ?action=login u. Ä. sind eigene Ansichten unter derselben Adresse */
  if (!(pfad in SEITEN) || /[?&]action/.test(location.search)) return;
  if (!document.querySelector('link[rel="canonical"]')) {
    const l = document.createElement("link");
    l.rel = "canonical"; l.href = "https://hgv-steinfeld.at" + pfad;
    document.head.append(l);
  }
  const meta = document.querySelector('meta[name="description"]');
  if (meta && SEITEN[pfad]) meta.content = SEITEN[pfad];
  if (pfad === "/") {
    const d = document.createElement("script");
    d.type = "application/ld+json";
    d.textContent = JSON.stringify(__VEREIN__);
    document.head.append(d);
  }
});
"""

# --------------------------------------------------------------------------- JS
def seo_js():
    daten = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', lesen("index.html"), re.S).group(1))
    daten["logo"] = "https://hgv-steinfeld.at" + WWW + "apple-touch-icon.png"
    return SEO_JS.replace("__VEREIN__", json.dumps(daten, ensure_ascii=False))

def js_bauen():
    js = lesen("assets/js/main.js")
    def raus(start, ende):
        nonlocal js
        a = js.index(start); b = js.index(ende, a)
        js = js[:a] + js[b:]
    raus("  /* Header: transparent", "  /* Hero-Diashow")
    raus("  /* Termine ---", "  /* Jahr im Footer")
    js = js.replace('document.documentElement.classList.remove("no-js");',
                    'document.documentElement.classList.add("hgv-js");')
    js = js.replace("(() => {", "document.addEventListener(\"DOMContentLoaded\", () => {", 1)
    js = js.rstrip()
    assert js.endswith("})();")
    js = js[:-len("})();")] + "});\n"
    return "/* Automatisch erzeugt aus assets/js/main.js – Quelle: _werkzeuge/clubdesk_nachbau.py */\n" + js + LISTEN_JS + KOPF_JS + EXTRA_JS + seo_js()

# --------------------------------------------------------------------------- Ablauf
def main():
    os.makedirs(OUT, exist_ok=True)
    index = lesen("index.html")
    sec = abschnitte(index)
    for name, keys in TEILE:
        teile = []
        for k in keys:
            s = sec[k]
            if name in ("teil-2-termine.html", "teil-4-vorstand.html"):
                s = nur_kopf(s)
            teile.append(s)
        html = '<div class="hgv">\n' + "\n\n".join(teile) + "\n</div>\n"
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(pfade(html))
    # Fußzeile der neuen Seite: kommt mit der Lightbox in „BODY-Ende“ (gilt für alle Seiten);
    # die ClubDesk-eigene Fußzeile wird per CSS ausgeblendet.
    fuss = re.search(r'<footer class="site-footer">.*?</footer>', index, re.S).group(0)
    fuss = fuss.replace('href="./"', 'href="/"').replace('href="#', 'href="/#')
    sym = lesen("assets/img/logo-symbol.svg")
    vb = re.search(r'<symbol id="logo" viewBox="([^"]+)">(.*)</symbol>', sym, re.S)
    fuss = fuss.replace('<svg class="brand__logo" aria-hidden="true"><use href="assets/img/logo-symbol.svg#logo"/></svg>',
                        f'<svg class="brand__logo" viewBox="{vb.group(1)}" aria-hidden="true">{vb.group(2)}</svg>')
    lb = re.search(r'<div class="lightbox".*?\n</div>', index, re.S).group(0)
    with open(os.path.join(OUT, "body-ende.html"), "w", encoding="utf-8") as f:
        f.write(pfade('<div class="hgv">\n' + fuss + "\n" + lb + "\n</div>\n"))
        f.write('<script src="' + WWW + 'hgv.js?v={{lastWwwFilesChange}}"></script>\n')
    css = css_bauen()
    with open(os.path.join(OUT, "hgv.css"), "w", encoding="utf-8") as f:
        f.write(css)
    with open(os.path.join(OUT, "hgv.js"), "w", encoding="utf-8") as f:
        f.write(js_bauen())
    # Design-Anpassungen kommen in die Web-Datei custom.css (Tipp vom ClubDesk-Support):
    # einfach hochladen und ersetzen, kein Einfügen in Code-Fragmente mehr nötig.
    design = lesen("_werkzeuge/clubdesk-design.css")
    design = design[design.index("/* HGV: Design der neuen Webseite"):].rstrip()
    with open(os.path.join(OUT, "custom.css"), "w", encoding="utf-8") as f:
        f.write("/* Heimgartenverein Steinfeld – automatisch erzeugt aus _werkzeuge/clubdesk-design.css,\n"
                "   bitte nicht in ClubDesk bearbeiten, sondern dort ändern und neu erzeugen. */\n" + design + "\n")
    # Beschreibung und Vorschaudaten (Suchmaschinen, WhatsApp usw.) aus index.html; og:url bleibt weg,
    # weil das HEAD-Ende für alle Seiten gilt. Das Vorschaubild liegt in den Web-Dateien.
    vorschau = [m for m in re.findall(r'<meta (?:name="description"|property="og:(?:type|locale|title|description|image)")[^>]*>', index)]
    vorschau = [m.replace("https://hgv-steinfeld.at/assets/img/", "https://hgv-steinfeld.at" + WWW) for m in vorschau]
    # Code-Fragment „HEAD-Ende“: nur noch Verweise. {{lastWwwFilesChange}} ändert sich bei jedem Hochladen,
    # dadurch holen Browser nach einem Upload automatisch die neue Fassung.
    # Reihenfolge: hgv.css (Grunddesign), dann custom.css (Anpassungen an ClubDesk, überschreibt).
    with open(os.path.join(OUT, "head-ende.html"), "w", encoding="utf-8") as f:
        f.write('<link rel="stylesheet" href="wwwfiles/hgv.css?v={{lastWwwFilesChange}}" />\n'
                '<link rel="stylesheet" href="wwwfiles/custom.css?v={{lastWwwFilesChange}}" />\n'
                + "".join(m + "\n" for m in vorschau) +
                f'<link rel="icon" href="{WWW}favicon.svg" type="image/svg+xml">\n'
                f'<link rel="icon" href="{WWW}favicon.ico" sizes="32x32">\n'
                f'<link rel="apple-touch-icon" href="{WWW}apple-touch-icon.png">\n')
    with open(os.path.join(OUT, "upload.txt"), "w", encoding="utf-8") as f:
        for d in sorted(dateien):
            f.write("assets/" + d + "\n")
        for d in FAVICONS:
            f.write(d + "\n")
        f.write("assets/img/og-bild.jpg\n_werkzeuge/clubdesk-nachbau/hgv.js\n")
        f.write("_werkzeuge/clubdesk-nachbau/hgv.css\n_werkzeuge/clubdesk-nachbau/custom.css\n")
    groesse = sum(os.path.getsize(os.path.join(ROOT, "assets", d)) for d in dateien) + sum(os.path.getsize(os.path.join(ROOT, d)) for d in FAVICONS)
    print(f"{len(dateien)} Dateien zum Hochladen, zusammen {groesse/1e6:.1f} MB")
    for name, _ in TEILE:
        print(f"  {name}: {os.path.getsize(os.path.join(OUT, name))/1000:.1f} kB")

if __name__ == "__main__":
    main()

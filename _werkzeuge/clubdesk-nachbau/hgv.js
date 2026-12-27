/* Automatisch erzeugt aus assets/js/main.js – Quelle: _werkzeuge/clubdesk_nachbau.py */
/* Heimgartenverein Steinfeld – Interaktion */
document.addEventListener("DOMContentLoaded", () => {
  "use strict";
  document.documentElement.classList.add("hgv-js");
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Hero-Diashow (Luftbilder) ---------------------------------------------- */
  const slides = $$(".hero__slide");
  const dots = $(".hero__dots");
  if (slides.length > 1) {
    let i = 0, timer;
    const caption = $(".hero__caption");
    slides.forEach((s, n) => {
      const b = document.createElement("button");
      b.type = "button";
      b.setAttribute("aria-label", `Luftbild ${n + 1} anzeigen`);
      b.addEventListener("click", () => { go(n); restart(); });
      dots.append(b);
    });
    const FADE = 1800; // muss zur Übergangsdauer im CSS passen
    const load = img => {
      if (img.dataset.src) { img.srcset = img.dataset.srcset; img.src = img.dataset.src; delete img.dataset.src; }
    };
    let token = 0;
    const go = async n => {
      const next = (n + slides.length) % slides.length;
      const s = slides[next], img = $("img", s);
      if (s.classList.contains("is-active")) return;
      const my = ++token;
      load(img);
      // erst überblenden, wenn das Bild fertig dekodiert ist (höchstens 2,5 s warten)
      await Promise.race([img.decode().catch(() => {}), new Promise(r => setTimeout(r, 2500))]);
      if (my !== token) return; // inzwischen wurde schon weitergeschaltet
      const prev = slides[i];
      slides.forEach(x => { if (x !== prev) x.classList.remove("is-leaving"); });
      if (prev !== s && prev.classList.contains("is-active")) {
        prev.classList.remove("is-active");
        prev.classList.add("is-leaving");
        clearTimeout(prev._t);
        prev._t = setTimeout(() => prev.classList.remove("is-leaving"), FADE + 200);
      }
      i = next;
      s.classList.add("is-active");
      $$("button", dots).forEach((b, k) => b.setAttribute("aria-current", k === i));
      if (caption) caption.textContent = s.dataset.caption || "";
      load($("img", slides[(i + 1) % slides.length])); // nächstes Bild vorbereiten
    };
    const restart = () => { clearInterval(timer); if (!reduceMotion) timer = setInterval(() => go(i + 1), 7000); };
    // nach dem Laden der Seite nur das nächste Bild holen, die weiteren erst bei Bedarf (siehe go)
    addEventListener("load", () => load($("img", slides[(i + 1) % slides.length])));
    // erstes Bild sofort zeigen – ohne auf irgendetwas zu warten
    slides[0].classList.add("is-active");
    $$("button", dots).forEach((b, k) => b.setAttribute("aria-current", k === 0));
    if (caption) caption.textContent = slides[0].dataset.caption || "";
    restart();
    document.addEventListener("visibilitychange", () => document.hidden ? clearInterval(timer) : restart());
  } else if (slides[0]) slides[0].classList.add("is-active");

  /* Zahlen hochzählen ------------------------------------------------------ */
  const countUp = el => {
    const target = parseFloat(el.dataset.count), dec = (el.dataset.count.split(".")[1] || "").length;
    if (reduceMotion) return;
    const t0 = performance.now(), dur = 1600;
    const step = t => {
      const p = Math.min((t - t0) / dur, 1), e = 1 - Math.pow(1 - p, 4);
      el.firstChild.nodeValue = (target * e).toFixed(dec).replace(".", ",");
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };

  /* Einblenden beim Scrollen ----------------------------------------------- */
  const io = new IntersectionObserver(entries => entries.forEach(e => {
    if (!e.isIntersecting) return;
    e.target.classList.add("is-visible");
    $$("[data-count]", e.target).forEach(countUp);
    io.unobserve(e.target);
  }), { threshold: .15, rootMargin: "0px 0px -40px 0px" });
  $$(".reveal").forEach(el => io.observe(el));

  /* Parallax für Bildbänder ------------------------------------------------ */
  const bands = $$(".band__bg");
  if (bands.length && !reduceMotion) {
    const par = () => bands.forEach(bg => {
      const r = bg.parentElement.getBoundingClientRect();
      if (r.bottom < 0 || r.top > innerHeight) return;
      const p = (r.top + r.height / 2 - innerHeight / 2) / innerHeight;
      const y = bg.classList.contains("band__bg--top") ? Math.min(0, p * -60) : p * -60; // oben nichts abschneiden
      bg.style.transform = `translate3d(0, ${y}px, 0)`;
    });
    addEventListener("scroll", () => requestAnimationFrame(par), { passive: true });
    par();
  }

  /* Jahreszeiten-Tabs ------------------------------------------------------ */
  const tabs = $$(".tab");
  tabs.forEach(tab => tab.addEventListener("click", () => {
    tabs.forEach(t => {
      const on = t === tab;
      t.setAttribute("aria-selected", on);
      t.tabIndex = on ? 0 : -1;
      const panel = document.getElementById(t.getAttribute("aria-controls"));
      panel.hidden = !on;
      if (on) { panel.classList.remove("is-entering"); void panel.offsetWidth; panel.classList.add("is-entering"); }
    });
    const intro = $(".season-intro");
    if (intro) intro.textContent = tab.dataset.intro;
  }));
  const tablist = $("[role=tablist]");
  if (tablist) tablist.addEventListener("keydown", e => {
    const i = tabs.indexOf(document.activeElement);
    if (i < 0) return;
    const n = e.key === "ArrowRight" ? i + 1 : e.key === "ArrowLeft" ? i - 1 : null;
    if (n === null) return;
    const t = tabs[(n + tabs.length) % tabs.length]; t.focus(); t.click();
  });

  /* Lightbox --------------------------------------------------------------- */
  const lb = $(".lightbox");
  if (lb) {
    const lbImg = $("img", lb), lbCap = $("figcaption", lb), lbCount = $(".lb-count", lb);
    let group = [], idx = 0, lastFocus;
    const show = n => {
      idx = (n + group.length) % group.length;
      const el = group[idx];
      lbImg.src = el.dataset.full;
      lbImg.alt = $("img", el)?.alt || "";
      lbCap.textContent = el.dataset.caption || "";
      lbCount.textContent = `${idx + 1} / ${group.length}`;
    };
    const open = el => {
      const g = el.dataset.group;
      group = $$(`[data-full][data-group="${g}"]`).filter(x => !x.closest("[hidden]"));
      lastFocus = el; show(group.indexOf(el));
      lb.classList.add("is-open"); lb.setAttribute("aria-hidden", "false");
      document.body.style.overflow = "hidden"; $(".lb-close", lb).focus();
    };
    const close = () => {
      lb.classList.remove("is-open"); lb.setAttribute("aria-hidden", "true");
      document.body.style.overflow = ""; lastFocus?.focus();
    };
    $$("[data-full]").forEach(el => el.addEventListener("click", e => { e.preventDefault(); open(el); }));
    $(".lb-close", lb).addEventListener("click", close);
    $(".lb-prev", lb).addEventListener("click", () => show(idx - 1));
    $(".lb-next", lb).addEventListener("click", () => show(idx + 1));
    lb.addEventListener("click", e => { if (e.target === lb) close(); });
    addEventListener("keydown", e => {
      if (!lb.classList.contains("is-open")) return;
      if (e.key === "Escape") close();
      if (e.key === "ArrowRight") show(idx + 1);
      if (e.key === "ArrowLeft") show(idx - 1);
    });
    let x0 = null;
    lb.addEventListener("touchstart", e => x0 = e.touches[0].clientX, { passive: true });
    lb.addEventListener("touchend", e => {
      if (x0 === null) return;
      const dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 50) show(idx + (dx < 0 ? 1 : -1));
      x0 = null;
    });
  }

  /* Jahr im Footer --------------------------------------------------------- */
  $$("[data-year]").forEach(el => el.textContent = new Date().getFullYear());
  // OpenStreetMap-Karte erst nach Klick laden (keine Verbindung zu Dritten ohne Zustimmung)
  const osm = document.querySelector("[data-osm]");
  if (osm) {
    osm.querySelector("[data-osm-laden]").addEventListener("click", () => {
      const lat = 47.0680, lon = 15.4068;
      const bbox = [lon - 0.0045, lat - 0.0016, lon + 0.0045, lat + 0.0016].join(",");
      osm.innerHTML =
        '<iframe title="Lageplan: Heimgarten Steinfeld, Eckertstraße 9, 8020 Graz" loading="lazy" ' +
        'src="https://www.openstreetmap.org/export/embed.html?bbox=' + bbox + '&layer=mapnik&marker=' + lat + ',' + lon + '"></iframe>' +
        '<div class="osm__quelle">Karte: © <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap</a>-Mitwirkende · ' +
        '<a href="https://www.openstreetmap.org/?mlat=' + lat + '&mlon=' + lon + '#map=17/' + lat + '/' + lon + '" rel="noopener">Größere Karte</a></div>';
      osm.style.gridTemplateRows = "1fr auto";
    });
  }
});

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
    d.textContent = JSON.stringify({"@context": "https://schema.org", "@type": "Organization", "name": "Heimgartenverein Steinfeld", "url": "https://hgv-steinfeld.at/", "logo": "https://hgv-steinfeld.at/clubdesk/wwwfiles/apple-touch-icon.png", "email": "info@hgv-steinfeld.at", "telephone": "+43 677 62235960", "address": {"@type": "PostalAddress", "streetAddress": "Eckertstraße 9", "postalCode": "8020", "addressLocality": "Graz", "addressCountry": "AT"}});
    document.head.append(d);
  }
});

/* Heimgartenverein Steinfeld – Interaktion */
(() => {
  "use strict";
  document.documentElement.classList.remove("no-js");
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Header: transparent über dem Hero, danach fest ------------------------ */
  const header = $(".site-header");
  if (header && !header.classList.contains("is-static")) {
    const onScroll = () => header.classList.toggle("is-solid", scrollY > 40);
    onScroll();
    addEventListener("scroll", onScroll, { passive: true });
  }

  /* Mobile Navigation ------------------------------------------------------ */
  const toggle = $(".nav-toggle"), nav = $(".nav");
  if (toggle && nav) {
    const setOpen = open => {
      nav.classList.toggle("is-open", open);
      toggle.setAttribute("aria-expanded", open);
      toggle.setAttribute("aria-label", open ? "Menü schließen" : "Menü öffnen");
    };
    toggle.addEventListener("click", () => setOpen(!nav.classList.contains("is-open")));
    $$("a", nav).forEach(a => a.addEventListener("click", () => setOpen(false)));
    /* Tippen außerhalb oder Esc schließt das Menü */
    document.addEventListener("click", e => {
      if (nav.classList.contains("is-open") && !nav.contains(e.target) && !toggle.contains(e.target)) setOpen(false);
    });
    addEventListener("keydown", e => {
      if (e.key === "Escape" && nav.classList.contains("is-open")) { setOpen(false); toggle.focus(); }
    });
  }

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

  /* Termine ---------------------------------------------------------------- */
  const list = $("#termin-liste");
  if (list && window.HGV_TERMINE) {
    const MON = ["Jän", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"];
    const WT = ["Sonntag", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag"];
    const pad = n => String(n).padStart(2, "0");
    const hm = d => `${pad(d.getHours())}:${pad(d.getMinutes())}`;
    const icsDate = d => `${d.getFullYear()}${pad(d.getMonth() + 1)}${pad(d.getDate())}T${pad(d.getHours())}${pad(d.getMinutes())}00`;
    const esc = s => String(s || "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
    const icsEsc = s => String(s || "").replace(/([,;\\])/g, "\\$1");
    const now = new Date();
    const items = window.HGV_TERMINE
      .map(t => ({ ...t, s: new Date(t.start), e: new Date(t.ende || t.start) }))
      .filter(t => t.e >= now)
      .sort((a, b) => a.s - b.s);
    if (!items.length) {
      list.innerHTML = `<div class="events-empty">Derzeit sind keine Termine eingetragen – schauen Sie bald wieder vorbei!</div>`;
    } else {
      list.innerHTML = items.map((t, n) => `
        <article class="event reveal${n ? " reveal-delay-" + Math.min(n, 3) : ""}">
          <div class="event__date" aria-hidden="true"><span class="d">${t.s.getDate()}</span><span class="m">${MON[t.s.getMonth()]}</span><span class="y">${t.s.getFullYear()}</span></div>
          <div>
            <h3>${esc(t.titel)}</h3>
            <div class="event__meta">
              <span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/></svg>${WT[t.s.getDay()]}, ${t.s.getDate()}. ${MON[t.s.getMonth()]} ${t.s.getFullYear()}</span>
              <span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>${hm(t.s)}–${hm(t.e)} Uhr</span>
              ${t.ort ? `<span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 21s-7-6.2-7-11a7 7 0 1 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>${esc(t.ort)}</span>` : ""}
            </div>
            ${t.text ? `<p>${esc(t.text)}</p>` : ""}
          </div>
          <button class="btn btn--line btn--small" type="button" data-ics="${n}">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18M12 13v5M9.5 15.5h5"/></svg>
            In den Kalender
          </button>
        </article>`).join("");
      $$("[data-ics]", list).forEach(b => b.addEventListener("click", () => {
        const t = items[+b.dataset.ics];
        const ics = [
          "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Heimgartenverein Steinfeld//DE", "CALSCALE:GREGORIAN",
          "BEGIN:VEVENT",
          `UID:${icsDate(t.s)}-${t.titel.replace(/\W+/g, "")}@hgv-steinfeld.at`,
          `DTSTAMP:${icsDate(new Date())}`,
          `DTSTART;TZID=Europe/Vienna:${icsDate(t.s)}`,
          `DTEND;TZID=Europe/Vienna:${icsDate(t.e)}`,
          `SUMMARY:${icsEsc(t.titel)} – Heimgarten Steinfeld`,
          `LOCATION:${icsEsc(/Eckertstra/.test(t.ort || "") ? t.ort + ", 8020 Graz" : (t.ort ? t.ort + ", " : "") + "Eckertstraße 9, 8020 Graz")}`,
          `DESCRIPTION:${icsEsc(t.text)}`,
          "END:VEVENT", "END:VCALENDAR"
        ].join("\r\n");
        const a = document.createElement("a");
        a.href = URL.createObjectURL(new Blob([ics], { type: "text/calendar;charset=utf-8" }));
        a.download = `${t.titel.replace(/\s+/g, "-")}.ics`;
        document.body.append(a); a.click(); a.remove();
      }));
      $$(".reveal", list).forEach(el => io.observe(el));
    }
  }

  /* Aufnahmeansuchen ------------------------------------------------------- */
  const form = $("#aufnahme");
  if (form) {
    $$("[data-reveals]", form).forEach(cb => {
      const target = document.getElementById(cb.dataset.reveals);
      const sync = () => { target.hidden = !cb.checked; $$("input,textarea", target).forEach(i => i.disabled = !cb.checked); };
      cb.addEventListener("change", sync); sync();
    });
    const status = $(".form-status", form);
    const geladen = Date.now();
    // Zurück-Taste nach dem Absenden: Knopf wieder freigeben
    addEventListener("pageshow", () => { $("button[type=submit]", form).disabled = false; status.textContent = ""; });
    form.addEventListener("submit", async e => {
      e.preventDefault();
      if (!form.reportValidity()) return;
      const btn = $("button[type=submit]", form);
      if (form.hasAttribute("data-clubdesk")) {
        // Direkt an das ClubDesk-Formular senden; ClubDesk zeigt danach die Bestätigung.
        // ClubDesk erwartet diesen Prüfwert (setzt ihn selbst per Script nach 3 Sekunden).
        btn.disabled = true;
        status.className = "form-status ok";
        status.textContent = "Ihr Ansuchen wird gesendet …";
        const warten = 3200 - (Date.now() - geladen);
        if (warten > 0) await new Promise(r => setTimeout(r, warten));
        form.elements["1000039_col_024"].value = "1000039_val_024";
        HTMLFormElement.prototype.submit.call(form);
        return;
      } else {
        // Ohne Formular-Dienst: fertige E-Mail im E-Mail-Programm öffnen
        const lines = [];
        $$("[name]", form).forEach(el => {
          if (el.disabled || el.type === "hidden" || !el.dataset.label) return;
          if ((el.type === "radio" || el.type === "checkbox") && !el.checked) return;
          const label = el.dataset.label || el.name;
          const val = el.type === "checkbox" ? "ja" : el.value.trim();
          if (val) lines.push(`${label}: ${val}`);
        });
        const name = `${form.elements["1000039_col_1"].value} ${form.elements["1000039_col_2"].value}`.trim();
        const body = `Sehr geehrter Vorstand,\n\nich ersuche um Aufnahme in den Verein „Heimgarten Steinfeld“ und um Zuweisung einer Gartenparzelle.\n\n${lines.join("\n")}\n\nMit freundlichen Grüßen\n${name}`;
        location.href = `mailto:info@hgv-steinfeld.at?subject=${encodeURIComponent("Aufnahmeansuchen – " + name)}&body=${encodeURIComponent(body)}`;
        status.className = "form-status ok";
        status.textContent = "Ihr E-Mail-Programm öffnet sich mit dem ausgefüllten Ansuchen – bitte dort nur noch auf „Senden“ klicken. Falls sich nichts öffnet, schreiben Sie uns bitte an info@hgv-steinfeld.at.";
      }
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
})();

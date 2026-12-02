/* ==========================================================================
   TERMINE  –  hier einfach neue Termine eintragen oder alte löschen.
   Vergangene Termine werden auf der Webseite automatisch ausgeblendet.

   Format:
   {
     titel:  "Name der Veranstaltung",
     start:  "JJJJ-MM-TTTHH:MM",      // Beginn (Datum + Uhrzeit)
     ende:   "JJJJ-MM-TTTHH:MM",      // Ende
     ort:    "Vereinshaus, Eckertstraße 9",
     text:   "Kurze Beschreibung (optional)"
   },
   ========================================================================== */

window.HGV_TERMINE = [
  {
    titel: "Jahreshauptversammlung",
    start: "2027-05-22T10:00",
    ende:  "2027-05-22T12:00",
    ort:   "Vereinshaus, Eckertstraße 9",
    text:  "Bericht des Vorstands, Kassabericht und Ausblick auf das Gartenjahr. Alle Mitglieder sind herzlich eingeladen."
  },
  {
    titel: "Frühlingsfest",
    start: "2027-05-22T12:00",
    ende:  "2027-05-22T20:00",
    ort:   "Vereinshaus, Eckertstraße 9",
    text:  "Mit Mehlspeisen, Gegrilltem, Musik und Tombola – Freunde und Nachbarn sind willkommen!"
  }
];

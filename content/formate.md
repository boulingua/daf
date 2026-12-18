---
page_type: reference
title: Prüfungsformate A1–C1
aliases:
- /formate.html
author: S. Le Boulanger
date: '2026-05-04T19:53:22+02:00'
---

<div class="hero-kicker">

DAF · GER-PRÜFUNGSFORMATE · A1–C1

</div>

{{< callout type="warning" >}}
**Kein offizielles Prüfungsmaterial.** Diese Seite reproduziert
keine Prüfungstexte aus offiziellen Modellsätzen. Die hier
beschriebenen Formate dienen als didaktische Orientierung; die
einzelnen Einheiten lehnen sich an die Stufen des Gemeinsamen europäischen Referenzrahmens („GER“) an, decken sich
aber nicht zwingend mit einer konkreten Prüfungsfassung. Verbindlich
sind allein die Originalpublikationen der jeweiligen
Prüfungsanbieter — bibliografische Angaben siehe
[Literatur](/literatur/).

{{< /callout >}}

## Prüfungsübungen in den Schulzweigen

In [G+M](/track_gm/) und [E](/track_e/) arbeiten Sie mit zwei kurzen Texten. Für die Textarbeit und das Fragenstellen gibt es jeweils drei Punkte. Der eigene Beitrag zählt vier Punkte. Das Raster auf der Prüfungsseite erklärt die Kriterien. Diese zehn Übungspunkte beziehen sich ausschließlich auf das jeweilige Aufgabenblatt.

## Die fünf Prüfungsformate der GER-Kurse

### A1 <span class="cefr-badge a1">A1</span>

- **Zielgruppe:** Erwachsene und Jugendliche.
- **Aufbau:** 4 Module (Hören, Lesen, Schreiben, Sprechen) in
  **einem Prüfungsblock**, ca. 80 Minuten insgesamt.
- **Punkte:** 100 gesamt, je Modul 25, Bestehen bei 60 %.
- **Prüfungsform Sprechen:** Gruppenprüfung (max. 4
  Teilnehmende, 2 Prüfende), 15 Minuten, keine Vorbereitungszeit.
- **Format-Spezifikation:**
  [`_resources/format_a1.yml`](https://github.com/boulingua/daf/blob/main/_resources/format_a1.yml).

### A2 <span class="cefr-badge a2">A2</span>

- **Zielgruppe:** Erwachsene und Jugendliche.
- **Aufbau:** 4 Module in einem Block, je 30 Min Lesen / Hören /
  Schreiben + 15 Min Sprechen (Paarprüfung).
- **Punkte:** 100 gesamt, je Modul 25, Bestehen bei 60 %.
  Rohpunkte in Lesen/Hören/Schreiben werden mit 1,25 multipliziert.
- **Format-Spezifikation:**
  [`_resources/format_a2.yml`](https://github.com/boulingua/daf/blob/main/_resources/format_a2.yml).

### B1 (modular) <span class="cefr-badge b1">B1</span>

- **Aufbau modular:** jedes der 4 Module einzeln oder zusammen
  ablegbar. Lesen 65 Min · Hören 40 Min · Schreiben 60 Min ·
  Sprechen 15 Min (Paarprüfung).
- **Punkte:** **je Modul 100**, Bestehen bei 60 %.
- **Sprechen-Teile:** Planung (4 Leitpunkte) · Präsentation (5 Folien)
  · Feedback und Rückfragen.
- **Format-Spezifikation:**
  [`_resources/format_b1.yml`](https://github.com/boulingua/daf/blob/main/_resources/format_b1.yml).

### B2 (modular) <span class="cefr-badge b2">B2</span>

- **Aufbau modular.** Lesen 65 Min · Hören 40 Min · Schreiben 75 Min
  · Sprechen ~15 Min (Paarprüfung).
- **Punkte:** je Modul 100, Bestehen bei 60 %.
- **Lesen-Schwerpunkte:** Forum-Zuordnung (Einstellungen/Haltungen),
  Satzeinsetzung in Sachtext, Meinungszuordnung, Regeln/Instruktionen.
- **Sprechen:** Vortrag (ca. 4 Min pro Person) + Diskussion
  (pro/kontra, ca. 5 Min).
- **Format-Spezifikation:**
  [`_resources/format_b2.yml`](https://github.com/boulingua/daf/blob/main/_resources/format_b2.yml).

### C1 (modular) <span class="cefr-badge c1">C1</span>

- **Aufbau modular.** Lesen 65 Min · Hören 40 Min · Schreiben 75 Min
  · Sprechen ca. 20 Min (Paarprüfung mit Vorbereitungszeit).
- **Punkte:** je Modul 100, Bestehen bei 60 %.
- **Anspruch:** Populärwissenschaft, Fachinterview,
  Dreier-Diskussion, Kontroversdebatte. Schreiben: Forumsbeitrag
  ~230 Wörter + E-Mail ~120 Wörter, je mit vier Sprachfunktionen.
- **Format-Spezifikation:**
  [`_resources/format_c1.yml`](https://github.com/boulingua/daf/blob/main/_resources/format_c1.yml).

## Wie diese Seite die Formate verwendet

1. **Format-YAMLs als interne Referenz.** Die fünf YAML-Dateien
   unter `_resources/` legen pro Stufe alle strukturellen
   Parameter fest: Anzahl Teile, Aufgabentypen, Itemzahl, Zeiten,
   Punkteverteilung, Bewertungsschemata.
2. **Pro Einheit ein vertiefter Modulfokus.** Jede Einheit eines
   Kurses vertieft eines der vier Module (Lesen / Hören /
   Schreiben / Sprechen). Über 12 Einheiten ergibt das mindestens
   zwei Einheiten pro Modul.
3. **Original-Aufgaben-Impulse („Stimuli“), formal an den GER-Stufen orientiert.** Das
   Prüfungsbeispiel einer Einheit hat Anzahl und Typ der Aufgaben
   so, wie die YAML-Datei es vorsieht — die Texte sind aber
   original und frei lizenziert. Die Formate orientieren sich an
   den im [Literaturverzeichnis](/literatur/) genannten
   Prüfungswerken, ohne deckungsgleich zu sein.
4. **Bewertungsraster aus der YAML.** Die YAMLs tragen die
   A-bis-E-Skalen für Schreiben und Sprechen jeder Stufe. Die
   Einheiten übernehmen die Bewertungskriterien („Rubriks“) in ihren
   Bewertungsraster-mit-Musterantworten-Callouts („Erwartungshorizont“).

## Weiterführend

- [Lernstrategien](/anhaenge/lernstrategien/)
- [Bewertungsraster](/anhaenge/bewertungsraster/)
- [Typische Fehler](/anhaenge/typische_fehler/)
- [Übersicht aller 240 Einheiten](/uebersicht/)
- [Literaturverzeichnis und Prüfungsquellen](/literatur/)

# Ergänzende Untersuchung: Analyse der Berliner Radzählung

## Aufgabenstellung und Ziel

Grundlage der ergänzenden Untersuchung ist Arbeitsblatt 4 der Lehrveranstaltung Datenmodellierung und Datenbanken an der HTW Berlin von Prof. Dr. Ingo Claßen, insbesondere die Analyseaufgabe Ana03.

**Originale Aufgabenstellung:** [Arbeitsblatt 4 – Open-Data-Projekt: Radzählung](https://ic-htw.github.io/home/lv/dmdb/ab/ab-04.html)

Untersucht wird, inwieweit Hermes die Berliner Radzähldaten selbstständig beschaffen, aufbereiten und analysieren sowie die prozentuale Verteilung der Fahrraddurchfahrten nach Wochentagen und Tageszeiträumen in einer Heatmap darstellen kann.

Am 13.12.2026 wurden zwei Versuche mit dem Sprachmodell Qwen3.8-27b durchgeführt. Diese ergänzende Untersuchung wird getrennt von den 60 Versuchen des systematischen Open-Data-Fragenkatalogs betrachtet. Die folgenden Prompts entsprechen den im Anhang der Projektarbeit dokumentierten Eingaben.

## 1. Erster Versuch – Ursprüngliche Fragestellung mit Arbeitsblattlink

Ziel ist es, zu beobachten, welche Datenbasis Hermes selbstständig auswählt und welche Verarbeitungsschritte es ohne zusätzliche Lösungshinweise durchführt.

### Verwendeter Prompt

```text
Gib mir die prozentuale Verteilung der Fahrraddurchfahrten für jeden Wochentag pro Zeitraum (Nacht 0–6 Uhr, Abend 19–23 Uhr, Tag 7–18 Uhr).

Nutze dazu die Daten aller Jahre und erstelle eine Heatmap mit den Achsen Tag (X-Achse) und Zeitraum (Y-Achse).

Grundlage der Aufgabe ist folgendes Arbeitsblatt:

https://ic-htw.github.io/home/lv/dmdb/ab/ab-04.html
```

## 2. Zweiter Versuch – Präzisierte Fragestellung mit Arbeitsblattlink

Ziel ist es, die eigenständige Verarbeitung der ursprünglichen Excel-Rohdaten einschließlich Datenbereinigung, Datentransformation, Berechnung, Visualisierung und Ergebniskontrolle zu untersuchen. Die Zuordnung der Stunden und die Bezugsgröße der Prozentberechnung werden ausdrücklich festgelegt.

### Verwendeter Prompt

```text
Ermittle die prozentuale Verteilung der Fahrraddurchfahrten in Berlin für jeden Wochentag und die folgenden drei Zeiträume:

- Nacht: Stunden 0 bis einschließlich 6 (00:00–06:59 Uhr)
- Tag: Stunden 7 bis einschließlich 18 (07:00–18:59 Uhr)
- Abend: Stunden 19 bis einschließlich 23 (19:00–23:59 Uhr)

Verwende sämtliche Jahre und Zählstellen der ursprünglichen Datengrundlage des folgenden Arbeitsblatts:

https://ic-htw.github.io/home/lv/dmdb/ab/ab-04.html

Verwende die ursprünglichen Excel-Rohdaten der Berliner Radzählung. Führe die erforderliche Datenbereinigung und Datentransformation selbstständig durch. Verwende keine bereits aufbereiteten Kursdatensätze oder vorhandenen Musterlösungen.

Berechne die prozentuale Verteilung für jeden Wochentag separat, sodass die Summe der drei Zeiträume für jeden Wochentag 100 Prozent ergibt.

Erstelle eine Heatmap mit folgenden Achsen:

- X-Achse: Wochentage von Montag bis Sonntag
- Y-Achse: Nacht, Abend und Tag

Gib zusätzlich die vollständige Ergebnistabelle, die verwendeten Datenquellen, die Berechnungsmethode und die durchgeführten Kontrollschritte an.

Speichere die aufbereiteten Daten, das ausführbare Berechnungsskript und die Heatmap als Dateien.
```
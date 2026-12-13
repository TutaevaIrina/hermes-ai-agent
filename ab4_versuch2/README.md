# Radzählung Berlin — Raddurchfahrten nach Wochentag und Zeitraum

## Aufgabe

Prozentuale Verteilung der Fahrraddurchfahrten in Berlin für jeden
Wochentag über drei Zeiträume (Anlage: Arbeitsblatt 4, DMDB, HTW Berlin,
Aufgabe "Ana03"):

- **Nacht:** Stunden 0–6 (00:00–06:59 Uhr)
- **Tag:** Stunden 7–18 (07:00–18:59 Uhr)
- **Abend:** Stunden 19–23 (19:00–23:59 Uhr)

Die drei Zeitanteile addieren sich für jeden Wochentag zu 100 %.

## Datenquellen

1. **Kurs-Arbeitsblatt (Aufgabenvorgabe):**
   Prof. Dr. Ingo Claßen, Arbeitsblatt 4 — DMDB "Open-Data-Projekt
   Radzählung", HTW Berlin:
   <https://ic-htw.github.io/home/lv/dmdb/ab/ab-04.html>

2. **Ursprüngliche Excel-Rohdaten** (einzige Datenbasis dieser Analyse,
   keine aufbereiteten Kursdatensätze):
   - Datensatz "Radzähldaten in Berlin", Berlin Open Data:
     <https://daten.berlin.de/datensaetze/radz%C3%A4hldaten-berlin>
   - Datenbereitsteller: Senatsverwaltung für Mobilität, Verkehr,
     Klimaschutz und Umwelt (Abt. VI — Verkehrsmanagement)
   - Lizenz: Datenlizenz Deutschland – Zero – Version 2.0 (dl-de-zero-2.0)
   - Datei: `gesamtdatei-stundenwerte.xlsx` (abgerufen am 2026-12-13,
     Stand: Daten 2012–2025)
   - Download-URL:
     <https://www.berlin.de/sen/uvk/_assets/verkehr/verkehrsplanung/radverkehr/weitere-radinfrastruktur/zaehlstellen-und-fahrradbarometer/gesamtdatei-stundenwerte.xlsx>

### Aufbau der Rohdaten

- **Tabellenblatt "Standortdaten"**: 35 Dauerzählstellen mit ID,
  Beschreibung (Messquerschnitt), Koordinaten und Inbetriebnahmedatum
  (erste Inbetriebnahme: 12-PA-SCH/Schwedter Steg am 01.03.2012; letzte:
  07-FK-ST/Strausberger Platz und 09-PA-SA-S/Schönhauser Allee am
  22.04.2024).
- **Tabellenblätter "Jahresdatei 2012" … "Jahresdatei 2025"**: pivotierte
  Darstellung — je Zeile eine Stunde (Zeitstempel), je Spalte eine
  Zählstelle (Spaltenkopf: "Zählstellen-ID Inbetriebnahmedatum"),
  Zellenwert = Anzahl der in der Stunde gezählten Raddurchfahrten.
  Die Anzahl der Zählstellen-Spalten wächst mit den Jahren
  (2012/13: 1, ab 2015: 25, 2021: 29, 2022: 30, 2023: 33, 2024/25: 35).
- **Legende der Rohdaten**: leere Zelle = in dem Zeitraum keine Zähldaten
  vorhanden (Datenlücke/Ausfall bzw. vor Inbetriebnahme); `0` = gezählte
  Null; rekonstruierte Lücken sind im Rohexport mit Zählwerten belegt.

## Durchgeführte Datenbereinigung / -transformation

1. **Unpivoten**: Pivotstruktur (Zeile = Stunde, Spalte = Zählstelle) in
   eine Langtabelle umgewandelt:
   `jahr, datum, stunde, wochentag, zaehlzeit, zaehlstelle, beschreibung, zaehlung`.
2. **Zählstellen-Zuordnung**: Die zweistelligen Präfixe der Zählstellen-IDs
   sind zwischen den Blättern inkonsistent (z. B. `17-SK-BRE-O` in
   Standortdaten vs. `17-SZ-BRE-O` in den Jahresblättern; `02-MI-AL-W`
   2021/22 vs. `01-MI-AL-W` ab 2023; `02-PA-SE-N` 2022 vs. `11-PA-SE-N`
   ab 2023; `03-SP-NO-O/W` 2023 vs. `16-SP-NO-O/W` ab 2024).
   Daher wurde jede Spalte über den **Namesteil** (ohne Präfix, z. B.
   `MI-AL-W`) eindeutig den 35 kanonischen Zählstellen der
   Standortdaten zugeordnet; Inbetriebnahmedatum aus dem Spaltenkopf und
   aus den Standortdaten gegengeprüft.
3. **Deduplizierung**: Das Blatt "Jahresdatei 2012" enthält zusätzlich
   das komplette Jahr 2013. Identität mit dem Blatt "Jahresdatei 2013"
   wurde Zelle für Zelle verifiziert (227.760 Zellen, 0 Unterschiede);
   das 2013er-Duplikat wurde verworfen.
4. **Fehlende Werte**: Leere Zellen (`None`/`''`) = Datenlücken (vor
   Inbetriebnahme, Batterie-/Geräteausfall, Übertragungsstörung) und
   wurden **verworfen, nicht mit 0 aufgefüllt** — eine Lücke ist keine
   gemessene Null. Der Rohwert `0` wurde als echte Messung behalten.
5. **Strukturaufräumung**: Leere Zeilen am Ende der Blätter (2017–2021)
   entfernt; alle verbliebenen Werte sind nicht-negative Ganzzahlen.
6. **Ableitung von Wochentag und Zeitraum**: Wochentag (Mo=1 … So=7) und
   Stunde (0–23) aus dem Stundenzeitstempel (Lokalzeit) der
   Dauerzählstellen; Zuordnung: Stunde 0–6 → Nacht, 7–18 → Tag,
   19–23 → Abend.

## Berechnungsmethode

Für jede Zählstunde (Zeitstempel × Zählstelle) wird der gezählte Wert der
Kombination (Wochentag, Zeitraum) zugeschlagen. Über alle Jahre 2012–2025
und alle 35 Zählstellen wird summiert:

```
Summe(w, z) = Σ counts  über alle (Stunde s mit wochentag(s)=w und
                             zeitraum(s)=z, alle Zählstellen, alle Jahre)

pct(w, z) = Summe(w, z) / Σ_z' Summe(w, z') × 100
```

Damit ergeben sich pro Wochentag exakt 100 % auf Nacht, Tag und Abend.
Basis sind die **Raddurchfahrten** (Zählwerte), nicht die Anzahl der
Zeitfenster.

## Kontrollschritte

| Nr. | Kontrolle | Ergebnis |
|-----|-----------|----------|
| K1 | Jede Zählstellen-Spalte jedes Jahresblatts eindeutig einer der 35 Standortdaten-Zählstellen zuordenbar (Namesteil + keine Doppelbelegung) | OK |
| K2 | Inbetriebnahmedatum im Spaltenkopf = Inbetriebnahmedatum in "Standortdaten" | Hinweis zur Rohdatenquelle (keine Auswirkung auf die Zuordnung): Spaltenkopf 2016-06-01 vs. 'Standortdaten' 2016-05-01 (SP-KLO-S). Für 15-SP-KLO-S beginnen die Messwerte tatsächlich am 01.05.2016 → 'Standortdaten' ist korrekt, der Spaltenkopf enthält einen Tippfehler. |
| K3 | 2013er-Block im Blatt "Jahresdatei 2012" identisch mit Blatt "Jahresdatei 2013" (227,760 Zellen, 0 Unterschiede) | OK |
| K4 | Stundenreihen je Jahr lückenlos: 8760 h bzw. 8784 h (Schaltjahre 2012, 2016, 2020, 2024) | Datenlücke in der Rohdatenquelle: 2019 fehlt 2019-03-31 02:00:00 — wird nicht imputiert, bleibt als fehlender Wert bestehen. |
| K5 | Alle Zählwerte nicht-negative Ganzzahlen; keine Textwerte; keine negativen Werte | OK |
| K6 | Pro Wochentag: Nacht + Tag + Abend = 100,000… % | OK |
| K7 | Plausibilität: Summe aller Durchfahrten 2012–2025 = 231,913,521; jeder Wochentag liefert Durchfahrten in allen drei Zeiträumen | OK |

Zusätzlich: Anzahl der verworfenen Lückenwerte und Zählwerte vor
Inbetriebnahme einzelner Stellen werden bei jeder Laufausführung im
Konsolenprotokoll ausgegeben (siehe `protokoll.txt`).

## Ergebnistabelle

(Prozentuale Verteilung der Raddurchfahrten je Wochentag; Spaltensumme
je Wochentag = 100 %)

| Wochentag | Nacht 00–06:59 | Tag 07–18:59 | Abend 19–23:59 |
|-----------|---------------:|-------------:|---------------:|
| Montag | 4.34 % | 78.19 % | 17.48 % |
| Dienstag | 4.34 % | 77.54 % | 18.12 % |
| Mittwoch | 4.57 % | 76.67 % | 18.76 % |
| Donnerstag | 4.73 % | 76.44 % | 18.84 % |
| Freitag | 5.14 % | 76.52 % | 18.33 % |
| Samstag | 7.12 % | 72.08 % | 20.80 % |
| Sonntag | 7.84 % | 73.21 % | 18.95 % |

Anzahlen (Basis):

| Wochentag | Nacht | Tag | Abend | Summe |
|-----------|------:|----:|------:|------:|
| Montag | 1,564,379 | 28,205,671 | 6,304,191 | 36,074,241 |
| Dienstag | 1,690,733 | 30,222,372 | 7,064,668 | 38,977,773 |
| Mittwoch | 1,771,021 | 29,721,815 | 7,274,626 | 38,767,462 |
| Donnerstag | 1,779,086 | 28,774,422 | 7,090,439 | 37,643,947 |
| Freitag | 1,770,499 | 26,332,737 | 6,309,323 | 34,412,559 |
| Samstag | 1,745,971 | 17,685,722 | 5,103,230 | 24,534,923 |
| Sonntag | 1,684,858 | 15,742,840 | 4,074,918 | 21,502,616 |

Visualisierung: `heatmap_wochentage_zeiten.png`
(X: Montag … Sonntag, Y: Nacht, Abend, Tag, Werte: %).

## Dateien

- `gesamtdatei-stundenwerte.xlsx` — Original-Rohdaten (unverändert)
- `radzaehlung_analyse.py` — ausführbares Berechnungsskript (dieses)
- `radzaehlung_rein.csv` — bereinigte Langtabelle (2,518,199 Zählstunden)
- `ergebnis_wochentage.csv` — Ergebnistabelle (Anzahlen + Prozentwerte)
- `heatmap_wochentage_zeiten.png` — Heatmap
- `protokoll.txt` — Konsolenprotokoll des letzten Laufs

## Wiedergabe

```bash
python3 radzaehlung_analyse.py [pfad/gesamtdatei-stundenwerte.xlsx]
```

Abhängigkeiten: Python 3.10+, `openpyxl`, `matplotlib`
(keine sonstigen Abhängigkeiten).

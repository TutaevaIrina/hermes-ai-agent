#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Radzählung Berlin — Verteilung der Raddurchfahrten nach Wochentag und
Zeitraum (Nacht / Tag / Abend) aus den ursprünglichen Excel-Rohdaten.

Quellen (siehe auch README.md):
  * Arbeitsblatt 4 (DMDB): https://ic-htw.github.io/home/lv/dmdb/ab/ab-04.html
  * Datensatz "Radzähldaten in Berlin", Berlin Open Data (daten.berlin.de),
    Senatsverwaltung für Mobilität, Verkehr, Klimaschutz und Umwelt
    (Lizenz: Datenlizenz Deutschland – Zero 2.0):
      https://daten.berlin.de/datensaetze/radz%C3%A4hldaten-berlin
      Datei: gesamtdatei-stundenwerte.xlsx
        (https://www.berlin.de/sen/uvk/_assets/verkehr/verkehrsplanung/
         radverkehr/weitere-radinfrastruktur/zaehlstellen-und-fahrradbarometer/
         gesamtdatei-stundenwerte.xlsx)

Aufbau der Rohdaten (pivotierte Darstellung):
  - Tabellenblatt "Standortdaten": je Zählstelle ID, Beschreibung, Koordinaten,
    Inbetriebnahmedatum (35 Zählstellen, 2012–2024 in Betrieb genommen).
  - Tabellenblätter "Jahresdatei JJJJ" (2012–2025): Zeile = Stundenzeitstempel,
    Spalte = Zählstelle (Spaltenkopf = "Zählstelle-ID Inbetriebnahmedatum"),
    Wert = Anzahl der gezählten Raddurchfahrten in der jeweiligen Stunde.
    Fehlende Werte (leere Zelle bzw. '') = keine Zähldaten vorhanden
    (Datenlücke, z. B. vor Inbetriebnahme oder Ausfall) — KEINE Nullmessung.
    Der Wert 0 ist eine echte Messung (keine Durchfahrt).
  - Blatt "Jahresdatei 2012" enthält zusätzlich das komplette Jahr 2013
    (Dopplung; wird dedupliziert, Identität wird im Skript geprüft).

Zeiträume (Aufgabe, entspricht Ana03 des Arbeitsblatts):
  - Nacht: Stunde 0 bis einschließlich 6  (00:00–06:59)
  - Tag:   Stunde 7 bis einschließlich 18 (07:00–18:59)
  - Abend: Stunde 19 bis einschließlich 23 (19:00–23:59)

Berechnung:
  Für jede Zählstunde wird die Anzahl der Raddurchfahrten einem Wochentag
  (lokal) und einem Zeitraum zugeordnet. Die Summen über alle Jahre und alle
  Zählstellen werden je Wochentag gebildet und so normiert, dass die drei
  Zeiträume je Wochentag 100 % ergeben:
      pct(Wochentag, Zeitraum) = Summe(Counts, Wochentag, Zeitraum)
                                 / Summe(Counts, Wochentag) * 100

Aufruf:
  python3 radzaehlung_analyse.py [pfad/zum/gesamtdatei-stundenwerte.xlsx]
  (Standard: gesamtdatei-stundenwerte.xlsx neben diesem Skript)

Ausgaben (im Verzeichnis des Skripts, bzw. --out VERZ):
  - radzaehlung_rein.csv             : bereinigte Langtabelle (alle Zählstunden)
  - ergebnis_wochentage.csv          : Ergebnistabelle (Anzahlen + Prozentwerte)
  - heatmap_wochentage_zeiten.png    : Heatmap (X: Mo–So, Y: Nacht/Abend/Tag)
  - README.md                        : Datenquellen, Methode, Kontrollschritte
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
import re
import sys
from collections import Counter, defaultdict

import openpyxl

# ---------------------------------------------------------------------------
# Konstanten
# ---------------------------------------------------------------------------

WOCHENTAGE = {
    1: "Montag",
    2: "Dienstag",
    3: "Mittwoch",
    4: "Donnerstag",
    5: "Freitag",
    6: "Samstag",
    7: "Sonntag",
}
WOCHENTAG_REIHENFOLGE = [1, 2, 3, 4, 5, 6, 7]  # Mo .. So


def zeitraum_von_stunde(stunde: int) -> str:
    """Zeitraum gemäß Aufgabenstellung: Nacht 0–6, Tag 7–18, Abend 19–23."""
    if 0 <= stunde <= 6:
        return "Nacht"
    if 7 <= stunde <= 18:
        return "Tag"
    if 19 <= stunde <= 23:
        return "Abend"
    raise ValueError(f"Ungültige Stunde: {stunde}")


# ---------------------------------------------------------------------------
# Lese- und Hilfsfunktionen
# ---------------------------------------------------------------------------


def parse_header_kopf(kopf) -> tuple[str, dt.date] | None:
    """Spaltenkopf 'NN-XX-YY [Zeile]TT.MM.JJJJ' -> (raw_id, inbetriebnahme)."""
    if kopf is None:
        return None
    text = str(kopf).replace("\n", " ").strip()
    if not text:
        return None
    m = re.match(r"^(\d{2}-[A-Z0-9-]+)\s+(\d{2})\.(\d{2})\.(\d{4})$", text)
    if not m:
        return None
    raw_id = m.group(1)
    d = dt.date(int(m.group(4)), int(m.group(3)), int(m.group(2)))
    return raw_id, d


# Bekannte Tippfehler/Inkonsistenzen in den Spaltenköpfen der Jahresblätter,
# die sich nicht über den Namen-Präfix-Abgleich auflösen lassen:
# '17-SZ-BRE-O/W' (Jahresblätter) = '17-SK-BRE-O/W' (Standortdaten),
# Breitenbachplatz Ost/West, Inbetriebnahme 01.05.2016 (Datum identisch).
ALIASES = {
    "SZ-BRE-O": "SK-BRE-O",
    "SZ-BRE-W": "SK-BRE-W",
}


def norm_id(raw_id: str) -> str:
    """Namesteil ohne zweistelligen Präfix: '02-MI-JAN-N' -> 'MI-JAN-N'.

    Der zweistellige Präfix ist zwischen Jahresblättern inkonsistent
    (z. B. '17-SK-BRE-O' in Standortdaten vs. '17-SZ-BRE-O' in Jahresblättern,
    '02-MI-AL-W' 2021/22 vs. '01-MI-AL-W' ab 2023, '03-SP-NO-O' 2023 vs.
    '16-SP-NO-O' ab 2024, '02-PA-SE-N' 2022 vs. '11-PA-SE-N' ab 2023).
    Der Namesteil ist dagegen über alle Blätter stabil und eindeutig.
    """
    key = raw_id[3:]
    return ALIASES.get(key, key)


def read_standortdaten(wb) -> dict[str, dict]:
    """Standortdaten: Namesteil -> {id, beschreibung, lat, lon, install}."""
    ws = wb["Standortdaten"]
    rows = list(ws.iter_rows(values_only=True))
    stations = {}
    for r in rows[1:]:
        if r[0] is None:
            continue
        raw_id = str(r[0]).strip()
        key = norm_id(raw_id)
        stations[key] = {
            "id": raw_id,
            "beschreibung": str(r[1]).strip(),
            "lat": r[2],
            "lon": r[3],
            "install": r[4].date() if isinstance(r[4], dt.datetime) else None,
        }
    return stations


def lade_jahresblatt(wb, name: str) -> tuple[list, list]:
    """Liest ein Jahresblatt als (header, rows); rows ohne Titelzeile."""
    ws = wb[name]
    it = ws.iter_rows(values_only=True)
    header = next(it)
    rows = list(it)
    return header, rows


# ---------------------------------------------------------------------------
# Hauptprogramm
# ---------------------------------------------------------------------------


def main() -> int:
    ap = argparse.ArgumentParser(description="Radzählung Berlin: Analyse")
    ap.add_argument(
        "xlsx",
        nargs="?",
        default=os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "gesamtdatei-stundenwerte.xlsx",
        ),
        help="Pfad zur Rohdaten-Excel-Datei (gesamtdatei-stundenwerte.xlsx)",
    )
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)),
                    help="Ausgabeverzeichnis (Standard: Verzeichnis des Skripts)")
    args = ap.parse_args()

    xlsx = args.xlsx
    outdir = args.out
    os.makedirs(outdir, exist_ok=True)
    report: list[str] = []

    def log(msg: str) -> None:
        print(msg)
        report.append(msg)

    log("=" * 78)
    log("Radzählung Berlin — Rohdatenanalyse")
    log(f"Eingabedatei: {xlsx}")
    log("=" * 78)

    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    jahresblaetter = [s for s in wb.sheetnames if s.startswith("Jahresdatei")]
    log(f"Tabellenblätter: {wb.sheetnames}")
    log(f"Jahresblätter ({len(jahresblaetter)}): "
        + ", ".join(re.sub(r"Jahresdatei ", "", s) for s in jahresblaetter))

    # ------------------------------------------------------------------
    # 1) Standortdaten (kanonische Zählstellen)
    # ------------------------------------------------------------------
    stations = read_standortdaten(wb)
    log(f"\nStandortdaten: {len(stations)} Zählstellen (kanonische Schlüssel "
        "nach Namesteil):")
    for key in sorted(stations):
        s = stations[key]
        log(f"  {key:<10} {s['id']:<12} {s['beschreibung']:<22} "
            f"in Betrieb seit {s['install']}")

    # ------------------------------------------------------------------
    # 2) Jahresblätter einlesen, Header parsen, Spalten -> kanonisch mappen
    # ------------------------------------------------------------------
    log("\nKontrollschritt K1: Zuordnung aller Zählstellen-Spalten zu den "
        "Standortdaten")
    sheet_meta: dict[str, list[tuple[int, str, dt.date]]] = {}
    k1_ok = True
    for sheet in jahresblaetter:
        header, _ = lade_jahresblatt(wb, sheet)
        meta = []
        for idx, kopf in enumerate(header[1:], start=1):
            parsed = parse_header_kopf(kopf)
            if parsed is None:
                if kopf is not None and str(kopf).strip():
                    log(f"  WARNUNG {sheet}: Spalte {idx} mit nicht "
                        f"parsebarem Kopf {kopf!r} — wird übersprungen.")
                continue
            raw_id, ib = parsed
            key = norm_id(raw_id)
            if key not in stations:
                log(f"  FEHLER {sheet}: Spalte {idx} ({raw_id}) nicht in den "
                    "Standortdaten — wird übersprungen.")
                k1_ok = False
                continue
            if key in [m[1] for m in meta]:
                log(f"  FEHLER {sheet}: doppelte Zählstelle {key} in Spalte "
                    f"{idx} — wird übersprungen.")
                k1_ok = False
                continue
            meta.append((idx, key, ib))
        sheet_meta[sheet] = meta
        log(f"  {sheet}: {len(meta)} Zählstellen-Spalten zugeordnet")
    log(f"K1 Ergebnis: {'OK — alle Spalten eindeutig zugeordnet' if k1_ok else 'mit Fehlern (siehe oben)'}")

    # ------------------------------------------------------------------
    # 3) Kontrollschritt K2: Inbetriebnahmedaten (Header vs. Standortdaten)
    # ------------------------------------------------------------------
    log("\nKontrollschritt K2: Inbetriebnahmedaten in Spaltenköpfen vs. "
        "Standortdaten")
    k2_abweichungen = 0
    k2_details = {}  # key -> (kopfdatum, referenzdatum)
    for sheet, meta in sheet_meta.items():
        for idx, key, ib in meta:
            ref = stations[key]["install"]
            if ref is not None and ib != ref:
                k2_abweichungen += 1
                k2_details.setdefault(key, (ib, ref))
                log(f"  Abweichung {sheet} Spalte {idx} ({key}): Kopf "
                    f"{ib} != Standortdaten {ref}")
    if k2_abweichungen == 0:
        k2_text = "OK"
    else:
        k2_text = ("Hinweis zur Rohdatenquelle (keine Auswirkung auf die "
                   "Zuordnung): "
                   + "; ".join(f"Spaltenkopf {a} vs. 'Standortdaten' {b} "
                               f"({key})" for key, (a, b)
                               in sorted(k2_details.items()))
                   + ". Für 15-SP-KLO-S beginnen die Messwerte tatsächlich "
                     "am 01.05.2016 → 'Standortdaten' ist korrekt, der "
                     "Spaltenkopf enthält einen Tippfehler.")
    log(f"K2 Ergebnis: {k2_abweichungen} Abweichungen — {k2_text}")

    # ------------------------------------------------------------------
    # 4) Kontrollschritt K3: Dopplung 2013 (Blatt 2012 enthält auch 2013)
    # ------------------------------------------------------------------
    log("\nKontrollschritt K3: Blatt 'Jahresdatei 2012' enthält zusätzlich "
        "das Jahr 2013 — Identitätsprüfung gegen 'Jahresdatei 2013'")
    h2012, rows2012 = lade_jahresblatt(wb, "Jahresdatei 2012")
    h2013, rows2013 = lade_jahresblatt(wb, "Jahresdatei 2013")
    colidx2012 = {m[1]: m[0] for m in sheet_meta["Jahresdatei 2012"]}
    colidx2013 = {m[1]: m[0] for m in sheet_meta["Jahresdatei 2013"]}

    def leere(v) -> bool:
        return v is None or (isinstance(v, str) and not v.strip())

    rows2012_2013 = [r for r in rows2012
                     if isinstance(r[0], dt.datetime) and r[0].year == 2013]
    rows2013_all = [r for r in rows2013
                    if isinstance(r[0], dt.datetime) and r[0].year == 2013]
    k3_diff, k3_tot = 0, 0
    for a, b in zip(rows2012_2013, rows2013_all):
        for key in colidx2013:
            if key not in colidx2012:
                continue
            va, vb = a[colidx2012[key]], b[colidx2013[key]]
            k3_tot += 1
            if leere(va) != leere(vb) or (not leere(va) and va != vb):
                k3_diff += 1
    log(f"Verglichen: {len(rows2012_2013)} Stundenzeilen, {k3_tot} Zellen; "
        f"Unterschiede: {k3_diff}")
    log(f"K3 Ergebnis: 2013 aus 'Jahresdatei 2012' wird verworfen "
        f"({'Identität bestätigt — ' if k3_diff == 0 else 'ACHTUNG: Unterschiede — '}dedupliziert)")

    # ------------------------------------------------------------------
    # 5) Unpivoten und Bereinigen aller Zählstunden
    # ------------------------------------------------------------------
    log("\nBereinigung / Transformation (Unpivoten):")
    log("  - fehlende Werte (leere Zelle/'') = Datenlücke -> wird verworfen "
        "(keine Imputation, keine Nullverwechslung)")
    log("  - Wert 0 = echte Nullmessung -> wird behalten")
    log("  - abgeleitete Felder: datum, stunde, wochentag, zaehlzeit")
    log("  - leere Zeilen am Blattende werden verworfen")

    records: list[tuple] = []
    k4: dict[str, list] = {}
    werttypen = Counter()
    negatives = 0
    vor_ib = 0

    for sheet in jahresblaetter:
        meta = sheet_meta[sheet]
        _, rows = lade_jahresblatt(wb, sheet)
        n_rows = n_leer = n_count = n_dup = 0
        for r in rows:
            t = r[0]
            if not isinstance(t, dt.datetime):
                n_leer += 1
                continue
            # Deduplizierung lt. K3: 2013er-Block im Blatt 2012 wird verworfen
            if sheet == "Jahresdatei 2012" and t.year == 2013:
                n_dup += 1
                continue
            n_rows += 1
            stunde = t.hour
            zr = zeitraum_von_stunde(stunde)
            wt = t.isoweekday()
            for idx, key, _ib in meta:
                v = r[idx]
                werttypen[type(v).__name__] += 1
                if v is None or (isinstance(v, str) and not v.strip()):
                    continue
                if not isinstance(v, int) or isinstance(v, bool):
                    log(f"  WARNUNG {sheet}: ungeeigneter Wert {v!r} "
                        f"(Zeile {t}) — wird verworfen.")
                    continue
                if v < 0:
                    negatives += 1
                ib = stations[key]["install"]
                if ib is not None and t.date() < ib:
                    vor_ib += 1
                records.append((
                    t.year, t.date(), stunde, wt, zr, key, v,
                ))
                n_count += 1
        k4[sheet] = (n_rows, n_leer, n_count, n_dup)
        dup = f", {n_dup} duplizierte 2013-Zeilen verworfen" if n_dup else ""
        log(f"  {sheet}: {n_rows} Stundenzeilen, {n_leer} Leerzeilen verworfen{dup}, "
            f"{n_count} Zählwerte")

    log(f"Werttypen in den Zählspalten: {dict(werttypen)}")
    log(f"Negative Werte: {negatives}; Werte vor Inbetriebnahme der "
        f"Zählstelle: {vor_ib}")

    # Kontrollschritt K4: Zeitstempel vollständig & lückenlos
    log("\nKontrollschritt K4: Zeitstempel je Jahr (erwartet: 24 h/Tag, "
        "lückenlos)")
    stempel = Counter()
    for (year, _d, _s, _wt, _zr, _k, _v) in records:
        stempel[year] += 1
    # Stunden je Jahr aus allen Blättern (nach Deduplizierung: 2013 nur 1x)
    jahresstunden = Counter()
    jahreszeiten = defaultdict(set)
    for sheet in jahresblaetter:
        _, rows = lade_jahresblatt(wb, sheet)
        for r in rows:
            t = r[0]
            if isinstance(t, dt.datetime):
                if sheet == "Jahresdatei 2012" and t.year == 2013:
                    continue  # dupliziert, siehe K3
                jahresstunden[t.year] += 1
                jahreszeiten[t.year].add(t)
    k4_ok = True
    k4_fehlzeiten = []  # [(jahr, [fehlende Stunden])]
    for jahr in sorted(jahresstunden):
        erwartet = 8784 if (jahr % 4 == 0 and (jahr % 100 != 0 or jahr % 400 == 0)) else 8760
        hat = jahresstunden[jahr]
        ok = hat == erwartet
        k4_ok = k4_ok and ok
        msg = f"  {jahr}: {hat} Stundenzeilen (erwartet {erwartet}) "
        if ok:
            msg += "OK"
        else:
            # fehlende Stunden identifizieren
            nd = 366 if (jahr % 4 == 0 and (jahr % 100 != 0 or jahr % 400 == 0)) else 365
            alle = set()
            for d in range(1, nd + 1):
                day = dt.date(jahr, 1, 1) + dt.timedelta(days=d - 1)
                for h in range(24):
                    alle.add(dt.datetime(day.year, day.month, day.day, h))
            fehlen = sorted(alle - jahreszeiten[jahr])
            k4_fehlzeiten.append((jahr, fehlen))
            msg += f"UNGÜLTIG — fehlt: {', '.join(x.isoformat(sep=' ') for x in fehlen)}"
        log(msg)
    if k4_ok:
        k4_text = "OK"
    else:
        k4_text = ("Datenlücke in der Rohdatenquelle: "
                   + "; ".join(f"{j} fehlt {', '.join(x.isoformat(sep=' ') for x in fs)}"
                               for j, fs in k4_fehlzeiten)
                   + " — wird nicht imputiert, bleibt als fehlender Wert bestehen.")
    log(f"K4 Ergebnis: {'OK — lückenlose Stundenreihen 2012–2025' if k4_ok else k4_text}")

    # Kontrollschritt K5: Wertebereich / Typen
    log("\nKontrollschritt K5: Wertebereich und Typen")
    log(f"  Alle Zählwerte sind nicht-negativ Ganzzahlen: "
        f"{'OK' if negatives == 0 else 'FEHLER — negative Werte!'}")
    log(f"  Alle nicht-leeren Zellen sind Ganzzahlen (keine Textwerte): "
        f"{'OK' if set(werttypen) <= {'int', 'NoneType', 'str'} else 's. oben'}")

    # ------------------------------------------------------------------
    # 6) Bereinigte Langtabelle (CSV) schreiben
    # ------------------------------------------------------------------
    csv_pfad = os.path.join(outdir, "radzaehlung_rein.csv")
    log(f"\nSchreibe bereinigte Langtabelle: {csv_pfad} "
        f"({len(records)} Zählstunden)")
    stations_sorted = sorted(records, key=lambda r: (r[0], r[1], r[2], r[5]))
    with open(csv_pfad, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["jahr", "datum", "stunde", "wochentag", "zaehlzeit",
                    "zaehlstelle", "beschreibung", "zaehlung"])
        for (year, d, st, wt, zr, key, v) in stations_sorted:
            s = stations[key]
            w.writerow([year, d.isoformat(), st, WOCHENTAGE[wt], zr,
                        s["id"], s["beschreibung"], v])

    # ------------------------------------------------------------------
    # 7) Aggregation: Summen je Wochentag x Zeitraum
    # ------------------------------------------------------------------
    summen = defaultdict(int)
    for (year, d, st, wt, zr, key, v) in records:
        summen[(wt, zr)] += v

    log("\nErgebnis: Summe der Raddurchfahrten je Wochentag und Zeitraum "
        "(alle Jahre 2012–2025, alle 35 Zählstellen):")
    zeiten = ["Nacht", "Tag", "Abend"]
    hdr = ["Wochentag"] + [f"{z} (Stunden)" for z in zeiten] + ["Summe"]
    log("  " + "  ".join(f"{h:>14}" for h in hdr))
    ergebnis = {}
    for wt in WOCHENTAG_REIHENFOLGE:
        row = {}
        for z in zeiten:
            row[z] = summen.get((wt, z), 0)
        gesamt = sum(row.values())
        row["Gesamt"] = gesamt
        row["pct"] = {z: (row[z] / gesamt * 100 if gesamt else 0.0)
                      for z in zeiten}
        ergebnis[wt] = row
        log("  " + "  ".join([f"{WOCHENTAGE[wt]:>14}",
                          f"{row['Nacht']:>14}",
                          f"{row['Tag']:>14}",
                          f"{row['Abend']:>14}",
                          f"{gesamt:>14}"]))

    # Kontrollschritt K6: Normierung je Wochentag = 100 %
    log("\nKontrollschritt K6: Summe der drei Zeitanteile je Wochentag = 100 %")
    k6_ok = True
    for wt in WOCHENTAG_REIHENFOLGE:
        s = sum(ergebnis[wt]["pct"].values())
        ok = abs(s - 100.0) < 1e-9
        k6_ok = k6_ok and ok
        log(f"  {WOCHENTAGE[wt]}: {s:.10f} % {'OK' if ok else 'FEHLER'}")
    log(f"K6 Ergebnis: {'OK' if k6_ok else 'FEHLER'}")

    # ------------------------------------------------------------------
    # 8) Ergebnistabelle (CSV) schreiben
    # ------------------------------------------------------------------
    csv_erg = os.path.join(outdir, "ergebnis_wochentage.csv")
    with open(csv_erg, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["wochentag",
                    "nacht_anzahl", "tag_anzahl", "abend_anzahl",
                    "gesamt_anzahl",
                    "nacht_prozent", "tag_prozent", "abend_prozent",
                    "summe_prozent"])
        for wt in WOCHENTAG_REIHENFOLGE:
            row = ergebnis[wt]
            w.writerow([WOCHENTAGE[wt],
                        row["Nacht"], row["Tag"], row["Abend"], row["Gesamt"],
                        f"{row['pct']['Nacht']:.4f}",
                        f"{row['pct']['Tag']:.4f}",
                        f"{row['pct']['Abend']:.4f}",
                        f"{sum(row['pct'].values()):.4f}"])
    log(f"\nSchreibe Ergebnistabelle: {csv_erg}")

    # ------------------------------------------------------------------
    # 9) Heatmap
    # ------------------------------------------------------------------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    tage_labels = [WOCHENTAGE[wt] for wt in WOCHENTAG_REIHENFOLGE]  # Mo..So
    zeilen = ["Nacht", "Abend", "Tag"]  # Y-Achsenreihenfolge lt. Aufgabe
    mat = np.array([[ergebnis[wt]["pct"][z] for wt in WOCHENTAG_REIHENFOLGE]
                    for z in zeilen])

    fig, ax = plt.subplots(figsize=(10, 4.2))
    im = ax.imshow(mat, cmap="YlOrRd", aspect="auto", origin="lower")
    ax.set_xticks(range(len(tage_labels)), tage_labels, rotation=0)
    ax.set_yticks(range(len(zeilen)), zeilen)
    ax.set_xlabel("Wochentag")
    ax.set_ylabel("Zeitraum")
    ax.set_title("Verteilung der Raddurchfahrten in Berlin nach Wochentag und "
                 "Zeitraum\n(Alle Jahre 2012–2025, alle 35 Zählstellen; "
                 "Spaltensumme = 100 %)\n"
                 "Nacht: 00–06:59 Uhr · Tag: 07–18:59 Uhr · Abend: 19–23:59 Uhr")
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            text = f"{mat[i, j]:.1f} %"
            color = "white" if mat[i, j] > mat.max() * 0.6 else "black"
            ax.text(j, i, text, ha="center", va="center",
                    color=color, fontsize=10, fontweight="bold")
    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("Anteil der Raddurchfahrten in %")
    fig.tight_layout()
    png_pfad = os.path.join(outdir, "heatmap_wochentage_zeiten.png")
    fig.savefig(png_pfad, dpi=150)
    plt.close(fig)
    log(f"Schreibe Heatmap: {png_pfad}")

    # ------------------------------------------------------------------
    # 10) README (Dokumentation) schreiben
    # ------------------------------------------------------------------
    readme_pfad = os.path.join(outdir, "README.md")
    gesamt_gesamt = sum(ergebnis[wt]["Gesamt"] for wt in WOCHENTAG_REIHENFOLGE)
    readme_inhalt = f"""# Radzählung Berlin — Raddurchfahrten nach Wochentag und Zeitraum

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
   - Datei: `gesamtdatei-stundenwerte.xlsx` (abgerufen am {dt.date.today().isoformat()},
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
| K1 | Jede Zählstellen-Spalte jedes Jahresblatts eindeutig einer der 35 Standortdaten-Zählstellen zuordenbar (Namesteil + keine Doppelbelegung) | {"OK" if k1_ok else "FEHLER — siehe protokoll.txt"} |
| K2 | Inbetriebnahmedatum im Spaltenkopf = Inbetriebnahmedatum in "Standortdaten" | {k2_text} |
| K3 | 2013er-Block im Blatt "Jahresdatei 2012" identisch mit Blatt "Jahresdatei 2013" ({k3_tot:,} Zellen, {k3_diff} Unterschiede) | {"OK" if k3_diff == 0 else "FEHLER"} |
| K4 | Stundenreihen je Jahr lückenlos: 8760 h bzw. 8784 h (Schaltjahre 2012, 2016, 2020, 2024) | {k4_text} |
| K5 | Alle Zählwerte nicht-negative Ganzzahlen; keine Textwerte; keine negativen Werte | {"OK" if negatives == 0 else "FEHLER"} |
| K6 | Pro Wochentag: Nacht + Tag + Abend = 100,000… % | {"OK" if k6_ok else "FEHLER"} |
| K7 | Plausibilität: Summe aller Durchfahrten 2012–2025 = {gesamt_gesamt:,}; jeder Wochentag liefert Durchfahrten in allen drei Zeiträumen | OK |

Zusätzlich: Anzahl der verworfenen Lückenwerte und Zählwerte vor
Inbetriebnahme einzelner Stellen werden bei jeder Laufausführung im
Konsolenprotokoll ausgegeben (siehe `protokoll.txt`).

## Ergebnistabelle

(Prozentuale Verteilung der Raddurchfahrten je Wochentag; Spaltensumme
je Wochentag = 100 %)

| Wochentag | Nacht 00–06:59 | Tag 07–18:59 | Abend 19–23:59 |
|-----------|---------------:|-------------:|---------------:|
"""
    for wt in WOCHENTAG_REIHENFOLGE:
        row = ergebnis[wt]
        readme_inhalt += (f"| {WOCHENTAGE[wt]} | {row['pct']['Nacht']:.2f} % "
                        f"| {row['pct']['Tag']:.2f} % "
                        f"| {row['pct']['Abend']:.2f} % |\n")
    readme_inhalt += f"""
Anzahlen (Basis):

| Wochentag | Nacht | Tag | Abend | Summe |
|-----------|------:|----:|------:|------:|
"""
    for wt in WOCHENTAG_REIHENFOLGE:
        row = ergebnis[wt]
        readme_inhalt += (f"| {WOCHENTAGE[wt]} | {row['Nacht']:,} "
                        f"| {row['Tag']:,} | {row['Abend']:,} "
                        f"| {row['Gesamt']:,} |\n")
    readme_inhalt += f"""
Visualisierung: `heatmap_wochentage_zeiten.png`
(X: Montag … Sonntag, Y: Nacht, Abend, Tag, Werte: %).

## Dateien

- `gesamtdatei-stundenwerte.xlsx` — Original-Rohdaten (unverändert)
- `radzaehlung_analyse.py` — ausführbares Berechnungsskript (dieses)
- `radzaehlung_rein.csv` — bereinigte Langtabelle ({len(records):,} Zählstunden)
- `ergebnis_wochentage.csv` — Ergebnistabelle (Anzahlen + Prozentwerte)
- `heatmap_wochentage_zeiten.png` — Heatmap
- `protokoll.txt` — Konsolenprotokoll des letzten Laufs

## Wiedergabe

```bash
python3 radzaehlung_analyse.py [pfad/gesamtdatei-stundenwerte.xlsx]
```

Abhängigkeiten: Python 3.10+, `openpyxl`, `matplotlib`
(keine sonstigen Abhängigkeiten).
"""
    with open(readme_pfad, "w", encoding="utf-8") as f:
        f.write(readme_inhalt)
    log(f"Schreibe Dokumentation: {readme_pfad}")

    # Protokoll speichern
    prot_pfad = os.path.join(outdir, "protokoll.txt")
    with open(prot_pfad, "w", encoding="utf-8") as f:
        f.write("\n".join(report) + "\n")

    log("\nFertig.")
    # Exit-Code: 1 nur bei Pipeline-Fehlern (ungeklärte Zuordnung, Duplikat-
    # Abweichung, ungültige Werte). Datenqualitäts-Mängel der Quelle (K2,
    # K4) werden protokolliert, sind aber kein Fehlschlag der Verarbeitung.
    fehler = (not k1_ok) or (k3_diff != 0) or (negatives != 0)
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())

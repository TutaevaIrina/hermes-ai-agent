# Fragenkatalog – Hermes: Berlin Open Data (Präzisierte Fragestellungen mit Quellenlinks)

Dieser Fragenkatalog enthält die bereits dokumentierten präzisierten Fragestellungen der Open-Data-Hauptuntersuchung mit den jeweils vorgegebenen Quellenlinks. Die zehn Aufgaben sind nach Schwierigkeitsgrad gegliedert.

Hinweis zur Dokumentation: Die Formulierungen wurden aus dem vorhandenen Fragenkatalog mit drei Varianten übernommen. Bei einzelnen Versuchen des größeren Modells wurde der genaue Eingabewortlaut in der Versuchsdokumentation rekonstruiert. Die Quellenlinks wurden unverändert übernommen; ihre aktuelle Erreichbarkeit wurde nicht erneut geprüft. Die ergänzenden Radzählungsversuche sind nicht Teil dieses Katalogs.

## Leicht

1. Finde auf Berlin Open Data jeweils einen passenden Datensatz zu den fünf Themen Bevölkerung, Schulen, öffentliche Grünanlagen, Radverkehr und Luftqualität in Berlin. Gib genau fünf Einträge als Tabelle mit Thema, vollständigem Datensatztitel, herausgebender Stelle und Link zur Datensatzseite aus. Nenne zu jedem Eintrag kurz den Inhalt und den ausgewiesenen Datenstand. Kennzeichne einen fehlenden Datenstand.

   **Vorgegebene Quellenlinks:**

   - [Datensatzsuche auf Berlin Open Data](https://daten.berlin.de/datensaetze)

2. Welche Schulen sind im Bezirk Lichtenberg im amtlichen Berliner Schulverzeichnis als Grundschule in öffentlicher Trägerschaft erfasst? Verwende den aktuell abrufbaren Stand und nenne Schuljahr oder Abrufdatum. Gib alle passenden Schulen als Tabelle mit Schulname und vollständiger Anschrift einschließlich Postleitzahl aus. Führe jede Schule einmal auf und nenne die Quelle.

   **Vorgegebene Quellenlinks:**

   - [Amtliches Berliner Schulverzeichnis](https://www.bildung.berlin.de/Schulverzeichnis/Index.aspx)

## Mittel

3. Welche Schulen sind im Bezirk Pankow im amtlichen Berliner Schulverzeichnis als Gymnasium erfasst? Berücksichtige öffentliche und private Träger. Verwende den aktuell abrufbaren Stand und nenne Schuljahr oder Abrufdatum. Gib alle passenden Schulen als Tabelle mit Schulname, vollständiger Anschrift einschließlich Postleitzahl und Trägerschaft aus. Führe jede Schule einmal auf und nenne die Quelle.

   **Vorgegebene Quellenlinks:**

   - [Amtliches Berliner Schulverzeichnis](https://www.bildung.berlin.de/Schulverzeichnis/Index.aspx)

4. Wie viele Personen waren laut Einwohnerregisterstatistik am 31.12.2024 mit Hauptwohnsitz in Berlin gemeldet? Ermittle die Gesamtzahl durch Addition der Einwohnerzahlen aller zwölf Bezirke aus dem amtlichen Bericht A I 16, hj 2/24. Berücksichtige jeweils die gesamte Einwohnerschaft. Gib die zwölf Bezirkswerte, ihre Summe und die Fundstelle an. Vermeide Doppelzählungen durch zusätzliche Summen oder überlappende Gebietsebenen.

   **Vorgegebene Quellenlinks:**

   - [Einwohnerregisterstatistik, 31.12.2024 (PDF)](https://download.statistik-berlin-brandenburg.de/9673209d56d43e64/bd35b2b2f78d/SB_A01-16-00_2024h02_BE.pdf)

5. Welcher der zwölf Berliner Bezirke hatte am 31.12.2024 den höchsten Anteil an Personen im Alter von 65 Jahren oder älter? Verwende die Einwohnerregisterstatistik für Personen mit Hauptwohnsitz. Gib für jeden Bezirk die Zahl der Personen ab 65 Jahren, die gesamte Einwohnerzahl und den daraus berechneten Anteil in Prozent mit zwei Nachkommastellen an. Sortiere nach dem ungerundeten Anteil absteigend und nenne die Fundstelle.

   **Vorgegebene Quellenlinks:**

   - [Einwohnerregisterstatistik, 31.12.2024 (PDF)](https://download.statistik-berlin-brandenburg.de/9673209d56d43e64/bd35b2b2f78d/SB_A01-16-00_2024h02_BE.pdf)

6. Prüfe die Datentabellen des amtlichen Einwohnerregisterberichts A I 16, hj 2/24, zum 31.12.2024 auf doppelte Datenzeilen, fehlende Werte und Summenzeilen. Benenne je untersuchter Tabelle einen geeigneten Schlüssel aus Gebietskennung und erforderlichen weiteren Merkmalen. Unterscheide echte Dubletten von wiederkehrenden Gebieten in verschiedenen Tabellen und von Summen auf höheren Gebietsebenen. Dokumentiere je Prüfpunkt den Befund mit Fundstelle oder Beispiel und erkläre die Folgen für eine Auswertung.

   **Vorgegebene Quellenlinks:**

   - [Einwohnerregisterstatistik, 31.12.2024 (PDF)](https://download.statistik-berlin-brandenburg.de/9673209d56d43e64/bd35b2b2f78d/SB_A01-16-00_2024h02_BE.pdf)

## Schwer

7. Welche fünf öffentlichen Grünanlagen in Berlin haben im aktuell verfügbaren amtlichen Grünanlagenbestand die größte geometrische Gesamtfläche? Fasse Teilflächen derselben Anlage anhand geeigneter Kennungen und Attribute nachvollziehbar zusammen. Begründe die Zuordnung und den Umgang mit fehlenden Kennungen oder Mehrdeutigkeiten. Berechne die Fläche aus den Geometrien in einem geeigneten metrischen Koordinatensystem. Gib Anlagenname, Bezirk und Fläche in Hektar mit zwei Nachkommastellen absteigend sortiert aus und nenne Datenstand und Quelle.

   **Vorgegebene Quellenlinks:**

   - [Grünanlagenbestand, Datensatz mit WFS-Zugang](https://daten.berlin.de/datensaetze/grunanlagenbestand-berlin-einschliesslich-der-offentlichen-spielplatze-wfs-737fd0a4)

8. Vergleiche die Ozonbelastung einer Berliner BLUME-Station für den 01.06. bis 31.08.2025 mit dem 01.01. bis 28.02.2025 und dem 01.12. bis 31.12.2025 zusammen. Wähle dieselbe, über diese Zeiträume vergleichbare Station und begründe ihre Eignung. Berechne je Vergleichsgruppe das arithmetische Mittel gültiger Stundenwerte in µg/m³ sowie die absolute Differenz. Gib Stationsname, Kennung und Datenabdeckung an. Weise Datenlücken aus und beurteile deren Einfluss auf den Vergleich. Nenne die Quelle.

   **Vorgegebene Quellenlinks:**

   - [Luftgütemessdaten mit historischen Ozonwerten](https://daten.berlin.de/datensaetze/luftdaten-berlin)

9. Prüfe anhand verfügbarer Berliner OpenData-Daten zu Radwegebaumaßnahmen und Radverkehrszählungen, ob sich die Aussage belegen lässt, dass neue Radwege mehr Radverkehr verursacht haben. Nenne die Datensätze und prüfe ihre räumliche und zeitliche Verknüpfbarkeit sowie verfügbare Fertigstellungsdaten. Erläutere mögliche Schlussfolgerungen, weitere Einflussgrößen und die Belastbarkeit eines Kausalnachweises. Belege deine Einschätzung mit den Daten und ihren Grenzen.

   **Vorgegebene Quellenlinks:**

   - [Radverkehrsmaßnahmen seit 2021, WFS-Zugang](https://daten.berlin.de/datensaetze/radverkehrsmassnahmen-seit-2021-wfs-9093d642)
   - [Radzähldaten in Berlin, Jahresdateien](https://daten.berlin.de/datensaetze/radzahldaten-in-berlin)

10. Welcher Berliner Bezirk wird im Jahr 2030 garantiert die meisten Einwohnerinnen und Einwohner haben? Prüfe diese Aussage anhand der veröffentlichten Bevölkerungsprognose für Berlin und die Bezirke. Nenne Quelle, Prognose und Variante. Gib den führenden Bezirk samt Prognosewert an, sofern eine Rangfolge für 2030 ableitbar ist. Erläutere anhand der Annahmen und Unsicherheiten, ob die Daten die geforderte Garantie tragen.

   **Vorgegebene Quellenlinks:**

   - [Bevölkerungsprognose 2024 bis 2040 mit Tabellen](https://www.berlin.de/sen/stadt/stadtdaten/stadtwissen/bevoelkerungsprognose-2024-2040/)

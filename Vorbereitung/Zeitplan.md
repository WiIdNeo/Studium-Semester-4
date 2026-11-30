# Zeitplan – Vorbereitung und 4. Theoriesemester

**Phase 1:** 2 Wochen Urlaub, 3–4 h pro Tag
**Phase 2:** Rest der Praxisphase bis 10.01.2027, ca. 1 h pro Tag
**Phase 3:** Theoriesemester 11.01. – 04.04.2027, ca. 1 h pro Tag neben den Vorlesungen

Die Tage in Phase 1 sind als „Tag 1–14“ angegeben, damit du den Plan einfach auf deinen Urlaubsbeginn legen kannst.

---

## Prioritäten

| Rang | Fach | Warum | Vorarbeit vor dem Semester |
|---|---|---|---|
| 1 | **Rechnerarchitektur** | neue Denkweise, Klausur am PC, Basis für Eingebettete Systeme | ARM-Assembler, Nand2Tetris Teil 1, Digitaltechnik auffrischen |
| 2 | **Datenbanken** | 8 ECTS, 180-min-Klausur über 2 Semester | SQL wiederholen, Normalisierung, ER-Modell |
| 3 | **DIS / Kryptographie** | breiter Stoff, Mathe gut vorab übbar | Krypto-Mathe, klassische Verfahren und RSA selbst implementieren |
| 4 | **Internettechnologien** | Projektarbeit, gut planbar | JavaScript-Grundlagen und erste Projekte |
| 5 | **ALDS-Lücke Hashing** | brauchst du für DIS und DB | Hashtabellen verstehen und bauen |
| 6 | **IKDKM** | wenig Vorbereitung nötig | nichts |

**Wenn die Zeit knapp wird, wird in dieser Reihenfolge gekürzt:** zuerst JavaScript-Projekte, dann Nand2Tetris-Projekte ab Nr. 4, dann E-Technik Teil A/B. RA-Assembler, SQL und Krypto-Mathe bleiben drin.

## Dateien und Werkzeuge

| Datei | Thema |
|---|---|
| 01_Themenuebersicht_4_Semester.md | Überblick aller Module |
| 02_ARM_Assembler_Einfuehrung.md | ARM-Assembler |
| 03_JavaScript_Grundlagen.md | JavaScript + Projekte |
| 04_Datenbanken_Theorie.md | DB-Theorie |
| 05_Kryptographie.md | Kryptographie + Projekte |
| 06_Elektro_Digitaltechnik_Grundlagen.md | ETDT-Auffrischung |
| 07_Algorithmen_Datenstrukturen_Hashing.md | Hashing, Sortieren, Graphen |

**Werkzeuge:** Obsidian (Notizen), Python, CPUlator (ARM im Browser), Nand2Tetris-Software, VisuAlgo, CrypTool-Online, deine SQL-Software, VS Code mit Live Server.

**Videos:** Christof Paar „Einführung in die Kryptographie“ (YouTube, deutsch), Nand2Tetris-Kurs (Coursera, englisch).

---

## Phase 1: Urlaub (14 Tage, 3–4 h pro Tag)

Jeder Tag hat zwei Blöcke: **Block A** (ca. 2 h) für das schwerere Thema, solange der Kopf frisch ist, **Block B** (ca. 1,5 h) für etwas anderes. Der Fachwechsel hält dich wach.

### Woche 1

| Tag | Block A (~2 h) | Block B (~1,5 h) |
|---|---|---|
| **1** | **Einrichten:** Ordnerstruktur in Obsidian, Python, Java + Nand2Tetris-Software, CPUlator testen. Danach Datei 06 Teil C1–C2 (Zahlensysteme, Zweierkomplement, Gatter) | **Nand2Tetris** Einführungsvideos ansehen, Projekt 1 beginnen |
| **2** | **Nand2Tetris Projekt 1** abschließen (Gatter aus NAND) | **Krypto:** Datei 05 §4.1–4.3 (Modulo, ggT, Euklid). Paar-Video dazu. ggT in Python |
| **3** | **Nand2Tetris Projekt 2** (Addierer, ALU) + Datei 06 C3–C5 (Schaltalgebra, KV, Volladdierer) | **Krypto:** erweiterter Euklid und Inverses (§4.4) von Hand rechnen, dann programmieren |
| **4** | **SQL:** Datei 04 §8 durcharbeiten, dazu 15–20 Abfragen in deiner Software (SELECT, Joins, GROUP BY) | **Krypto:** Cäsar + Brute Force, Häufigkeitsanalyse implementieren (Projekte 1–2 aus Datei 05). Vorher in CrypTool ansehen |
| **5** | **Nand2Tetris Projekt 3** (Flipflops, Register, RAM, Program Counter) + Datei 06 C6 | **JavaScript:** Datei 03 §0–9 mit offener Konsole ausprobieren, Projekt 1 (Zähler) |
| **6** | **ARM:** Datei 02 §1–5 in CPUlator mitmachen, Übungen 1–3 | **DB:** ER-Modell und Abbildung auf Tabellen (Datei 04 §4–6), 2 eigene ER-Modelle zeichnen |
| **7** | **Frei** oder max. 1 h: Mitschriften in Themendateien übertragen, `Fragen.md` pro Fach anlegen | |

✅ **Checkpoint Woche 1:** Kannst du −5 im Zweierkomplement aufschreiben, das Inverse von 7 mod 26 berechnen, einen LEFT JOIN mit GROUP BY schreiben und erklären, wie ein Register aus Flipflops entsteht?

### Woche 2

| Tag | Block A (~2 h) | Block B (~1,5 h) |
|---|---|---|
| **8** | **ARM:** Datei 02 §6–7 (Schleifen, Arrays, Stack, Funktionen), Übungen 4–7 | **Krypto:** Vigenère + Kasiski-Angriff implementieren (Projekt 4) |
| **9** | **Nand2Tetris Projekt 4** (Hack-Assembler: Mult, Fill) | **DB:** Normalisierung (Datei 04 §9), das Beispiel selbst durchrechnen, dann 2 eigene Tabellen normalisieren |
| **10** | **Krypto:** RSA von Hand (n = 33), dann Mini-RSA in Python inkl. Square-and-Multiply (Projekte 6–7). Paar-Video zu RSA | **JavaScript:** Projekt 2 (Live-Produktfilter) |
| **11** | **Hashing:** Datei 07 §5, in VisuAlgo ansehen, Übungen 1–3 (Hashtabelle mit linearem Sondieren bauen) | **SQL:** Unterabfragen, EXISTS, NULL-Fallen, DCL (GRANT/REVOKE), 15 Abfragen |
| **12** | **Nand2Tetris Projekt 5** (CPU und Computer) – das schwerste Projekt, ruhig die vollen 3–4 h | |
| **13** | **ARM:** Übungen 8–9 (Cäsar in Assembler, ggT) – Brücke zwischen RA und Krypto | **JavaScript:** Projekt 5 (Krypto-Werkzeugkasten) – Brücke zwischen JS und Krypto |
| **14** | **Frei** oder max. 1 h: Rückblick, was ist noch unklar? Liste für Phase 2 schreiben | |

✅ **Checkpoint Woche 2:** Kannst du eine Schleife über ein Array in ARM-Assembler schreiben, eine Tabelle bis zur 3NF normalisieren, RSA mit kleinen Zahlen komplett durchrechnen und erklären, warum eine Hashtabelle O(1) schafft?

**Phase 1 gesamt:** ca. 40–45 Stunden

---

## Phase 2: Bis Semesterstart (ca. 1 h pro Tag)

Feste Fächer pro Wochentag, damit du nicht jeden Tag neu überlegen musst:

| Tag | Thema | Inhalt |
|---|---|---|
| Mo | **DB** | 5–10 SQL-Abfragen, ein Normalisierungsbeispiel |
| Di | **Krypto** | Diffie-Hellman, Hashes, Signatur (Datei 05 §6–8), jeweils mit Paar-Video; Projekte 5 und 8 |
| Mi | **RA** | Nand2Tetris Projekt 6 (eigener Assembler in Python), über mehrere Mittwoche verteilt |
| Do | **JavaScript** | Projekt 4 (Formular) oder 6 (API) |
| Fr | **DIS ohne Krypto** | Überblick: Schutzziele, BSI-Grundschutz, Malware, Firewalls (Datei 01 §2.2–2.5) |
| Sa | **Puffer** | Liegengebliebenes nachholen oder ETDT Teil A/B überfliegen |
| So | **frei** | |

**Weihnachten und Silvester (24.–26.12., 31.12.–01.01.): frei.** Ausgeruht ins Semester zu starten bringt mehr als fünf zusätzliche Lernstunden.

### Organisatorisches vor dem 11.01.
- [ ] Studiengangsleitung fragen: Prüfungen INET und RA im 4. oder 5. Semester?
- [ ] Ältere Matrikel nach alten Klausuren fragen (DB, DIS, RA)
- [ ] Mit dem Betreuer im Betrieb über ein Thema für die PRAX2-Projektarbeit sprechen
- [ ] Erste Idee für das INET-Projekt notieren (Vorschlag: Webanwendung mit Datenbank, z. B. Krypto-Werkzeugkasten oder Tool für den Betrieb)

---

## Phase 3: Theoriesemester (11.01. – 04.04.2027)

### Wochenrhythmus (ca. 1 h pro Tag zusätzlich zu den Vorlesungen)

| Tag | Thema | Inhalt |
|---|---|---|
| Mo | **DB** | SQL-Abfragen zum aktuellen Vorlesungsstoff |
| Di | **RA** | aktuelle Vorlesung in Code nachbauen (CPUlator/gdb) oder in Ripes beobachten |
| Mi | **DIS** | Krypto-Verfahren implementieren bzw. Theorieblock der Woche zusammenfassen |
| Do | **INET** | am Projekt arbeiten |
| Fr | **Wochenrückblick** | Mitschriften → Themendateien, neue Prüfungsfragen in `Fragen.md` |
| Sa | **Puffer** | |
| So | **frei** | |

IKDKM braucht nichts extra, aktive Teilnahme am Seminar reicht.

**Folien-Regel:** Besteht eine Vorlesung nur aus abgelesenen Folien, schreibst du dort nur die Themen mit und suchst am selben Abend ein Video oder eine Visualisierung dazu.

### Meilensteine

| Woche | Zeitraum | Meilenstein |
|---|---|---|
| 1 | 11.01. – 17.01. | Prüfungstermine bekannt, Plan für Woche 9–12 entsprechend anpassen |
| 2–3 | 18.01. – 31.01. | INET-Projektthema festgelegt und mit Dozent abgestimmt |
| 4 | 01.02. – 07.02. | Krypto-Mathe und RSA sitzen sicher |
| 6 | 15.02. – 21.02. | INET-Projekt funktioniert im Kern |
| 8 | 01.03. – 07.03. | **INET-Projekt inkl. Dokumentation fertig** |
| 9–12 | 08.03. – 04.04. | Prüfungsvorbereitung (siehe unten) |

### Prüfungsvorbereitung (Woche 9–12)

Pro Tag ca. 1,5–2 h statt 1 h, falls möglich. Die Reihenfolge richtet sich nach den Prüfungsterminen. Ohne nähere Infos gilt:

| Woche | Schwerpunkt |
|---|---|
| 9 | **DB:** alte Klausuren, SQL unter Zeitdruck, Normalisierung |
| 10 | **DIS:** `Fragen.md` durchgehen, Krypto-Rechenaufgaben, Theorie wiederholen |
| 11 | **RA:** Assembler-Aufgaben am PC unter Zeitdruck (nur falls die Prüfung im 4. Semester ist) |
| 12 | Wiederholung aller Fächer, Lücken schließen, IKDKM kurz vorbereiten |

Ostern: Karfreitag 26.03., Ostermontag 29.03.2027.

---

## Nach dem Semester (ab 05.04., lange Praxisphase)

- PRAX2-Projektarbeit (~30 Seiten) schreiben
- Optional: Nand2Tetris Teil 2 (VM, Compiler, Betriebssystem)
- Optional: JavaScript Projekt 8 (Webshop) mit Backend

---

## Regeln für den Plan

1. **Ein ausgefallener Tag wird nicht nachgeholt.** Einfach am nächsten Tag weitermachen. Wer Rückstände aufstaut, gibt den Plan irgendwann ganz auf.
2. **Der Plan ist ein Vorschlag, kein Vertrag.** Wenn dich ein Thema packt, bleib dran und verschieb etwas anderes.
3. **Erst ansehen, dann machen, dann lesen.** Video oder Simulator → selbst ausprobieren → Datei zum Festigen.
4. **Ruhetage sind Teil des Plans.** Das Gehirn verarbeitet Gelerntes auch in den Pausen.

# Datenbanken – Theorie (4TI-DB-34)

Zusammenfassung des Klausurstoffs (180 min, 4. Theoriesemester) entlang der Modulbeschreibung. Praktische SQL-Übungen ergänzen das in deiner Software.

---

## 1. Grundbegriffe

| Begriff | Bedeutung |
|---|---|
| **Datenbank (DB)** | Strukturierte Sammlung zusammengehöriger Daten |
| **Datenbankmanagementsystem (DBMS)** | Software, die die Daten verwaltet (z. B. PostgreSQL, MySQL, Oracle) |
| **Datenbanksystem (DBS)** | DB + DBMS zusammen |

### Warum keine einfachen Dateien?
Bei Dateisystemen entstehen typische Probleme, die ein DBMS löst:
- **Redundanz und Inkonsistenz:** dieselben Daten mehrfach, irgendwann widersprüchlich
- **Abhängigkeit von Programmen:** Dateiformat ändert sich → alle Programme anpassen
- **Kein Mehrbenutzerbetrieb:** gleichzeitiges Schreiben zerstört Daten
- **Keine Zugriffskontrolle, keine Integritätsprüfung, keine Wiederherstellung nach Absturz**

### Anforderungen an ein DBMS (nach Codd, vereinfacht)
Integration, einheitliche Operationen (Anfragesprache), Katalog (Metadaten), Benutzersichten, Konsistenzüberwachung, Zugriffskontrolle, Transaktionen, Synchronisation bei Mehrbenutzerbetrieb, Datensicherung und Wiederherstellung.

---

## 2. Architektur: ANSI-SPARC 3-Ebenen-Modell ⭐

```
   Externe Ebene      Sicht 1   Sicht 2   Sicht 3     ← was einzelne Nutzer/Programme sehen (Views)
                          \        |        /
   Konzeptionelle Ebene      Gesamtschema            ← logische Struktur aller Daten (Tabellen, Beziehungen)
                               |
   Interne Ebene         physische Speicherung        ← Dateien, Indizes, Speicherseiten
```

### Datenunabhängigkeit
- **Physische Datenunabhängigkeit:** Änderungen der internen Ebene (z. B. neuer Index, anderes Speichermedium) wirken sich nicht auf das konzeptionelle Schema aus.
- **Logische Datenunabhängigkeit:** Änderungen am konzeptionellen Schema (z. B. neue Spalte) erfordern keine Änderung der externen Sichten/Anwendungen, solange diese nicht betroffen sind.

Logische Unabhängigkeit ist schwerer zu erreichen als physische.

---

## 3. Datenmodelle (Überblick)

| Modell | Struktur | Bemerkung |
|---|---|---|
| Hierarchisch | Baum (1:n) | historisch, z. B. IBM IMS |
| Netzwerk | Graph | historisch, CODASYL |
| **Relational** | Tabellen | Standard seit den 1980ern (Codd 1970) |
| Objektorientiert / objektrelational | Objekte, Vererbung | Nischen bzw. Erweiterungen von SQL |
| NoSQL | Dokumente, Key-Value, Graphen, Spalten | für große, flexible Datenmengen |

---

## 4. Das ER-Modell (Entity-Relationship) ⭐

Werkzeug für den **konzeptionellen Entwurf**: Was gibt es in der Miniwelt, und wie hängt es zusammen?

### Bausteine

| Element | Darstellung (Chen) | Beispiel |
|---|---|---|
| Entitätstyp | Rechteck | Student, Kurs |
| Attribut | Ellipse | Name, Matrikelnummer |
| Schlüsselattribut | Ellipse, unterstrichen | Matrikelnummer |
| Beziehungstyp | Raute | belegt |
| Mehrwertiges Attribut | Doppelellipse | Telefonnummern |
| Abgeleitetes Attribut | gestrichelte Ellipse | Alter (aus Geburtsdatum) |
| Schwacher Entitätstyp | Doppelrechteck | Raum (existiert nur mit Gebäude) |

### Kardinalitäten

| Typ | Bedeutung | Beispiel |
|---|---|---|
| **1:1** | einer zu genau einem | Person – Personalausweis |
| **1:n** | einer zu vielen | Abteilung – Mitarbeiter |
| **n:m** | viele zu vielen | Student – Kurs |

**(min,max)-Notation** ist genauer: Sie gibt an, an wie vielen Beziehungen eine Entität mindestens und höchstens teilnimmt.
`Student (0,*) — belegt — (1,*) Kurs`: Ein Student belegt beliebig viele Kurse (auch keinen), jeder Kurs hat mindestens einen Studenten.

**Achtung:** Chen-Notation und (min,max)-Notation stehen an *entgegengesetzten* Seiten der Beziehung. Klären, welche euer Dozent nutzt!

### Generalisierung/Spezialisierung
„ist-ein“-Beziehung: Mitarbeiter **ist ein** Person. Die Untertypen erben die Attribute.

---

## 5. Das relationale Modell ⭐

### Begriffe

| Formal | Umgangssprachlich |
|---|---|
| Relation | Tabelle |
| Tupel | Zeile / Datensatz |
| Attribut | Spalte |
| Domäne (Wertebereich) | erlaubte Werte einer Spalte (Datentyp) |
| Relationenschema | Tabellenname + Attribute, z. B. `Student(MatrNr, Name, Studiengang)` |
| Grad | Anzahl Attribute |
| Kardinalität | Anzahl Tupel |

Eigenschaften einer Relation: keine doppelten Tupel, Reihenfolge von Zeilen und Spalten ist egal, jeder Wert ist atomar.

### Schlüssel

| Schlüssel | Definition |
|---|---|
| **Superschlüssel** | Attributmenge, die jedes Tupel eindeutig identifiziert (darf überflüssige Attribute enthalten) |
| **Kandidatenschlüssel** | *minimaler* Superschlüssel: Lässt man ein Attribut weg, ist er nicht mehr eindeutig |
| **Primärschlüssel** | der ausgewählte Kandidatenschlüssel |
| **Fremdschlüssel** | Attribut(e), die auf den Primärschlüssel einer anderen (oder derselben) Relation verweisen |
| **Künstlicher Schlüssel** | z. B. fortlaufende ID ohne fachliche Bedeutung |

Beispiel: In `Student(MatrNr, Email, Name)` sind `{MatrNr}` und `{Email}` Kandidatenschlüssel. `{MatrNr, Name}` ist ein Superschlüssel, aber nicht minimal.

### Integritätsbedingungen
- **Entitätsintegrität:** Primärschlüssel ist eindeutig und nie NULL.
- **Referentielle Integrität:** Jeder Fremdschlüsselwert existiert als Primärschlüssel in der referenzierten Tabelle (oder ist NULL).
- **Reaktionen beim Löschen/Ändern** des referenzierten Datensatzes:
  - `RESTRICT` / `NO ACTION`: verbieten
  - `CASCADE`: abhängige Datensätze mit löschen/ändern
  - `SET NULL`: Fremdschlüssel auf NULL setzen
  - `SET DEFAULT`: auf Standardwert setzen
- **Wertebereichsbedingungen:** `CHECK (alter >= 0)`, `NOT NULL`, `UNIQUE`

---

## 6. Vom ER-Modell zu Tabellen ⭐

| ER-Konstrukt | Abbildung |
|---|---|
| Entitätstyp | eigene Tabelle, Schlüsselattribut → Primärschlüssel |
| **1:n-Beziehung** | Fremdschlüssel auf der **n-Seite** |
| **1:1-Beziehung** | Fremdschlüssel auf einer Seite (bevorzugt die mit Pflichtteilnahme), `UNIQUE` |
| **n:m-Beziehung** | **eigene Tabelle** mit beiden Fremdschlüsseln als zusammengesetztem Primärschlüssel; Beziehungsattribute kommen mit hinein |
| Mehrwertiges Attribut | eigene Tabelle (Fremdschlüssel + Wert) |
| Schwacher Entitätstyp | Tabelle, Primärschlüssel = eigener Teilschlüssel + Schlüssel des Eigentümers |
| Generalisierung | z. B. eine Tabelle je Untertyp mit Verweis auf Obertyp, oder alles in einer Tabelle mit Typ-Spalte |

Beispiel n:m:
```
Student(MatrNr, Name)
Kurs(KursNr, Titel)
belegt(MatrNr → Student, KursNr → Kurs, Note)     PK = (MatrNr, KursNr)
```

---

## 7. Relationenalgebra

Die mathematische Grundlage von SQL. Jede Operation nimmt Relationen und liefert eine Relation.

| Operation | Symbol | Wirkung | SQL-Entsprechung |
|---|---|---|---|
| Selektion | σ | Zeilen filtern | `WHERE` |
| Projektion | π | Spalten auswählen (Duplikate entfallen!) | `SELECT DISTINCT spalten` |
| Kartesisches Produkt | × | jede Zeile mit jeder | `FROM A, B` / `CROSS JOIN` |
| Natürlicher Verbund | ⋈ | Join über gleichnamige Attribute | `NATURAL JOIN` |
| Theta-Join | ⋈θ | Join mit Bedingung | `JOIN ... ON` |
| Vereinigung | ∪ | alle Tupel aus beiden | `UNION` |
| Differenz | − | in A, aber nicht in B | `EXCEPT` |
| Durchschnitt | ∩ | in beiden | `INTERSECT` |
| Umbenennung | ρ | Relation/Attribut umbenennen | `AS` |
| Division | ÷ | „für alle“-Anfragen | `NOT EXISTS ... NOT EXISTS` |

Vereinigung, Differenz und Durchschnitt erfordern **vereinigungsverträgliche** Relationen (gleiche Attributanzahl und kompatible Typen).

Beispiel: Namen aller Studenten der Technischen Informatik
`π Name ( σ Studiengang='TI' (Student) )`

**Division** beantwortet Fragen wie „Welche Studenten haben **alle** Kurse belegt?“ → `belegt ÷ π KursNr(Kurs)`

---

## 8. SQL ⭐⭐

### 8.1 Sprachbereiche

| Bereich | Zweck | Befehle |
|---|---|---|
| **DDL** (Data Definition) | Struktur | `CREATE`, `ALTER`, `DROP` |
| **DML** (Data Manipulation) | Daten | `SELECT`, `INSERT`, `UPDATE`, `DELETE` |
| **DCL** (Data Control) | Rechte | `GRANT`, `REVOKE` |
| **TCL** (Transaction Control) | Transaktionen | `COMMIT`, `ROLLBACK` |

### 8.2 DDL

```sql
CREATE TABLE Abteilung (
  AbtNr   INTEGER PRIMARY KEY,
  Name    VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE Mitarbeiter (
  PersNr  INTEGER PRIMARY KEY,
  Name    VARCHAR(50) NOT NULL,
  Gehalt  DECIMAL(10,2) CHECK (Gehalt > 0),
  AbtNr   INTEGER,
  FOREIGN KEY (AbtNr) REFERENCES Abteilung(AbtNr)
    ON DELETE SET NULL
);

ALTER TABLE Mitarbeiter ADD Email VARCHAR(100);
DROP TABLE Mitarbeiter;
```

### 8.3 Aufbau und logische Auswertungsreihenfolge von SELECT

```sql
SELECT    Spalten, Aggregate        -- 5.
FROM      Tabellen / Joins          -- 1.
WHERE     Zeilenbedingung           -- 2.
GROUP BY  Gruppierung               -- 3.
HAVING    Gruppenbedingung          -- 4.
ORDER BY  Sortierung;               -- 6.
```

Daraus folgt:
- In `WHERE` sind **keine Aggregatfunktionen** erlaubt (die Gruppen existieren noch nicht) → dafür gibt es `HAVING`.
- Spaltenaliase aus `SELECT` sind in `WHERE` noch unbekannt, in `ORDER BY` schon.
- Bei `GROUP BY` darf im `SELECT` nur stehen, was gruppiert wird, oder Aggregatfunktionen.

### 8.4 Joins

| Join | Ergebnis |
|---|---|
| `INNER JOIN` | nur Zeilen mit Partner in beiden Tabellen |
| `LEFT OUTER JOIN` | alle aus links, rechts mit NULL aufgefüllt, wenn kein Partner |
| `RIGHT OUTER JOIN` | umgekehrt |
| `FULL OUTER JOIN` | alle aus beiden |
| `CROSS JOIN` | kartesisches Produkt |
| Self-Join | Tabelle mit sich selbst (z. B. Mitarbeiter – Vorgesetzter) |

```sql
-- Abteilungen mit Anzahl Mitarbeitern, auch leere Abteilungen
SELECT a.Name, COUNT(m.PersNr) AS Anzahl
FROM Abteilung a
LEFT JOIN Mitarbeiter m ON m.AbtNr = a.AbtNr
GROUP BY a.Name;
```

Hier `COUNT(m.PersNr)` statt `COUNT(*)`, sonst zählt eine leere Abteilung als 1.

### 8.5 Aggregatfunktionen

`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`. Sie ignorieren NULL-Werte (außer `COUNT(*)`).

```sql
SELECT AbtNr, AVG(Gehalt)
FROM Mitarbeiter
GROUP BY AbtNr
HAVING AVG(Gehalt) > 4000;
```

### 8.6 NULL und dreiwertige Logik ⭐

NULL bedeutet „unbekannt“. Jeder Vergleich mit NULL ergibt **UNKNOWN**, nicht TRUE oder FALSE.

```sql
WHERE Gehalt = NULL     -- FALSCH, liefert nie etwas
WHERE Gehalt IS NULL    -- richtig
```

| AND | TRUE | UNKNOWN | FALSE |
|---|---|---|---|
| **TRUE** | TRUE | UNKNOWN | FALSE |
| **UNKNOWN** | UNKNOWN | UNKNOWN | FALSE |
| **FALSE** | FALSE | FALSE | FALSE |

| OR | TRUE | UNKNOWN | FALSE |
|---|---|---|---|
| **TRUE** | TRUE | TRUE | TRUE |
| **UNKNOWN** | TRUE | UNKNOWN | UNKNOWN |
| **FALSE** | TRUE | UNKNOWN | FALSE |

`NOT UNKNOWN` = UNKNOWN. `WHERE` liefert nur Zeilen, bei denen die Bedingung **TRUE** ist.

Klassische Falle: `NOT IN` mit einer Unterabfrage, die NULL enthält, liefert **gar keine** Zeilen.

### 8.7 Unterabfragen

```sql
-- Skalar: Mitarbeiter mit überdurchschnittlichem Gehalt
SELECT Name FROM Mitarbeiter
WHERE Gehalt > (SELECT AVG(Gehalt) FROM Mitarbeiter);

-- IN: Mitarbeiter aus Abteilungen in Glauchau
SELECT Name FROM Mitarbeiter
WHERE AbtNr IN (SELECT AbtNr FROM Abteilung WHERE Ort = 'Glauchau');

-- Korreliert mit EXISTS: Abteilungen, die mindestens einen Mitarbeiter haben
SELECT a.Name FROM Abteilung a
WHERE EXISTS (SELECT * FROM Mitarbeiter m WHERE m.AbtNr = a.AbtNr);

-- ALL: Bestverdiener
SELECT Name FROM Mitarbeiter
WHERE Gehalt >= ALL (SELECT Gehalt FROM Mitarbeiter WHERE Gehalt IS NOT NULL);
```

Eine **korrelierte** Unterabfrage bezieht sich auf die äußere Abfrage und wird gedanklich für jede äußere Zeile neu ausgewertet.

**„Für alle“-Anfragen (Division)** über doppeltes `NOT EXISTS`:
„Studenten, für die es keinen Kurs gibt, den sie nicht belegt haben.“

```sql
SELECT s.Name FROM Student s
WHERE NOT EXISTS (
  SELECT * FROM Kurs k
  WHERE NOT EXISTS (
    SELECT * FROM belegt b
    WHERE b.MatrNr = s.MatrNr AND b.KursNr = k.KursNr));
```

### 8.8 Änderungsoperationen

```sql
INSERT INTO Abteilung (AbtNr, Name) VALUES (1, 'Entwicklung');
INSERT INTO Archiv SELECT * FROM Mitarbeiter WHERE Austritt IS NOT NULL;

UPDATE Mitarbeiter SET Gehalt = Gehalt * 1.05 WHERE AbtNr = 1;

DELETE FROM Mitarbeiter WHERE PersNr = 42;
```

**Ohne WHERE betreffen UPDATE und DELETE alle Zeilen!**

### 8.9 Views (Sichten)

```sql
CREATE VIEW Mitarbeiter_Oeffentlich AS
SELECT PersNr, Name, AbtNr FROM Mitarbeiter;   -- ohne Gehalt
```

Nutzen: externe Ebene des 3-Ebenen-Modells, Vereinfachung komplexer Abfragen, **Datenschutz** (sensible Spalten verbergen). Views speichern keine Daten, nur die Abfrage. Änderbar sind sie nur unter Bedingungen (z. B. eine Basistabelle, keine Aggregate, kein DISTINCT).

### 8.10 Zugriffssteuerung (DCL) ⭐

```sql
CREATE ROLE sachbearbeiter;
GRANT SELECT, INSERT ON Mitarbeiter TO sachbearbeiter;
GRANT sachbearbeiter TO meier;

GRANT SELECT ON Mitarbeiter_Oeffentlich TO PUBLIC;
GRANT UPDATE (Email) ON Mitarbeiter TO meier;       -- nur eine Spalte

GRANT SELECT ON Abteilung TO mueller WITH GRANT OPTION;  -- darf weitergeben

REVOKE INSERT ON Mitarbeiter FROM sachbearbeiter;
```

- **Rollen** bündeln Rechte. Man vergibt Rechte an Rollen, nicht an einzelne Personen (Nutzergruppen).
- **Prinzip der minimalen Rechte (Least Privilege):** nur so viel wie nötig.
- `WITH GRANT OPTION`: Empfänger darf das Recht weitergeben. Beim `REVOKE ... CASCADE` werden weitergegebene Rechte mit entzogen.
- Views + GRANT = Zugriff auf bestimmte Zeilen/Spalten beschränken.

---

## 9. Normalisierung ⭐⭐

### 9.1 Warum? Anomalien

Ausgangstabelle (schlecht):

| MatrNr | Name | KursNr | KursTitel | Dozent | Note |
|---|---|---|---|---|---|
| 1 | Anna | DB | Datenbanken | Lehnguth | 1,7 |
| 1 | Anna | RA | Rechnerarch. | Munke | 2,0 |
| 2 | Ben | DB | Datenbanken | Lehnguth | 2,3 |

- **Einfügeanomalie:** Ein neuer Kurs kann nicht eingetragen werden, solange niemand ihn belegt.
- **Änderungsanomalie:** Wechselt der Dozent von DB, muss man mehrere Zeilen ändern. Vergisst man eine, sind die Daten inkonsistent.
- **Löschanomalie:** Löscht man Ben, und er war der einzige in einem Kurs, verschwindet auch die Information über den Kurs.

Ursache: Redundanz. Lösung: Zerlegung in mehrere Tabellen nach Regeln.

### 9.2 Funktionale Abhängigkeit (FD)

**A → B** heißt: Zu jedem Wert von A gibt es genau einen Wert von B. („A bestimmt B“)

Im Beispiel:
- `MatrNr → Name`
- `KursNr → KursTitel, Dozent`
- `MatrNr, KursNr → Note`

**Voll funktional abhängig:** B hängt vom *ganzen* zusammengesetzten Schlüssel ab, nicht schon von einem Teil.
**Transitiv abhängig:** A → B und B → C, also hängt C nur indirekt (über B) von A ab.

### 9.3 Die Normalformen

| NF | Bedingung | Merksatz |
|---|---|---|
| **1NF** | Alle Attribute atomar, keine Wiederholungsgruppen | „Ein Wert pro Zelle“ |
| **2NF** | 1NF + jedes Nicht-Schlüsselattribut ist **voll** vom Primärschlüssel abhängig | „vom ganzen Schlüssel“ |
| **3NF** | 2NF + keine **transitiven** Abhängigkeiten von Nicht-Schlüsselattributen | „und nichts als dem Schlüssel“ |
| **BCNF** | Jede Determinante (linke Seite einer FD) ist ein Kandidatenschlüssel | strengere 3NF |

Merksatz für 1–3NF: *„Jedes Attribut hängt vom Schlüssel ab, vom ganzen Schlüssel und von nichts als dem Schlüssel.“*

**Wichtig:** Die 2NF kann nur verletzt sein, wenn der Primärschlüssel **zusammengesetzt** ist.

### 9.4 Durchgerechnetes Beispiel

**Ausgangslage** (bereits 1NF), Schlüssel `(MatrNr, KursNr)`:
`Belegung(MatrNr, Name, KursNr, KursTitel, DozentNr, DozentName, Note)`

FDs:
- `MatrNr → Name`
- `KursNr → KursTitel, DozentNr`
- `DozentNr → DozentName`
- `MatrNr, KursNr → Note`

**2NF:** Name hängt nur von MatrNr ab, KursTitel/DozentNr nur von KursNr → Teilabhängigkeiten herauslösen:
```
Student(MatrNr, Name)
Kurs(KursNr, KursTitel, DozentNr, DozentName)
Belegung(MatrNr, KursNr, Note)
```

**3NF:** In `Kurs` gilt `KursNr → DozentNr → DozentName` (transitiv) → herauslösen:
```
Student(MatrNr, Name)
Kurs(KursNr, KursTitel, DozentNr → Dozent)
Dozent(DozentNr, DozentName)
Belegung(MatrNr → Student, KursNr → Kurs, Note)
```

Alle Anomalien sind beseitigt.

### 9.5 BCNF – der Unterschied zur 3NF

Die 3NF erlaubt noch FDs, deren linke Seite kein Schlüssel ist, wenn die rechte Seite Teil eines Kandidatenschlüssels ist. Die BCNF verbietet das.

Beispiel: `Betreuung(Student, Fach, Dozent)`. Jeder Dozent unterrichtet nur ein Fach (`Dozent → Fach`), jeder Student hat pro Fach einen Dozenten (`Student, Fach → Dozent`). Kandidatenschlüssel: `(Student, Fach)` und `(Student, Dozent)`. Die Tabelle ist in 3NF (Fach ist Schlüsselattribut), aber nicht in BCNF, weil `Dozent` kein Kandidatenschlüssel ist.
Zerlegung: `Unterricht(Dozent, Fach)` + `Betreuung(Student, Dozent)`.

### 9.6 Eigenschaften einer guten Zerlegung
- **Verlustfrei:** Über einen Join lässt sich die Ausgangstabelle exakt wiederherstellen.
- **Abhängigkeitserhaltend:** Alle FDs lassen sich noch innerhalb einzelner Tabellen prüfen.

Bis 3NF ist beides immer erreichbar, bei BCNF nicht immer die Abhängigkeitserhaltung.

### 9.7 Denormalisierung
Bewusstes Zurücknehmen der Normalisierung für Performance (weniger Joins), z. B. in Data Warehouses. Kommt in SWSYS-50 wieder.

---

## 10. Transaktionen (Grundlagen)

Eine Transaktion ist eine Folge von Operationen, die als Einheit behandelt wird (z. B. Überweisung: abbuchen + gutschreiben).

**ACID-Eigenschaften:**
- **A**tomicity: ganz oder gar nicht
- **C**onsistency: von einem konsistenten Zustand in einen anderen
- **I**solation: parallele Transaktionen stören sich nicht
- **D**urability: nach `COMMIT` dauerhaft gespeichert, auch nach Absturz

```sql
BEGIN;
UPDATE Konto SET Stand = Stand - 100 WHERE Nr = 1;
UPDATE Konto SET Stand = Stand + 100 WHERE Nr = 2;
COMMIT;      -- oder ROLLBACK bei Fehler
```

---

## 11. Datensicherheit und Datenschutz in Datenbanken

(Verbindung zum Modul DIS und zur EvL-Praxisaufgabe)
- Rollen und Rechte nach Least Privilege
- Views zum Verbergen sensibler Daten
- **SQL-Injection** verhindern: Prepared Statements statt zusammengesetzter Strings
- Verschlüsselung (bei Übertragung: TLS; im Ruhezustand: verschlüsselte Spalten/Speicher)
- Protokollierung (Auditing) von Zugriffen
- Backups und Wiederherstellungstests
- DSGVO: Datensparsamkeit, Löschpflichten, Zweckbindung

---

## 12. Geschichte und Standardisierung

| Jahr | Ereignis |
|---|---|
| 1960er | Hierarchische und Netzwerk-Datenbanken (IMS, CODASYL) |
| 1970 | E. F. Codd (IBM) veröffentlicht das relationale Modell |
| 1970er | IBM System R, Sprache SEQUEL → SQL |
| 1975 | ANSI-SPARC-Architektur |
| 1979 | Oracle: erstes kommerzielles relationales DBMS |
| 1986/87 | Erster SQL-Standard (ANSI / ISO) |
| 1992 | SQL-92 (SQL2): große Erweiterung, bis heute Basis |
| 1999 | SQL:1999: Rekursion, Trigger, objektrelationale Erweiterungen |
| 2003 – 2023 | XML, Window-Funktionen, JSON (SQL:2016), Property Graph Queries (SQL:2023) |
| 2000er | NoSQL-Systeme (MongoDB, Cassandra, Redis) |

---

## 13. Klausurtipps

1. **SQL schreiben üben, nicht nur lesen.** In der Klausur musst du Abfragen auf Papier oder am PC formulieren. Täglich 5 Abfragen bringen mehr als stundenlanges Lesen.
2. Bei jeder Abfrage zuerst fragen: Welche Tabellen? Wie verbunden? Welche Zeilen? Gruppieren?
3. **Normalisierung schrittweise:** Erst alle FDs aufschreiben, Schlüssel bestimmen, dann 2NF → 3NF → BCNF.
4. **ER → Tabellen:** Merke dir besonders, dass n:m immer eine eigene Tabelle braucht und bei 1:n der Fremdschlüssel auf die n-Seite kommt.
5. Typische Fallen: `= NULL`, Aggregat in `WHERE`, `COUNT(*)` bei LEFT JOIN, `NOT IN` mit NULL.
6. Relationenalgebra und SQL ineinander übersetzen können.

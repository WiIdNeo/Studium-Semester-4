# Themenübersicht 4. Theoriesemester – Technische Informatik (DHSN Glauchau)

**Zeitraum:** 11.01.2027 – 04.04.2027
**Sortierung:** nach Wichtigkeit (ECTS, Prüfungsart, Umfang und Bedeutung für spätere Module)

> ⚠️ Prüfungstermine für INET und RA widersprechen sich in den Unterlagen (Studienablaufplan: 4. Semester, Modulbeschreibung: 5. Theoriesemester). Bei der Studiengangsleitung nachfragen!

| Rang | Modul | ECTS | Prüfung | Warum so wichtig? |
|---|---|---|---|---|
| 1 | Datenbanken (4TI-DB-34) | 8 | Klausur, 180 min | Meiste ECTS, längste Klausur, Stoff aus 2 Semestern, Basis für SWSYS-50 |
| 2 | Daten- und Informationssicherheit (4TI-DIS-40) | 5 | Klausur, 120 min | Sehr breiter Stoff, Kryptographie mit Mathe |
| 3 | Rechnerarchitektur (4TI-RA-40) | 5 | Klausur am PC, 120 min | Assembler muss man *können*, nicht nur wissen; Basis für Eingebettete Systeme |
| 4 | Internettechnologien (4TI-INET-40) | 5 | Projektarbeit, ~15 Seiten | Planbar, aber Voraussetzung für Mobile Anwendungen |
| 5 | Interkulturelles, Diversity- und Konfliktmanagement (4TI-IKDKM-40) | 5 | Mündliche Prüfung, 30 min | Wenig Vorarbeit nötig, eher Verständnis als Auswendiglernen |
| ➕ | Praxismodul Ingenieurmäßiges Arbeiten (4TI-PRAX2-34) | 12 | Projektarbeit, ~30 Seiten | Wird in der langen Praxisphase ab 05.04.2027 geschrieben – Thema früh klären |

---

## 1. Datenbanken (4TI-DB-34) – höchste Priorität

### 1.1 Grundlagen
- Begriffe: Datenbank, DBMS, Datenbanksystem
- Anforderungen an DBMS (Redundanzfreiheit, Integrität, Mehrbenutzerbetrieb, Datensicherheit)
- Geschichte und Standardisierung von Datenbanken und SQL

### 1.2 Architektur
- ANSI-SPARC 3-Ebenen-Modell (extern, konzeptionell, intern)
- Physische und logische Datenunabhängigkeit
- Client-Server-Architekturen

### 1.3 Datenmodelle
- Hierarchisches Modell, Netzwerkmodell, relationales Modell
- Ausblick: objektorientiert, NoSQL

### 1.4 Relationales Modell
- Relation, Tupel, Attribut, Domäne, Schema
- Schlüssel: Superschlüssel, Kandidatenschlüssel, Primärschlüssel, Fremdschlüssel
- Integritätsbedingungen (Entitäts- und referentielle Integrität)
- Relationenalgebra (Selektion, Projektion, Join, Mengenoperationen, Division)

### 1.5 Datenbankentwurf ⭐
- ER-Modell: Entitäten, Attribute, Beziehungen, Kardinalitäten
- Abbildung ER-Modell → Relationenschema
- Normalisierung: Anomalien, funktionale Abhängigkeiten, 1NF, 2NF, 3NF, BCNF

### 1.6 SQL ⭐ (klausurentscheidend)
- DDL: CREATE, ALTER, DROP, Constraints
- DML: SELECT, INSERT, UPDATE, DELETE
- Joins (INNER, LEFT/RIGHT/FULL OUTER, Self-Join)
- Aggregatfunktionen, GROUP BY, HAVING
- Unterabfragen (IN, EXISTS, ANY/ALL, korreliert)
- NULL-Werte und dreiwertige Logik
- Views
- DCL: GRANT, REVOKE, Rollen und Nutzergruppen

---

## 2. Daten- und Informationssicherheit (4TI-DIS-40)

### 2.1 Kryptographie ⭐ (Mathe, gut übbar)
- Grundbegriffe: Kryptographie vs. Kryptoanalyse, Kerckhoffs-Prinzip
- Klassische Verfahren: Transposition, Cäsar, monoalphabetische Substitution, homophone Substitution, polyalphabetisch (Vigenère)
- Symmetrische Verfahren (DES, AES, Betriebsmodi)
- Asymmetrische Verfahren (RSA, Diffie-Hellman)
- Mathematische Grundlagen: Modulo-Rechnung, Restklassen, ggT, euklidischer Algorithmus, modulare Inverse
- Hashfunktionen, digitale Signatur
- Aktuelle Verschlüsselungsstandards

### 2.2 Grundwerte und Vorgehen
- Verfügbarkeit, Vertraulichkeit, Integrität
- Schwachstellen, Gefährdungen, Maßnahmen
- Erstellung von Sicherheitskonzepten
- Verantwortlichkeiten, Gewaltenteilung

### 2.3 Recht und Standards
- Datenschutzrecht (DSGVO, BDSG), Compliance
- BSI-Standards 100-1, 100-2 (heute 200-x), IT-Grundschutz
- ISO 27001

### 2.4 Technische Schutzmaßnahmen
- Hochverfügbarkeit, Redundanz
- Schadsoftware (Viren, Trojaner, Rootkits, Spam, Hoax)
- Datensicherung (Voll, inkrementell, differentiell, Deduplizierung) und Wiederherstellung
- Zugriffsschutz, Rights Management
- Authentifizierungsverfahren und ihre Sicherheit
- Angriffsszenarien
- Firewalls/Sicherheitsgateways, IDS, IPS, NAP

### 2.5 Betrieb
- Sicherheit in den Wirkungsbereichen (Infrastruktur, vernetzte/nicht vernetzte Systeme, Datenübertragung, Telekommunikation)
- ITIL

---

## 3. Rechnerarchitektur (4TI-RA-40)

### 3.1 Maschinennahe Programmierung ⭐ (Klausur am PC!)
- Programmiermodell der Beispielarchitektur (vermutlich ARM / Raspberry Pi)
- Register, Befehlssatz, Adressierungsarten
- Sprünge, Schleifen, Unterprogramme, Stack
- Algorithmen mit beschränkten Ressourcen
- Anbindung von Peripherie (GPIO)

### 3.2 Von-Neumann-Architektur
- Aufbau Prozessor, Daten- und Steuerpfad
- Befehlszyklus (Fetch, Decode, Execute)
- Befehlspipelining und Pipeline-Konflikte (Hazards)
- Sprungvorhersage

### 3.3 Speicher
- Speicherhierarchie
- Cache (Abbildungsverfahren, Ersetzungsstrategien, Schreibstrategien)
- Virtueller Speicher (Paging, TLB)

### 3.4 Ein-/Ausgabe
- Polling, Interrupts, DMA

### 3.5 Parallelität
- Flynn-Klassifikation (SISD, SIMD, MIMD)
- Superskalar, VLIW
- Speicherkonsistenz

---

## 4. Internettechnologien (4TI-INET-40)

### 4.1 Grundlagen
- Kommunikation in Rechnernetzen (HTTP, TCP/IP, DNS)
- Client-Server-Prinzip
- Professionelle Recherche

### 4.2 Clientseitig ⭐
- HTML, CSS (Seitenbeschreibungssprachen und Erweiterungen)
- JavaScript, DOM-Manipulation, Events
- Fetch/AJAX

### 4.3 Serverseitig
- Serverseitiges Scripting (z. B. PHP, Node.js, Python)
- Datenbankanbindung
- Anbindung von Legacy-Anwendungen

### 4.4 Datenaustausch
- XML, DTD/XML-Schema, XPath, XSLT
- JSON
- Web-Services (REST, SOAP)

### 4.5 Projektarbeit
- Realisierung einer webbasierten Anwendung (EvL Praxis)
- Dokumentation (~15 Seiten)

---

## 5. Interkulturelles, Diversity- und Konfliktmanagement (4TI-IKDKM-40)

### 5.1 Interkulturelle Kommunikation
- Kulturbegriffe und Kulturmodelle (z. B. Hofstede, Eisbergmodell)
- Stereotype, Normen, Werte
- Eigene kulturelle Prägung, Wahrnehmung

### 5.2 Diversity Management
- Rechtliche Grundlagen (AGG)
- Diversität im Unternehmen, Gleichstellung, Inklusion

### 5.3 Konfliktmanagement
- Harvard-Konzept
- Mediation, Supervision
- Stressreduktion und Selbstcoaching

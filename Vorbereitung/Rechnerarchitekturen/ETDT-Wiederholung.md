# Elektrotechnik & Digitaltechnik – Grundlagen zum Auffrischen

Basierend auf den Modulen Ingenieurtechnische Grundlagen (4TI-ITG-10) und Elektrotechnik/Digitaltechnik (4TI-ETDT-20).

**Für Rechnerarchitektur am wichtigsten:** Teil C (Digitaltechnik) komplett, aus Teil B der Transistor als Schalter und der CMOS-Inverter. Teil A brauchst du eher für Eingebettete Systeme im 5. Semester.

**Zum Ausprobieren statt Lesen:**
- **Falstad Circuit Simulator** (falstad.com/circuit): Schaltungen im Browser, Strom fließt animiert sichtbar
- **Logisim-evolution** oder **Digital** (von H. Neemann): Logikgatter zusammenklicken und simulieren

---

# Teil A: Elektrotechnik

## A1. Grundgrößen

| Größe | Formelzeichen | Einheit | Bedeutung |
|---|---|---|---|
| Ladung | Q | Coulomb (C) = As | „Menge“ an Elektrizität |
| Stromstärke | I | Ampere (A) | Ladung pro Zeit: I = Q / t |
| Spannung | U | Volt (V) | „Druck“, der den Strom treibt (Potentialdifferenz) |
| Widerstand | R | Ohm (Ω) | Hemmt den Stromfluss |
| Leitwert | G | Siemens (S) | G = 1 / R |
| Leistung | P | Watt (W) | P = U · I |
| Energie/Arbeit | W | Joule (J) = Ws | W = P · t |

**Wasser-Analogie:** Spannung = Wasserdruck, Strom = durchfließende Wassermenge, Widerstand = Engstelle im Rohr.

### Ohmsches Gesetz ⭐
```
U = R · I        R = U / I        I = U / R
```

Leistung, mit dem Ohmschen Gesetz kombiniert:
```
P = U · I = I² · R = U² / R
```

Widerstand eines Leiters: R = ρ · l / A (spezifischer Widerstand · Länge / Querschnitt)

---

## A2. Kirchhoffsche Gesetze ⭐

### Knotenregel (1. Kirchhoff)
Die Summe der zufließenden Ströme ist gleich der Summe der abfließenden. **Σ I = 0** an jedem Knoten.

```
      I1 →  ●  → I3
            ↑
            I2           I1 + I2 = I3
```

### Maschenregel (2. Kirchhoff)
In jeder geschlossenen Masche ist die Summe aller Spannungen null. **Σ U = 0**
Anders gesagt: Die Quellspannung teilt sich auf die Verbraucher auf.

### Reihen- und Parallelschaltung

| | Reihenschaltung | Parallelschaltung |
|---|---|---|
| Strom | überall gleich | teilt sich auf |
| Spannung | teilt sich auf | überall gleich |
| Gesamtwiderstand | R = R1 + R2 + … | 1/R = 1/R1 + 1/R2 + … |
| Zwei Widerstände | R1 + R2 | (R1 · R2) / (R1 + R2) |

Merke: Der Gesamtwiderstand einer Parallelschaltung ist **immer kleiner** als der kleinste Einzelwiderstand.

### Spannungsteiler ⭐ (ständig gebraucht, z. B. bei Sensoren)
```
  U ──┬── R1 ──┬── R2 ──┬── GND
                  U2 = U · R2 / (R1 + R2)
```
Beispiel: U = 12 V, R1 = 1 kΩ, R2 = 2 kΩ → U2 = 12 · 2/3 = **8 V**

### Stromteiler
Bei zwei parallelen Widerständen: I1 = I · R2 / (R1 + R2). Der Strom nimmt bevorzugt den Weg des **kleineren** Widerstands.

---

## A3. Quellen

| | Ideale Quelle | Reale Quelle |
|---|---|---|
| Spannungsquelle | Spannung konstant, egal wie viel Strom | hat Innenwiderstand Ri → Spannung sinkt bei Belastung |
| Stromquelle | Strom konstant, egal welche Last | Innenwiderstand parallel |

**Reale Spannungsquelle:** U_Klemme = U₀ − Ri · I

**Leistungsanpassung:** Die maximale Leistung wird an den Verbraucher abgegeben, wenn **Ra = Ri** (dann aber Wirkungsgrad nur 50 %).

---

## A4. Netzwerkberechnung

Methoden für Schaltungen mit mehreren Quellen und Maschen:

| Methode | Idee |
|---|---|
| **Kirchhoff direkt** | Für jeden unbekannten Strom eine Gleichung (Knoten- + Maschengleichungen), Gleichungssystem lösen |
| **Maschenstromverfahren** | Jeder Masche einen Kreisstrom zuordnen → weniger Gleichungen |
| **Knotenpotentialverfahren** | Potentiale der Knoten als Unbekannte → gut für viele Parallelzweige |
| **Überlagerungssatz** | Bei mehreren Quellen: Wirkung jeder Quelle einzeln berechnen (andere Spannungsquellen kurzschließen, Stromquellen auftrennen), Ergebnisse addieren. Gilt nur bei linearen Netzwerken |
| **Ersatzspannungsquelle (Thévenin)** | Beliebiges lineares Netzwerk lässt sich von zwei Klemmen aus durch **eine Spannungsquelle + einen Innenwiderstand** ersetzen |
| **Ersatzstromquelle (Norton)** | dasselbe mit Stromquelle + Parallelwiderstand |

**Thévenin in zwei Schritten:**
1. U₀ = Leerlaufspannung an den Klemmen (ohne Last)
2. Ri = Widerstand zwischen den Klemmen, wenn alle Quellen „abgeschaltet“ sind (Spannungsquellen → Kurzschluss)

---

## A5. Kondensator und Spule

| | Kondensator | Spule |
|---|---|---|
| Kenngröße | Kapazität C, Farad (F) | Induktivität L, Henry (H) |
| speichert Energie im | elektrischen Feld | magnetischen Feld |
| Grundgleichung | Q = C · U | Φ = L · I |
| Strom-Spannung | i = C · du/dt | u = L · di/dt |
| Energie | W = ½ · C · U² | W = ½ · L · I² |
| verhindert schnelle Änderung der | **Spannung** | **Stroms** |
| bei Gleichspannung (eingeschwungen) | wie Unterbrechung | wie Kurzschluss |
| Reihenschaltung | 1/C = 1/C1 + 1/C2 | L = L1 + L2 |
| Parallelschaltung | C = C1 + C2 | 1/L = 1/L1 + 1/L2 |

Achtung: Kondensatoren werden genau **umgekehrt** zu Widerständen zusammengefasst.

Plattenkondensator: C = ε₀ · εr · A / d

### Transiente Vorgänge (Ein- und Ausschalten) ⭐

**Zeitkonstante:**
```
RC-Glied:  τ = R · C
RL-Glied:  τ = L / R
```

**Kondensator laden** über Widerstand an Spannung U₀:
```
u_C(t) = U₀ · (1 − e^(−t/τ))
```
**Entladen:**
```
u_C(t) = U₀ · e^(−t/τ)
```

Faustregeln:
| Zeit | geladen auf |
|---|---|
| 1 τ | 63 % |
| 3 τ | 95 % |
| 5 τ | > 99 % → gilt als „vollständig“ |

```
U₀ ┤        ___________
   │     .‾‾
   │   .‾
   │  /       Ladekurve u_C(t)
   │ /
 0 ┼/─────┬─────┬──────── t
          τ    5τ
```

Beispiel: R = 10 kΩ, C = 100 µF → τ = 1 s → nach ca. 5 s voll geladen.

Praktische Anwendung: Entprellen von Tastern, Verzögerungen, Glättung.

---

## A6. Wechselstrom

### Sinusgrößen
```
u(t) = û · sin(ω·t + φ)
ω = 2π · f       (Kreisfrequenz)
T = 1 / f        (Periodendauer)
```

**Effektivwert:** der Wert, der dieselbe Leistung wie eine Gleichspannung erzeugt:
```
U_eff = û / √2 ≈ 0,707 · û
```
Steckdose: 230 V ist der Effektivwert, der Scheitelwert ist ca. 325 V.

### Blindwiderstände (Reaktanzen)
| Bauteil | Blindwiderstand | Verhalten | Phase |
|---|---|---|---|
| Widerstand | R | frequenzunabhängig | Strom und Spannung in Phase |
| Kondensator | X_C = 1 / (ω · C) | hohe Frequenz → kleiner Widerstand | Strom eilt Spannung um 90° **vor** |
| Spule | X_L = ω · L | hohe Frequenz → großer Widerstand | Strom eilt Spannung um 90° **nach** |

Merksatz: **„Beim Kondensator eilt der Strom vor, bei Induktivitäten wird er sich verspäten.“**

### Komplexe Rechnung
Man rechnet mit komplexen Zahlen (in der E-Technik **j** statt i):
```
Z_R = R
Z_C = 1 / (jωC) = −j / (ωC)
Z_L = jωL
```
Die **Impedanz** Z = R + jX kombiniert Wirk- und Blindanteil. Damit gelten Ohm und Kirchhoff wie bei Gleichstrom, nur komplex.

Betrag: |Z| = √(R² + X²), Phasenwinkel: φ = arctan(X / R)

### Leistung bei Wechselstrom
| Leistung | Formel | Einheit |
|---|---|---|
| Wirkleistung | P = U · I · cos φ | W |
| Blindleistung | Q = U · I · sin φ | var |
| Scheinleistung | S = U · I = √(P² + Q²) | VA |

cos φ heißt **Leistungsfaktor**.

### RC-Tiefpass (Filter)
```
U_ein ── R ──┬── U_aus
             C
             │
            GND
```
Lässt tiefe Frequenzen durch, dämpft hohe. **Grenzfrequenz:**
```
f_g = 1 / (2π · R · C)
```
Bei f_g ist die Ausgangsspannung auf 70,7 % (−3 dB) gefallen. Vertauscht man R und C, entsteht ein **Hochpass**.

---

# Teil B: Elektronische Bauelemente

## B1. Halbleiter

### Bändermodell
```
          Leiter          Halbleiter         Isolator
        ┌────────┐       ┌────────┐        ┌────────┐
        │Leitungs│       │Leitungs│        │Leitungs│
        │ band   │       │ band   │        │ band   │
        ├────────┤       └────────┘        └────────┘
        │überlap-│        kleine            große
        │  pend  │        Lücke             Lücke
        ├────────┤       ┌────────┐        ┌────────┐
        │Valenz- │       │Valenz- │        │Valenz- │
        │ band   │       │ band   │        │ band   │
        └────────┘       └────────┘        └────────┘
```
Elektronen müssen vom Valenzband ins Leitungsband springen, um Strom zu leiten. Bei Halbleitern ist die Lücke klein (Silizium ca. 1,1 eV), sodass Wärme oder Licht genügt.

### Eigenleitung
In reinem Silizium entstehen durch Wärme einzelne freie Elektronen und **Löcher** (fehlende Elektronen, verhalten sich wie positive Ladungen). Leitfähigkeit steigt mit der Temperatur (anders als bei Metallen).

### Störstellenleitung (Dotierung) ⭐
Silizium hat 4 Valenzelektronen. Man baut gezielt Fremdatome ein:

| | n-Dotierung | p-Dotierung |
|---|---|---|
| Fremdatom | 5 Valenzelektronen (z. B. Phosphor) | 3 Valenzelektronen (z. B. Bor) |
| Ergebnis | freies **Elektron** übrig | **Loch** entsteht |
| Majoritätsträger | Elektronen (negativ) | Löcher (positiv) |

### pn-Übergang
Treffen p- und n-Gebiet aufeinander, wandern Elektronen und Löcher an der Grenze ineinander und rekombinieren. Es entsteht eine **Sperrschicht** (Raumladungszone) ohne freie Ladungsträger.

- **Durchlassrichtung** (+ an p, − an n): Sperrschicht wird abgebaut, Strom fließt ab ca. **0,7 V** (Silizium)
- **Sperrrichtung** (+ an n, − an p): Sperrschicht wird breiter, fast kein Strom

---

## B2. Dioden

**Schaltzeichen:** `──▶|──` (Anode → Kathode, der Strich ist die Kathode)
Der Pfeil zeigt die Richtung, in der Strom fließen darf.

```
 I │            /
   │           /
   │          /
   │_________/
───┼─────────┬─────── U
   │        0,7 V
```

| Diode | Anwendung |
|---|---|
| Gleichrichterdiode | Wechselstrom → Gleichstrom (Netzteile, Brückengleichrichter mit 4 Dioden) |
| Freilaufdiode | schützt Transistoren beim Abschalten von Spulen (Relais, Motoren) |
| **Z-Diode** | wird gezielt in Sperrrichtung betrieben, hält Spannung konstant (Spannungsstabilisierung) |
| **LED** | leuchtet in Durchlassrichtung, braucht **immer einen Vorwiderstand** |

**LED-Vorwiderstand** berechnen ⭐:
```
R = (U_Versorgung − U_LED) / I_LED
```
Beispiel: 5 V, rote LED 2 V, 20 mA → R = 3 V / 0,02 A = **150 Ω**

---

## B3. Bipolartransistor (BJT)

Drei Anschlüsse: **B**asis, **C**ollector, **E**mitter. Typen: NPN (häufiger) und PNP.

```
         C
         │
    B ──┤ NPN
         │
         E
```

**Prinzip:** Ein kleiner Basisstrom steuert einen großen Kollektorstrom.
```
I_C = B · I_B        (B = Stromverstärkung, typisch 100–500)
U_BE ≈ 0,7 V         (Basis-Emitter wie eine Diode)
```

### Transistor als Schalter ⭐ (Grundlage der Digitaltechnik)
- I_B = 0 → Transistor **sperrt** → Schalter offen
- I_B groß genug → Transistor **gesättigt** → Schalter geschlossen

Beispiel: Mikrocontroller (3,3 V) soll eine Last mit 100 mA schalten, B = 100:
```
I_B mindestens = 100 mA / 100 = 1 mA, sicherheitshalber übersteuern: ca. 3 mA
R_B = (3,3 V − 0,7 V) / 3 mA ≈ 870 Ω → 820 Ω wählen
```

### Als Verstärker
In der **Emitterschaltung** verstärkt der Transistor kleine Wechselsignale (Spannung invertiert). Weitere Grundschaltungen: Kollektorschaltung (Emitterfolger, Impedanzwandler), Basisschaltung.

---

## B4. Feldeffekttransistor (FET / MOSFET)

Anschlüsse: **G**ate, **D**rain, **S**ource.

Unterschied zum BJT: **spannungsgesteuert**. Das Gate ist isoliert, es fließt (fast) kein Steuerstrom → nahezu leistungslose Ansteuerung.

| | n-Kanal-MOSFET | p-Kanal-MOSFET |
|---|---|---|
| leitet, wenn | Gate **positiv** gegenüber Source | Gate **negativ** gegenüber Source |

### CMOS-Inverter ⭐ (der Grundbaustein jedes Prozessors)
```
        +U
         │
     ┌───┤ p-MOSFET
     │   │
 E ──┤   ├──── A
     │   │
     └───┤ n-MOSFET
         │
        GND
```
- Eingang 1 → n-MOSFET leitet, p sperrt → Ausgang mit GND verbunden → **0**
- Eingang 0 → p-MOSFET leitet, n sperrt → Ausgang mit +U verbunden → **1**

Es ist immer genau ein Transistor gesperrt, deshalb fließt im Ruhezustand fast kein Strom. Verlustleistung entsteht nur beim **Umschalten**. Deshalb steigt der Stromverbrauch eines Prozessors mit der Taktfrequenz (Verbindung zu RA!).

---

## B5. Operationsverstärker (OPV)

Ein Verstärker mit zwei Eingängen (+ nichtinvertierend, − invertierend) und einem Ausgang.

### Idealer OPV
- Verstärkung unendlich
- Eingangsströme null
- Ausgangswiderstand null

### Goldene Regeln (bei Gegenkopplung)
1. Es fließt kein Strom in die Eingänge.
2. Der Ausgang regelt so, dass die **Spannung zwischen + und − null** ist.

Mit diesen zwei Regeln lassen sich alle Grundschaltungen berechnen.

| Schaltung | Verstärkung | Anwendung |
|---|---|---|
| **Komparator** (ohne Rückkopplung) | – | Ausgang springt auf Max/Min, je nachdem welcher Eingang größer ist → Analog zu Digital |
| **Invertierender Verstärker** | V = −R2 / R1 | Verstärken mit Vorzeichenumkehr |
| **Nichtinvertierender Verstärker** | V = 1 + R2 / R1 | Verstärken ohne Umkehr |
| **Impedanzwandler** (Spannungsfolger) | V = 1 | Signal entkoppeln, hochohmige Quelle belastbar machen |
| Addierer, Integrierer, Differenzierer | | analoge Rechenschaltungen |

---

# Teil C: Digitaltechnik ⭐⭐ (wichtig für RA)

## C1. Zahlensysteme

| Dezimal | Binär | Hex | Oktal |
|---|---|---|---|
| 0 | 0000 | 0 | 0 |
| 5 | 0101 | 5 | 5 |
| 9 | 1001 | 9 | 11 |
| 10 | 1010 | A | 12 |
| 15 | 1111 | F | 17 |
| 16 | 1 0000 | 10 | 20 |
| 255 | 1111 1111 | FF | 377 |

### Umrechnen
**Dezimal → Binär:** wiederholt durch 2 teilen, Reste von unten nach oben lesen.
```
13 : 2 = 6 Rest 1   ↑
 6 : 2 = 3 Rest 0   │
 3 : 2 = 1 Rest 1   │
 1 : 2 = 0 Rest 1   │   → 1101
```
**Binär → Dezimal:** Stellenwerte addieren: 1101 = 8 + 4 + 0 + 1 = 13
**Binär ↔ Hex:** je **4 Bit = 1 Hex-Ziffer** → 1101 0111 = D7

### Negative Zahlen: Zweierkomplement ⭐
So speichert jeder Prozessor negative Ganzzahlen.

**Bilden:** alle Bits invertieren, dann +1.
```
 +5 = 0000 0101
      1111 1010   (invertiert)
    +         1
 −5 = 1111 1011   = 0xFB
```
- Höchstes Bit = 1 → negativ
- 8 Bit: Bereich −128 … +127
- Vorteil: Subtraktion = Addition des Zweierkomplements, nur ein Addierwerk nötig
- **Überlauf:** 127 + 1 = −128 (das V-Flag aus dem Assembler!)

### Gleitkommazahlen (IEEE 754)
```
Wert = (−1)^Vorzeichen · 1,Mantisse · 2^(Exponent − Bias)
```
| Format | Vorzeichen | Exponent | Mantisse | Bias |
|---|---|---|---|---|
| float (32 Bit) | 1 | 8 | 23 | 127 |
| double (64 Bit) | 1 | 11 | 52 | 1023 |

Folge: Viele Dezimalzahlen sind binär nicht exakt darstellbar → 0,1 + 0,2 ≠ 0,3.

### Codes
| Code | Zweck |
|---|---|
| **BCD** | jede Dezimalziffer einzeln in 4 Bit (z. B. für Anzeigen): 59 = 0101 1001 |
| **Gray-Code** | benachbarte Werte unterscheiden sich in **genau einem Bit** → keine Fehlablesungen bei Drehgebern; auch im KV-Diagramm |
| **ASCII** | 7 Bit für Zeichen ('A' = 65 = 0x41) |
| **Unicode / UTF-8** | alle Schriftzeichen, UTF-8 ist ASCII-kompatibel mit 1–4 Byte |

Gray-Code 3 Bit: 000, 001, 011, 010, 110, 111, 101, 100

### Fehlererkennung und -korrektur
- **Paritätsbit:** zusätzliches Bit, sodass die Anzahl der Einsen gerade (bzw. ungerade) ist. Erkennt 1-Bit-Fehler, korrigiert nichts.
- **Hamming-Distanz d:** minimale Anzahl unterschiedlicher Bits zwischen zwei gültigen Codewörtern
  - erkennt **d − 1** Fehler
  - korrigiert **⌊(d − 1) / 2⌋** Fehler
- **Hamming-Code:** Prüfbits an den Positionen 1, 2, 4, 8, … → kann 1-Bit-Fehler korrigieren (z. B. ECC-RAM)
- **CRC** (Cyclic Redundancy Check): Polynomdivision, erkennt Burst-Fehler, Standard in Netzwerken (Ethernet) und Dateien

---

## C2. Logische Grundverknüpfungen ⭐

| A | B | AND | OR | XOR | NAND | NOR | XNOR |
|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |
| 0 | 1 | 0 | 1 | 1 | 1 | 0 | 0 |
| 1 | 0 | 0 | 1 | 1 | 1 | 0 | 0 |
| 1 | 1 | 1 | 1 | 0 | 0 | 0 | 1 |

| Gatter | Formel | Symbol (DIN/IEC) | Merkhilfe |
|---|---|---|---|
| NOT | ¬A, Ā | Kasten „1“ mit Kreis | kehrt um |
| AND | A ∧ B, A · B | Kasten „&“ | nur wenn **alle** 1 |
| OR | A ∨ B, A + B | Kasten „≥1“ | wenn **mindestens eine** 1 |
| XOR | A ⊕ B | Kasten „=1“ | wenn **genau eine** 1 (bzw. ungleich) |
| NAND / NOR | | mit Kreis am Ausgang | AND / OR invertiert |

---

## C3. Schaltalgebra (Boolesche Algebra)

### Rechenregeln
| Regel | AND-Form | OR-Form |
|---|---|---|
| Kommutativ | A·B = B·A | A+B = B+A |
| Assoziativ | (A·B)·C = A·(B·C) | (A+B)+C = A+(B+C) |
| Distributiv | A·(B+C) = A·B + A·C | A+(B·C) = (A+B)·(A+C) |
| Neutrales Element | A·1 = A | A+0 = A |
| Null-Element | A·0 = 0 | A+1 = 1 |
| Komplement | A·Ā = 0 | A+Ā = 1 |
| Idempotenz | A·A = A | A+A = A |
| **Absorption** | A·(A+B) = A | A + A·B = A |
| **De Morgan** ⭐ | ¬(A·B) = Ā + B̄ | ¬(A+B) = Ā · B̄ |

**De Morgan merken:** „Balken trennen, Zeichen tauschen.“

### Normalformen
**DNF (disjunktive Normalform):** ODER-Verknüpfung von **Mintermen**. Ein Minterm ist eine UND-Verknüpfung aller Variablen für eine Zeile, in der die Funktion **1** ist.

**KNF (konjunktive Normalform):** UND-Verknüpfung von **Maxtermen** (Zeilen, in denen die Funktion **0** ist, Variablen invertiert und ODER-verknüpft).

Beispiel:
| A | B | f |
|---|---|---|
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

DNF: f = Ā·B + A·B̄ (das ist XOR)
KNF: f = (A + B) · (Ā + B̄)

### Vollständige Funktionalsysteme
Eine Menge von Gattern, mit der man **jede** logische Funktion bauen kann:
- {AND, OR, NOT}
- **{NAND}** allein
- **{NOR}** allein

Mit NAND: NOT A = A NAND A. Deshalb bestehen echte Chips oft fast nur aus NAND-Gattern (einfach in CMOS herzustellen).

---

## C4. Schaltungsvereinfachung mit KV-Diagramm ⭐

Das Karnaugh-Veitch-Diagramm ordnet die Wahrheitstabelle so an, dass benachbarte Felder sich nur in **einer** Variable unterscheiden (Gray-Code!).

**Beispiel:** f(A, B, C) = 1 bei den Mintermen 1, 3, 6, 7

| A | B | C | Nr. | f |
|---|---|---|---|---|
| 0 | 0 | 1 | 1 | 1 |
| 0 | 1 | 1 | 3 | 1 |
| 1 | 1 | 0 | 6 | 1 |
| 1 | 1 | 1 | 7 | 1 |
| sonst | | | | 0 |

KV-Diagramm (Spalten BC in Gray-Reihenfolge):
```
            BC
          00   01   11   10
       ┌────┬────┬────┬────┐
  A=0  │ 0  │ 1    1  │ 0  │     Block 1: A=0, C=1  → Ā·C
       ├────┼────┼────┴────┤
  A=1  │ 0  │ 0  │ 1    1  │     Block 2: A=1, B=1  → A·B
       └────┴────┴─────────┘
```

**Ergebnis:** f = Ā·C + A·B (statt vier Minterme mit je drei Variablen)

**Regeln:**
- Nur Einsen zusammenfassen, in Blöcken der Größe **1, 2, 4, 8, …** (Rechtecke)
- Blöcke so **groß** wie möglich, so **wenige** wie möglich
- Felder dürfen mehrfach verwendet werden
- Der Rand ist zyklisch: linke und rechte Spalte sind benachbart
- In einem Block fallen die Variablen weg, die sich darin ändern
- **Don't-Care-Felder** (X, Eingangskombination kommt nie vor) dürfen als 1 oder 0 genutzt werden, wie es passt

---

## C5. Schaltnetze

Ein **Schaltnetz** hat kein Gedächtnis: Der Ausgang hängt nur von den aktuellen Eingängen ab.

### Halbaddierer
Addiert zwei Bits.
```
S = A ⊕ B         (Summe)
C = A · B         (Übertrag, Carry)
```

### Volladdierer ⭐
Addiert zwei Bits plus einen Übertrag vom vorherigen Bit.
```
S    = A ⊕ B ⊕ C_in
C_out = A·B + C_in·(A ⊕ B)
```

| A | B | C_in | S | C_out |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 1 | 0 |
| 0 | 1 | 0 | 1 | 0 |
| 0 | 1 | 1 | 0 | 1 |
| 1 | 0 | 0 | 1 | 0 |
| 1 | 0 | 1 | 0 | 1 |
| 1 | 1 | 0 | 0 | 1 |
| 1 | 1 | 1 | 1 | 1 |

**Ripple-Carry-Addierer:** n Volladdierer hintereinander für n-Bit-Zahlen. Nachteil: Der Übertrag muss durch alle Stufen laufen (langsam). Lösung: **Carry-Lookahead**.

### Weitere wichtige Schaltnetze
| Schaltnetz | Funktion | Anwendung |
|---|---|---|
| **Multiplexer (MUX)** | wählt per Steuersignal einen von mehreren Eingängen aus | Datenpfad im Prozessor |
| **Demultiplexer** | verteilt einen Eingang auf einen von mehreren Ausgängen | |
| **Decoder** | n Eingänge → genau einer von 2ⁿ Ausgängen aktiv | Adressdecodierung im Speicher, Befehlsdecodierung |
| **Encoder** | umgekehrt | Tastatur |
| **Komparator** | vergleicht zwei Zahlen (=, <, >) | CMP-Befehl |
| **ALU** | Addierer + Logik + MUX | Herz des Prozessors |

---

## C6. Brücke zur Rechnerarchitektur: Schaltwerke

Ein **Schaltwerk** hat ein **Gedächtnis**: Der Ausgang hängt auch vom bisherigen Zustand ab. (Nicht mehr ETDT-Stoff, aber die Grundlage für RA.)

| Baustein | Funktion |
|---|---|
| **RS-Latch** | Setzen (S) und Rücksetzen (R) eines Bits, aus zwei rückgekoppelten NOR- oder NAND-Gattern |
| **D-Flipflop** | übernimmt bei der **Taktflanke** den Wert am Eingang D und hält ihn bis zur nächsten Flanke |
| **Register** | mehrere D-Flipflops parallel → speichert ein ganzes Wort (die Register r0–r15!) |
| **Schieberegister** | Bits wandern bei jedem Takt eine Stelle weiter (Shift-Befehle, serielle Schnittstellen) |
| **Zähler** | zählt Taktimpulse (Program Counter!) |
| **Zustandsautomat** | Steuerwerk des Prozessors (Fetch → Decode → Execute) |

**So hängt alles zusammen:**
Transistoren → CMOS-Gatter → Schaltnetze (Addierer, MUX) + Flipflops → Register und ALU → Datenpfad + Steuerwerk → **Prozessor** → Assembler-Befehle

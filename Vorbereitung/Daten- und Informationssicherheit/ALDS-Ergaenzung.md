# Algorithmen & Datenstrukturen – Grundlagen und Lücken schließen

Basierend auf den Lerninhalten von 4TI-ALDS-30. Die Themen, die bei euch behandelt wurden (Listen, Bäume, AVL, Heap), sind kurz als Auffrischung drin. Die Lücken sind ausführlich: **Hashing**, **Sortieren** und **Graphen**.

Die Codebeispiele sind in Python, weil es sich wie Pseudocode liest. Die C++-Entsprechung steht jeweils dabei.

**Zum Zuschauen statt Lesen:** **VisuAlgo** (visualgo.net) animiert fast alle Datenstrukturen und Algorithmen Schritt für Schritt, auch Hashtabellen mit allen Kollisionsverfahren. Dort kannst du eigene Werte eingeben und zusehen, was passiert.

---

## 1. Komplexität und Landau-Notation

Die Landau-Notation beschreibt, wie der Aufwand eines Algorithmus **mit der Eingabegröße n wächst**. Konstanten und kleinere Terme fallen weg: 3n² + 5n + 7 → **O(n²)**.

| Symbol | Bedeutung |
|---|---|
| O(f) | obere Schranke: wächst **höchstens** so schnell wie f |
| Ω(f) | untere Schranke: wächst **mindestens** so schnell |
| Θ(f) | genau: wächst **so schnell** wie f |

### Die wichtigsten Klassen

| Klasse | Name | Beispiel | n = 1000 → Schritte |
|---|---|---|---|
| O(1) | konstant | Array-Zugriff, Hashtabelle (Durchschnitt) | 1 |
| O(log n) | logarithmisch | binäre Suche, AVL-Baum | ≈ 10 |
| O(n) | linear | lineare Suche, Liste durchlaufen | 1.000 |
| O(n log n) | linearithmisch | Mergesort, Heapsort | ≈ 10.000 |
| O(n²) | quadratisch | Bubblesort, zwei verschachtelte Schleifen | 1.000.000 |
| O(2ⁿ) | exponentiell | alle Teilmengen, Brute Force auf Schlüssel | ≈ 10³⁰¹ |

Die letzte Zeile ist der Grund, warum Kryptographie funktioniert: Ein 128-Bit-Schlüssel hat 2¹²⁸ Möglichkeiten.

### Am Code erkennen
```python
for i in range(n):            # O(n)
    ...

for i in range(n):            # O(n²)
    for j in range(n):
        ...

while n > 1:                  # O(log n) – Problem wird jedes Mal halbiert
    n = n // 2
```

Man unterscheidet **Best Case**, **Average Case** und **Worst Case**. In Prüfungen ist meist der Worst Case gemeint, wenn nichts anderes steht.

---

## 2. Grundlegende abstrakte Datentypen

Ein **abstrakter Datentyp (ADT)** beschreibt, *was* eine Struktur kann (Operationen), nicht *wie* sie gebaut ist.

| ADT | Prinzip | Operationen | Anwendung |
|---|---|---|---|
| **Stack** (Stapel) | LIFO – Last In, First Out | push, pop, top | Funktionsaufrufe (der Stack aus dem Assembler!), Undo, Klammerprüfung |
| **Queue** (Warteschlange) | FIFO – First In, First Out | enqueue, dequeue | Druckerwarteschlange, Breitensuche, Prozess-Scheduling |
| **Priority Queue** | höchste Priorität zuerst | insert, extractMax | Scheduler, Dijkstra → als **Heap** gebaut |
| **Menge** (Set) | jedes Element nur einmal | add, contains, remove | Duplikate entfernen → als **Hashtabelle** gebaut |
| **Map / Dictionary** | Schlüssel → Wert | put, get, remove | Telefonbuch, Caches → als **Hashtabelle** gebaut |

```
Stack:   push →  │ 3 │  → pop          Queue:   enqueue → [ 3 | 2 | 1 ] → dequeue
                 │ 2 │
                 │ 1 │
                 └───┘
```

---

## 3. Arrays und Listen (Auffrischung)

```
Array:          [ 7 | 3 | 9 | 1 ]      zusammenhängend im Speicher

Einfach         ┌───┬─┐    ┌───┬─┐   ┌───┬─┐
verkettet:      │ 7 │•┼──▶│ 3 │•┼──▶│ 9 │/│
                └───┴─┘    └───┴─┘   └───┴─┘

Doppelt         ┌─┬───┬─┐   ┌─┬───┬─┐   ┌─┬───┬─┐
verkettet:      │/│ 7 │•┼──▶│•│ 3 │•┼──▶│•│ 9 │/│
                └─┴───┴─┘◀──┼─┴───┴─┘◀──┼─┴───┴─┘
```

| Operation | Array | Einfach verkettete Liste | Doppelt verkettet |
|---|---|---|---|
| Zugriff auf i-tes Element | **O(1)** | O(n) | O(n) |
| Suchen | O(n) (sortiert: O(log n)) | O(n) | O(n) |
| Einfügen am Anfang | O(n) (alles verschieben) | **O(1)** | **O(1)** |
| Einfügen/Löschen bei bekanntem Knoten | O(n) | O(1) nach dem Knoten | **O(1)** |
| Speicher | kompakt | + 1 Zeiger pro Element | + 2 Zeiger pro Element |

C++: `std::vector` (Array), `std::list` (doppelt verkettet), `std::forward_list` (einfach verkettet)

---

## 4. Bäume (Auffrischung)

### Begriffe
```
              8          ← Wurzel
            /   \
           3     10      ← innere Knoten
          / \      \
         1   6      14   ← Blätter (1, 14) bzw. Knoten
            / \
           4   7
```
- **Höhe:** längster Weg von der Wurzel zu einem Blatt (hier 3)
- **Binärbaum:** jeder Knoten hat höchstens 2 Kinder

### Binärer Suchbaum (BST)
Regel: **links kleiner, rechts größer** (das Beispiel oben ist einer).

| Operation | balanciert | entartet (z. B. sortiert eingefügt → wird zur Liste) |
|---|---|---|
| Suchen, Einfügen, Löschen | O(log n) | O(n) |

### Traversierungen (Durchlaufarten) ⭐
| Art | Reihenfolge | Ergebnis im Beispiel | Anwendung |
|---|---|---|---|
| **Preorder** | Wurzel, links, rechts | 8 3 1 6 4 7 10 14 | Baum kopieren |
| **Inorder** | links, Wurzel, rechts | 1 3 4 6 7 8 10 14 | **liefert sortierte Reihenfolge** |
| **Postorder** | links, rechts, Wurzel | 1 4 7 6 3 14 10 8 | Baum löschen |
| **Levelorder** | Ebene für Ebene | 8 3 10 1 6 14 4 7 | mit Queue |

### AVL-Baum
Ein selbstbalancierender Suchbaum. **Balancefaktor** = Höhe(rechts) − Höhe(links), muss bei jedem Knoten **−1, 0 oder +1** sein. Bei Verletzung wird **rotiert**:

| Fall | Rotation |
|---|---|
| links-links | einfache Rechtsrotation |
| rechts-rechts | einfache Linksrotation |
| links-rechts | Doppelrotation (erst links, dann rechts) |
| rechts-links | Doppelrotation (erst rechts, dann links) |

Garantiert **O(log n)** für alle Operationen. C++: `std::map` und `std::set` sind intern balancierte Bäume (meist Rot-Schwarz-Bäume, ähnliches Prinzip).

### Heap
Ein **vollständiger Binärbaum** mit Heap-Eigenschaft:
- **Max-Heap:** jeder Elternknoten ≥ seine Kinder → Maximum steht oben
- **Min-Heap:** umgekehrt

Wird als **Array** gespeichert, ganz ohne Zeiger:
```
            90
          /    \
        50      70           Array: [90, 50, 70, 20, 30, 60]
       /  \    /              Index:   0   1   2   3   4   5
      20  30  60

Für Index i:  linkes Kind = 2i + 1,  rechtes Kind = 2i + 2,  Eltern = (i − 1) // 2
```

| Operation | Aufwand |
|---|---|
| Maximum ansehen | O(1) |
| Einfügen (hinten anhängen, nach oben „sickern“) | O(log n) |
| Maximum entnehmen (letztes Element nach oben, nach unten sickern) | O(log n) |
| Heap aus Array bauen | O(n) |

C++: `std::priority_queue`, Python: `heapq`

---

## 5. Hashing ⭐⭐⭐

### 5.1 Die Idee
Problem: In einem Array findet man ein Element nur über den Index schnell. Sucht man nach einem **Schlüssel** (Name, Matrikelnummer), muss man alles durchsuchen → O(n).

Idee: Eine **Hashfunktion** rechnet aus dem Schlüssel direkt den Index aus.

```
  Schlüssel          Hashfunktion         Tabelle (Array)
                                          ┌───┬──────────────┐
  "Anna"   ──▶  h("Anna") = 3  ──────────▶│ 0 │              │
                                          │ 1 │              │
  "Ben"    ──▶  h("Ben")  = 0  ──┐        │ 2 │              │
                                 │        │ 3 │ Anna: 0371…  │
                                 └───────▶│ 0 │ Ben:  0152…  │
                                          └───┴──────────────┘
```

Damit sind Einfügen, Suchen und Löschen **im Durchschnitt O(1)**, egal wie groß die Tabelle ist. Deshalb sind Hashtabellen eine der wichtigsten Datenstrukturen überhaupt.

C++: `std::unordered_map`, `std::unordered_set` | Java: `HashMap` | Python: `dict`, `set`

### 5.2 Die Hashfunktion
Anforderungen:
- **schnell** zu berechnen
- **deterministisch** (gleicher Schlüssel → immer gleicher Index)
- **gleichmäßige Verteilung** über die Tabelle (wenige Kollisionen)

**Divisionsrestmethode** (die Standardmethode):
```
h(k) = k mod m          (m = Tabellengröße)
```
Für m nimmt man am besten eine **Primzahl**, die nicht nahe an einer Zweierpotenz liegt. Sonst fließen nur die unteren Bits des Schlüssels ein und es gibt mehr Kollisionen.

**Multiplikative Methode:**
```
h(k) = ⌊ m · (k · A mod 1) ⌋     mit 0 < A < 1, z. B. A ≈ 0,618 (goldener Schnitt)
```
(„mod 1“ heißt: nur den Nachkommaanteil nehmen.) Vorteil: m darf beliebig sein, auch eine Zweierpotenz.

**Strings hashen:** Zeichen in Zahlen umwandeln und als Polynom verrechnen:
```python
def string_hash(s, m):
    h = 0
    for zeichen in s:
        h = (h * 31 + ord(zeichen)) % m
    return h
```
Die Faktor-31-Variante ist z. B. die von Java. Einfach nur die Zeichencodes zu addieren wäre schlecht: „ABC“ und „CBA“ hätten denselben Hash.

### 5.3 Kollisionen
Eine **Kollision** liegt vor, wenn zwei verschiedene Schlüssel denselben Index bekommen: h(k₁) = h(k₂).

Kollisionen sind **unvermeidbar**, weil es viel mehr mögliche Schlüssel als Tabellenplätze gibt (Schubfachprinzip). Und sie kommen früher als gedacht: Das **Geburtstagsparadoxon** sagt, dass schon bei 23 Personen die Wahrscheinlichkeit über 50 % liegt, dass zwei am selben Tag Geburtstag haben, obwohl es 365 Tage gibt. Dasselbe Prinzip kommt bei kryptographischen Hashes wieder.

Es gibt zwei Strategien zur Kollisionsauflösung.

### 5.4 Strategie 1: Verkettung (Chaining)
Jeder Tabellenplatz enthält eine **verkettete Liste**. Kollidierende Elemente werden einfach angehängt.

```
  ┌───┐
  │ 0 │──▶ [28]
  │ 1 │──▶ [22] ──▶ [15]
  │ 2 │
  │ 3 │──▶ [10] ──▶ [31]
  │ 4 │──▶ [ 4]
  │ 5 │
  │ 6 │
  └───┘
```
(Tabelle m = 7, Schlüssel 10, 22, 31, 4, 15, 28 mit h(k) = k mod 7)

- **Vorteil:** einfach, Tabelle kann nie „voll“ werden, Löschen problemlos
- **Nachteil:** zusätzlicher Speicher für Zeiger, Listen verteilt im Speicher (cache-unfreundlich)

### 5.5 Strategie 2: Offene Adressierung
Alles bleibt in der Tabelle selbst. Bei einer Kollision wird nach einer festen Regel ein **anderer freier Platz gesucht** (Sondieren).

| Verfahren | Sondierreihenfolge (i = 0, 1, 2, …) | Problem |
|---|---|---|
| **Lineares Sondieren** | h(k), h(k)+1, h(k)+2, … (mod m) | **Clusterbildung**: belegte Bereiche wachsen zusammen |
| **Quadratisches Sondieren** | h(k), h(k)+1², h(k)+2², … | weniger Cluster, findet evtl. nicht alle Plätze |
| **Doppeltes Hashing** | h(k) + i · h₂(k) | beste Verteilung, zweite Hashfunktion nötig |

**Beispiel: Lineares Sondieren** ⭐ (typische Klausuraufgabe)
Tabelle m = 7, h(k) = k mod 7, Schlüssel nacheinander einfügen: **10, 22, 31, 4, 15, 28**

| Schlüssel | h(k) | Ablauf | landet auf |
|---|---|---|---|
| 10 | 3 | frei | 3 |
| 22 | 1 | frei | 1 |
| 31 | 3 | 3 belegt → 4 frei | 4 |
| 4 | 4 | 4 belegt → 5 frei | 5 |
| 15 | 1 | 1 belegt → 2 frei | 2 |
| 28 | 0 | frei | 0 |

Ergebnis:
```
Index:  0    1    2    3    4    5    6
      [ 28 | 22 | 15 | 10 | 31 |  4 |  – ]
```
Man sieht schön den Cluster von 0 bis 5. Ein neuer Schlüssel mit Hashwert 0 müsste 6 Plätze absuchen.

**Suchen** funktioniert genauso: ab h(k) sondieren, bis der Schlüssel gefunden ist oder ein **leerer** Platz kommt (dann ist er nicht drin).

**Löschen** ist heikel: Würde man 22 einfach entfernen, bricht die Suche nach 15 an Platz 1 ab („leer“ → nicht gefunden), obwohl 15 auf Platz 2 liegt. Lösung: Platz als **„gelöscht“ markieren** (Grabstein, *Tombstone*). Beim Suchen wird er übersprungen, beim Einfügen darf er überschrieben werden.

### 5.6 Belegungsfaktor und Rehashing
**Belegungsfaktor α = n / m** (Anzahl Elemente / Tabellengröße)

- Je voller die Tabelle, desto mehr Kollisionen und desto langsamer
- Offene Adressierung: α muss < 1 sein, ab ca. **0,7** wird es merklich langsam
- Verkettung: α darf > 1 sein, die Listen werden aber länger

**Rehashing:** Wird α zu groß, legt man eine neue, etwa **doppelt so große** Tabelle an und fügt **alle** Elemente neu ein (die Indizes ändern sich, weil sich m ändert). Das kostet einmalig O(n), passiert aber selten. Im Mittel bleibt jede Einfügung O(1) (**amortisierte** Laufzeit).

### 5.7 Laufzeiten

| Operation | Durchschnitt | Worst Case |
|---|---|---|
| Einfügen | **O(1)** | O(n) |
| Suchen | **O(1)** | O(n) |
| Löschen | **O(1)** | O(n) |

Der Worst Case tritt ein, wenn alle Schlüssel auf denselben Index fallen. Dann ist die Hashtabelle nur noch eine Liste.

**Was eine Hashtabelle nicht kann:** sortierte Ausgabe, kleinstes/größtes Element finden, Bereichsabfragen („alle Werte zwischen 10 und 20“). Dafür braucht man einen balancierten Baum.

| | Hashtabelle | Balancierter Baum (AVL) |
|---|---|---|
| Suchen/Einfügen | O(1) Durchschnitt | O(log n) garantiert |
| Sortierte Reihenfolge | ❌ | ✅ |
| Minimum/Maximum | O(n) | O(log n) |
| C++ | `unordered_map` | `map` |

### 5.8 Eine Hashtabelle selbst bauen (Verkettung)

```python
class HashTabelle:
    def __init__(self, groesse=7):
        self.m = groesse
        self.tabelle = [[] for _ in range(self.m)]   # jede Zelle eine Liste
        self.anzahl = 0

    def _hash(self, schluessel):
        return hash(schluessel) % self.m

    def einfuegen(self, schluessel, wert):
        eimer = self.tabelle[self._hash(schluessel)]
        for paar in eimer:
            if paar[0] == schluessel:      # existiert schon → überschreiben
                paar[1] = wert
                return
        eimer.append([schluessel, wert])
        self.anzahl += 1
        if self.anzahl / self.m > 0.75:    # Belegungsfaktor zu hoch
            self._rehash()

    def suchen(self, schluessel):
        for k, v in self.tabelle[self._hash(schluessel)]:
            if k == schluessel:
                return v
        return None

    def loeschen(self, schluessel):
        eimer = self.tabelle[self._hash(schluessel)]
        for i, (k, v) in enumerate(eimer):
            if k == schluessel:
                del eimer[i]
                self.anzahl -= 1
                return True
        return False

    def _rehash(self):
        alte_paare = [p for eimer in self.tabelle for p in eimer]
        self.m = self.m * 2 + 1
        self.tabelle = [[] for _ in range(self.m)]
        self.anzahl = 0
        for k, v in alte_paare:
            self.einfuegen(k, v)

t = HashTabelle()
t.einfuegen("Anna", "0371-123")
t.einfuegen("Ben", "0152-456")
print(t.suchen("Anna"))
```

### 5.9 Hashing in der Datenstruktur vs. kryptographische Hashes ⭐

Dasselbe Wort, zwei verschiedene Werkzeuge. Das solltest du für DIS unbedingt auseinanderhalten:

| | Hash für Hashtabellen | Kryptographischer Hash |
|---|---|---|
| Beispiele | k mod m, Java hashCode, MurmurHash | SHA-256, SHA-3 |
| Ziel | schnell, gleichmäßig verteilt | **sicher** gegen einen Angreifer |
| Ausgabe | kleiner Index (0 … m−1) | 256 Bit und mehr |
| Kollisionen | normal, werden aufgelöst | dürfen praktisch **nie** gefunden werden |
| Umkehrbar? | oft trivial (k mod 7 = 3 → k = 3, 10, 17, …) | **Einwegfunktion** |
| Geschwindigkeit | so schnell wie möglich | schnell (Prüfsummen) bzw. **absichtlich langsam** (Passwörter: bcrypt, Argon2) |

**Gemeinsame Ideen:** fester Wertebereich, Determinismus, gleichmäßige Verteilung, Kollisionen wegen des Schubfachprinzips unvermeidbar, Geburtstagsparadoxon.

### 5.10 Wo sich Hashing und Sicherheit treffen
- **Hash-Flooding (DoS-Angriff):** Kennt ein Angreifer die Hashfunktion eines Webservers, schickt er Tausende Parameter, die alle auf denselben Index fallen. Die Hashtabelle entartet zur Liste, jede Anfrage braucht O(n), der Server bricht zusammen (2011 betraf das PHP, Java, Python und andere). Abwehr: **zufälliger Seed** pro Programmstart (Python macht das bei Strings, deshalb liefert `hash("abc")` bei jedem Start einen anderen Wert) oder schlüsselabhängige Hashfunktionen wie SipHash.
- **Passwortspeicherung:** In der Nutzerdatenbank steht nur der kryptographische Hash mit Salt. Beim Login wird das eingegebene Passwort gehasht und verglichen.
- **Datenbankindizes:** Hash-Index für schnelle Gleichheitssuche (`WHERE id = 42`), B-Baum für Bereichsabfragen (Verbindung zu DB).
- **Integrität:** Dateien, Git-Commits und Blockchains werden über Hashwerte identifiziert und verkettet.

---

## 6. Suchen

| Verfahren | Voraussetzung | Aufwand |
|---|---|---|
| Lineare Suche | keine | O(n) |
| **Binäre Suche** | **sortiertes** Array | O(log n) |
| Hashtabelle | Hashtabelle | O(1) Durchschnitt |

**Binäre Suche:** In der Mitte nachsehen. Ist der gesuchte Wert kleiner, links weitersuchen, sonst rechts. Jeder Schritt halbiert den Bereich.
```
Suche 23 in [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]
             L              M                   R    16 < 23 → rechts
                               L    M           R    56 > 23 → links
                               L/M R                 23 gefunden
```

```python
def binaere_suche(a, x):
    links, rechts = 0, len(a) - 1
    while links <= rechts:
        mitte = (links + rechts) // 2
        if a[mitte] == x:
            return mitte
        elif a[mitte] < x:
            links = mitte + 1
        else:
            rechts = mitte - 1
    return -1
```

---

## 7. Sortieralgorithmen ⭐

### Übersicht

| Verfahren | Best | Average | Worst | Speicher | stabil? | Idee |
|---|---|---|---|---|---|---|
| Bubblesort | O(n) | O(n²) | O(n²) | O(1) | ✅ | Nachbarn vertauschen, große Werte „blubbern“ nach oben |
| Selectionsort | O(n²) | O(n²) | O(n²) | O(1) | ❌ | jeweils das Minimum suchen und nach vorne holen |
| Insertionsort | O(n) | O(n²) | O(n²) | O(1) | ✅ | wie Spielkarten in der Hand einsortieren |
| **Mergesort** | O(n log n) | O(n log n) | O(n log n) | O(n) | ✅ | teilen, rekursiv sortieren, zusammenmischen |
| **Quicksort** | O(n log n) | O(n log n) | O(n²) | O(log n) | ❌ | Pivot wählen, kleinere links, größere rechts, rekursiv |
| **Heapsort** | O(n log n) | O(n log n) | O(n log n) | O(1) | ❌ | Heap bauen, wiederholt das Maximum entnehmen |

**Stabil** heißt: Gleiche Werte behalten ihre ursprüngliche Reihenfolge. Wichtig, wenn man nach mehreren Kriterien nacheinander sortiert.

**Untere Schranke:** Kein vergleichsbasiertes Sortierverfahren kann im Worst Case besser als **O(n log n)** sein.

### Insertionsort
```
[5 | 2 4 6 1 3]   sortierter Teil links
[2 5 | 4 6 1 3]   2 einsortiert
[2 4 5 | 6 1 3]   4 einsortiert
[2 4 5 6 | 1 3]
[1 2 4 5 6 | 3]
[1 2 3 4 5 6]
```
Gut bei kleinen oder fast sortierten Daten.

### Mergesort (Teile und herrsche)
```
        [38 27 43 3 9 82 10]
         /                \
   [38 27 43 3]       [9 82 10]          teilen
    /       \          /      \
 [38 27]  [43 3]    [9 82]   [10]
  /  \     /  \      /  \
[38][27] [43][3]   [9][82]  [10]
  \  /     \  /      \  /
 [27 38]  [3 43]    [9 82]   [10]        mischen
    \       /          \      /
   [3 27 38 43]       [9 10 82]
         \                /
     [3 9 10 27 38 43 82]
```

### Quicksort
```
[7 2 1 6 8 5 3 4]    Pivot = 4
[2 1 3] 4 [7 6 8 5]  links ≤ 4, rechts > 4, dann beide Teile rekursiv
```
In der Praxis meist am schnellsten. Worst Case O(n²) bei schlecht gewähltem Pivot (z. B. bereits sortiertes Array, Pivot immer erstes Element). Abhilfe: Pivot zufällig oder Median aus drei wählen.

---

## 8. Graphen ⭐

### Begriffe
- **Graph** G = (V, E): Knoten (Vertices) und Kanten (Edges)
- **gerichtet / ungerichtet**, **gewichtet / ungewichtet**
- **Pfad**, **Zyklus**, **zusammenhängend**
- Ein **Baum** ist ein zusammenhängender Graph ohne Zyklen

```
      A ──4── B
      │ \     │
      2   5   1
      │     \ │
      C ──8── D
```

### Darstellung

**Adjazenzmatrix:** n × n-Tabelle, Eintrag = Kantengewicht (oder 1/0)
```
     A  B  C  D
A  [ 0  4  2  5 ]
B  [ 4  0  0  1 ]
C  [ 2  0  0  8 ]
D  [ 5  1  8  0 ]
```
Speicher O(n²), Kante prüfen O(1). Gut für **dichte** Graphen.

**Adjazenzliste:** pro Knoten eine Liste der Nachbarn
```
A: B(4), C(2), D(5)
B: A(4), D(1)
C: A(2), D(8)
D: A(5), B(1), C(8)
```
Speicher O(n + Kanten). Gut für **dünne** Graphen (Normalfall).

### Breitensuche (BFS)
Erst alle direkten Nachbarn, dann deren Nachbarn usw. **Mit einer Queue.**
Findet den **kürzesten Weg in ungewichteten Graphen** (wenigste Kanten).

### Tiefensuche (DFS)
So weit wie möglich in die Tiefe, dann zurück (Backtracking). **Mit einem Stack oder rekursiv.**
Anwendungen: Zyklen erkennen, Labyrinth lösen, topologische Sortierung.

Beide: O(Knoten + Kanten)

```python
from collections import deque

def bfs(graph, start):
    besucht = {start}
    queue = deque([start])
    while queue:
        knoten = queue.popleft()
        print(knoten)
        for nachbar in graph[knoten]:
            if nachbar not in besucht:
                besucht.add(nachbar)
                queue.append(nachbar)
```

### Dijkstra – kürzeste Wege in gewichteten Graphen ⭐
Voraussetzung: **keine negativen Gewichte**.

1. Startknoten Distanz 0, alle anderen ∞
2. Den noch nicht fertigen Knoten mit der **kleinsten** Distanz nehmen
3. Für alle seine Nachbarn prüfen: Ist der Weg über diesen Knoten kürzer? Dann Distanz aktualisieren
4. Knoten als fertig markieren, weiter mit 2

Beispiel ab A im Graphen oben:

| Schritt | fertig | A | B | C | D |
|---|---|---|---|---|---|
| Start | – | 0 | ∞ | ∞ | ∞ |
| 1 | A | 0 | 4 | 2 | 5 |
| 2 | C | 0 | 4 | 2 | 5 (über C wären es 10, nicht besser) |
| 3 | B | 0 | 4 | 2 | 5 (über B: 4+1 = 5, gleich) |
| 4 | D | 0 | 4 | 2 | 5 |

Mit einem Min-Heap als Priority Queue: O((Knoten + Kanten) · log Knoten).

**Praxisbezug:** Das Routingprotokoll **OSPF** berechnet mit Dijkstra die kürzesten Wege im Netzwerk (Verbindung zu Rechnernetze und Spezielle Netze im 6. Semester).

### Weitere Graphalgorithmen (zum Kennen)
| Algorithmus | Zweck |
|---|---|
| Bellman-Ford | kürzeste Wege, auch mit negativen Gewichten (Distanzvektor-Routing, RIP) |
| Kruskal, Prim | **minimaler Spannbaum** (alle Knoten verbinden, Gesamtgewicht minimal) → Spanning Tree Protocol im Netzwerk |
| Topologische Sortierung | Reihenfolge bei Abhängigkeiten (Build-Systeme, Projektplanung) |

---

## 9. Mengenoperationen

Mit Hash-Sets in durchschnittlich linearer Zeit:

| Operation | Mathematisch | Python | C++ |
|---|---|---|---|
| Vereinigung | A ∪ B | `a \| b` | `std::set_union` (auf sortierten Bereichen) |
| Schnittmenge | A ∩ B | `a & b` | `std::set_intersection` |
| Differenz | A \ B | `a - b` | `std::set_difference` |
| Enthalten | x ∈ A | `x in a` | `s.count(x)` / `s.contains(x)` |

Verbindung zu DB: `UNION`, `INTERSECT` und `EXCEPT` in SQL sind genau diese Operationen.

---

## 10. Spickzettel: Welche Struktur wofür?

| Ich brauche … | Struktur | Aufwand |
|---|---|---|
| schnellen Zugriff über Index | Array / `vector` | O(1) |
| schnelles Suchen über Schlüssel | **Hashtabelle** | O(1) Ø |
| Daten sortiert halten + schnell suchen | balancierter Baum (AVL, `map`) | O(log n) |
| immer das größte/kleinste Element | Heap / `priority_queue` | O(log n) |
| viel Einfügen/Löschen in der Mitte | verkettete Liste | O(1) am Knoten |
| letztes zuerst | Stack | O(1) |
| erstes zuerst | Queue | O(1) |
| Beziehungen/Netze | Graph | – |

---

## 11. Übungen

1. Füge die Schlüssel 12, 44, 13, 88, 23, 94, 11, 39, 20 in eine Hashtabelle mit m = 11 ein, h(k) = k mod 11:
   a) mit Verkettung, b) mit linearem Sondieren. Wie groß ist der Belegungsfaktor?
2. Lösche in b) den Schlüssel 23 und suche danach 94 bzw. 11. Was passiert ohne Tombstone?
3. Implementiere die Hashtabelle aus 5.8 mit **linearem Sondieren** statt Verkettung, inklusive Tombstones.
4. Vergleiche die Laufzeit: 100.000 Zahlen in eine Python-Liste vs. ein Set einfügen, dann 10.000 Mal `x in ...` prüfen. Miss mit `time`.
5. Schreibe eine schlechte Hashfunktion (Summe der Zeichencodes) und zähle die Kollisionen für alle Wörter einer Textdatei. Vergleiche mit der Faktor-31-Variante.
6. Sortiere [29, 10, 14, 37, 13] von Hand mit Insertionsort, Mergesort und Quicksort (Pivot = letztes Element).
7. Implementiere BFS und Dijkstra für den Beispielgraphen aus Abschnitt 8.
8. **Brücke zu DIS:** Berechne mit `hashlib` die SHA-256-Hashes von „Passwort1“ und „passwort1“. Baue danach einen kleinen Login mit Salt: Speichere Salt und Hash in einem Dictionary und prüfe Logins dagegen.

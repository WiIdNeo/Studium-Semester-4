# ARM-Assembler – Einführung für Rechnerarchitektur

Diese Einführung nutzt **32-Bit-ARM (ARMv7, A32-Befehlssatz)**. Das ist die Variante, die man auf dem Raspberry Pi mit 32-Bit-Betriebssystem programmiert und die in den meisten Lehrveranstaltungen verwendet wird. Am Ende gibt es einen kurzen Abschnitt zu den Unterschieden bei 64-Bit (AArch64). Frag am Semesteranfang nach, welche Variante eure Vorlesung nutzt.

---

## 1. Was ist Assembler überhaupt?

Ein Prozessor versteht nur Maschinencode, also Bitmuster. Assembler ist die menschenlesbare Schreibweise dieser Bitmuster: **Ein Assemblerbefehl entspricht (fast immer) genau einem Maschinenbefehl.**

```
ADD r0, r1, r2      →   0xE0810002
```

Es gibt keine Variablen, keine Schleifen, kein `if`. Es gibt nur:
- **Register** (winzige, superschnelle Speicherplätze im Prozessor)
- **Speicher** (RAM, über Adressen erreichbar)
- **Befehle**, die Daten bewegen, rechnen, vergleichen und springen

Alles, was du aus Hochsprachen kennst, baust du aus diesen Bausteinen selbst.

---

## 2. Die Grundidee von ARM: Load/Store-Architektur

ARM ist ein **RISC**-Prozessor. Die wichtigste Regel:

> **Gerechnet wird nur mit Registern. Auf den Speicher greift man nur mit LDR (laden) und STR (speichern) zu.**

Bei x86 kann man direkt `add [speicher], 5` schreiben. Bei ARM geht das nicht. Der Ablauf ist immer:

1. Wert aus dem Speicher ins Register laden (`LDR`)
2. Im Register rechnen (`ADD`, `SUB`, ...)
3. Ergebnis zurück in den Speicher schreiben (`STR`)

Das macht die Befehle einfach und gleich lang (32 Bit), was gut für Pipelining ist. Hier siehst du gleich die Verbindung zur Theorie der Vorlesung.

---

## 3. Register

ARM hat **16 Register à 32 Bit**, `r0` bis `r15`:

| Register | Alias | Bedeutung |
|---|---|---|
| r0 – r3 | | Funktionsargumente und Rückgabewert (r0) |
| r4 – r11 | | Allgemeine Register, müssen von Funktionen erhalten werden |
| r12 | ip | Hilfsregister |
| r13 | **sp** | Stack Pointer – zeigt auf die Spitze des Stacks |
| r14 | **lr** | Link Register – Rücksprungadresse nach Funktionsaufruf |
| r15 | **pc** | Program Counter – Adresse des aktuellen Befehls |

Dazu kommt das **Statusregister CPSR** mit den Flags:

| Flag | Name | Gesetzt, wenn ... |
|---|---|---|
| N | Negative | Ergebnis negativ (oberstes Bit = 1) |
| Z | Zero | Ergebnis = 0 |
| C | Carry | Übertrag (vorzeichenlos) |
| V | Overflow | Überlauf (vorzeichenbehaftet) |

Die Flags werden von `CMP` gesetzt (und von Rechenbefehlen mit `S`-Suffix, z. B. `ADDS`). Bedingte Sprünge lesen sie aus.

---

## 4. Aufbau eines Programms

```asm
.global _start          @ Einstiegspunkt nach außen sichtbar machen

.section .data          @ Hier liegen Daten
zahl:   .word 42        @ 32-Bit-Wert
text:   .ascii "Hi\n"   @ Zeichenkette

.section .text          @ Hier liegt der Code
_start:
    mov r0, #5          @ Kommentar beginnt mit @
    ...
```

- **Labels** (`zahl:`, `_start:`) sind Namen für Adressen.
- **Direktiven** beginnen mit Punkt (`.word`, `.ascii`, `.section`) und sind Anweisungen an den Assembler, keine Prozessorbefehle.
- **Konstanten** (Immediates) stehen mit `#` davor: `#5`, `#0x1F`.
- Kommentare: `@` (GNU-ARM) oder `//`.

---

## 5. Die wichtigsten Befehle

### 5.1 Daten bewegen

```asm
mov r0, #10         @ r0 = 10
mov r1, r0          @ r1 = r0
mvn r2, r0          @ r2 = NOT r0 (bitweise invertiert)
ldr r3, =12345678   @ große Konstante oder Adresse laden (Pseudobefehl)
```

**Wichtig:** `mov` kann nur kleine Konstanten direkt aufnehmen (8 Bit, rotiert), weil der Wert in den 32-Bit-Befehl passen muss. Für große Zahlen und Adressen nimmst du `ldr rX, =wert`.

### 5.2 Rechnen

```asm
add r0, r1, r2      @ r0 = r1 + r2
add r0, r0, #1      @ r0 = r0 + 1
sub r0, r1, #3      @ r0 = r1 - 3
rsb r0, r1, #0      @ r0 = 0 - r1   (reverse subtract → Negation)
mul r0, r1, r2      @ r0 = r1 * r2
```

Das Format ist fast immer: **Befehl Ziel, Operand1, Operand2**.

Division gibt es auf älteren ARMs nicht als Befehl. Auf neueren (z. B. Raspberry Pi 2+) gibt es `sdiv`/`udiv`. Sonst muss man mit Schleifen oder Shifts arbeiten.

### 5.3 Logik und Shifts

```asm
and r0, r1, #0xFF   @ nur die unteren 8 Bit behalten (Maske)
orr r0, r0, #1      @ Bit 0 setzen
eor r0, r0, r1      @ XOR – spannend für Krypto!
bic r0, r0, #4      @ Bit 2 löschen (bit clear)
lsl r0, r1, #2      @ r0 = r1 << 2   (= r1 * 4)
lsr r0, r1, #1      @ r0 = r1 >> 1   (vorzeichenlos /2)
asr r0, r1, #1      @ arithmetisch, Vorzeichen bleibt
```

ARM-Besonderheit: Der zweite Operand kann **direkt geshiftet** werden:

```asm
add r0, r1, r2, lsl #2   @ r0 = r1 + (r2 * 4) – in EINEM Befehl
```

Das ist praktisch für Array-Indizes (Index × 4 Byte).

### 5.4 Speicherzugriff (LDR / STR)

```asm
ldr r0, =zahl       @ r0 = ADRESSE von zahl
ldr r1, [r0]        @ r1 = Inhalt an Adresse r0 (also 42)
add r1, r1, #1
str r1, [r0]        @ Inhalt an Adresse r0 = r1

ldrb r2, [r0]       @ nur 1 Byte laden (für Zeichen)
strb r2, [r0]       @ 1 Byte speichern
```

Die eckigen Klammern bedeuten: **„der Inhalt an dieser Adresse“** (wie `*ptr` in C).

### 5.5 Adressierungsarten (prüfungsrelevant!)

| Schreibweise | Name | Wirkung |
|---|---|---|
| `[r0]` | Register-indirekt | Adresse = r0 |
| `[r0, #4]` | mit Offset | Adresse = r0 + 4, r0 bleibt gleich |
| `[r0, r1]` | Register-Offset | Adresse = r0 + r1 |
| `[r0, r1, lsl #2]` | skaliert | Adresse = r0 + r1·4 (Array-Element r1) |
| `[r0, #4]!` | Pre-Index | erst r0 = r0 + 4, dann zugreifen |
| `[r0], #4` | Post-Index | erst zugreifen, dann r0 = r0 + 4 |

Post-Index ist ideal, um ein Array durchzulaufen: laden und gleichzeitig zum nächsten Element springen.

### 5.6 Vergleichen und Springen

```asm
cmp r0, #10         @ berechnet r0 - 10, setzt NUR die Flags
beq gleich          @ springe, wenn gleich (Z=1)
bne ungleich        @ springe, wenn ungleich
b   immer           @ unbedingter Sprung
```

Bedingungscodes:

| Suffix | Bedeutung | vorzeichen­behaftet / -los |
|---|---|---|
| EQ / NE | gleich / ungleich | beide |
| GT / GE | größer / größer-gleich | signed |
| LT / LE | kleiner / kleiner-gleich | signed |
| HI / HS | größer / größer-gleich | unsigned |
| LO / LS | kleiner / kleiner-gleich | unsigned |

**ARM-Besonderheit: Fast jeder Befehl kann bedingt ausgeführt werden.**

```asm
cmp   r0, r1
movgt r2, r0        @ nur wenn r0 > r1
movle r2, r1        @ nur wenn r0 <= r1
@ → r2 = max(r0, r1), ganz ohne Sprung!
```

Das vermeidet Sprünge und damit Pipeline-Leerläufe. Das ist eine schöne Verbindung zum Thema Sprungvorhersage.

---

## 6. Kontrollstrukturen nachbauen

### if / else

```c
if (r0 == 5) { r1 = 1; } else { r1 = 2; }
```

```asm
    cmp r0, #5
    bne else_zweig
    mov r1, #1
    b   ende_if
else_zweig:
    mov r1, #2
ende_if:
```

Trick: Man springt bei der **umgekehrten** Bedingung weg.

### while-Schleife: Summe 1 bis 10

```asm
    mov r0, #0          @ summe = 0
    mov r1, #1          @ i = 1
schleife:
    cmp r1, #10
    bgt fertig          @ wenn i > 10 → raus
    add r0, r0, r1      @ summe += i
    add r1, r1, #1      @ i++
    b   schleife
fertig:                 @ r0 = 55
```

### Array durchlaufen: Summe aller Elemente

```asm
.section .data
werte:  .word 3, 7, 1, 9, 4
anzahl = 5

.section .text
    ldr r0, =werte      @ Zeiger auf erstes Element
    mov r1, #anzahl     @ Zähler
    mov r2, #0          @ Summe
loop:
    ldr r3, [r0], #4    @ Element laden, Zeiger +4 (Post-Index)
    add r2, r2, r3
    subs r1, r1, #1     @ Zähler -1, setzt Flags (S!)
    bne loop            @ solange nicht 0
                        @ r2 = 24
```

`subs` statt `sub` spart den `cmp`: Der Befehl setzt die Flags selbst.

---

## 7. Stack und Funktionen

### Der Stack

Der Stack ist ein Speicherbereich, der **nach unten wächst**. `sp` zeigt auf das zuletzt abgelegte Element.

```asm
push {r4, r5, lr}   @ Register sichern
pop  {r4, r5, pc}   @ wiederherstellen – lr direkt in pc = Rücksprung!
```

### Funktionsaufruf

```asm
    mov r0, #5
    bl  quadrat         @ Branch with Link: lr = Rücksprungadresse, springe
    @ hier ist r0 = 25

quadrat:
    mul r0, r0, r0
    bx  lr              @ zurückspringen
```

### Aufrufkonvention (AAPCS)

Damit Funktionen zusammenarbeiten, gibt es feste Regeln:
- Argumente in **r0–r3** (mehr kommen auf den Stack)
- Rückgabewert in **r0**
- **r4–r11** muss eine Funktion unverändert zurückgeben → bei Benutzung vorher `push`, am Ende `pop`
- Ruft eine Funktion selbst eine andere auf, muss sie **lr sichern**, sonst ist die Rücksprungadresse weg

### Beispiel: Rekursive Fakultät

```asm
@ int fak(int n)  →  n in r0, Ergebnis in r0
fak:
    push {r4, lr}       @ r4 und Rücksprungadresse sichern
    mov  r4, r0         @ n merken
    cmp  r0, #1
    movle r0, #1        @ wenn n <= 1: Ergebnis 1
    ble  fak_ende
    sub  r0, r0, #1     @ n - 1
    bl   fak            @ r0 = fak(n-1)
    mul  r0, r4, r0     @ r0 = n * fak(n-1)
fak_ende:
    pop  {r4, pc}       @ wiederherstellen und zurück
```

---

## 8. Ein komplettes Programm: Hallo Welt (Linux, Raspberry Pi 32 Bit)

Mit dem Betriebssystem spricht man über **Systemaufrufe** (Syscalls): Nummer in `r7`, Argumente in `r0`–`r2`, dann `svc #0`.

```asm
.global _start

.section .data
msg:    .ascii "Hallo Welt!\n"
len = . - msg               @ Länge = aktuelle Adresse - Start

.section .text
_start:
    @ write(1, msg, len)
    mov r0, #1              @ 1 = Standardausgabe
    ldr r1, =msg            @ Adresse des Textes
    mov r2, #len            @ Länge
    mov r7, #4              @ Syscall 4 = write
    svc #0

    @ exit(0)
    mov r0, #0              @ Rückgabecode
    mov r7, #1              @ Syscall 1 = exit
    svc #0
```

### Übersetzen und ausführen

```bash
as hallo.s -o hallo.o       # assemblieren
ld hallo.o -o hallo         # linken
./hallo                     # ausführen
echo $?                     # Rückgabecode anzeigen (praktisch zum Testen!)
```

**Testtrick ohne Ausgabe:** Lege dein Ergebnis vor `exit` in `r0`, dann zeigt `echo $?` es an (nur 0–255).

### Debuggen mit gdb

```bash
as -g hallo.s -o hallo.o && ld hallo.o -o hallo
gdb ./hallo
(gdb) break _start
(gdb) run
(gdb) stepi              # einen Befehl ausführen
(gdb) info registers     # alle Register anzeigen
(gdb) x/4xw &zahl        # 4 Wörter Speicher ab zahl als Hex
```

Den Inhalt der Register Schritt für Schritt zu beobachten ist **die** beste Lernmethode für Assembler.

---

## 9. Ohne Raspberry Pi üben

- **CPUlator** (cpulator.01xz.net, „ARMv7 System Simulator“): läuft im Browser, zeigt Register, Speicher und Flags live an. Ideal zum Einstieg.
- **QEMU** unter Linux: `sudo apt install gcc-arm-linux-gnueabihf qemu-user`, dann mit `arm-linux-gnueabihf-as` / `-ld` bauen und mit `qemu-arm ./hallo` ausführen.
- **Compiler Explorer** (godbolt.org): C-Code schreiben, Compiler „ARM gcc“ wählen und sehen, welcher Assembler daraus wird. Sehr lehrreich!

---

## 10. Kurz: Unterschiede bei 64-Bit (AArch64)

Falls ihr ein 64-Bit-System nutzt:
- 31 Register `x0`–`x30` (64 Bit), unteres Halbregister heißt `w0`–`w30`
- `x30` ist das Link Register, `sp` separat, `pc` nicht direkt ansprechbar
- Keine bedingte Ausführung jedes Befehls mehr, stattdessen `csel` (conditional select)
- `ret` statt `bx lr`, kein `push`/`pop` (stattdessen `stp`/`ldp`)
- Syscalls: Nummer in `x8`, `svc #0`, write = 64, exit = 93

---

## 11. Übungsaufgaben (steigend)

1. Lade zwei Zahlen, berechne Summe, Differenz und Produkt. Gib das Produkt über `echo $?` aus.
2. Berechne das Maximum zweier Zahlen **ohne Sprung** (bedingte Ausführung).
3. Berechne `2^n` mit einem Shift-Befehl.
4. Finde das größte Element in einem Array aus 8 Werten.
5. Zähle, wie viele Bits in einer Zahl gesetzt sind (Bit für Bit mit `and` und `lsr`).
6. Bestimme die Länge eines nullterminierten Strings (`.asciz`) mit `ldrb`.
7. Wandle einen String in Großbuchstaben um (ASCII: Kleinbuchstabe − 32).
8. **Krypto-Brücke:** Verschlüssele einen String mit Cäsar (Verschiebung 3) und gib ihn mit `write` aus. Danach: XOR-Verschlüsselung mit einem Schlüsselbyte.
9. Schreibe eine Funktion `ggt(a, b)` nach dem euklidischen Algorithmus (Subtraktionsvariante). Das brauchst du auch in DIS!
10. Rekursive Fibonacci-Funktion mit korrektem Sichern der Register.

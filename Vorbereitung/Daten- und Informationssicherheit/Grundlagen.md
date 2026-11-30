# Kryptographie – Daten- und Informationssicherheit (4TI-DIS-40)

Aufgebaut entlang der Lerninhalte der Modulbeschreibung. Jeder Abschnitt hat ein Rechenbeispiel zum Nachvollziehen und, wo sinnvoll, eine kleine Python-Implementierung zum Selbstbauen.

**Video-Begleitung:** Christof Paar, „Einführung in die Kryptographie“ (YouTube, deutsch)
**Interaktiv ausprobieren:** CrypTool-Online (cryptool.org)

---

## 1. Grundbegriffe

| Begriff | Bedeutung |
|---|---|
| **Kryptologie** | Oberbegriff: Kryptographie + Kryptoanalyse |
| **Kryptographie** | Wissenschaft vom Verschlüsseln (Verfahren entwickeln) |
| **Kryptoanalyse** | Wissenschaft vom Brechen der Verfahren |
| **Klartext** (m) | lesbare Nachricht |
| **Chiffrat / Geheimtext** (c) | verschlüsselte Nachricht |
| **Schlüssel** (k) | geheimer Parameter des Verfahrens |
| **Verschlüsselung** | c = E(k, m) |
| **Entschlüsselung** | m = D(k, c) |
| **Steganographie** | Nachricht *verstecken* (z. B. in Bildern), nicht verschlüsseln |

### Schutzziele, die Kryptographie erfüllen kann
- **Vertraulichkeit:** Nur Berechtigte können lesen → Verschlüsselung
- **Integrität:** Veränderung wird erkannt → Hash, MAC
- **Authentizität:** Absender ist der, der er vorgibt → MAC, Signatur
- **Verbindlichkeit (Nichtabstreitbarkeit):** Absender kann nicht leugnen → digitale Signatur

### Kerckhoffs-Prinzip ⭐
> Die Sicherheit eines Verfahrens darf nur von der Geheimhaltung des **Schlüssels** abhängen, nicht von der Geheimhaltung des **Verfahrens**.

Gegenteil: *Security through Obscurity*. Gilt als schlecht, weil geheime Verfahren nicht öffentlich geprüft werden und irgendwann doch bekannt werden.

---

## 2. Klassifizierung der Verfahren

```
Kryptographische Verfahren
├── Klassisch (historisch)
│   ├── Transposition    (Zeichen werden umgestellt)
│   └── Substitution     (Zeichen werden ersetzt)
│       ├── monoalphabetisch
│       ├── homophon
│       └── polyalphabetisch
└── Modern
    ├── Symmetrisch      (gleicher Schlüssel für Ver- und Entschlüsselung)
    │   ├── Blockchiffren (AES, DES)
    │   └── Stromchiffren (ChaCha20, RC4)
    ├── Asymmetrisch     (öffentlicher + privater Schlüssel: RSA, DH, ECC)
    └── Schlüssellose Primitive (Hashfunktionen)
```

### Angriffsmodelle (was weiß der Angreifer?)
| Angriff | Angreifer hat ... |
|---|---|
| Ciphertext-only | nur Chiffrate |
| Known-Plaintext | Paare aus Klartext und Chiffrat |
| Chosen-Plaintext | kann Klartexte wählen und verschlüsseln lassen |
| Chosen-Ciphertext | kann Chiffrate wählen und entschlüsseln lassen |
| Brute Force | probiert alle Schlüssel durch |

Ein modernes Verfahren muss auch gegen Chosen-Plaintext-Angriffe sicher sein.

---

## 3. Klassische Verfahren

### 3.1 Transposition
Die Buchstaben bleiben dieselben, nur die **Reihenfolge** ändert sich. Die Buchstabenhäufigkeit bleibt also erhalten.

**Skytale** (Sparta): Lederstreifen um einen Stab gewickelt. Der Stabdurchmesser ist der Schlüssel.

**Gartenzaun (Rail Fence)** mit 2 Zeilen:
```
Klartext:  DUALESTUDIUM
Zeile 1:   D A E T D U      (Positionen 1,3,5,...)
Zeile 2:   U L S U I M      (Positionen 2,4,6,...)
Chiffrat:  DAETDUULSUIM
```

**Spaltentransposition:** Text zeilenweise in eine Tabelle schreiben, Spalten in der Reihenfolge eines Schlüsselworts auslesen.

### 3.2 Cäsar-Verschlüsselung ⭐
Jeder Buchstabe wird um k Stellen verschoben.

```
c = (m + k) mod 26
m = (c − k) mod 26
```
(A = 0, B = 1, …, Z = 25)

Beispiel k = 3: `HALLO` → `KDOOR`

**Schwäche:** nur 25 mögliche Schlüssel → Brute Force in Sekunden.

ROT13 ist Cäsar mit k = 13 (zweimal anwenden ergibt wieder den Klartext).

```python
def caesar(text, k):
    erg = ""
    for z in text.upper():
        if z.isalpha():
            erg += chr((ord(z) - 65 + k) % 26 + 65)
        else:
            erg += z
    return erg

print(caesar("HALLO", 3))    # KDOOR
print(caesar("KDOOR", -3))   # HALLO
```

### 3.3 Monoalphabetische Substitution
Jeder Buchstabe wird durch **genau einen festen** anderen ersetzt (beliebige Permutation des Alphabets).

```
Klar:     ABCDEFGHIJKLMNOPQRSTUVWXYZ
Geheim:   QWERTZUIOPASDFGHJKLYXCVBNM
```

Schlüsselraum: 26! ≈ 4 · 10²⁶ → Brute Force unmöglich.

**Aber: Häufigkeitsanalyse** ⭐ bricht es trotzdem. In deutschen Texten ist **E** mit ca. 17 % mit Abstand am häufigsten, danach N, I, S, R, A, T. Der häufigste Buchstabe im Chiffrat ist also vermutlich E. Häufige Bigramme (ER, EN, CH, DE) helfen weiter.

Spezialfall **affine Chiffre:** c = (a · m + b) mod 26, wobei a teilerfremd zu 26 sein muss (sonst nicht umkehrbar).

### 3.4 Homophone Substitution
Häufige Buchstaben bekommen **mehrere** Geheimzeichen (z. B. E → 17 verschiedene Zahlen, Q → nur eine). Dadurch werden die Häufigkeiten im Chiffrat **ausgeglichen** und die einfache Häufigkeitsanalyse versagt. Angreifbar bleibt das Verfahren über Bigramm-Statistiken.

### 3.5 Polyalphabetische Verschlüsselung: Vigenère ⭐
Ein **Schlüsselwort** bestimmt für jede Position eine andere Cäsar-Verschiebung.

```
c_i = (m_i + k_(i mod Schlüssellänge)) mod 26
```

Beispiel, Schlüssel `KEY` (K=10, E=4, Y=24):
```
Klartext:   H  A  L  L  O
Schlüssel:  K  E  Y  K  E
            7+10 0+4 11+24 11+10 14+4
            =17  =4  =35→9 =21  =18
Chiffrat:   R  E  J  V  S
```

Derselbe Klartextbuchstabe (L) wird unterschiedlich verschlüsselt (J, V) → die Häufigkeitsanalyse über den ganzen Text funktioniert nicht mehr direkt.

**Angriff in zwei Schritten:**
1. **Schlüssellänge bestimmen**
   - *Kasiski-Test:* Wiederholte Zeichenfolgen im Chiffrat suchen. Ihre Abstände sind meist Vielfache der Schlüssellänge.
   - *Friedman-Test / Koinzidenzindex:* statistisches Maß dafür, wie „deutsch“ die Buchstabenverteilung ist.
2. Text in so viele Spalten aufteilen, wie der Schlüssel lang ist. **Jede Spalte ist eine einfache Cäsar-Chiffre** → per Häufigkeitsanalyse lösen.

### 3.6 One-Time-Pad
Vigenère mit einem Schlüssel, der
- **so lang wie die Nachricht** ist,
- **echt zufällig** ist und
- **nur einmal** verwendet wird.

Das ist das einzige **beweisbar sichere** Verfahren (perfekte Sicherheit nach Shannon). Unpraktisch, weil man genauso viel Schlüsselmaterial sicher austauschen muss wie Daten. Wird der Schlüssel zweimal verwendet, ist es gebrochen: c₁ ⊕ c₂ = m₁ ⊕ m₂.

Binär mit XOR: `c = m ⊕ k`, `m = c ⊕ k` (weil k ⊕ k = 0).

---

## 4. Mathematische Grundlagen ⭐⭐

### 4.1 Modulo-Rechnung
`a mod n` ist der Rest bei der Division von a durch n.
- 17 mod 5 = 2
- −3 mod 26 = 23 (immer im Bereich 0 … n−1)

**Kongruenz:** a ≡ b (mod n) heißt, a und b haben denselben Rest, also n teilt (a − b).
Beispiel: 38 ≡ 2 (mod 12) (wie bei der Uhr).

**Rechenregeln** (man darf zwischendurch reduzieren!):
```
(a + b) mod n = ((a mod n) + (b mod n)) mod n
(a · b) mod n = ((a mod n) · (b mod n)) mod n
```

### 4.2 Restklassen
**ℤₙ = {0, 1, …, n−1}** ist die Menge der Reste modulo n. Darin kann man addieren und multiplizieren.

Ist n eine **Primzahl p**, hat jedes Element außer 0 ein multiplikatives Inverses. ℤₚ ist dann ein **Körper** (man kann auch „teilen“).

### 4.3 Größter gemeinsamer Teiler und euklidischer Algorithmus ⭐
Idee: ggT(a, b) = ggT(b, a mod b), bis der Rest 0 ist.

Beispiel ggT(240, 46):
```
240 = 5 · 46 + 10
 46 = 4 · 10 + 6
 10 = 1 ·  6 + 4
  6 = 1 ·  4 + 2
  4 = 2 ·  2 + 0    → ggT = 2
```

a und b heißen **teilerfremd**, wenn ggT(a, b) = 1.

```python
def ggt(a, b):
    while b != 0:
        a, b = b, a % b
    return a
```

### 4.4 Erweiterter euklidischer Algorithmus und modulares Inverses ⭐⭐
Das **Inverse** von a modulo n ist die Zahl x mit **a · x ≡ 1 (mod n)**. Es existiert genau dann, wenn ggT(a, n) = 1.

Der erweiterte euklidische Algorithmus findet x und y mit **a · x + n · y = ggT(a, n)**. Ist der ggT 1, ist x das Inverse.

**Beispiel: Inverses von 7 modulo 26**

Vorwärts (normaler Euklid):
```
26 = 3 · 7 + 5
 7 = 1 · 5 + 2
 5 = 2 · 2 + 1
```

Rückwärts einsetzen:
```
1 = 5 − 2 · 2
  = 5 − 2 · (7 − 1 · 5)        = 3 · 5 − 2 · 7
  = 3 · (26 − 3 · 7) − 2 · 7   = 3 · 26 − 11 · 7
```
Also ist −11 · 7 ≡ 1 (mod 26), und −11 mod 26 = **15**.
Probe: 7 · 15 = 105 = 4 · 26 + 1 ✓

```python
def erw_euklid(a, b):
    if b == 0:
        return a, 1, 0
    g, x, y = erw_euklid(b, a % b)
    return g, y, x - (a // b) * y

def inverses(a, n):
    g, x, _ = erw_euklid(a, n)
    if g != 1:
        raise ValueError("kein Inverses")
    return x % n

print(inverses(7, 26))    # 15
# Python 3.8+ kann das auch direkt: pow(7, -1, 26)
```

### 4.5 Eulersche Phi-Funktion
φ(n) = Anzahl der Zahlen von 1 bis n, die zu n teilerfremd sind.
- Für eine Primzahl p: **φ(p) = p − 1**
- Für zwei verschiedene Primzahlen: **φ(p · q) = (p − 1)(q − 1)** ← Grundlage von RSA

Beispiel: φ(15) = φ(3 · 5) = 2 · 4 = 8 (nämlich 1, 2, 4, 7, 8, 11, 13, 14).

### 4.6 Satz von Euler und kleiner Satz von Fermat
- **Euler:** Ist ggT(a, n) = 1, dann gilt a^φ(n) ≡ 1 (mod n).
- **Fermat:** Für eine Primzahl p und p ∤ a gilt a^(p−1) ≡ 1 (mod p).

Daraus folgt, warum RSA funktioniert (siehe Abschnitt 6).

### 4.7 Schnelles Potenzieren (Square-and-Multiply)
Für RSA braucht man Rechnungen wie 4⁷⁰⁰ mod 33 mit riesigen Zahlen. Man potenziert nicht direkt, sondern zerlegt den Exponenten binär, quadriert wiederholt und reduziert nach jedem Schritt modulo n.

Beispiel 5¹³ mod 23, wobei 13 = 1101₂ = 8 + 4 + 1:
```
5¹ ≡ 5
5² ≡ 25 ≡ 2
5⁴ ≡ 2² = 4
5⁸ ≡ 4² = 16
5¹³ = 5⁸ · 5⁴ · 5¹ ≡ 16 · 4 · 5 = 320 ≡ 320 − 13·23 = 21   (mod 23)
```

```python
pow(5, 13, 23)   # 21 – Python macht das intern genau so
```

### 4.8 Polynom-Restklassen (für AES) ⭐
AES rechnet nicht mit normalen Zahlen, sondern mit **Bytes als Polynomen** über GF(2) (Koeffizienten nur 0 oder 1).

Ein Byte b₇b₆…b₀ entspricht dem Polynom b₇x⁷ + … + b₁x + b₀.
Beispiel: 0x57 = 0101 0111 = x⁶ + x⁴ + x² + x + 1

- **Addition** = bitweises **XOR** (weil 1 + 1 = 0 in GF(2)):
  0x57 ⊕ 0x83 = 0xD4
- **Multiplikation** = Polynome multiplizieren, dann **modulo des irreduziblen Polynoms** m(x) = x⁸ + x⁴ + x³ + x + 1 (0x11B) reduzieren, damit das Ergebnis wieder in ein Byte passt.
  Beispiel aus dem AES-Standard: 0x57 · 0x83 = 0xC1

Das Ergebnis ist der Körper **GF(2⁸)** mit 256 Elementen. „Irreduzibel“ ist das Gegenstück zu „Primzahl“ bei Polynomen; deshalb hat jedes Element ≠ 0 ein Inverses (wird in der AES-S-Box benutzt).

---

## 5. Symmetrische Verfahren

Beide Seiten nutzen **denselben geheimen Schlüssel**.

**Vorteil:** sehr schnell, auch in Hardware.
**Problem:** Schlüsselaustausch. Bei n Teilnehmern braucht man n(n−1)/2 Schlüssel (bei 100 Personen: 4950).

### 5.1 Blockchiffren vs. Stromchiffren
| | Blockchiffre | Stromchiffre |
|---|---|---|
| Arbeitsweise | feste Blöcke (z. B. 128 Bit) | Bit für Bit / Byte für Byte |
| Beispiele | AES, DES | ChaCha20, (RC4 – gebrochen) |
| Prinzip | komplexe Rundenfunktion | Schlüsselstrom erzeugen, mit Klartext XOR |

### 5.2 Konfusion und Diffusion (Shannon)
- **Konfusion:** Zusammenhang zwischen Schlüssel und Chiffrat möglichst kompliziert (→ S-Boxen, Substitution)
- **Diffusion:** Ein Klartextbit beeinflusst möglichst viele Chiffratbits (→ Permutation, Mischen). Ändert man 1 Bit im Klartext, sollte sich etwa die Hälfte des Chiffrats ändern (**Lawineneffekt**).

### 5.3 DES (Data Encryption Standard)
- 1977 standardisiert
- Blockgröße 64 Bit, **Schlüssel effektiv 56 Bit**
- 16 Runden **Feistel-Netzwerk** (Block in zwei Hälften, nur eine Hälfte wird pro Runde verändert; dadurch ist Ver- und Entschlüsselung fast identisch)
- **Unsicher:** 56 Bit per Brute Force knackbar (1998 in wenigen Tagen mit Spezialhardware)
- **3DES:** DES dreimal (Verschlüsseln-Entschlüsseln-Verschlüsseln), mittlerweile ebenfalls veraltet

### 5.4 AES (Advanced Encryption Standard) ⭐
- 2001 standardisiert, Gewinner eines offenen Wettbewerbs (Algorithmus *Rijndael*, belgische Entwickler)
- Blockgröße **128 Bit**
- Schlüssellänge **128, 192 oder 256 Bit** → **10, 12 oder 14 Runden**
- **Kein** Feistel-Netzwerk, sondern Substitutions-Permutations-Netzwerk
- Block wird als **4×4-Byte-Matrix** (State) betrachtet

Jede Runde besteht aus vier Schritten:

| Schritt | Wirkung | Zweck |
|---|---|---|
| **SubBytes** | jedes Byte über S-Box ersetzen (Inverses in GF(2⁸) + affine Abbildung) | Konfusion, Nichtlinearität |
| **ShiftRows** | Zeilen zyklisch verschieben (Zeile i um i Stellen) | Diffusion |
| **MixColumns** | jede Spalte mit fester Matrix in GF(2⁸) multiplizieren | Diffusion |
| **AddRoundKey** | State mit Rundenschlüssel XOR | Schlüssel einbringen |

Vor der ersten Runde ein AddRoundKey, in der letzten Runde entfällt MixColumns. Die Rundenschlüssel entstehen per **Key Schedule** aus dem Hauptschlüssel.

Bis heute **kein praktischer Angriff** bekannt. Standard für fast alles (WLAN, VPN, HTTPS, Festplattenverschlüsselung).

### 5.5 Betriebsmodi ⭐
Eine Blockchiffre verschlüsselt nur einen Block. Für längere Daten braucht man einen **Modus**:

| Modus | Prinzip | Bewertung |
|---|---|---|
| **ECB** (Electronic Codebook) | jeder Block einzeln | ❌ gleiche Klartextblöcke → gleiche Chiffratblöcke; Muster bleiben sichtbar (berühmt: der „ECB-Pinguin“) |
| **CBC** (Cipher Block Chaining) | jeder Block wird vorher mit dem vorherigen Chiffratblock XOR verknüpft, Start mit zufälligem **IV** | ✅ verbreitet, aber nicht parallelisierbar beim Verschlüsseln |
| **CTR** (Counter) | Zähler verschlüsseln → Schlüsselstrom, XOR mit Klartext | ✅ macht aus Blockchiffre eine Stromchiffre, parallelisierbar |
| **GCM** (Galois/Counter Mode) | CTR + Authentifizierung | ✅✅ heutiger Standard: Vertraulichkeit **und** Integrität (AEAD) |

**IV / Nonce:** darf nie mit demselben Schlüssel wiederverwendet werden (bei CTR/GCM katastrophal, siehe One-Time-Pad).

---

## 6. Asymmetrische Verfahren ⭐⭐

Jeder Teilnehmer hat ein **Schlüsselpaar**:
- **öffentlicher Schlüssel** (darf jeder kennen) → zum Verschlüsseln / Signatur prüfen
- **privater Schlüssel** (bleibt geheim) → zum Entschlüsseln / Signieren

Bildlich: Der öffentliche Schlüssel ist ein offenes Vorhängeschloss, das jeder zuschnappen lassen kann; den Schlüssel dazu hat nur der Besitzer.

**Vorteile:** kein geheimer Schlüsselaustausch nötig, nur n Schlüsselpaare für n Teilnehmer.
**Nachteil:** etwa 1000-mal langsamer als symmetrische Verfahren.

Grundlage sind **Einwegfunktionen mit Falltür:** leicht zu berechnen, ohne Zusatzwissen praktisch nicht umkehrbar.

| Verfahren | schweres mathematisches Problem |
|---|---|
| RSA | Faktorisierung großer Zahlen |
| Diffie-Hellman, ElGamal | diskreter Logarithmus |
| ECC | diskreter Logarithmus auf elliptischen Kurven |

### 6.1 RSA (Rivest, Shamir, Adleman, 1977) ⭐⭐

**Schlüsselerzeugung:**
1. Zwei große Primzahlen p und q wählen
2. **n = p · q** (Modul)
3. **φ(n) = (p − 1)(q − 1)**
4. **e** wählen mit 1 < e < φ(n) und ggT(e, φ(n)) = 1 (in der Praxis meist e = 65537)
5. **d = e⁻¹ mod φ(n)** berechnen (erweiterter Euklid!)

- Öffentlicher Schlüssel: **(e, n)**
- Privater Schlüssel: **(d, n)** (p, q, φ(n) werden vernichtet bzw. geheim gehalten)

**Verschlüsseln:** c = mᵉ mod n
**Entschlüsseln:** m = cᵈ mod n

**Beispiel zum Mitrechnen:**
```
p = 3, q = 11
n = 33
φ(n) = 2 · 10 = 20
e = 3            (ggT(3, 20) = 1 ✓)
d = 7            (3 · 7 = 21 ≡ 1 mod 20 ✓)

Öffentlich: (3, 33)    Privat: (7, 33)

Klartext m = 4
c = 4³ mod 33 = 64 mod 33 = 31

Entschlüsseln: 31⁷ mod 33
  31 ≡ −2 (mod 33)
  (−2)⁷ = −128
  −128 mod 33 = 4   ✓
```

**Warum funktioniert das?** Weil e · d ≡ 1 (mod φ(n)), also e · d = 1 + k · φ(n). Dann gilt mit dem Satz von Euler:
c^d = m^(e·d) = m · (m^φ(n))^k ≡ m · 1^k = m (mod n).

**Sicherheit:** Wer n in p und q zerlegen kann, kann φ(n) und damit d berechnen. Bei 3072-Bit-Zahlen ist das mit heutigen Computern unmöglich. Das BSI empfiehlt aktuell mindestens 3000 Bit.

**Wichtig in der Praxis:** „Textbook-RSA“ wie oben ist unsicher (deterministisch, gleicher Klartext → gleiches Chiffrat). Echte Implementierungen nutzen **Padding** (OAEP).

```python
p, q = 61, 53
n = p * q                    # 3233
phi = (p - 1) * (q - 1)      # 3120
e = 17
d = pow(e, -1, phi)          # 2753

m = 65
c = pow(m, e, n)             # 2790
print(pow(c, d, n))          # 65
```

**Übung zum Knacken:** Gegeben n = 3233, e = 17. Faktorisiere n per Probedivision, berechne d, entschlüssele c = 2790.

### 6.2 Diffie-Hellman-Schlüsselaustausch (1976) ⭐
Zwei Parteien einigen sich über einen **öffentlichen** Kanal auf einen **gemeinsamen geheimen** Schlüssel, ohne ihn je zu übertragen.

1. Öffentlich vereinbart: Primzahl **p** und Basis **g**
2. Alice wählt geheim **a**, sendet **A = gᵃ mod p**
3. Bob wählt geheim **b**, sendet **B = gᵇ mod p**
4. Alice berechnet **K = Bᵃ mod p**, Bob berechnet **K = Aᵇ mod p**
5. Beide erhalten **K = gᵃᵇ mod p**

**Beispiel:**
```
p = 23, g = 5
Alice: a = 6   →  A = 5⁶ mod 23  = 8
Bob:   b = 15  →  B = 5¹⁵ mod 23 = 19

Alice: K = 19⁶ mod 23 = 2
Bob:   K = 8¹⁵ mod 23 = 2     ✓ gemeinsamer Schlüssel 2
```

Ein Lauscher kennt p, g, A und B, müsste aber a aus A = gᵃ mod p berechnen (**diskreter Logarithmus**), was bei großen Zahlen praktisch unmöglich ist.

**Schwäche:** keine Authentifizierung → anfällig für **Man-in-the-Middle**. Mallory tauscht mit beiden getrennt Schlüssel aus. Abhilfe: Werte signieren (Zertifikate).

### 6.3 Elliptische Kurven (ECC)
Gleiches Prinzip wie DH, aber auf Punkten einer elliptischen Kurve. Vorteil: **viel kürzere Schlüssel** bei gleicher Sicherheit (256 Bit ECC ≈ 3072 Bit RSA). Verbreitet in TLS, Smartphones, Messengern (ECDH, ECDSA, Curve25519).

### 6.4 Hybride Verschlüsselung ⭐
In der Praxis kombiniert man beides:
1. Zufälligen **symmetrischen Sitzungsschlüssel** erzeugen
2. Daten damit **symmetrisch** verschlüsseln (schnell, z. B. AES-GCM)
3. Sitzungsschlüssel **asymmetrisch** übertragen bzw. per DH aushandeln

So funktionieren **TLS/HTTPS**, PGP, S/MIME und SSH.

---

## 7. Hashfunktionen ⭐

Eine Hashfunktion bildet beliebig lange Daten auf einen **Wert fester Länge** ab (Fingerabdruck).

### Anforderungen an kryptographische Hashfunktionen
| Eigenschaft | Bedeutung |
|---|---|
| **Einwegeigenschaft** (Urbildresistenz) | Aus h(x) kann man x nicht berechnen |
| **Schwache Kollisionsresistenz** (2. Urbildresistenz) | Zu gegebenem x findet man kein x' ≠ x mit h(x') = h(x) |
| **Starke Kollisionsresistenz** | Man findet überhaupt kein Paar x ≠ x' mit h(x) = h(x') |
| **Lawineneffekt** | Kleine Änderung → völlig anderer Hash |

**Geburtstagsparadoxon:** Für eine Kollision bei n Bit Hashlänge braucht man nur etwa 2^(n/2) Versuche, nicht 2ⁿ. Deshalb braucht man mindestens 256 Bit für 128 Bit Sicherheit.

### Verfahren
| Verfahren | Länge | Status |
|---|---|---|
| MD5 | 128 Bit | ❌ gebrochen (Kollisionen trivial) |
| SHA-1 | 160 Bit | ❌ gebrochen (praktische Kollision 2017, „SHAttered“) |
| **SHA-2** (SHA-256, SHA-512) | 256 / 512 Bit | ✅ Standard |
| **SHA-3** | variabel | ✅ andere Bauweise (Keccak, Schwamm-Konstruktion) |

### Anwendungen
- Integritätsprüfung von Downloads
- Digitale Signaturen (man signiert den Hash, nicht das ganze Dokument)
- **Passwortspeicherung:** nie im Klartext, sondern gehasht mit **Salt** (zufälliger Zusatzwert pro Nutzer gegen Rainbow Tables) und mit **langsamen** Verfahren (bcrypt, scrypt, Argon2), damit Brute Force teuer wird

```python
import hashlib
print(hashlib.sha256(b"Hallo").hexdigest())
print(hashlib.sha256(b"hallo").hexdigest())   # völlig anders
```

### MAC und HMAC
Ein Hash allein schützt nicht vor gezielter Manipulation (Angreifer berechnet einfach den neuen Hash). Ein **MAC** (Message Authentication Code) bezieht einen **geheimen Schlüssel** ein:

**HMAC(k, m) = H((k ⊕ opad) ‖ H((k ⊕ ipad) ‖ m))**

→ Integrität **und** Authentizität, aber keine Verbindlichkeit (beide Seiten kennen den Schlüssel).

---

## 8. Digitale Signatur ⭐⭐

Umkehrung der asymmetrischen Verschlüsselung:

**Signieren (Absender):**
1. Hash des Dokuments berechnen: h = H(m)
2. Hash mit dem **privaten** Schlüssel signieren: s = hᵈ mod n (bei RSA)
3. Dokument + Signatur versenden

**Prüfen (Empfänger):**
1. Signatur mit dem **öffentlichen** Schlüssel des Absenders öffnen: h' = sᵉ mod n
2. Selbst den Hash des empfangenen Dokuments berechnen: H(m)
3. Stimmen h' und H(m) überein → gültig

Erfüllt: **Integrität, Authentizität, Verbindlichkeit**.

**Merkhilfe:**
| | mit öffentlichem Schlüssel | mit privatem Schlüssel |
|---|---|---|
| Verschlüsselung | verschlüsseln | entschlüsseln |
| Signatur | prüfen | signieren |

Verfahren: RSA-Signatur (mit PSS-Padding), DSA, **ECDSA**, Ed25519.

### Das Vertrauensproblem: PKI und Zertifikate
Woher weiß ich, dass ein öffentlicher Schlüssel wirklich zu Bob gehört? → **Zertifikat** (Standard X.509): Eine **Zertifizierungsstelle (CA)** bestätigt mit ihrer Signatur, dass Schlüssel und Identität zusammengehören.

- **Vertrauenskette:** Root-CA → Zwischen-CA → Zertifikat der Webseite. Root-Zertifikate sind im Browser/Betriebssystem vorinstalliert.
- **Sperrung** kompromittierter Zertifikate: Sperrlisten (CRL), OCSP
- Alternative ohne zentrale Stelle: **Web of Trust** (PGP)
- In der EU rechtlich geregelt durch die **eIDAS-Verordnung** (qualifizierte elektronische Signatur = rechtlich gleichwertig zur Unterschrift)

---

## 9. Aktuelle Standards (Stand der Technik)

Orientierung: BSI Technische Richtlinie **TR-02102** („Kryptographische Verfahren: Empfehlungen und Schlüssellängen“).

| Zweck | empfohlen | veraltet / unsicher |
|---|---|---|
| Symmetrisch | **AES-128/256** in GCM, ChaCha20-Poly1305 | DES, 3DES, RC4, AES-ECB |
| Hash | **SHA-256, SHA-512, SHA-3** | MD5, SHA-1 |
| Asymmetrisch | **RSA ≥ 3000 Bit**, ECC ≥ 250 Bit | RSA 1024 Bit |
| Schlüsselaustausch | **ECDHE**, DHE (mit Forward Secrecy) | statischer RSA-Schlüsseltransport |
| Passwörter | **Argon2**, scrypt, bcrypt | ungesalzene Hashes |
| Transport | **TLS 1.3**, TLS 1.2 | SSL, TLS 1.0/1.1 |

**Forward Secrecy:** Wird der langfristige private Schlüssel später gestohlen, bleiben früher aufgezeichnete Sitzungen trotzdem sicher, weil für jede Sitzung ein neuer DH-Schlüssel erzeugt wurde.

### Ausblick: Post-Quanten-Kryptographie
Ein ausreichend großer **Quantencomputer** könnte mit dem **Shor-Algorithmus** RSA, DH und ECC brechen. Symmetrische Verfahren sind weniger betroffen (Grover-Algorithmus halbiert nur die effektive Schlüssellänge → AES-256 bleibt sicher).

Die US-Standardisierungsbehörde NIST hat 2024 erste Post-Quanten-Standards veröffentlicht, u. a. **ML-KEM** (Kyber, Schlüsselaustausch) und **ML-DSA** (Dilithium, Signaturen). Sie basieren auf Gitterproblemen. Das Stichwort für die Übergangszeit ist **hybride Verfahren** (klassisch + post-quanten kombiniert) und **Krypto-Agilität** (Verfahren austauschbar halten).

---

## 10. Übersicht zum Wiederholen

| Verfahren | Typ | Schlüssel | Sicher? | Angriff |
|---|---|---|---|---|
| Skytale / Gartenzaun | Transposition | Stab / Zeilenanzahl | ❌ | Ausprobieren |
| Cäsar | monoalph. Substitution | 1–25 | ❌ | Brute Force |
| Allg. Substitution | monoalph. Substitution | Permutation (26!) | ❌ | Häufigkeitsanalyse |
| Homophon | Substitution | Zuordnungstabelle | ❌ | Bigramm-Statistik |
| Vigenère | polyalph. Substitution | Schlüsselwort | ❌ | Kasiski / Friedman + Häufigkeit |
| One-Time-Pad | polyalph. | zufällig, so lang wie Text | ✅ (perfekt) | nur bei Wiederverwendung |
| DES | symm. Block, Feistel | 56 Bit | ❌ | Brute Force |
| AES | symm. Block, SPN | 128/192/256 Bit | ✅ | – |
| RSA | asymm. | ≥ 3000 Bit | ✅ | Faktorisierung |
| Diffie-Hellman | Schlüsselaustausch | ≥ 3000 Bit / ECC | ✅ | MitM ohne Authentifizierung |
| SHA-256 | Hash | – | ✅ | – |
| MD5, SHA-1 | Hash | – | ❌ | Kollisionen |

---

## 11. Implementierungsprojekte (steigend)

1. **Cäsar + Brute Force:** alle 25 Möglichkeiten ausgeben, automatisch die wahrscheinlichste finden (Bewertung über deutsche Buchstabenhäufigkeit)
2. **Häufigkeitsanalyse:** Balkendiagramm der Buchstaben eines Textes (z. B. mit `matplotlib`)
3. **Monoalphabetische Substitution knacken:** Häufigkeiten zuordnen, dann interaktiv nachbessern
4. **Vigenère + Kasiski-Angriff:** Schlüssellänge automatisch bestimmen und Text entschlüsseln
5. **XOR und One-Time-Pad:** zeigen, dass zwei mit demselben Schlüssel verschlüsselte Texte c₁ ⊕ c₂ = m₁ ⊕ m₂ ergeben
6. **Mathe-Bibliothek:** ggT, erweiterter Euklid, Inverses, Square-and-Multiply selbst implementieren (ohne `pow`)
7. **Mini-RSA:** Primzahlen erzeugen (Miller-Rabin-Test), Schlüssel erzeugen, Text verschlüsseln; danach kleine RSA-Schlüssel per Faktorisierung knacken
8. **Diffie-Hellman** zwischen zwei Python-Programmen über eine Socket-Verbindung, danach einen Man-in-the-Middle dazwischenschalten
9. **Passwort-Cracker (nur eigene Testdaten!):** Wörterbuchangriff auf ungesalzene SHA-256-Hashes, dann zeigen, wie Salt und bcrypt das ausbremsen
10. **Echte Bibliothek:** Datei mit AES-GCM aus der Python-Bibliothek `cryptography` verschlüsseln und signieren. So macht man es in der Praxis.

Weiter zum Spielen: **CryptoHack** (cryptohack.org), Krypto-Challenges im CTF-Stil.

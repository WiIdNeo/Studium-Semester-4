# JavaScript-Grundlagen – für Leute, die HTML/CSS können und JS bisher gemieden haben

Ziel: JavaScript so verstehen, dass es nicht mehr „plötzlich alles kaputt macht“, und genug können für Internettechnologien und Mobile Anwendungen.

---

## 0. Warum „plötzlich keine Seite mehr funktioniert“

Das liegt fast immer an einem von drei Gründen. Wer die kennt, verliert den Großteil des Frusts:

1. **Ein einziger Fehler stoppt das ganze Skript.** JavaScript läuft von oben nach unten. Kommt ein Fehler (Tippfehler, Element nicht gefunden), bricht es an dieser Stelle ab. Alles danach passiert nicht mehr, auch völlig unabhängige Funktionen.
2. **Das Skript läuft, bevor das HTML da ist.** Steht `<script>` im `<head>`, sucht es nach Elementen, die noch nicht existieren → `null` → Fehler → siehe Punkt 1.
3. **Man sieht den Fehler nicht.** Der Browser zeigt keine Fehlermeldung auf der Seite, sondern nur in der Konsole.

**Die Lösung für alle drei:**

```html
<head>
  <script src="script.js" defer></script>
</head>
```

`defer` bedeutet: Lade die Datei, aber führe sie erst aus, wenn das HTML fertig ist.

Und: **Immer die Konsole offen haben.** `F12` → Tab „Konsole“. Rote Zeilen sind Fehler, mit Dateiname und Zeilennummer. Klick drauf, und du bist an der Stelle.

---

## 1. Die Konsole ist dein bester Freund

```js
console.log("Hallo");               // einfache Ausgabe
console.log("Wert von x:", x);      // mehrere Dinge
console.table([{a:1},{a:2}]);       // Arrays/Objekte als Tabelle
console.error("Das ging schief");   // rot
```

Du kannst in der Konsole auch direkt JS eintippen und ausprobieren, z. B. `document.querySelector("h1")`. Perfekt zum Testen, bevor du es in die Datei schreibst.

---

## 2. Variablen

```js
const name = "Max";     // kann nicht neu zugewiesen werden – Standard!
let alter = 20;         // kann geändert werden
alter = 21;             // ok
// var  → alt, NICHT benutzen (verhält sich merkwürdig)
```

**Faustregel:** Immer `const`. Nur wenn du den Wert später ändern musst, `let`.

---

## 3. Datentypen

```js
const zahl = 42;                // number (keine Unterscheidung int/float)
const text = "Hallo";           // string ("..." oder '...')
const wahr = true;              // boolean
const nichts = null;            // absichtlich leer
let unbekannt;                  // undefined – noch kein Wert
const liste = [1, 2, 3];        // Array
const person = { name: "Max", alter: 20 };  // Objekt
```

### Template-Strings (sehr praktisch)

```js
const name = "Max";
const gruss = `Hallo ${name}, du bist ${20 + 1} Jahre alt.`;  // Backticks!
```

### Die berühmte JS-Falle: `==` vs. `===`

```js
"5" == 5     // true   ← JS wandelt heimlich Typen um
"5" === 5    // false  ← vergleicht auch den Typ
0 == ""      // true   (!!)
```

**Immer `===` und `!==` benutzen.** Damit vermeidest du eine ganze Klasse komischer Bugs.

Weitere Falle: Werte aus Formularen sind **immer Strings**.

```js
const eingabe = document.querySelector("#zahl").value;  // "5"
eingabe + 1          // "51"  ← String-Verkettung!
Number(eingabe) + 1  // 6
```

---

## 4. Bedingungen und Schleifen

Fast wie in Java oder C:

```js
if (alter >= 18) {
  console.log("volljährig");
} else if (alter >= 16) {
  console.log("fast");
} else {
  console.log("minderjährig");
}

// Kurzform (Ternary)
const status = alter >= 18 ? "volljährig" : "minderjährig";

for (let i = 0; i < 5; i++) {
  console.log(i);
}

const farben = ["rot", "grün", "blau"];
for (const farbe of farben) {     // über Werte laufen
  console.log(farbe);
}
```

---

## 5. Funktionen

```js
// klassisch
function addiere(a, b) {
  return a + b;
}

// Arrow Function – gleiche Wirkung, kürzer
const addiere2 = (a, b) => a + b;

// mit Block
const begruesse = (name) => {
  const text = `Hallo ${name}`;
  return text;
};
```

Funktionen sind in JS **Werte**. Man kann sie Variablen zuweisen und anderen Funktionen übergeben. Genau das passiert bei Events und Array-Methoden.

---

## 6. Arrays und ihre Methoden (das ist dein Filter-Werkzeug!)

```js
const zahlen = [5, 12, 8, 3, 20];

zahlen.push(7);                         // hinten anfügen
zahlen.length;                          // Anzahl

zahlen.forEach(z => console.log(z));    // für jedes Element etwas tun

const gross = zahlen.filter(z => z > 7);    // [12, 8, 20] – neues Array
const doppelt = zahlen.map(z => z * 2);     // jedes Element umwandeln
const erstes = zahlen.find(z => z > 10);    // 12 – erstes passendes
const summe = zahlen.reduce((acc, z) => acc + z, 0);  // aufsummieren
zahlen.includes(8);                     // true
```

`filter` und `map` ändern das Original nicht, sie liefern ein neues Array. Das macht Code vorhersehbar.

---

## 7. Objekte

```js
const produkt = {
  name: "Tastatur",
  preis: 49.99,
  kategorie: "hardware",
  tags: ["usb", "mechanisch"]
};

produkt.name;            // "Tastatur"
produkt["preis"];        // 49.99
produkt.lager = 12;      // neue Eigenschaft hinzufügen

// Array von Objekten – typische Datenstruktur
const produkte = [
  { name: "Tastatur", preis: 49.99, kategorie: "hardware" },
  { name: "Maus",     preis: 19.99, kategorie: "hardware" },
  { name: "Antivirus",preis: 29.99, kategorie: "software" }
];

const hardware = produkte.filter(p => p.kategorie === "hardware");
```

---

## 8. Das DOM – JS und HTML verbinden

Das DOM ist der HTML-Baum als Objekte, die JS verändern kann.

### Elemente finden

```js
const titel = document.querySelector("h1");          // erstes passendes (CSS-Selektor!)
const knopf = document.querySelector("#start");      // per id
const karten = document.querySelectorAll(".karte");  // ALLE passenden (Liste)
```

Wenn `querySelector` nichts findet, gibt es `null` zurück. Typischer Fehler: `Cannot read properties of null` → Selektor falsch oder Skript zu früh geladen.

### Inhalte und Attribute ändern

```js
titel.textContent = "Neuer Titel";       // Text (sicher)
box.innerHTML = "<b>fett</b>";           // HTML – Vorsicht bei Nutzereingaben (XSS!)
bild.src = "neu.png";
link.setAttribute("href", "https://...");
eingabe.value;                           // Wert eines Input-Felds
```

### Klassen statt direktes Styling

Statt `element.style.display = "none"` lieber CSS-Klassen umschalten. Das Aussehen bleibt in CSS, JS sagt nur *welcher Zustand*.

```css
.versteckt { display: none; }
.aktiv { background: steelblue; color: white; }
```

```js
karte.classList.add("aktiv");
karte.classList.remove("aktiv");
karte.classList.toggle("aktiv");                 // an/aus
karte.classList.toggle("versteckt", preis > 50); // an, wenn Bedingung wahr
karte.classList.contains("aktiv");               // true/false
```

`element.hidden = true`, wie du es bisher machst, ist übrigens völlig okay. Du wirst merken, dass `classList.toggle` mit Bedingung oft eleganter ist.

### Neue Elemente erzeugen

```js
const li = document.createElement("li");
li.textContent = "Neuer Eintrag";
li.classList.add("eintrag");
document.querySelector("#liste").append(li);

li.remove();   // wieder entfernen
```

### data-Attribute – perfekt für Filter

```html
<div class="karte" data-kategorie="hardware" data-preis="49.99">Tastatur</div>
```

```js
karte.dataset.kategorie;          // "hardware"
Number(karte.dataset.preis);      // 49.99
```

---

## 9. Events – auf Nutzer reagieren

```js
const knopf = document.querySelector("#start");

knopf.addEventListener("click", () => {
  console.log("geklickt!");
});
```

Wichtige Events:

| Event | Wann |
|---|---|
| `click` | Klick |
| `input` | bei **jedem** Tastendruck in einem Feld (live-Suche!) |
| `change` | wenn Select/Checkbox geändert wird |
| `submit` | Formular abgeschickt |
| `keydown` | Taste gedrückt |
| `DOMContentLoaded` | HTML fertig geladen (brauchst du mit `defer` nicht) |

### Das Event-Objekt

```js
formular.addEventListener("submit", (event) => {
  event.preventDefault();   // verhindert Neuladen der Seite – SEHR wichtig bei Formularen
  console.log(event.target); // welches Element hat das Event ausgelöst
});
```

### Event Delegation – ein Listener für viele Elemente

Statt jedem von 100 Buttons einen Listener zu geben, einen auf den Container:

```js
document.querySelector("#liste").addEventListener("click", (e) => {
  if (e.target.matches(".loeschen")) {
    e.target.closest("li").remove();
  }
});
```

Vorteil: Funktioniert auch für Elemente, die erst später per JS hinzugefügt werden.

---

## 10. Ein sauberer Filter – so, wie du es eigentlich machen willst

```html
<input id="suche" placeholder="Suchen...">
<select id="kategorie">
  <option value="alle">Alle</option>
  <option value="hardware">Hardware</option>
  <option value="software">Software</option>
</select>

<div class="karte" data-kategorie="hardware">Tastatur</div>
<div class="karte" data-kategorie="hardware">Maus</div>
<div class="karte" data-kategorie="software">Antivirus</div>
```

```js
const suche = document.querySelector("#suche");
const kategorie = document.querySelector("#kategorie");
const karten = document.querySelectorAll(".karte");

function filtern() {
  const begriff = suche.value.toLowerCase();
  const kat = kategorie.value;

  karten.forEach(karte => {
    const passtText = karte.textContent.toLowerCase().includes(begriff);
    const passtKat = kat === "alle" || karte.dataset.kategorie === kat;
    karte.hidden = !(passtText && passtKat);
  });
}

suche.addEventListener("input", filtern);
kategorie.addEventListener("change", filtern);
```

Prinzip: **Eine** Funktion prüft **alle** Filterbedingungen gemeinsam. Jeder Filter ruft nur diese Funktion auf. So widersprechen sich die Filter nie.

---

## 11. Daten nachladen: fetch und async/await

```js
async function ladeDaten() {
  try {
    const antwort = await fetch("https://jsonplaceholder.typicode.com/users");
    if (!antwort.ok) throw new Error("HTTP-Fehler " + antwort.status);
    const daten = await antwort.json();   // JSON → JS-Objekte
    console.log(daten);
  } catch (fehler) {
    console.error("Laden fehlgeschlagen:", fehler);
  }
}

ladeDaten();
```

- `await` wartet auf das Ergebnis, ohne die Seite einzufrieren. Geht nur in `async`-Funktionen.
- `try/catch` fängt Fehler ab, sodass nicht das ganze Skript stirbt.
- **Hinweis:** `fetch` auf lokale Dateien funktioniert nicht beim Öffnen per Doppelklick (`file://`). Nutze die VS-Code-Erweiterung „Live Server“.

### JSON

```js
const text = JSON.stringify({ a: 1 });   // Objekt → String
const obj  = JSON.parse('{"a":1}');      // String → Objekt
```

---

## 12. Daten im Browser speichern

```js
localStorage.setItem("todos", JSON.stringify(todos));
const gespeichert = JSON.parse(localStorage.getItem("todos")) || [];
```

Bleibt nach dem Neuladen erhalten. Nur Strings, daher `JSON.stringify`/`parse`.

---

## 13. Module (für größere Projekte)

```js
// mathe.js
export function addiere(a, b) { return a + b; }

// main.js
import { addiere } from "./mathe.js";
```

```html
<script type="module" src="main.js"></script>   <!-- module = automatisch defer -->
```

---

## 14. Checkliste bei Fehlern

1. Konsole offen? Rote Meldung lesen, Zeilennummer anklicken.
2. `null`-Fehler? → Selektor prüfen, `defer` gesetzt?
3. `is not a function`? → Tippfehler oder falscher Typ (z. B. `querySelectorAll` liefert NodeList, kein einzelnes Element).
4. Komische Rechenergebnisse? → String statt Zahl, `Number()` benutzen.
5. Seite lädt bei Formular neu? → `event.preventDefault()`.
6. `console.log` an verdächtige Stellen setzen und schauen, bis wohin der Code kommt.

---

# Übungsprojekte

Steigend im Schwierigkeitsgrad. Jedes Projekt: eine HTML-, eine CSS- und eine JS-Datei. Erst selbst versuchen, Konsole immer offen.

## Projekt 1: Zähler mit Dark Mode
**Lernziel:** querySelector, Events, textContent, classList

Anforderungen:
- Eine große Zahl in der Mitte, darunter Buttons „−“, „Reset“, „+“
- Die Zahl wird rot, wenn sie negativ ist, grün, wenn positiv
- Ein Button oben rechts schaltet Dark Mode um (Klasse auf `<body>`)
- Bonus: Tastatur – Pfeil hoch/runter ändert den Zähler

## Projekt 2: Live-Produktfilter
**Lernziel:** data-Attribute, input/change-Events, kombinierte Filter

Anforderungen:
- 12 Produktkarten (Name, Kategorie, Preis) als **JS-Array von Objekten**. Die Karten werden per JS erzeugt, nicht im HTML hingeschrieben
- Suchfeld (live bei jedem Tastendruck)
- Dropdown für Kategorie
- Schieberegler (`<input type="range">`) für Maximalpreis, aktueller Wert wird daneben angezeigt
- Anzeige „X von 12 Produkten“
- Sortierung nach Preis auf-/absteigend
- Wenn nichts passt: Meldung „Keine Produkte gefunden“

## Projekt 3: To-do-Liste
**Lernziel:** Elemente erzeugen/löschen, Event Delegation, localStorage

Anforderungen:
- Eingabefeld + Button (auch Enter-Taste) zum Hinzufügen
- Leere Eingaben werden ignoriert
- Klick auf Eintrag markiert ihn als erledigt (durchgestrichen)
- Jeder Eintrag hat einen Löschen-Button
- Filter-Buttons: Alle / Offen / Erledigt
- Nach dem Neuladen ist alles noch da (localStorage)
- Tipp: Halte die Daten als Array von Objekten und baue die Liste nach jeder Änderung aus diesem Array neu auf (`render()`-Funktion). Das ist das Grundprinzip moderner Frameworks.

## Projekt 4: Registrierungsformular mit Validierung
**Lernziel:** submit, preventDefault, Formularwerte, reguläre Ausdrücke

Anforderungen:
- Felder: Benutzername, E-Mail, Passwort, Passwort wiederholen, AGB-Checkbox
- Live-Prüfung beim Tippen mit Fehlermeldung unter dem Feld:
  - Benutzername mind. 4 Zeichen
  - E-Mail im gültigen Format
  - Passwort mind. 10 Zeichen, mit Großbuchstabe, Zahl und Sonderzeichen
  - Passwörter stimmen überein
- **Passwortstärke-Anzeige** als farbiger Balken (schwach/mittel/stark)
- Submit-Button erst aktiv, wenn alles gültig ist
- Nach Absenden: Erfolgsmeldung statt Formular

## Projekt 5: Krypto-Werkzeugkasten 🔐
**Lernziel:** Strings verarbeiten, Zeichencodes, Funktionen – und Vorbereitung auf DIS

Anforderungen:
- Tabs oder Buttons zur Auswahl des Verfahrens
- **Cäsar:** Text + Verschiebung (Slider 1–25) → live verschlüsselter Text; Entschlüsseln-Button
- **Brute Force:** Alle 25 möglichen Cäsar-Entschlüsselungen untereinander anzeigen
- **Häufigkeitsanalyse:** Balkendiagramm (nur HTML/CSS-Divs) der Buchstabenhäufigkeit eines Textes
- **Vigenère:** Text + Schlüsselwort
- Tipps: `"A".charCodeAt(0)` → 65, `String.fromCharCode(65)` → "A", Modulo `%` für den Umlauf Z → A. Achtung: `%` in JS kann negative Ergebnisse liefern → `((x % n) + n) % n`

## Projekt 6: Wetter- oder Nutzer-Dashboard mit API
**Lernziel:** fetch, async/await, Fehlerbehandlung, Lade-Zustände

Anforderungen:
- Daten von einer öffentlichen API laden, z. B. JSONPlaceholder (`/users`, `/posts`) oder Open-Meteo (Wetter, ohne API-Key)
- Während des Ladens: Spinner/„Lädt…“
- Bei Fehler: freundliche Fehlermeldung statt leerer Seite (teste mit falscher URL!)
- Daten als Karten oder Tabelle darstellen, mit Suchfilter
- Klick auf einen Eintrag lädt Details nach (z. B. Posts eines Users)

## Projekt 7: Quiz-App
**Lernziel:** Zustand verwalten, dynamische Oberfläche

Anforderungen:
- Fragen als JSON-Datei, per fetch geladen (Live Server nötig)
- Eine Frage pro Seite, 4 Antwortbuttons
- Sofortiges Feedback: richtige Antwort grün, falsche rot
- Fortschrittsbalken und Punktestand
- Ergebnisseite mit „Nochmal“-Button, Fragen beim Neustart gemischt
- Idee: Fülle es mit Fragen aus deinem DB- oder DIS-Stoff – dann lernst du doppelt

## Projekt 8 (Abschluss): Mini-Webshop mit Warenkorb
**Lernziel:** alles zusammen, Code in Module aufteilen

Anforderungen:
- Produktliste aus JSON-Datei, mit Filter und Suche (aus Projekt 2)
- „In den Warenkorb“-Button, Warenkorb als Seitenleiste
- Menge im Warenkorb erhöhen/verringern, entfernen
- Gesamtsumme mit MwSt. korrekt berechnet (Tipp: in Cent rechnen, wegen `0.1 + 0.2 !== 0.3`)
- Warenkorb bleibt nach Neuladen erhalten
- Code aufgeteilt in Module: `daten.js`, `warenkorb.js`, `anzeige.js`, `main.js`
- **Brücke zu INET:** Später ein kleines PHP- oder Node-Backend mit Datenbank dahinter setzen, das die Produkte liefert. Das ist genau der Stoff des Moduls.

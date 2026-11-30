#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SQL-Trainer – Beispieldatenbank »ti25_coursemgmt« (DHSN Glauchau, TI25)

Start:      python sql_trainer.py
Selbsttest: python sql_trainer.py --selftest

Benötigt nur die Python-Standardbibliothek (tkinter + sqlite3).
Die Datenbank ist eingebettet und wird beim Start im Arbeitsspeicher aufgebaut –
du kannst also nichts kaputt machen.

SQL-Dialekt: Die Abfragen laufen auf SQLite. Die gängigen MySQL-Funktionen
(CONCAT, LEFT, RIGHT, YEAR, MONTH, DAY, DATEDIFF, CURDATE, NOW, IF, IFNULL,
CEIL, FLOOR, TRUNCATE, STDDEV, DATE_FORMAT, ...) sind nachgebildet, sodass
normales MySQL-SELECT-SQL funktioniert.
"""

import base64
import math
import random
import re
import sqlite3
import statistics
import sys
import textwrap
import time
import zlib
from collections import Counter
from datetime import date, datetime

# ----------------------------------------------------------------------------
# Datenbank
# ----------------------------------------------------------------------------

TABLE_ORDER = ["tbPeople", "tbLecturers", "tbCourses", "tbCourseSubjects", "tbCourseAttendees"]

# (Tabelle, Spalte) -> (Tabelle, Spalte)
FOREIGN_KEYS = [
    ("tbLecturers", "lecturer2tbPeople", "tbPeople", "person_Id"),
    ("tbCourses", "course2tbLecturer", "tbLecturers", "lecturer_Id"),
    ("tbCourses", "course2tbCoursesub", "tbCourseSubjects", "coursesub_Id"),
    ("tbCourseSubjects", "coursesub_Requirement", "tbCourseSubjects", "coursesub_Id"),
    ("tbCourseAttendees", "courseattendee2tbCourse", "tbCourses", "course_Id"),
    ("tbCourseAttendees", "courseattendee2tbPeople", "tbPeople", "person_Id"),
]

PRIMARY_KEYS = {
    "tbPeople": "person_Id",
    "tbLecturers": "lecturer_Id",
    "tbCourses": "course_Id",
    "tbCourseSubjects": "coursesub_Id",
    "tbCourseAttendees": "courseattendee_Id",
}

# MySQL-Datentypen laut Kursskripten (nur zur Anzeige)
MYSQL_TYPES = {
    "person_Id": "INT", "person_FirstName": "NVARCHAR(20)", "person_LastName": "NVARCHAR(50)",
    "person_Postcode": "NVARCHAR(5)", "person_Location": "NVARCHAR(75)",
    "person_Street": "NVARCHAR(50)", "person_BirthDay": "DATE",
    "lecturer_Id": "INT", "lecturer2tbPeople": "INT", "lecturer_StartOfEmployment": "DATE",
    "lecturer_HourlyRate": "FLOAT", "lecturer_Company": "CHAR(50)", "lecturer_Titel": "CHAR(50)",
    "lecturer_Qualification": "VARCHAR(255)",
    "course_Id": "CHAR(10)", "course2tbLecturer": "INT", "course2tbCoursesub": "INT",
    "course_Identifier": "CHAR(30)", "course_DurationInHour": "INT", "course_Begin": "DATE",
    "course_End": "DATE", "course_Certificate": "CHAR(50)", "course_Price": "FLOAT",
    "course_TaxMantadory": "CHAR(1)",
    "coursesub_Id": "INT", "coursesub_Subject": "VARCHAR(255)", "coursesub_Description": "VARCHAR(255)",
    "coursesub_Duration": "INT", "coursesub_Requirement": "INT",
    "courseattendee_Id": "INT", "courseattendee2tbCourse": "CHAR(10)", "courseattendee2tbPeople": "INT",
    "courseattendee_DaysOff": "TINYINT", "courseattendee_Certificate": "CHAR(1)",
    "courseattendee_SelfPayer": "CHAR(1)", "courseattendee_PaymentMethod": "VARCHAR(12)",
    "courseattendee_Discount": "FLOAT", "courseattendee_AmountPaid": "FLOAT",
}

COLUMN_INFO = {
    "person_Id": "Personen-ID",
    "person_FirstName": "Vorname",
    "person_LastName": "Familienname / Nachname",
    "person_Postcode": "PLZ (Text, 5-stellig)",
    "person_Location": "Ort / Wohnort",
    "person_Street": "Straße mit Hausnummer",
    "person_BirthDay": "Geburtsdatum",
    "lecturer_Id": "Dozenten-ID",
    "lecturer2tbPeople": "→ Person des Dozenten",
    "lecturer_StartOfEmployment": "Beschäftigungsbeginn",
    "lecturer_HourlyRate": "Stundensatz (EUR)",
    "lecturer_Company": "Firma",
    "lecturer_Titel": "Titel / Beruf",
    "lecturer_Qualification": "Qualifikation",
    "course_Id": "Kurs-ID (z. B. GL01)",
    "course2tbLecturer": "→ Dozent des Kurses (kann NULL sein)",
    "course2tbCoursesub": "→ Kursthema",
    "course_Identifier": "Kurskennung (z. B. DE-Prog1)",
    "course_DurationInHour": "tatsächliche Kursdauer (h)",
    "course_Begin": "Kursbeginn",
    "course_End": "Kursende",
    "course_Certificate": "Zertifikatsart",
    "course_Price": "Kursgebühr (netto, EUR)",
    "course_TaxMantadory": "umsatzsteuerpflichtig (Y/N)",
    "coursesub_Id": "Kursthemen-ID",
    "coursesub_Subject": "Kursthema",
    "coursesub_Description": "Beschreibung des Themas",
    "coursesub_Duration": "geplante Dauer (h)",
    "coursesub_Requirement": "→ vorausgesetztes Kursthema (NULL = keine)",
    "courseattendee_Id": "Kursteilnehmer-ID (eine Kursbelegung)",
    "courseattendee2tbCourse": "→ belegter Kurs",
    "courseattendee2tbPeople": "→ Person des Teilnehmers",
    "courseattendee_DaysOff": "Fehltage",
    "courseattendee_Certificate": "Zertifikat erhalten (Y/N)",
    "courseattendee_SelfPayer": "Selbstzahler (Y/N)",
    "courseattendee_PaymentMethod": "Zahlweise: transfer / cash / voucher",
    "courseattendee_Discount": "Rabatt (EUR)",
    "courseattendee_AmountPaid": "bereits gezahlter Betrag (EUR)",
}

TABLE_INFO = {
    "tbPeople": "Personen (Teilnehmer, Dozenten und sonstige)",
    "tbLecturers": "Dozenten – jede Zeile verweist auf eine Person",
    "tbCourses": "Konkrete Kurse (Termin, Gebühr, Dozent, Thema)",
    "tbCourseSubjects": "Kursthemen (mit Selbstbezug: Voraussetzung)",
    "tbCourseAttendees": "Kursbelegungen: welche Person besucht welchen Kurs",
}


def _d(v):
    """Datumswert (Text) -> date oder None."""
    if v is None:
        return None
    try:
        return datetime.fromisoformat(str(v)[:19]).date() if len(str(v)) > 10 else date.fromisoformat(str(v)[:10])
    except ValueError:
        return None


class _StdDev:
    def __init__(self, sample=False):
        self.vals, self.sample = [], sample

    def step(self, v):
        if v is not None:
            self.vals.append(float(v))

    def finalize(self):
        if self.sample:
            return statistics.stdev(self.vals) if len(self.vals) > 1 else None
        return statistics.pstdev(self.vals) if self.vals else None


class _StdDevSamp(_StdDev):
    def __init__(self):
        super().__init__(True)


class _VarPop(_StdDev):
    def finalize(self):
        return statistics.pvariance(self.vals) if self.vals else None


def _mysql_date_format(d, fmt):
    dd = _d(d)
    if dd is None or fmt is None:
        return None
    table = {"%Y": "%Y", "%y": "%y", "%m": "%m", "%d": "%d", "%e": str(dd.day), "%c": str(dd.month),
             "%M": "%B", "%b": "%b", "%W": "%A", "%a": "%a", "%H": "%H", "%i": "%M", "%s": "%S", "%%": "%%"}
    out = re.sub(r"%.", lambda m: table.get(m.group(0), m.group(0)), fmt)
    return dd.strftime(out)


def register_mysql_functions(con):
    def nn(f):
        return lambda *a: None if any(x is None for x in a) else f(*a)

    f = con.create_function
    f("CONCAT", -1, lambda *a: None if any(x is None for x in a) else "".join(_fmt_concat(x) for x in a))
    f("CONCAT_WS", -1, lambda sep, *a: None if sep is None else str(sep).join(_fmt_concat(x) for x in a if x is not None))
    f("LEFT", 2, nn(lambda s, n: str(s)[:max(int(n), 0)]))
    f("RIGHT", 2, nn(lambda s, n: str(s)[-int(n):] if int(n) > 0 else ""))
    f("LCASE", 1, nn(lambda s: str(s).lower()))
    f("UCASE", 1, nn(lambda s: str(s).upper()))
    f("CHAR_LENGTH", 1, nn(lambda s: len(str(s))))
    f("CHARACTER_LENGTH", 1, nn(lambda s: len(str(s))))
    f("LOCATE", 2, nn(lambda sub, s: str(s).lower().find(str(sub).lower()) + 1))
    f("LOCATE", 3, nn(lambda sub, s, p: str(s).lower().find(str(sub).lower(), int(p) - 1) + 1))
    f("POSITION", 2, nn(lambda sub, s: str(s).lower().find(str(sub).lower()) + 1))
    f("REVERSE", 1, nn(lambda s: str(s)[::-1]))
    f("LPAD", 3, nn(lambda s, n, p: str(s).rjust(int(n), str(p)[:1] or " ")[:int(n)]))
    f("RPAD", 3, nn(lambda s, n, p: str(s).ljust(int(n), str(p)[:1] or " ")[:int(n)]))
    f("SPACE", 1, nn(lambda n: " " * int(n)))
    f("YEAR", 1, lambda v: _d(v).year if _d(v) else None)
    f("MONTH", 1, lambda v: _d(v).month if _d(v) else None)
    f("DAY", 1, lambda v: _d(v).day if _d(v) else None)
    f("DAYOFMONTH", 1, lambda v: _d(v).day if _d(v) else None)
    f("DAYOFYEAR", 1, lambda v: _d(v).timetuple().tm_yday if _d(v) else None)
    f("WEEKDAY", 1, lambda v: _d(v).weekday() if _d(v) else None)
    f("DAYOFWEEK", 1, lambda v: (_d(v).isoweekday() % 7) + 1 if _d(v) else None)
    f("CURDATE", 0, lambda: date.today().isoformat())
    f("NOW", 0, lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    f("SYSDATE", 0, lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    f("GETDATE", 0, lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    f("DATEDIFF", 2, lambda a, b: (_d(a) - _d(b)).days if _d(a) and _d(b) else None)
    f("DATE_FORMAT", 2, _mysql_date_format)
    f("IF", 3, lambda c, a, b: a if c else b)
    f("CEIL", 1, nn(lambda x: math.ceil(float(x))))
    f("CEILING", 1, nn(lambda x: math.ceil(float(x))))
    f("FLOOR", 1, nn(lambda x: math.floor(float(x))))
    f("TRUNCATE", 2, nn(lambda x, n: math.trunc(float(x) * 10 ** int(n)) / 10 ** int(n)))
    f("MOD", 2, nn(lambda a, b: None if b == 0 else math.fmod(a, b)))
    f("POW", 2, nn(lambda a, b: float(a) ** float(b)))
    f("POWER", 2, nn(lambda a, b: float(a) ** float(b)))
    f("SQRT", 1, nn(lambda x: math.sqrt(x) if x >= 0 else None))
    f("EXP", 1, nn(lambda x: math.exp(x)))
    f("LN", 1, nn(lambda x: math.log(x) if x > 0 else None))
    f("LOG10", 1, nn(lambda x: math.log10(x) if x > 0 else None))
    f("PI", 0, lambda: math.pi)
    f("RAND", 0, random.random)
    f("SIGN", 1, nn(lambda x: (x > 0) - (x < 0)))
    con.create_aggregate("STDDEV", 1, _StdDev)
    con.create_aggregate("STD", 1, _StdDev)
    con.create_aggregate("STDDEV_POP", 1, _StdDev)
    con.create_aggregate("STDEV", 1, _StdDevSamp)
    con.create_aggregate("STDDEV_SAMP", 1, _StdDevSamp)
    con.create_aggregate("VARIANCE", 1, _VarPop)
    con.create_aggregate("VAR_POP", 1, _VarPop)


def _fmt_concat(x):
    if isinstance(x, float) and x.is_integer():
        return str(int(x))
    return str(x)


class QueryError(Exception):
    pass


_WRITE_WORDS = re.compile(r"^\s*(insert|update|delete|drop|create|alter|replace|truncate|attach|detach|pragma|vacuum)\b", re.I)


def prepare_sql(sql):
    """Bereitet die Eingabe vor: Kommentare/Semikolon am Ende, DB-Präfixe entfernen."""
    s = sql.strip()
    s = re.sub(r";\s*$", "", s)
    # Datenbank-/Schema-Präfixe wie ti25_coursemgmt.tbPeople, [DHSN].[tbPeople], dbo.tbPeople
    s = re.sub(r"(?i)[`\[]?(ti25_coursemgmt|dhsn|dbo)[`\]]?\s*\.\s*(?=[`\[]?tb)", "", s)
    return s


class Database:
    TIMEOUT = 5.0
    MAX_ROWS = 20000

    def __init__(self, script):
        self.con = sqlite3.connect(":memory:", check_same_thread=False)
        self.con.executescript(script)
        register_mysql_functions(self.con)
        ok = sqlite3.SQLITE_OK
        allowed = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION,
                   getattr(sqlite3, "SQLITE_RECURSIVE", 33)}

        def auth(action, *_):
            return ok if action in allowed else sqlite3.SQLITE_DENY

        self.con.set_authorizer(auth)
        self._deadline = float("inf")
        self.con.set_progress_handler(lambda: 1 if time.time() > self._deadline else 0, 20000)

    def query(self, sql):
        s = prepare_sql(sql)
        if not s:
            raise QueryError("Die Abfrage ist leer.")
        if _WRITE_WORDS.match(s):
            raise QueryError("Im Trainer sind nur lesende Abfragen (SELECT) erlaubt.")
        self._deadline = time.time() + self.TIMEOUT
        try:
            cur = self.con.execute(s)
            if cur.description is None:
                raise QueryError("Die Anweisung liefert keine Ergebnismenge. Bitte eine SELECT-Abfrage schreiben.")
            rows = cur.fetchmany(self.MAX_ROWS + 1)
        except sqlite3.Warning:
            raise QueryError("Bitte nur EINE Anweisung auf einmal ausführen (nur ein SELECT).")
        except sqlite3.OperationalError as e:
            raise QueryError(translate_error(str(e)))
        except sqlite3.DatabaseError as e:
            raise QueryError(translate_error(str(e)))
        finally:
            self._deadline = float("inf")
        cols = [d[0] for d in cur.description]
        truncated = len(rows) > self.MAX_ROWS
        return cols, rows[: self.MAX_ROWS], truncated

    def table_columns(self, table):
        return [d[0] for d in self.con.execute(f"SELECT * FROM {table} LIMIT 0").description]


def translate_error(msg):
    m = msg
    rules = [
        (r"only execute one statement", "Bitte nur EINE Anweisung auf einmal ausführen (nur ein SELECT)."),
        (r"no such column: (.+)", "Spalte nicht gefunden: {0}  – Schreibweise, Tabellen-Alias oder fehlender JOIN prüfen."),
        (r"no such table: (.+)", "Tabelle nicht gefunden: {0}  – verfügbare Tabellen siehe Tabs rechts."),
        (r"ambiguous column name: (.+)", "Spaltenname nicht eindeutig: {0}  – die Spalte gibt es in mehreren Tabellen, bitte mit Tabelle/Alias qualifizieren (z. B. p.person_Id)."),
        (r"near \"(.+?)\": syntax error", "Syntaxfehler in der Nähe von »{0}«."),
        (r"incomplete input", "Die Abfrage ist unvollständig (fehlt etwas am Ende? Klammer zu?)."),
        (r"misuse of aggregate.*", "Aggregatfunktion falsch verwendet – Aggregatfunktionen gehören in SELECT/HAVING, nicht in WHERE."),
        (r"interrupted", "Abbruch nach {t} Sekunden – vermutlich fehlt eine JOIN-Bedingung (kartesisches Produkt)."),
        (r"not authorized", "Nicht erlaubt – im Trainer sind nur SELECT-Abfragen möglich."),
        (r"wrong number of arguments to function (.+)\(\)", "Falsche Anzahl Argumente für die Funktion {0}()."),
        (r"no such function: (.+)", "Unbekannte Funktion: {0}"),
        (r"a GROUP BY clause is required before HAVING", "HAVING ohne GROUP BY ist hier nicht erlaubt."),
        (r"SELECTs to the left and right of (.+) do not have the same number of result columns",
         "Bei {0} müssen beide SELECTs gleich viele Spalten haben."),
    ]
    for pat, text in rules:
        mm = re.search(pat, m)
        if mm:
            out = text.format(*mm.groups(), t=int(Database.TIMEOUT))
            if re.search(r'near "ON"', m, re.I):
                out += ("\nHinweis: Die verschachtelte JOIN-Schreibweise (JOIN … JOIN … ON … ON …) aus MSSQL "
                        "wird nicht unterstützt – schreibe die ON-Bedingung direkt hinter jeden JOIN.")
            return out + f"\n(SQLite: {msg})"
    return f"SQL-Fehler: {msg}"


# ----------------------------------------------------------------------------
# Bewertung
# ----------------------------------------------------------------------------

def norm(v):
    if v is None:
        return None
    if isinstance(v, bool):
        return float(v)
    if isinstance(v, (int, float)):
        r = round(float(v), 2)
        return 0.0 if r == 0 else r
    if isinstance(v, bytes):
        return v
    return str(v).strip()


def fmt_value(v):
    if v is None:
        return "NULL"
    if isinstance(v, float):
        if v.is_integer():
            return str(int(v))
        return f"{v:.4f}".rstrip("0").rstrip(".")
    return str(v)


def _clean_name(n):
    return str(n).strip().strip('`"[]\'').lower()


def grade(q, ref_cols, ref_rows, user_cols, user_rows):
    """Liefert (ok: bool, Meldung: str)."""
    k = len(ref_cols)
    R = [tuple(norm(v) for v in r) for r in ref_rows]
    U = [tuple(norm(v) for v in r) for r in user_rows]

    if len(user_cols) != k:
        msg = f"Spaltenanzahl stimmt nicht: erwartet {k} Spalte(n), deine Abfrage liefert {len(user_cols)}."
        if len(user_cols) > k and k > 0:
            msg += " Zeige nur die geforderten Spalten an (kein SELECT *, falls nicht verlangt)."
        return False, msg

    ref_sig = [Counter(r[j] for r in R) for j in range(k)]
    usr_sig = [Counter(r[i] for r in U) for i in range(k)]

    if len(U) != len(R):
        msg = f"Zeilenanzahl stimmt nicht: erwartet {len(R)}, erhalten {len(U)}."
        if len(U) > len(R):
            if len(set(U)) < len(U) and len(set(U)) <= len(R):
                msg += " Deine Ergebnismenge enthält Duplikate – fehlt DISTINCT oder eine GROUP BY?"
            else:
                msg += " Zu viele Zeilen – Filterbedingung (WHERE/HAVING) oder JOIN-Bedingung prüfen."
        else:
            msg += " Zu wenige Zeilen – Filter zu streng? Oder wird ein OUTER JOIN / DISTINCT nicht benötigt?"
        return False, msg

    # Spaltenzuordnung (Reihenfolge der Spalten ist egal)
    cands = [[i for i in range(k) if usr_sig[i] == ref_sig[j]] for j in range(k)]
    bad_cols = [ref_cols[j] for j in range(k) if not cands[j]]
    if bad_cols:
        return False, ("Zeilenanzahl stimmt, aber die Werte folgender erwarteter Spalte(n) findet sich in "
                       "keiner deiner Spalten wieder: " + ", ".join(bad_cols) +
                       ". Falsche Spalte gewählt, falsche Berechnung oder falscher Filter?")

    ref_counter = Counter(R)
    perm_found = None
    tries = [0]

    def bt(j, used, perm):
        nonlocal perm_found
        if perm_found is not None or tries[0] > 5000:
            return
        if j == k:
            tries[0] += 1
            mapped = Counter(tuple(r[p] for p in perm) for r in U)
            if mapped == ref_counter:
                perm_found = list(perm)
            return
        for i in cands[j]:
            if i not in used:
                used.add(i)
                perm.append(i)
                bt(j + 1, used, perm)
                perm.pop()
                used.discard(i)

    bt(0, set(), [])
    if perm_found is None:
        return False, ("Alle Spalten enthalten die richtigen Werte, aber sie gehören nicht korrekt zusammen "
                       "(falsche Zeilenkombinationen). JOIN-Bedingung prüfen!")

    mapped_rows = [tuple(r[p] for p in perm_found) for r in U]
    notes = []
    if q.get("order"):
        idx = q["order"]
        if [tuple(r[j] for j in idx) for r in mapped_rows] != [tuple(r[j] for j in idx) for r in R]:
            return False, ("Die Werte stimmen, aber die Sortierung nicht. Verlangt ist eine Sortierung nach: "
                           + ", ".join(ref_cols[j] for j in idx) + ". (ASC/DESC und Reihenfolge der Sortierkriterien prüfen)")
    if q.get("aliases"):
        wrong = []
        for j, alias in enumerate(q["aliases"]):
            if alias is None:
                continue
            got = user_cols[perm_found[j]]
            if _clean_name(got) != _clean_name(alias):
                wrong.append(f"»{alias}« (bei dir: »{got}«)")
        if wrong:
            return False, "Die Werte stimmen, aber die geforderten Spalten-Aliase fehlen/abweichen: " + ", ".join(wrong)
    if perm_found != list(range(k)):
        notes.append("Hinweis: Deine Spaltenreihenfolge weicht von der Musterlösung ab – das wird hier toleriert.")
    return True, "Richtig! " + " ".join(notes)

# ----------------------------------------------------------------------------
# Fragenkatalog
# ----------------------------------------------------------------------------
# Jede Frage:  cat, text, sql  (+ optional p = Parameter, order = Sortier-
# spalten (Indizes der Ergebnis-Spalten), aliases = geforderte Spaltennamen)
# Parameter werden bei jeder Abfrage neu gewürfelt -> immer neue Varianten.

C1 = "Grundlagen (SELECT, Alias, DISTINCT, ORDER BY)"
C2 = "Filtern (WHERE, LIKE, IN, BETWEEN, NULL)"
C3 = "Berechnungen & Funktionen"
C4 = "Aggregation (GROUP BY, HAVING)"
C5 = "JOIN – 2 Tabellen"
C6 = "JOIN – 3 und mehr Tabellen"
C7 = "OUTER / SELF / CROSS JOIN"
C8 = "Unterabfragen (Subselects)"
CATEGORIES = [C1, C2, C3, C4, C5, C6, C7, C8]

QUESTIONS = []


def Q(cat, text, sql, p=None, order=None, aliases=None, empty_ok=False):
    QUESTIONS.append(dict(cat=cat, text=" ".join(textwrap.dedent(text).split()),
                          sql=textwrap.dedent(sql).strip(), p=p or {}, order=order,
                          aliases=aliases, empty_ok=empty_ok))


# ============================ C1 Grundlagen =================================
Q(C1, "Es sind aus den Kursthemen alle Felder anzuzeigen.",
  "SELECT *\nFROM tbCourseSubjects")
Q(C1, """Ermitteln Sie für alle Kursthemen das Thema, die Beschreibung sowie die geplante Dauer.
      Verwenden Sie für die Tabelle den Alias »cs« und qualifizieren Sie alle Feldnamen darüber.""",
  """SELECT cs.coursesub_Subject, cs.coursesub_Description, cs.coursesub_Duration
  FROM tbCourseSubjects cs""")
Q(C1, """Ermitteln Sie für alle Kursthemen das Thema unter dem Alias »Thema«, die Beschreibung unter
      »Beschreibung« und die geplante Dauer unter »Dauer geplant«.""",
  """SELECT coursesub_Subject AS Thema,
         coursesub_Description AS Beschreibung,
         coursesub_Duration AS "Dauer geplant"
  FROM tbCourseSubjects""", aliases=["Thema", "Beschreibung", "Dauer geplant"])
Q(C1, "Welche unterschiedlichen geplanten Kursdauern sind in den Kursthemen enthalten?",
  "SELECT DISTINCT coursesub_Duration\nFROM tbCourseSubjects")
Q(C1, """Erstellen Sie eine Liste der {n} jüngsten Personen mit Familienname, Vorname und Geburtsdatum.
      Die jüngste Person steht oben; bei gleichem Geburtsdatum kommt die kleinere person_Id zuerst.""",
  """SELECT person_LastName, person_FirstName, person_BirthDay
  FROM tbPeople
  ORDER BY person_BirthDay DESC, person_Id
  LIMIT {n}""", p={"n": [5, 8, 10, 15]}, order=[2])
Q(C1, """Listen Sie alle Personen aus »{city}« mit Familienname, Vorname und Straße auf –
      alphabetisch nach Familienname und innerhalb gleicher Familiennamen nach Vorname.""",
  """SELECT person_LastName, person_FirstName, person_Street
  FROM tbPeople
  WHERE person_Location = '{city}'
  ORDER BY person_LastName, person_FirstName""", p={"city": "city_mid"}, order=[0, 1])
Q(C1, """Erstellen Sie eine Liste aller Kursthemen mit Thema und geplanter Dauer, wobei die am
      längsten dauernden Themen oben stehen.""",
  """SELECT coursesub_Subject, coursesub_Duration
  FROM tbCourseSubjects
  ORDER BY coursesub_Duration DESC""", order=[1])
Q(C1, """Erstellen Sie eine Liste aller Kursteilnehmer mit allen Datenfeldern, aufsteigend sortiert nach
      der Kurs-ID. Innerhalb eines Kurses sollen die höchsten Rabatte oben stehen.""",
  """SELECT *
  FROM tbCourseAttendees
  ORDER BY courseattendee2tbCourse ASC, courseattendee_Discount DESC""", order=[1, 7])
Q(C1, """Welche verschiedenen Orte beginnen mit »{pre}«? Geben Sie jeden Ort nur einmal aus,
      alphabetisch sortiert.""",
  """SELECT DISTINCT person_Location
  FROM tbPeople
  WHERE person_Location LIKE '{pre}%'
  ORDER BY person_Location""", p={"pre": "loc_prefix"}, order=[0])
Q(C1, """Listen Sie alle Kurse mit Kurs-ID, Kurskennung und Kursgebühr auf. Die teuersten Kurse
      stehen oben, bei gleicher Gebühr wird nach der Kurs-ID aufsteigend sortiert.""",
  """SELECT course_Id, course_Identifier, course_Price
  FROM tbCourses
  ORDER BY course_Price DESC, course_Id ASC""", order=[2, 0])
Q(C1, "Welche unterschiedlichen Zahlweisen kommen bei den Kursteilnehmern vor?",
  "SELECT DISTINCT courseattendee_PaymentMethod\nFROM tbCourseAttendees")
Q(C1, """Listen Sie alle Dozenten mit ID, Firma und Stundensatz auf – höchster Stundensatz zuerst,
      bei gleichem Stundensatz aufsteigend nach ID.""",
  """SELECT lecturer_Id, lecturer_Company, lecturer_HourlyRate
  FROM tbLecturers
  ORDER BY lecturer_HourlyRate DESC, lecturer_Id""", order=[2, 0])
Q(C1, "Listen Sie alle Kurse mit Kurskennung, Kursbeginn und Kursende chronologisch nach dem Kursbeginn auf.",
  """SELECT course_Identifier, course_Begin, course_End
  FROM tbCourses
  ORDER BY course_Begin""", order=[1])
Q(C1, "Welche verschiedenen Zertifikatsarten werden bei den Kursen vergeben?",
  "SELECT DISTINCT course_Certificate\nFROM tbCourses")
Q(C1, """Zeigen Sie die ersten {n} Personen (nach person_Id aufsteigend) mit ID, PLZ, Ort und Straße an.""",
  """SELECT person_Id, person_Postcode, person_Location, person_Street
  FROM tbPeople
  ORDER BY person_Id
  LIMIT {n}""", p={"n": [5, 10, 12, 20]}, order=[0])
Q(C1, """Listen Sie alle Kursthemen mit Thema und geplanter Dauer auf, aufsteigend nach der Dauer und
      bei gleicher Dauer alphabetisch nach dem Thema.""",
  """SELECT coursesub_Subject, coursesub_Duration
  FROM tbCourseSubjects
  ORDER BY coursesub_Duration, coursesub_Subject""", order=[1, 0])
Q(C1, "Welche unterschiedlichen Firmen haben die Dozenten? Alphabetisch sortiert, jede Firma nur einmal.",
  """SELECT DISTINCT lecturer_Company
  FROM tbLecturers
  ORDER BY lecturer_Company""", order=[0])

# ============================ C2 Filtern ====================================
Q(C2, "Ermitteln Sie alle Personen mit Familienname, Vorname, PLZ und Geburtsdatum, die in »{city}« wohnen.",
  """SELECT person_LastName, person_FirstName, person_Postcode, person_BirthDay
  FROM tbPeople
  WHERE person_Location = '{city}'""", p={"city": "city_mid"})
Q(C2, """Ermitteln Sie alle Personen mit Familienname, Vorname und Ort, deren Ort mit »{ch}« beginnt.
      Sortieren Sie alphabetisch nach dem Ort.""",
  """SELECT person_LastName, person_FirstName, person_Location
  FROM tbPeople
  WHERE person_Location LIKE '{ch}%'
  ORDER BY person_Location""", p={"ch": "loc_letter"}, order=[2])
Q(C2, """Ermitteln Sie alle Personen mit Familienname, Vorname, PLZ, Ort und Straße, deren Postleitzahl
      kleiner als {plz} ist und deren Straße »allee« enthält. Sortieren Sie die PLZ aufsteigend und
      geben Sie dem PLZ-Feld den Alias »kleiner {plz}«.""",
  """SELECT person_LastName, person_FirstName,
         person_Postcode AS "kleiner {plz}",
         person_Location, person_Street
  FROM tbPeople
  WHERE person_Postcode < '{plz}' AND person_Street LIKE '%allee%'
  ORDER BY person_Postcode""", p={"plz": [25000, 40000, 60000, 80000]}, order=[2],
  aliases=[None, None, "kleiner {plz}", None, None])
Q(C2, """Ermitteln Sie alle Kursthemen, in deren Beschreibung »SQL«, »C++« oder »Datenbank« vorkommt
      und deren geplante Dauer 60 oder 90 Stunden beträgt. Zeigen Sie nur das Thema an.""",
  """SELECT coursesub_Subject
  FROM tbCourseSubjects
  WHERE (coursesub_Description LIKE '%SQL%'
      OR coursesub_Description LIKE '%C++%'
      OR coursesub_Description LIKE '%Datenbank%')
    AND coursesub_Duration IN (60, 90)""")
Q(C2, """Ermitteln Sie die Kursteilnehmer des Kurses »{c}« mit ID, Zahlweise, Rabatt und gezahltem Betrag,
      die entweder per Gutschein (voucher) zahlen oder bereits mindestens {amt} € gezahlt haben.
      Sortieren Sie absteigend nach dem gezahlten Betrag.""",
  """SELECT courseattendee_Id, courseattendee_PaymentMethod,
         courseattendee_Discount, courseattendee_AmountPaid
  FROM tbCourseAttendees
  WHERE courseattendee2tbCourse = '{c}'
    AND (courseattendee_PaymentMethod = 'voucher' OR courseattendee_AmountPaid >= {amt})
  ORDER BY courseattendee_AmountPaid DESC""", p={"c": "course_att", "amt": [100, 150, 250, 300]}, order=[3])
Q(C2, """Ermitteln Sie alle Personen mit Familienname, Vorname und Geburtsdatum, die im Jahr {y} geboren
      sind, sortiert nach dem Geburtsdatum.""",
  """SELECT person_LastName, person_FirstName, person_BirthDay
  FROM tbPeople
  WHERE person_BirthDay BETWEEN '{y}-01-01' AND '{y}-12-31'
  ORDER BY person_BirthDay""", p={"y": "year"}, order=[2])
Q(C2, """Ermitteln Sie alle Personen aus »{city}« (Familienname, Vorname, Geburtsdatum), die zwischen
      {yr[0]} und {yr[1]} (jeweils einschließlich) geboren sind.""",
  """SELECT person_LastName, person_FirstName, person_BirthDay
  FROM tbPeople
  WHERE person_Location = '{city}'
    AND person_BirthDay BETWEEN '{yr[0]}-01-01' AND '{yr[1]}-12-31'""",
  p={"city": "city_big", "yr": "yrange"})
Q(C2, """Ermitteln Sie Familienname, Vorname und Straße aller Personen aus »{city}«, deren Familienname
      mit »{ch}« beginnt.""",
  """SELECT person_LastName, person_FirstName, person_Street
  FROM tbPeople
  WHERE person_Location = '{city}' AND person_LastName LIKE '{ch}%'""",
  p={"city": "city_big", "ch": "last_letter"})
Q(C2, "Welche Kurse (Kurs-ID und Kurskennung) haben keinen Dozenten zugeordnet?",
  """SELECT course_Id, course_Identifier
  FROM tbCourses
  WHERE course2tbLecturer IS NULL""")
Q(C2, "Welche Kursthemen haben keine Voraussetzung? Geben Sie Thema und geplante Dauer aus.",
  """SELECT coursesub_Subject, coursesub_Duration
  FROM tbCourseSubjects
  WHERE coursesub_Requirement IS NULL""")
Q(C2, "Welche Kursthemen setzen ein anderes Thema voraus? Geben Sie das Thema und die ID des vorausgesetzten Themas aus.",
  """SELECT coursesub_Subject, coursesub_Requirement
  FROM tbCourseSubjects
  WHERE coursesub_Requirement IS NOT NULL""")
Q(C2, """Ermitteln Sie ID, Kurs-ID und Rabatt aller Kursteilnehmer, die mit der Zahlweise »{pay}«
      bezahlen und einen Rabatt erhalten haben (Rabatt größer 0).""",
  """SELECT courseattendee_Id, courseattendee2tbCourse, courseattendee_Discount
  FROM tbCourseAttendees
  WHERE courseattendee_PaymentMethod = '{pay}' AND courseattendee_Discount > 0""", p={"pay": "pay"})
Q(C2, """Ermitteln Sie ID, Kurs-ID und gezahlten Betrag aller Kursteilnehmer, die zwischen {rng[0]} und
      {rng[1]} € (einschließlich) gezahlt haben. Sortierung aufsteigend nach dem Betrag.""",
  """SELECT courseattendee_Id, courseattendee2tbCourse, courseattendee_AmountPaid
  FROM tbCourseAttendees
  WHERE courseattendee_AmountPaid BETWEEN {rng[0]} AND {rng[1]}
  ORDER BY courseattendee_AmountPaid""",
  p={"rng": [(50, 150), (100, 300), (0, 50), (200, 350), (10, 100), (30, 200)]}, order=[2])
Q(C2, "Ermitteln Sie Kurs-ID, Kurskennung und Gebühr aller Kurse, die genau {pr[0]} € oder {pr[1]} € kosten.",
  """SELECT course_Id, course_Identifier, course_Price
  FROM tbCourses
  WHERE course_Price IN ({pr[0]}, {pr[1]})""", p={"pr": [(120, 350), (99, 280), (350, 400), (120, 400), (99, 120)]})
Q(C2, """Ermitteln Sie Familienname, PLZ und Ort aller Personen, deren PLZ mit »{plz2}« beginnt.
      Sortieren Sie nach der PLZ und bei gleicher PLZ nach dem Familiennamen.""",
  """SELECT person_LastName, person_Postcode, person_Location
  FROM tbPeople
  WHERE person_Postcode LIKE '{plz2}%'
  ORDER BY person_Postcode, person_LastName""", p={"plz2": "plz2"}, order=[1, 0])
Q(C2, """Ermitteln Sie Familienname, Vorname und Straße aller Personen aus »{city}«, deren Straßenname
      »{sw}« enthält.""",
  """SELECT person_LastName, person_FirstName, person_Street
  FROM tbPeople
  WHERE person_Location = '{city}' AND person_Street LIKE '%{sw}%'""",
  p={"city": "city_big", "sw": ["strasse", "weg", "platz", "allee", "ring", "damm", "str"]})
Q(C2, """Ermitteln Sie ID, Kurs-ID und Fehltage aller Kursteilnehmer mit mindestens einem Fehltag.
      Die meisten Fehltage zuerst, bei Gleichstand aufsteigend nach ID.""",
  """SELECT courseattendee_Id, courseattendee2tbCourse, courseattendee_DaysOff
  FROM tbCourseAttendees
  WHERE courseattendee_DaysOff > 0
  ORDER BY courseattendee_DaysOff DESC, courseattendee_Id""", order=[2, 0])
Q(C2, "Ermitteln Sie ID und Kurs-ID aller Kursteilnehmer, die Selbstzahler sind UND ein Zertifikat erhalten haben.",
  """SELECT courseattendee_Id, courseattendee2tbCourse
  FROM tbCourseAttendees
  WHERE courseattendee_SelfPayer = 'Y' AND courseattendee_Certificate = 'Y'""")
Q(C2, "Ermitteln Sie Kurskennung und Gebühr aller umsatzsteuerpflichtigen Kurse, die weniger als {pr} € kosten.",
  """SELECT course_Identifier, course_Price
  FROM tbCourses
  WHERE course_TaxMantadory = 'Y' AND course_Price < {pr}""", p={"pr": [200, 300, 400]})
Q(C2, "Ermitteln Sie ID und Beschäftigungsbeginn aller Dozenten, die vor dem 01.01.{y} angefangen haben.",
  """SELECT lecturer_Id, lecturer_StartOfEmployment
  FROM tbLecturers
  WHERE lecturer_StartOfEmployment < '{y}-01-01'""", p={"y": [2016, 2017, 2018, 2019]})
Q(C2, """Ermitteln Sie ID, Kurs-ID und Zahlweise aller Kursteilnehmer, die NICHT per Überweisung
      (transfer) zahlen und NICHT im Kurs »{c}« sind.""",
  """SELECT courseattendee_Id, courseattendee2tbCourse, courseattendee_PaymentMethod
  FROM tbCourseAttendees
  WHERE courseattendee_PaymentMethod <> 'transfer'
    AND courseattendee2tbCourse <> '{c}'""", p={"c": "course_att"})
Q(C2, """Welche Kursthemen enthalten im Thema das Wort »Programmierung«, beginnen aber NICHT damit?
      Geben Sie das Thema aus.""",
  """SELECT coursesub_Subject
  FROM tbCourseSubjects
  WHERE coursesub_Subject LIKE '%Programmierung%'
    AND coursesub_Subject NOT LIKE 'Programmierung%'""")
Q(C2, """Ermitteln Sie Familienname und Ort aller Personen mit dem Vornamen »{fn}«,
      alphabetisch nach Familienname sortiert.""",
  """SELECT person_LastName, person_Location
  FROM tbPeople
  WHERE person_FirstName = '{fn}'
  ORDER BY person_LastName""", p={"fn": "first_name"}, order=[0])
Q(C2, """Ermitteln Sie ID, Zahlweise und Rabatt aller Kursteilnehmer, die bar (cash) oder per
      Überweisung (transfer) zahlen und deren Rabatt zwischen 5 und 20 € (einschließlich) liegt.""",
  """SELECT courseattendee_Id, courseattendee_PaymentMethod, courseattendee_Discount
  FROM tbCourseAttendees
  WHERE courseattendee_PaymentMethod IN ('cash', 'transfer')
    AND courseattendee_Discount BETWEEN 5 AND 20""")

# ============================ C3 Berechnungen ===============================
Q(C3, """Erstellen Sie eine Übersicht aller Kursbesuche mit Kursteilnehmer-ID, Kursgebühr und Rabatt.
      Berechnen Sie zusätzlich die um den Rabatt verminderte Gebühr in einer Spalte »Reduzierte Gebühr«.""",
  """SELECT ca.courseattendee_Id, c.course_Price, ca.courseattendee_Discount,
         c.course_Price - ca.courseattendee_Discount AS "Reduzierte Gebühr"
  FROM tbCourseAttendees ca
  JOIN tbCourses c ON c.course_Id = ca.courseattendee2tbCourse""",
  aliases=[None, None, None, "Reduzierte Gebühr"])
Q(C3, """Geben Sie für alle umsatzsteuerpflichtigen Kurse die Kurskennung, den Nettopreis, die
      Umsatzsteuer (19 %) als »MwSt« und den Bruttopreis als »Brutto« aus.""",
  """SELECT course_Identifier, course_Price,
         course_Price * 0.19 AS MwSt,
         course_Price * 1.19 AS Brutto
  FROM tbCourses
  WHERE course_TaxMantadory = 'Y'""", aliases=[None, None, "MwSt", "Brutto"])
Q(C3, """Geben Sie für alle Personen aus »{city}« eine Spalte »Name« im Format »Nachname, Vorname«
      (z. B. »Schulz, Silke«) und eine Spalte »Geburtsjahr« aus.""",
  """SELECT CONCAT(person_LastName, ', ', person_FirstName) AS Name,
         YEAR(person_BirthDay) AS Geburtsjahr
  FROM tbPeople
  WHERE person_Location = '{city}'""", p={"city": "city_mid"}, aliases=["Name", "Geburtsjahr"])
Q(C3, "Ermitteln Sie für alle Kurse die Kurskennung und die Differenz zwischen Kursende und Kursbeginn in Tagen.",
  """SELECT course_Identifier, DATEDIFF(course_End, course_Begin) AS Tage
  FROM tbCourses""")
Q(C3, "Welche Personen haben am {dm[0]}.{dm[1]}. Geburtstag (egal in welchem Jahr)? Familienname, Vorname, Geburtsdatum.",
  """SELECT person_LastName, person_FirstName, person_BirthDay
  FROM tbPeople
  WHERE MONTH(person_BirthDay) = {dm[1]} AND DAY(person_BirthDay) = {dm[0]}""", p={"dm": "daymonth"})
Q(C3, """Berechnen Sie für jede Kursbelegung den offenen Betrag (Kursgebühr − Rabatt − bereits gezahlter
      Betrag). Geben Sie Kursteilnehmer-ID, Kurs-ID und offenen Betrag nur für Belegungen mit offenem
      Betrag größer 0 aus – höchster offener Betrag zuerst.""",
  """SELECT ca.courseattendee_Id, ca.courseattendee2tbCourse,
         c.course_Price - ca.courseattendee_Discount - ca.courseattendee_AmountPaid AS offen
  FROM tbCourseAttendees ca
  JOIN tbCourses c ON c.course_Id = ca.courseattendee2tbCourse
  WHERE c.course_Price - ca.courseattendee_Discount - ca.courseattendee_AmountPaid > 0
  ORDER BY offen DESC""", order=[2])
Q(C3, "Geben Sie alle Kursthemen in Großbuchstaben sowie die Anzahl der Zeichen des Themas aus.",
  """SELECT UPPER(coursesub_Subject), CHAR_LENGTH(coursesub_Subject)
  FROM tbCourseSubjects""")
Q(C3, """Geben Sie für alle Personen aus »{city}« Familienname, Vorname und eine Spalte »Initialen« aus
      (erster Buchstabe Vorname + erster Buchstabe Nachname, z. B. »SS« für Silke Schulz).""",
  """SELECT person_LastName, person_FirstName,
         CONCAT(LEFT(person_FirstName, 1), LEFT(person_LastName, 1)) AS Initialen
  FROM tbPeople
  WHERE person_Location = '{city}'""", p={"city": "city_mid"}, aliases=[None, None, "Initialen"])
Q(C3, """Geben Sie für alle Kurse die Kurskennung, die Gebühr und eine um {pct} % erhöhte Gebühr
      (auf 2 Nachkommastellen gerundet) unter dem Alias »Neue Gebühr« aus.""",
  """SELECT course_Identifier, course_Price,
         ROUND(course_Price * {fac}, 2) AS "Neue Gebühr"
  FROM tbCourses""", p={"pct": [5, 10, 15, 20, 25]}, aliases=[None, None, "Neue Gebühr"])
Q(C3, """Berechnen Sie für jeden Kurs mit Dozent die Dozentenkosten (Stundensatz × tatsächliche
      Kursdauer). Geben Sie Kurs-ID, Dozenten-ID und Kosten aus.""",
  """SELECT c.course_Id, l.lecturer_Id,
         l.lecturer_HourlyRate * c.course_DurationInHour AS Kosten
  FROM tbCourses c
  JOIN tbLecturers l ON l.lecturer_Id = c.course2tbLecturer""")
Q(C3, """Geben Sie für jedes Kursthema das Thema, die geplante Dauer und die Anzahl Schulungstage unter
      dem Alias »Tage« aus, wenn ein Schulungstag 8 Stunden hat (angefangene Tage aufrunden).""",
  """SELECT coursesub_Subject, coursesub_Duration,
         CEIL(coursesub_Duration / 8) AS Tage
  FROM tbCourseSubjects""", aliases=[None, None, "Tage"])
Q(C3, """Geben Sie für alle Kurse die Kurs-ID und die Dozenten-ID aus. Hat ein Kurs keinen Dozenten,
      soll statt NULL eine 0 erscheinen.""",
  """SELECT course_Id, COALESCE(course2tbLecturer, 0)
  FROM tbCourses""")
Q(C3, """Geben Sie für alle Kursteilnehmer die ID und die Zahlweise auf Deutsch unter dem Alias »Zahlweise«
      aus: transfer → »Überweisung«, cash → »Bar«, voucher → »Gutschein«.""",
  """SELECT courseattendee_Id,
         CASE courseattendee_PaymentMethod
              WHEN 'transfer' THEN 'Überweisung'
              WHEN 'cash'     THEN 'Bar'
              WHEN 'voucher'  THEN 'Gutschein'
         END AS Zahlweise
  FROM tbCourseAttendees""", aliases=[None, "Zahlweise"])
Q(C3, """Geben Sie für alle Kurse Kurskennung, Gebühr und eine Spalte »Kategorie« aus:
      unter 150 € → »günstig«, 150 bis 300 € → »mittel«, über 300 € → »teuer«.""",
  """SELECT course_Identifier, course_Price,
         CASE WHEN course_Price < 150 THEN 'günstig'
              WHEN course_Price <= 300 THEN 'mittel'
              ELSE 'teuer'
         END AS Kategorie
  FROM tbCourses""", aliases=[None, None, "Kategorie"])
Q(C3, """Geben Sie für alle Personen aus »{city}« Familienname und Geburtsjahr aus, sortiert nach dem
      Geburtsjahr und bei gleichem Jahr nach dem Familiennamen.""",
  """SELECT person_LastName, YEAR(person_BirthDay) AS Geburtsjahr
  FROM tbPeople
  WHERE person_Location = '{city}'
  ORDER BY Geburtsjahr, person_LastName""", p={"city": "city_mid"}, order=[1, 0])
Q(C3, """Geben Sie für alle Personen aus »{city}« Familienname, Vorname, Geburtsmonat und Geburtstag (Tag
      im Monat) in eigenen Spalten aus – aufsteigend nach Monat und Tag sortiert.""",
  """SELECT person_LastName, person_FirstName,
         MONTH(person_BirthDay) AS Monat, DAY(person_BirthDay) AS Tag
  FROM tbPeople
  WHERE person_Location = '{city}'
  ORDER BY Monat, Tag""", p={"city": "city_mid"}, order=[2, 3])
Q(C3, """Für alle Kurse mit Dozent: Neben den Dozentenkosten (Stundensatz × tatsächliche Kursdauer)
      fällt noch einmal der gleiche Betrag an sonstigen Kosten an. Geben Sie Kurs-ID, Gebühr,
      Dozentenkosten und die Anzahl Teilnehmer aus, die zur Kostendeckung nötig ist (auf ganze
      Teilnehmer aufgerundet).""",
  """SELECT c.course_Id, c.course_Price,
         l.lecturer_HourlyRate * c.course_DurationInHour AS Dozentenkosten,
         CEIL(2 * l.lecturer_HourlyRate * c.course_DurationInHour / c.course_Price) AS Teilnehmer
  FROM tbCourses c
  JOIN tbLecturers l ON l.lecturer_Id = c.course2tbLecturer""")

# ============================ C4 Aggregation ================================
Q(C4, "Ermitteln Sie die Anzahl der Datensätze in der Tabelle der Kursteilnehmer.",
  "SELECT COUNT(*)\nFROM tbCourseAttendees")
Q(C4, "Ermitteln Sie, wie viele Kursbelegungen je Zahlweise bezahlt werden. Geben Sie Zahlweise und Anzahl aus.",
  """SELECT courseattendee_PaymentMethod, COUNT(*) AS Anzahl
  FROM tbCourseAttendees
  GROUP BY courseattendee_PaymentMethod""")
Q(C4, "Ermitteln Sie je Kurs (Kurs-ID) die Anzahl der Selbstzahler. Andere Datensätze interessieren nicht.",
  """SELECT courseattendee2tbCourse, COUNT(*) AS Selbstzahler
  FROM tbCourseAttendees
  WHERE courseattendee_SelfPayer = 'Y'
  GROUP BY courseattendee2tbCourse""")
Q(C4, """Ermitteln Sie die Anzahl der Teilnehmer für die Kurse »{cp[0]}« und »{cp[1]}« – Kurs-ID und Anzahl,
      absteigend nach Anzahl sortiert.""",
  """SELECT courseattendee2tbCourse, COUNT(*) AS Anzahl
  FROM tbCourseAttendees
  WHERE courseattendee2tbCourse IN ('{cp[0]}', '{cp[1]}')
  GROUP BY courseattendee2tbCourse
  ORDER BY Anzahl DESC""", p={"cp": "course_pair"}, order=[1])
Q(C4, "Ermitteln Sie je Kurs die Summe der Fehltage. Geben Sie Kurs-ID, Kursthema und Summe der Fehltage aus.",
  """SELECT c.course_Id, cs.coursesub_Subject, SUM(ca.courseattendee_DaysOff) AS Fehltage
  FROM tbCourseAttendees ca
  JOIN tbCourses c ON c.course_Id = ca.courseattendee2tbCourse
  JOIN tbCourseSubjects cs ON cs.coursesub_Id = c.course2tbCoursesub
  GROUP BY c.course_Id, cs.coursesub_Subject""")
Q(C4, """Ermitteln Sie je Kurs (Kurs-ID) den kleinsten und den größten gewährten Rabatt. Geben Sie nur
      Kurse aus, deren größter Rabatt mindestens {d} € beträgt, absteigend nach größtem Rabatt.""",
  """SELECT courseattendee2tbCourse,
         MIN(courseattendee_Discount) AS kleinster,
         MAX(courseattendee_Discount) AS groesster
  FROM tbCourseAttendees
  GROUP BY courseattendee2tbCourse
  HAVING MAX(courseattendee_Discount) >= {d}
  ORDER BY groesster DESC""", p={"d": [10, 20, 35, 50]}, order=[2])
Q(C4, """Ermitteln Sie je Kurs die Kurs-ID und den durchschnittlichen Rabatt. Geben Sie nur Kurse aus,
      bei denen der durchschnittlich gezahlte Betrag kleiner als {a} € ist.""",
  """SELECT courseattendee2tbCourse, AVG(courseattendee_Discount) AS Rabatt_Schnitt
  FROM tbCourseAttendees
  GROUP BY courseattendee2tbCourse
  HAVING AVG(courseattendee_AmountPaid) < {a}""", p={"a": [100, 150, 250, 300]})
Q(C4, """Gruppieren Sie alle Kurse nach ihrer Gebühr. Geben Sie Gebühr und Anzahl Kurse aus – nur Gruppen
      mit mindestens zwei Kursen, aufsteigend nach Gebühr.""",
  """SELECT course_Price, COUNT(*) AS Anzahl
  FROM tbCourses
  GROUP BY course_Price
  HAVING COUNT(*) >= 2
  ORDER BY course_Price""", order=[0])
Q(C4, "Ermitteln Sie die Anzahl der Kurse, die mindestens {pr} € kosten, gruppiert nach der Gebühr (Gebühr und Anzahl).",
  """SELECT course_Price, COUNT(*) AS Anzahl
  FROM tbCourses
  WHERE course_Price >= {pr}
  GROUP BY course_Price""", p={"pr": [99, 120, 300, 350]})
Q(C4, """Ermitteln Sie über alle Kurse die Summe, das Minimum, das Maximum und den Durchschnitt der
      tatsächlichen Kursstunden.""",
  """SELECT SUM(course_DurationInHour), MIN(course_DurationInHour),
         MAX(course_DurationInHour), AVG(course_DurationInHour)
  FROM tbCourses""")
Q(C4, "Ermitteln Sie je Kurs die Kurs-ID, die Summe der gezahlten Beträge und den durchschnittlichen gezahlten Betrag.",
  """SELECT courseattendee2tbCourse,
         SUM(courseattendee_AmountPaid) AS Summe,
         AVG(courseattendee_AmountPaid) AS Schnitt
  FROM tbCourseAttendees
  GROUP BY courseattendee2tbCourse""")
Q(C4, "Wie viele Personen wohnen in »{city}«?",
  """SELECT COUNT(*)
  FROM tbPeople
  WHERE person_Location = '{city}'""", p={"city": "city_big"})
Q(C4, """Welche {n} Orte haben die meisten Personen? Geben Sie Ort und Anzahl aus, absteigend nach Anzahl,
      bei Gleichstand alphabetisch nach Ort.""",
  """SELECT person_Location, COUNT(*) AS Anzahl
  FROM tbPeople
  GROUP BY person_Location
  ORDER BY Anzahl DESC, person_Location
  LIMIT {n}""", p={"n": [3, 5, 8, 10]}, order=[1, 0])
Q(C4, """Ermitteln Sie die Anzahl der Personen je Geburtsjahr für die Jahrgänge {yr[0]} bis {yr[1]}
      (Jahr und Anzahl), aufsteigend nach Jahr.""",
  """SELECT YEAR(person_BirthDay) AS Jahr, COUNT(*) AS Anzahl
  FROM tbPeople
  WHERE YEAR(person_BirthDay) BETWEEN {yr[0]} AND {yr[1]}
  GROUP BY YEAR(person_BirthDay)
  ORDER BY Jahr""", p={"yr": "yrange"}, order=[0])
Q(C4, "Ermitteln Sie je Dozenten-ID die Anzahl der Kurse, die er leitet (Kurse ohne Dozent nicht berücksichtigen).",
  """SELECT course2tbLecturer, COUNT(*) AS Kurse
  FROM tbCourses
  WHERE course2tbLecturer IS NOT NULL
  GROUP BY course2tbLecturer""")
Q(C4, """Ermitteln Sie je Zahlweise die Summe der gezahlten Beträge. Geben Sie nur Zahlweisen aus,
      deren Summe größer als {s} € ist.""",
  """SELECT courseattendee_PaymentMethod, SUM(courseattendee_AmountPaid) AS Summe
  FROM tbCourseAttendees
  GROUP BY courseattendee_PaymentMethod
  HAVING SUM(courseattendee_AmountPaid) > {s}""", p={"s": [300, 600, 1000, 1500]})
Q(C4, "Wie viele verschiedene Orte gibt es in der Personentabelle?",
  "SELECT COUNT(DISTINCT person_Location)\nFROM tbPeople")
Q(C4, "Wie hoch ist der durchschnittliche Stundensatz aller Dozenten?",
  "SELECT AVG(lecturer_HourlyRate)\nFROM tbLecturers")
Q(C4, "Ermitteln Sie für jedes Kursthema, zu dem es Kurse gibt, das Thema und die Anzahl der Kurse.",
  """SELECT cs.coursesub_Subject, COUNT(*) AS Kurse
  FROM tbCourseSubjects cs
  JOIN tbCourses c ON c.course2tbCoursesub = cs.coursesub_Id
  GROUP BY cs.coursesub_Id, cs.coursesub_Subject""")
Q(C4, """Ermitteln Sie die Anzahl der Personen je PLZ-Bereich (erste Ziffer der PLZ). Geben Sie die Ziffer
      und die Anzahl aus, aufsteigend nach Ziffer.""",
  """SELECT LEFT(person_Postcode, 1) AS Bereich, COUNT(*) AS Anzahl
  FROM tbPeople
  GROUP BY LEFT(person_Postcode, 1)
  ORDER BY Bereich""", order=[0])
Q(C4, "Wie viele Personen haben einen Familiennamen, der mit »{ch}« beginnt?",
  """SELECT COUNT(*)
  FROM tbPeople
  WHERE person_LastName LIKE '{ch}%'""", p={"ch": "last_letter"})

# ============================ C5 JOIN 2 Tabellen ============================
Q(C5, """Ermitteln Sie für alle Kurse die Kurskennung, das Kursthema sowie die tatsächliche und die
      geplante Kursdauer. Sortieren Sie alphabetisch nach der Kurskennung.""",
  """SELECT c.course_Identifier, cs.coursesub_Subject,
         c.course_DurationInHour, cs.coursesub_Duration
  FROM tbCourses c
  JOIN tbCourseSubjects cs ON c.course2tbCoursesub = cs.coursesub_Id
  ORDER BY c.course_Identifier""", order=[0])
Q(C5, "Erstellen Sie eine alphabetische Liste aller Dozenten mit Familienname, Vorname, PLZ, Ort und Stundensatz.",
  """SELECT p.person_LastName, p.person_FirstName, p.person_Postcode,
         p.person_Location, l.lecturer_HourlyRate
  FROM tbLecturers l
  JOIN tbPeople p ON l.lecturer2tbPeople = p.person_Id
  ORDER BY p.person_LastName, p.person_FirstName""", order=[0, 1])
Q(C5, """Erstellen Sie eine Liste mit Dozenten-ID, Stundensatz, Kurskennung, Kursbeginn und Kursende der
      Kurse, die die Dozenten leiten. Sortierung aufsteigend nach Kursbeginn.""",
  """SELECT l.lecturer_Id, l.lecturer_HourlyRate, c.course_Identifier,
         c.course_Begin, c.course_End
  FROM tbLecturers l
  JOIN tbCourses c ON l.lecturer_Id = c.course2tbLecturer
  ORDER BY c.course_Begin""", order=[3])
Q(C5, "Ermitteln Sie Familienname, Vorname und Zahlweise aller Teilnehmer des Kurses »{c}«.",
  """SELECT p.person_LastName, p.person_FirstName, ca.courseattendee_PaymentMethod
  FROM tbCourseAttendees ca
  JOIN tbPeople p ON p.person_Id = ca.courseattendee2tbPeople
  WHERE ca.courseattendee2tbCourse = '{c}'""", p={"c": "course_att"})
Q(C5, """Ermitteln Sie Familienname, Vorname, Ort und gezahlten Betrag aller Kursbelegungen, bei denen
      noch keine {amt} € angezahlt wurden.""",
  """SELECT p.person_LastName, p.person_FirstName, p.person_Location, ca.courseattendee_AmountPaid
  FROM tbCourseAttendees ca
  JOIN tbPeople p ON p.person_Id = ca.courseattendee2tbPeople
  WHERE ca.courseattendee_AmountPaid < {amt}""", p={"amt": [50, 100, 150, 250]})
Q(C5, """Ermitteln Sie die Kursteilnehmer-ID, den gezahlten Betrag und die Kursgebühr aller Belegungen, bei
      denen der gezahlte Betrag (unabhängig vom Rabatt) kleiner als die Kursgebühr ist.""",
  """SELECT ca.courseattendee_Id, ca.courseattendee_AmountPaid, c.course_Price
  FROM tbCourseAttendees ca
  JOIN tbCourses c ON c.course_Id = ca.courseattendee2tbCourse
  WHERE ca.courseattendee_AmountPaid < c.course_Price""")
Q(C5, "Ermitteln Sie Kurskennung, Kursthema und Gebühr aller Kurse, deren Thema »{w}« enthält.",
  """SELECT c.course_Identifier, cs.coursesub_Subject, c.course_Price
  FROM tbCourses c
  JOIN tbCourseSubjects cs ON cs.coursesub_Id = c.course2tbCoursesub
  WHERE cs.coursesub_Subject LIKE '%{w}%'""", p={"w": ["Programmierung", "Datenbank", "Windows", "Angular", "PHP"]})
Q(C5, """Ermitteln Sie zu allen Kursthemen, zu denen Kurse existieren, das Thema, die Kurs-ID und den
      Kursbeginn – sortiert nach Kursbeginn.""",
  """SELECT cs.coursesub_Subject, c.course_Id, c.course_Begin
  FROM tbCourseSubjects cs
  JOIN tbCourses c ON c.course2tbCoursesub = cs.coursesub_Id
  ORDER BY c.course_Begin""", order=[2])
Q(C5, "Ermitteln Sie Familienname und Kurs-ID aller Kursbelegungen von Personen, die in »{city}« wohnen.",
  """SELECT p.person_LastName, ca.courseattendee2tbCourse
  FROM tbCourseAttendees ca
  JOIN tbPeople p ON p.person_Id = ca.courseattendee2tbPeople
  WHERE p.person_Location = '{city}'""", p={"city": "att_city"})
Q(C5, "Ermitteln Sie Familienname, Vorname, Firma und Stundensatz aller Dozenten mit einem Stundensatz von mindestens {r} €.",
  """SELECT p.person_LastName, p.person_FirstName, l.lecturer_Company, l.lecturer_HourlyRate
  FROM tbLecturers l
  JOIN tbPeople p ON p.person_Id = l.lecturer2tbPeople
  WHERE l.lecturer_HourlyRate >= {r}""", p={"r": [14, 15, 16]})
Q(C5, "Ermitteln Sie Familienname, Geburtsdatum und Kurs-ID aller Kursbelegungen von Personen, die vor dem 01.01.{y} geboren sind.",
  """SELECT p.person_LastName, p.person_BirthDay, ca.courseattendee2tbCourse
  FROM tbCourseAttendees ca
  JOIN tbPeople p ON p.person_Id = ca.courseattendee2tbPeople
  WHERE p.person_BirthDay < '{y}-01-01'""", p={"y": [1970, 1975, 1980, 1985, 1990]})
Q(C5, "Ermitteln Sie für alle Kurse mit Dozent die Kurskennung, die Kursgebühr und den Stundensatz des Dozenten.",
  """SELECT c.course_Identifier, c.course_Price, l.lecturer_HourlyRate
  FROM tbCourses c
  JOIN tbLecturers l ON l.lecturer_Id = c.course2tbLecturer""")
Q(C5, "Ermitteln Sie Kursteilnehmer-ID, Kurs-ID und Kursgebühr aller Belegungen von Kursen, die mehr als {pr} € kosten.",
  """SELECT ca.courseattendee_Id, c.course_Id, c.course_Price
  FROM tbCourseAttendees ca
  JOIN tbCourses c ON c.course_Id = ca.courseattendee2tbCourse
  WHERE c.course_Price > {pr}""", p={"pr": [100, 150, 300]})
Q(C5, """Ermitteln Sie Familienname und Vorname aller Kursbelegungen mit der Zahlweise »{pay}«,
      sortiert nach Familienname und Vorname.""",
  """SELECT p.person_LastName, p.person_FirstName
  FROM tbCourseAttendees ca
  JOIN tbPeople p ON p.person_Id = ca.courseattendee2tbPeople
  WHERE ca.courseattendee_PaymentMethod = '{pay}'
  ORDER BY p.person_LastName, p.person_FirstName""", p={"pay": "pay"}, order=[0, 1])
Q(C5, "Ermitteln Sie Kurskennung, Kursthema und Kursbeginn aller Kurse, die im Jahr {y} beginnen.",
  """SELECT c.course_Identifier, cs.coursesub_Subject, c.course_Begin
  FROM tbCourses c
  JOIN tbCourseSubjects cs ON cs.coursesub_Id = c.course2tbCoursesub
  WHERE YEAR(c.course_Begin) = {y}""", p={"y": [2023, 2024, 2025]})
Q(C5, "Ermitteln Sie Familienname, Ort und Fehltage aller Kursbelegungen mit mindestens einem Fehltag.",
  """SELECT p.person_LastName, p.person_Location, ca.courseattendee_DaysOff
  FROM tbCourseAttendees ca
  JOIN tbPeople p ON p.person_Id = ca.courseattendee2tbPeople
  WHERE ca.courseattendee_DaysOff > 0""")

# ============================ C6 JOIN 3+ Tabellen ===========================
Q(C6, """Erstellen Sie eine eindeutige, alphabetisch sortierte Liste (Familienname, Vorname) aller
      Kursteilnehmer, die einen Kurs besuchen, in dessen Themenbeschreibung »C++« vorkommt.""",
  """SELECT DISTINCT p.person_LastName, p.person_FirstName
  FROM tbPeople p
  JOIN tbCourseAttendees ca ON p.person_Id = ca.courseattendee2tbPeople
  JOIN tbCourses c ON c.course_Id = ca.courseattendee2tbCourse
  JOIN tbCourseSubjects cs ON cs.coursesub_Id = c.course2tbCoursesub
  WHERE cs.coursesub_Description LIKE '%C++%'
  ORDER BY p.person_LastName, p.person_FirstName""", order=[0, 1])
Q(C6, "Ermitteln Sie für alle Lehrkräfte Familienname, Vorname, Stundensatz und die Gebühr der Kurse, die sie betreuen.",
  """SELECT p.person_LastName, p.person_FirstName, l.lecturer_HourlyRate, c.course_Price
  FROM tbPeople p
  JOIN tbLecturers l ON l.lecturer2tbPeople = p.person_Id
  JOIN tbCourses c ON c.course2tbLecturer = l.lecturer_Id""")
Q(C6, """Ermitteln Sie zu jedem Kurs mit Dozent das Kursthema, die Kurskennung sowie Familienname und
      Vorname der Lehrkraft. Sortieren Sie alphabetisch nach dem Familiennamen der Lehrkraft.""",
  """SELECT cs.coursesub_Subject, c.course_Identifier, p.person_LastName, p.person_FirstName
  FROM tbCourses c
  JOIN tbCourseSubjects cs ON cs.coursesub_Id = c.course2tbCoursesub
  JOIN tbLecturers l ON l.lecturer_Id = c.course2tbLecturer
  JOIN tbPeople p ON p.person_Id = l.lecturer2tbPeople
  ORDER BY p.person_LastName""", order=[2])
Q(C6, """Für die Lehrkraft {lec[1]} {lec[2]} ist eine Liste mit Kurskennung, Stundensatz, Kursteilnehmer-ID
      und gezahltem Betrag aller Kursbelegungen ihrer Kurse zu erstellen – kleinste Beträge zuerst.""",
  """SELECT c.course_Identifier, l.lecturer_HourlyRate,
         ca.courseattendee_Id, ca.courseattendee_AmountPaid
  FROM tbPeople p
  JOIN tbLecturers l ON l.lecturer2tbPeople = p.person_Id
  JOIN tbCourses c ON c.course2tbLecturer = l.lecturer_Id
  JOIN tbCourseAttendees ca ON ca.courseattendee2tbCourse = c.course_Id
  WHERE p.person_FirstName = '{lec[1]}' AND p.person_LastName = '{lec[2]}'
  ORDER BY ca.courseattendee_AmountPaid""", p={"lec": "lec_with_att"}, order=[3])
Q(C6, "Ermitteln Sie Familienname, Vorname und Kursthema aller Teilnehmer des Kurses »{c}«.",
  """SELECT p.person_LastName, p.person_FirstName, cs.coursesub_Subject
  FROM tbCourseAttendees ca
  JOIN tbPeople p ON p.person_Id = ca.courseattendee2tbPeople
  JOIN tbCourses c ON c.course_Id = ca.courseattendee2tbCourse
  JOIN tbCourseSubjects cs ON cs.coursesub_Id = c.course2tbCoursesub
  WHERE ca.courseattendee2tbCourse = '{c}'""", p={"c": "course_att"})
Q(C6, """Geben Sie für alle Belegungen des Kurses »{c}« den Familiennamen des Teilnehmers und den
      Familiennamen des Dozenten aus. (Tipp: Die Personentabelle wird zweimal benötigt.)""",
  """SELECT tp.person_LastName AS Teilnehmer, dp.person_LastName AS Dozent
  FROM tbCourseAttendees ca
  JOIN tbPeople tp ON tp.person_Id = ca.courseattendee2tbPeople
  JOIN tbCourses c ON c.course_Id = ca.courseattendee2tbCourse
  JOIN tbLecturers l ON l.lecturer_Id = c.course2tbLecturer
  JOIN tbPeople dp ON dp.person_Id = l.lecturer2tbPeople
  WHERE ca.courseattendee2tbCourse = '{c}'""", p={"c": "course_att"})
Q(C6, "Ermitteln Sie je Dozent (Familienname) die Summe der von den Teilnehmern seiner Kurse gezahlten Beträge.",
  """SELECT p.person_LastName, SUM(ca.courseattendee_AmountPaid) AS Summe
  FROM tbLecturers l
  JOIN tbPeople p ON p.person_Id = l.lecturer2tbPeople
  JOIN tbCourses c ON c.course2tbLecturer = l.lecturer_Id
  JOIN tbCourseAttendees ca ON ca.courseattendee2tbCourse = c.course_Id
  GROUP BY l.lecturer_Id, p.person_LastName""")
Q(C6, "Geben Sie für alle Kursbelegungen die Kursteilnehmer-ID, das Kursthema und den Familiennamen des Dozenten aus.",
  """SELECT ca.courseattendee_Id, cs.coursesub_Subject, p.person_LastName
  FROM tbCourseAttendees ca
  JOIN tbCourses c ON c.course_Id = ca.courseattendee2tbCourse
  JOIN tbCourseSubjects cs ON cs.coursesub_Id = c.course2tbCoursesub
  JOIN tbLecturers l ON l.lecturer_Id = c.course2tbLecturer
  JOIN tbPeople p ON p.person_Id = l.lecturer2tbPeople""")
Q(C6, """Ermitteln Sie je Kursthema die Anzahl der Kursbelegungen (Thema und Anzahl), absteigend nach
      Anzahl, bei Gleichstand alphabetisch nach Thema. Nur Themen mit Belegungen.""",
  """SELECT cs.coursesub_Subject, COUNT(*) AS Anzahl
  FROM tbCourseAttendees ca
  JOIN tbCourses c ON c.course_Id = ca.courseattendee2tbCourse
  JOIN tbCourseSubjects cs ON cs.coursesub_Id = c.course2tbCoursesub
  GROUP BY cs.coursesub_Id, cs.coursesub_Subject
  ORDER BY Anzahl DESC, cs.coursesub_Subject""", order=[1, 0])
Q(C6, "Ermitteln Sie alle Personen (Familienname, Vorname – jede nur einmal), die zugleich Kursteilnehmer und Dozent sind.",
  """SELECT DISTINCT p.person_LastName, p.person_FirstName
  FROM tbPeople p
  JOIN tbCourseAttendees ca ON ca.courseattendee2tbPeople = p.person_Id
  JOIN tbLecturers l ON l.lecturer2tbPeople = p.person_Id""")
Q(C6, """Ermitteln Sie Familienname und Vorname der Teilnehmer sowie Kurskennung und Kursbeginn für alle
      Belegungen von Kursen mit einer Gebühr von mindestens {pr} €.""",
  """SELECT p.person_LastName, p.person_FirstName, c.course_Identifier, c.course_Begin
  FROM tbCourseAttendees ca
  JOIN tbPeople p ON p.person_Id = ca.courseattendee2tbPeople
  JOIN tbCourses c ON c.course_Id = ca.courseattendee2tbCourse
  WHERE c.course_Price >= {pr}""", p={"pr": [280, 350, 400]})
Q(C6, """Geben Sie für alle Belegungen des Kurses »{c}« die Kursteilnehmer-ID, den Wohnort des Teilnehmers
      und den Wohnort des Dozenten aus.""",
  """SELECT ca.courseattendee_Id, tp.person_Location AS Ort_Teilnehmer,
         dp.person_Location AS Ort_Dozent
  FROM tbCourseAttendees ca
  JOIN tbPeople tp ON tp.person_Id = ca.courseattendee2tbPeople
  JOIN tbCourses c ON c.course_Id = ca.courseattendee2tbCourse
  JOIN tbLecturers l ON l.lecturer_Id = c.course2tbLecturer
  JOIN tbPeople dp ON dp.person_Id = l.lecturer2tbPeople
  WHERE c.course_Id = '{c}'""", p={"c": "course_att"})
Q(C6, """Ermitteln Sie Kurskennung, Kursthema, Familienname des Dozenten und Anzahl der Teilnehmer für
      alle Kurse, die Teilnehmer haben.""",
  """SELECT c.course_Identifier, cs.coursesub_Subject, p.person_LastName, COUNT(*) AS Teilnehmer
  FROM tbCourses c
  JOIN tbCourseSubjects cs ON cs.coursesub_Id = c.course2tbCoursesub
  JOIN tbLecturers l ON l.lecturer_Id = c.course2tbLecturer
  JOIN tbPeople p ON p.person_Id = l.lecturer2tbPeople
  JOIN tbCourseAttendees ca ON ca.courseattendee2tbCourse = c.course_Id
  GROUP BY c.course_Id, c.course_Identifier, cs.coursesub_Subject, p.person_LastName""")

# ============================ C7 OUTER / SELF / CROSS =======================
Q(C7, """Ermitteln Sie alle Kursthemen mit den dazugehörigen Kursen – auch Themen, zu denen es zurzeit
      keinen Kurs gibt. Geben Sie Thema, Kurs-ID, Kursbeginn und Kursende aus.""",
  """SELECT cs.coursesub_Subject, c.course_Id, c.course_Begin, c.course_End
  FROM tbCourseSubjects cs
  LEFT JOIN tbCourses c ON c.course2tbCoursesub = cs.coursesub_Id""")
Q(C7, "Zu welchen Kursthemen gibt es keinen Kurs? Geben Sie nur das Thema aus.",
  """SELECT cs.coursesub_Subject
  FROM tbCourseSubjects cs
  LEFT JOIN tbCourses c ON c.course2tbCoursesub = cs.coursesub_Id
  WHERE c.course_Id IS NULL""")
Q(C7, """Geben Sie für alle Kursthemen mit Voraussetzung das Thema und den NAMEN (nicht die ID) des
      vorausgesetzten Themas aus. (Selbstbezug!)""",
  """SELECT t.coursesub_Subject AS Thema, v.coursesub_Subject AS Voraussetzung
  FROM tbCourseSubjects t
  JOIN tbCourseSubjects v ON v.coursesub_Id = t.coursesub_Requirement""")
Q(C7, """Geben Sie für ALLE Kursthemen das Thema und – falls vorhanden – den Namen des vorausgesetzten
      Themas aus (sonst NULL).""",
  """SELECT t.coursesub_Subject AS Thema, v.coursesub_Subject AS Voraussetzung
  FROM tbCourseSubjects t
  LEFT JOIN tbCourseSubjects v ON v.coursesub_Id = t.coursesub_Requirement""")
Q(C7, "Geben Sie für ALLE Kurse die Kurs-ID und den Familiennamen des Dozenten aus – auch Kurse ohne Dozent.",
  """SELECT c.course_Id, p.person_LastName
  FROM tbCourses c
  LEFT JOIN tbLecturers l ON l.lecturer_Id = c.course2tbLecturer
  LEFT JOIN tbPeople p ON p.person_Id = l.lecturer2tbPeople""")
Q(C7, """Ermitteln Sie alle möglichen Kombinationen von Dozenten (Dozenten-ID und Stundensatz) und
      Kursthemen (Thema), wenn theoretisch jeder Dozent jedes Thema halten kann.""",
  """SELECT l.lecturer_Id, l.lecturer_HourlyRate, cs.coursesub_Subject
  FROM tbLecturers l
  CROSS JOIN tbCourseSubjects cs""")
Q(C7, """Ermitteln Sie alle Kombinationen von Dozenten und Kursthemen mit Familienname und Vorname des
      Dozenten sowie dem Thema.""",
  """SELECT p.person_LastName, p.person_FirstName, cs.coursesub_Subject
  FROM tbLecturers l
  JOIN tbPeople p ON p.person_Id = l.lecturer2tbPeople
  CROSS JOIN tbCourseSubjects cs""")
Q(C7, """Ermitteln Sie für die Personen mit person_Id bis einschließlich {n} die ID, den Familiennamen und –
      falls die Person Kursteilnehmer ist – die belegte Kurs-ID. Personen ohne Kurs erscheinen mit NULL.
      Sortierung nach person_Id.""",
  """SELECT p.person_Id, p.person_LastName, ca.courseattendee2tbCourse
  FROM tbPeople p
  LEFT JOIN tbCourseAttendees ca ON ca.courseattendee2tbPeople = p.person_Id
  WHERE p.person_Id <= {n}
  ORDER BY p.person_Id""", p={"n": [10, 15, 25, 35]}, order=[0])
Q(C7, "Welche Dozenten leiten keinen Kurs? Geben Sie Dozenten-ID und Familienname aus.",
  """SELECT l.lecturer_Id, p.person_LastName
  FROM tbLecturers l
  JOIN tbPeople p ON p.person_Id = l.lecturer2tbPeople
  LEFT JOIN tbCourses c ON c.course2tbLecturer = l.lecturer_Id
  WHERE c.course_Id IS NULL""")
Q(C7, "Welche Personen haben mehr als eine Kursbelegung? Geben Sie person_Id, Familienname und Anzahl der Belegungen aus.",
  """SELECT p.person_Id, p.person_LastName, COUNT(*) AS Belegungen
  FROM tbPeople p
  JOIN tbCourseAttendees ca ON ca.courseattendee2tbPeople = p.person_Id
  GROUP BY p.person_Id, p.person_LastName
  HAVING COUNT(*) > 1""")
Q(C7, """Welche Kurse haben dasselbe Kursthema? Geben Sie jedes Paar nur einmal aus: Kurs-ID 1, Kurs-ID 2
      (Kurs-ID 1 < Kurs-ID 2) und den Namen des gemeinsamen Themas.""",
  """SELECT c1.course_Id, c2.course_Id, cs.coursesub_Subject
  FROM tbCourses c1
  JOIN tbCourses c2 ON c1.course2tbCoursesub = c2.course2tbCoursesub
                   AND c1.course_Id < c2.course_Id
  JOIN tbCourseSubjects cs ON cs.coursesub_Id = c1.course2tbCoursesub""")
Q(C7, """Welche anderen Personen wohnen im selben Ort wie die Person mit der person_Id {pid}? Geben Sie
      Familienname und Vorname aus (ohne die Person selbst).""",
  """SELECT b.person_LastName, b.person_FirstName
  FROM tbPeople a
  JOIN tbPeople b ON b.person_Location = a.person_Location
  WHERE a.person_Id = {pid} AND b.person_Id <> a.person_Id""", p={"pid": "pid_same_city"})
Q(C7, """Geben Sie für die Personen mit person_Id bis einschließlich {n} die ID, den Familiennamen, die
      belegte Kurs-ID (falls Teilnehmer) und die Dozenten-ID (falls Dozent) aus.""",
  """SELECT p.person_Id, p.person_LastName, ca.courseattendee2tbCourse, l.lecturer_Id
  FROM tbPeople p
  LEFT JOIN tbCourseAttendees ca ON ca.courseattendee2tbPeople = p.person_Id
  LEFT JOIN tbLecturers l ON l.lecturer2tbPeople = p.person_Id
  WHERE p.person_Id <= {n}""", p={"n": [10, 20, 30]})
Q(C7, """Welche Personen mit person_Id bis einschließlich {n} sind weder Kursteilnehmer noch Dozent?
      Lösen Sie die Aufgabe mit OUTER JOINs. Geben Sie ID und Familienname aus.""",
  """SELECT p.person_Id, p.person_LastName
  FROM tbPeople p
  LEFT JOIN tbCourseAttendees ca ON ca.courseattendee2tbPeople = p.person_Id
  LEFT JOIN tbLecturers l ON l.lecturer2tbPeople = p.person_Id
  WHERE p.person_Id <= {n} AND ca.courseattendee_Id IS NULL AND l.lecturer_Id IS NULL""",
  p={"n": [15, 25, 40]})

# ============================ C8 Unterabfragen ==============================
Q(C8, """Erstellen Sie eine Liste aller Dozenten (ID und Stundensatz), deren Stundensatz mindestens so hoch
      ist wie der durchschnittliche Stundensatz aller Dozenten.""",
  """SELECT lecturer_Id, lecturer_HourlyRate
  FROM tbLecturers
  WHERE lecturer_HourlyRate >= (SELECT AVG(lecturer_HourlyRate) FROM tbLecturers)""")
Q(C8, "Geben Sie die jüngste Person mit Familienname und Vorname aus.",
  """SELECT person_LastName, person_FirstName
  FROM tbPeople
  WHERE person_BirthDay = (SELECT MAX(person_BirthDay) FROM tbPeople)""")
Q(C8, "Wer ist die älteste Person aus »{city}«? Familienname, Vorname, Geburtsdatum.",
  """SELECT person_LastName, person_FirstName, person_BirthDay
  FROM tbPeople
  WHERE person_Location = '{city}'
    AND person_BirthDay = (SELECT MIN(person_BirthDay) FROM tbPeople
                           WHERE person_Location = '{city}')""", p={"city": "city_big"})
Q(C8, """Ermitteln Sie Kurs-ID und durchschnittlichen Rabatt aller Kurse, deren durchschnittlicher Rabatt
      mindestens so hoch ist wie der durchschnittliche Rabatt aller Kursteilnehmer.""",
  """SELECT courseattendee2tbCourse, AVG(courseattendee_Discount) AS Rabatt
  FROM tbCourseAttendees
  GROUP BY courseattendee2tbCourse
  HAVING AVG(courseattendee_Discount) >= (SELECT AVG(courseattendee_Discount) FROM tbCourseAttendees)""")
Q(C8, """Listen Sie die Kursteilnehmer auf, deren gezahlter Betrag dem maximalen Zahlbetrag entspricht
      (Kursteilnehmer-ID, Kurs-ID, Betrag).""",
  """SELECT courseattendee_Id, courseattendee2tbCourse, courseattendee_AmountPaid
  FROM tbCourseAttendees
  WHERE courseattendee_AmountPaid = (SELECT MAX(courseattendee_AmountPaid) FROM tbCourseAttendees)""")
Q(C8, """Listen Sie die Kursteilnehmer des Kurses »{c}« auf, deren gezahlter Betrag dem höchsten Zahlbetrag
      innerhalb dieses Kurses entspricht (Kursteilnehmer-ID, Kurs-ID, Betrag).""",
  """SELECT courseattendee_Id, courseattendee2tbCourse, courseattendee_AmountPaid
  FROM tbCourseAttendees
  WHERE courseattendee2tbCourse = '{c}'
    AND courseattendee_AmountPaid = (SELECT MAX(courseattendee_AmountPaid)
                                     FROM tbCourseAttendees
                                     WHERE courseattendee2tbCourse = '{c}')""", p={"c": "course_att"})
Q(C8, """Ermitteln Sie die Kurs-ID und den durchschnittlich gezahlten Betrag des Kurses, bei dem dieser
      Durchschnitt am größten ist.""",
  """SELECT courseattendee2tbCourse, AVG(courseattendee_AmountPaid) AS Schnitt
  FROM tbCourseAttendees
  GROUP BY courseattendee2tbCourse
  HAVING AVG(courseattendee_AmountPaid) = (
      SELECT MAX(s) FROM (SELECT AVG(courseattendee_AmountPaid) AS s
                          FROM tbCourseAttendees
                          GROUP BY courseattendee2tbCourse) AS t)""")
Q(C8, """Ermitteln Sie Kursteilnehmer-ID, gezahlten Betrag, Rabatt, Kurskennung und Kursgebühr für die
      Belegung(en) mit dem geringsten noch offenen Betrag (Gebühr − Rabatt − gezahlter Betrag).""",
  """SELECT ca.courseattendee_Id, ca.courseattendee_AmountPaid, ca.courseattendee_Discount,
         c.course_Identifier, c.course_Price
  FROM tbCourseAttendees ca
  JOIN tbCourses c ON c.course_Id = ca.courseattendee2tbCourse
  WHERE c.course_Price - ca.courseattendee_Discount - ca.courseattendee_AmountPaid = (
      SELECT MIN(c2.course_Price - a2.courseattendee_Discount - a2.courseattendee_AmountPaid)
      FROM tbCourseAttendees a2
      JOIN tbCourses c2 ON c2.course_Id = a2.courseattendee2tbCourse)""")
Q(C8, "Ermitteln Sie Kurs-ID, Gebühr und Dozenten-ID aller Kurse, deren Gebühr über der durchschnittlichen Kursgebühr liegt.",
  """SELECT course_Id, course_Price, course2tbLecturer
  FROM tbCourses
  WHERE course_Price > (SELECT AVG(course_Price) FROM tbCourses)""")
Q(C8, """Ermitteln Sie person_Id, Familienname und Vorname aller Personen, die mindestens einen Kurs belegen –
      jede Person nur einmal (Lösung z. B. mit IN und Unterabfrage).""",
  """SELECT person_Id, person_LastName, person_FirstName
  FROM tbPeople
  WHERE person_Id IN (SELECT courseattendee2tbPeople FROM tbCourseAttendees)""")
Q(C8, """Ermitteln Sie person_Id und Familienname aller Personen mit person_Id bis einschließlich {n},
      die weder Kursteilnehmer noch Dozent sind (Lösung mit NOT IN).""",
  """SELECT person_Id, person_LastName
  FROM tbPeople
  WHERE person_Id <= {n}
    AND person_Id NOT IN (SELECT courseattendee2tbPeople FROM tbCourseAttendees)
    AND person_Id NOT IN (SELECT lecturer2tbPeople FROM tbLecturers)""", p={"n": [12, 20, 30, 40]})
Q(C8, """Ermitteln Sie die Kurs-IDs aller Kurse, die einen Dozenten haben, aber NICHT von
      {lec[1]} {lec[2]} betreut werden.""",
  """SELECT course_Id
  FROM tbCourses
  WHERE course2tbLecturer IS NOT NULL
    AND course2tbLecturer NOT IN (
        SELECT l.lecturer_Id
        FROM tbLecturers l
        JOIN tbPeople p ON p.person_Id = l.lecturer2tbPeople
        WHERE p.person_FirstName = '{lec[1]}' AND p.person_LastName = '{lec[2]}')""",
  p={"lec": "lec_with_course"})
Q(C8, "Welche Kursthemen werden von mindestens einem anderen Thema vorausgesetzt? Geben Sie das Thema aus.",
  """SELECT coursesub_Subject
  FROM tbCourseSubjects
  WHERE coursesub_Id IN (SELECT coursesub_Requirement FROM tbCourseSubjects)""")
Q(C8, """Ermitteln Sie Kursteilnehmer-ID, Kurs-ID und gezahlten Betrag aller Belegungen, bei denen mehr
      gezahlt wurde als der Durchschnitt des jeweiligen Kurses (korrelierte Unterabfrage).""",
  """SELECT a.courseattendee_Id, a.courseattendee2tbCourse, a.courseattendee_AmountPaid
  FROM tbCourseAttendees a
  WHERE a.courseattendee_AmountPaid > (
      SELECT AVG(b.courseattendee_AmountPaid)
      FROM tbCourseAttendees b
      WHERE b.courseattendee2tbCourse = a.courseattendee2tbCourse)""")
Q(C8, """Ermitteln Sie für jedes Kursthema den/die teuersten Kurs(e): Kurs-ID, Kursthemen-ID und Gebühr
      (korrelierte Unterabfrage).""",
  """SELECT c.course_Id, c.course2tbCoursesub, c.course_Price
  FROM tbCourses c
  WHERE c.course_Price = (SELECT MAX(c2.course_Price)
                          FROM tbCourses c2
                          WHERE c2.course2tbCoursesub = c.course2tbCoursesub)""")
Q(C8, "Wie viele Kursbelegungen haben einen höheren gezahlten Betrag als der Durchschnitt aller Belegungen?",
  """SELECT COUNT(*)
  FROM tbCourseAttendees
  WHERE courseattendee_AmountPaid > (SELECT AVG(courseattendee_AmountPaid) FROM tbCourseAttendees)""")
Q(C8, """Ermitteln Sie person_Id, Familienname und Vorname aller Personen, die im selben Jahr geboren sind
      wie die Person mit der person_Id {pid} (die Person selbst eingeschlossen).""",
  """SELECT person_Id, person_LastName, person_FirstName
  FROM tbPeople
  WHERE YEAR(person_BirthDay) = (SELECT YEAR(person_BirthDay) FROM tbPeople WHERE person_Id = {pid})""",
  p={"pid": "pid_any"})
Q(C8, """Ermitteln Sie Familienname und Vorname aller Dozenten, die mindestens einen Kurs leiten, dessen
      Gebühr über der durchschnittlichen Kursgebühr liegt (jeder Dozent nur einmal).""",
  """SELECT p.person_LastName, p.person_FirstName
  FROM tbLecturers l
  JOIN tbPeople p ON p.person_Id = l.lecturer2tbPeople
  WHERE l.lecturer_Id IN (SELECT course2tbLecturer FROM tbCourses
                          WHERE course_Price > (SELECT AVG(course_Price) FROM tbCourses))""")


# ----------------------------------------------------------------------------
# Parameter
# ----------------------------------------------------------------------------

def build_pools(db):
    con = db.con

    def col(sql):
        return [r[0] for r in con.execute(sql) if r[0] is not None and "'" not in str(r[0])]

    pools = {
        "city_mid": col("SELECT person_Location FROM tbPeople GROUP BY person_Location HAVING COUNT(*) BETWEEN 5 AND 25"),
        "city_big": col("SELECT person_Location FROM tbPeople GROUP BY person_Location HAVING COUNT(*) >= 12"),
        "loc_prefix": col("""SELECT substr(person_Location,1,2) FROM tbPeople
                             GROUP BY substr(person_Location,1,2)
                             HAVING COUNT(DISTINCT person_Location) BETWEEN 3 AND 20"""),
        "loc_letter": col("""SELECT substr(person_Location,1,1) FROM tbPeople
                             GROUP BY substr(person_Location,1,1) HAVING COUNT(*) BETWEEN 40 AND 400"""),
        "last_letter": col("""SELECT substr(person_LastName,1,1) FROM tbPeople
                              GROUP BY substr(person_LastName,1,1) HAVING COUNT(*) BETWEEN 100 AND 500"""),
        "plz2": col("""SELECT substr(person_Postcode,1,2) FROM tbPeople
                       GROUP BY substr(person_Postcode,1,2) HAVING COUNT(*) BETWEEN 8 AND 60"""),
        "first_name": col("SELECT person_FirstName FROM tbPeople GROUP BY person_FirstName HAVING COUNT(*) BETWEEN 10 AND 60"),
        "year": list(range(1958, 2007)),
        "course_att": col("SELECT DISTINCT courseattendee2tbCourse FROM tbCourseAttendees ORDER BY 1"),
        "att_city": col("""SELECT DISTINCT p.person_Location FROM tbPeople p
                           JOIN tbCourseAttendees ca ON ca.courseattendee2tbPeople = p.person_Id"""),
        "pay": ["transfer", "cash", "voucher"],
        "pid_same_city": col("""SELECT p.person_Id FROM tbPeople p
                                WHERE p.person_Location IN (SELECT person_Location FROM tbPeople
                                      GROUP BY person_Location HAVING COUNT(*) BETWEEN 3 AND 10)"""),
        "pid_any": list(range(1, 5008)),
        "lec_with_att": [tuple(r) for r in con.execute(
            """SELECT DISTINCT l.lecturer_Id, p.person_FirstName, p.person_LastName
               FROM tbLecturers l JOIN tbPeople p ON p.person_Id = l.lecturer2tbPeople
               JOIN tbCourses c ON c.course2tbLecturer = l.lecturer_Id
               JOIN tbCourseAttendees ca ON ca.courseattendee2tbCourse = c.course_Id""")],
        "lec_with_course": [tuple(r) for r in con.execute(
            """SELECT DISTINCT l.lecturer_Id, p.person_FirstName, p.person_LastName
               FROM tbLecturers l JOIN tbPeople p ON p.person_Id = l.lecturer2tbPeople
               JOIN tbCourses c ON c.course2tbLecturer = l.lecturer_Id""")],
    }
    return pools


def _gen_value(spec, rnd, pools):
    if isinstance(spec, list):
        return rnd.choice(spec)
    if spec == "yrange":
        y1 = rnd.randint(1960, 1998)
        return (y1, y1 + rnd.randint(2, 8))
    if spec == "daymonth":
        m = rnd.randint(1, 12)
        return (rnd.randint(1, 28), m)
    if spec == "course_pair":
        return tuple(sorted(rnd.sample(pools["course_att"], 2)))
    return rnd.choice(pools[spec])


def instantiate(q, db, pools, rnd, tries=40):
    """Erzeugt eine konkrete Variante einer Frage inkl. Referenzergebnis."""
    last = None
    for _ in range(tries):
        vals = {k: _gen_value(v, rnd, pools) for k, v in q["p"].items()}
        if "pct" in vals:
            vals["fac"] = round(1 + vals["pct"] / 100, 2)
        text = q["text"].format(**vals)
        sql = q["sql"].format(**vals)
        cols, rows, _ = db.query(sql)
        aliases = [a.format(**vals) if a else None for a in q["aliases"]] if q.get("aliases") else None
        last = dict(q=q, text=text, sql=sql, cols=cols, rows=rows, aliases=aliases, vals=vals)
        if rows or q.get("empty_ok"):
            if q["p"] and len(rows) > 3000:
                continue
            return last
    return last


def tables_in(sql):
    seen = []
    for t in re.findall(r"\b(tb\w+)\b", sql):
        if t not in seen:
            seen.append(t)
    return seen

# ----------------------------------------------------------------------------
# GUI (tkinter)
# ----------------------------------------------------------------------------

tk = ttk = messagebox = tkfont = None   # werden in main() importiert

SQL_KEYWORDS = r"""\b(SELECT|DISTINCT|FROM|WHERE|AND|OR|NOT|IN|IS|NULL|LIKE|BETWEEN|ORDER|BY|GROUP|HAVING|ASC|DESC|
LIMIT|OFFSET|AS|JOIN|INNER|LEFT|RIGHT|OUTER|CROSS|FULL|ON|USING|UNION|ALL|CASE|WHEN|THEN|ELSE|END|EXISTS|ANY|SOME|
COUNT|SUM|AVG|MIN|MAX|ROUND|CONCAT|UPPER|LOWER|COALESCE|IFNULL|IF|YEAR|MONTH|DAY|DATEDIFF|CEIL|CEILING|FLOOR|
LEFT|RIGHT|LENGTH|CHAR_LENGTH|SUBSTRING|SUBSTR|TRIM|REPLACE|CAST|CURDATE|NOW|WITH)\b""".replace("\n", "")

HELP_TEXT = """\
SO FUNKTIONIERT'S
• Oben steht die Aufgabe. Schreibe deine SELECT-Abfrage in das Editorfeld.
• Strg+Enter  → Abfrage prüfen (bewerten)
• F5          → Abfrage nur ausführen (ohne Bewertung)
• Strg+N      → nächste Frage
• Doppelklick auf einen Spaltennamen in den Tabellen-Tabs fügt ihn in den Editor ein.
• Die Kästen im Tab »Beziehungen« kannst du mit der Maus verschieben.

BEWERTUNG
Verglichen wird das ERGEBNIS deiner Abfrage mit dem Ergebnis der Musterlösung:
• Anzahl Spalten und Zeilen müssen stimmen, die Werte ebenfalls.
• Die Reihenfolge der Spalten ist egal.
• Die Zeilenreihenfolge zählt nur, wenn in der Aufgabe eine Sortierung verlangt ist.
• Spalten-Aliase zählen nur, wenn die Aufgabe einen konkreten Alias fordert.
• Zahlen werden auf 2 Nachkommastellen verglichen.
Jede Frage hat Parameter (Orte, Beträge, Kurse …), die bei jedem Aufruf neu gewürfelt
werden – Auswendiglernen bringt also nichts.

SQL-DIALEKT
Die Abfragen laufen auf SQLite, die üblichen MySQL-Funktionen sind nachgebildet:
CONCAT, CONCAT_WS, LEFT, RIGHT, UCASE, LCASE, CHAR_LENGTH, LOCATE, YEAR, MONTH, DAY,
DATEDIFF, CURDATE, NOW, DATE_FORMAT, IF, IFNULL, COALESCE, CEIL, FLOOR, ROUND, TRUNCATE,
MOD, POW, SQRT, STDDEV, LIMIT …
Unterschiede, die du kennen solltest:
• Text wird ohne Beachtung von Groß-/Kleinschreibung verglichen (wie bei MySQL).
• Abgeleitete Tabellen (FROM (SELECT …)) brauchen in MySQL einen Alias – gewöhn ihn dir an.
• Die verschachtelte MSSQL-Schreibweise »JOIN a JOIN b ON … ON …« geht nicht –
  schreibe hinter jeden JOIN direkt seine ON-Bedingung.
• Präfixe wie ti25_coursemgmt.tbPeople oder [DHSN].[tbPeople] werden automatisch entfernt.
• Es sind nur lesende Abfragen erlaubt; die Datenbank liegt im Arbeitsspeicher.
"""

BOX_POS = {
    "tbPeople": (20, 20),
    "tbCourseAttendees": (360, 20),
    "tbLecturers": (20, 270),
    "tbCourses": (360, 280),
    "tbCourseSubjects": (20, 520),
}


class TrainerApp:
    def __init__(self, root, db, pools):
        self.root, self.db, self.pools = root, db, pools
        self.rnd = random.Random()
        self.stats = {"richtig": 0, "falsch": 0, "uebersprungen": 0, "geloest_angesehen": 0}
        self.current = None
        self.solved_current = False
        self.failed_current = False
        self.solution_shown = False
        self.order, self.pos = [], -1
        self.box_pos = dict(BOX_POS)
        self._drag = None

        root.title("SQL-Trainer – Beispieldatenbank ti25_coursemgmt")
        root.geometry("1500x920")
        root.minsize(1100, 700)
        self._setup_style()
        self._build_ui()
        self._bind_keys()
        self._new_round(announce=False)
        self.next_question()

    # ------------------------------------------------------------------ UI
    def _setup_style(self):
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        base = tkfont.nametofont("TkDefaultFont")
        base.configure(size=10)
        self.f_question = tkfont.Font(family=base.cget("family"), size=12)
        self.f_bold = tkfont.Font(family=base.cget("family"), size=10, weight="bold")
        fams = set(tkfont.families())
        mono_family = next((f for f in ("Consolas", "DejaVu Sans Mono", "Menlo", "Liberation Mono",
                                        "Courier New", "Courier") if f in fams), "Courier")
        self.f_mono = tkfont.Font(family=mono_family, size=12)
        self.f_mono_small = tkfont.Font(family=mono_family, size=9)
        self.f_mono_small_b = tkfont.Font(family=mono_family, size=9, weight="bold")
        style.configure("Treeview", rowheight=22)
        style.configure("Treeview.Heading", font=self.f_bold)
        style.configure("Accent.TButton", font=self.f_bold)

    def _build_ui(self):
        paned = ttk.PanedWindow(self.root, orient="horizontal")
        paned.pack(fill="both", expand=True, padx=6, pady=6)
        left = ttk.Frame(paned)
        right = ttk.Frame(paned)
        paned.add(left, weight=3)
        paned.add(right, weight=2)

        # --- Kopfzeile
        head = ttk.Frame(left)
        head.pack(fill="x")
        self.lbl_progress = ttk.Label(head, text="", font=self.f_bold)
        self.lbl_progress.pack(side="left")
        ttk.Label(head, text="   Themen:").pack(side="left")
        self.cat_var = tk.StringVar(value="Alle Themen")
        cb = ttk.Combobox(head, textvariable=self.cat_var, state="readonly", width=42,
                          values=["Alle Themen"] + CATEGORIES)
        cb.pack(side="left", padx=4)
        cb.bind("<<ComboboxSelected>>", lambda e: (self._new_round(announce=False), self.next_question()))
        self.lbl_score = ttk.Label(head, text="", font=self.f_bold)
        self.lbl_score.pack(side="right")

        # --- Frage
        qbox = ttk.LabelFrame(left, text="Aufgabe")
        qbox.pack(fill="x", pady=(6, 4))
        self.lbl_cat = ttk.Label(qbox, text="", foreground="#555")
        self.lbl_cat.pack(anchor="w", padx=8, pady=(4, 0))
        self.lbl_question = ttk.Label(qbox, text="", font=self.f_question, justify="left", wraplength=800)
        self.lbl_question.pack(fill="x", padx=8, pady=(2, 8))
        qbox.bind("<Configure>", lambda e: self.lbl_question.configure(wraplength=max(300, e.width - 24)))

        # --- Editor
        ebox = ttk.LabelFrame(left, text="Deine SQL-Abfrage   (Strg+Enter = prüfen,  F5 = nur ausführen)")
        ebox.pack(fill="both", expand=False, pady=4)
        efr = ttk.Frame(ebox)
        efr.pack(fill="both", expand=True, padx=4, pady=4)
        self.editor = tk.Text(efr, height=10, font=self.f_mono, undo=True, wrap="none",
                              background="#fbfbf7", insertbackground="#000", tabs=("1c",))
        ysb = ttk.Scrollbar(efr, orient="vertical", command=self.editor.yview)
        self.editor.configure(yscrollcommand=ysb.set)
        self.editor.pack(side="left", fill="both", expand=True)
        ysb.pack(side="right", fill="y")
        self.editor.tag_configure("kw", foreground="#0033b3", font=self.f_mono)
        self.editor.tag_configure("str", foreground="#067d17")
        self.editor.tag_configure("num", foreground="#1750eb")
        self.editor.tag_configure("cmt", foreground="#8c8c8c")
        self.editor.bind("<KeyRelease>", lambda e: self._highlight())

        btns = ttk.Frame(left)
        btns.pack(fill="x", pady=2)
        ttk.Button(btns, text="✔ Prüfen", style="Accent.TButton", command=self.check).pack(side="left")
        ttk.Button(btns, text="▶ Ausführen", command=self.run_only).pack(side="left", padx=4)
        ttk.Button(btns, text="? Tipp", command=self.hint).pack(side="left", padx=4)
        ttk.Button(btns, text="Lösung zeigen", command=self.show_solution).pack(side="left", padx=4)
        ttk.Button(btns, text="Editor leeren", command=lambda: self.editor.delete("1.0", "end")).pack(side="left", padx=4)
        ttk.Button(btns, text="Nächste Frage ➜", command=self.next_question).pack(side="right")

        self.lbl_feedback = tk.Label(left, text="", anchor="w", justify="left", font=self.f_bold,
                                     background="#eeeeee", padx=8, pady=6, wraplength=800)
        self.lbl_feedback.pack(fill="x", pady=4)
        left.bind("<Configure>", lambda e: self.lbl_feedback.configure(wraplength=max(300, e.width - 24)))

        # --- Ergebnisse
        self.res_nb = ttk.Notebook(left)
        self.res_nb.pack(fill="both", expand=True)
        self.tree_user, self.lbl_user = self._make_result_tab(self.res_nb, "Dein Ergebnis")
        self.tree_ref, self.lbl_ref = self._make_result_tab(self.res_nb, "Musterlösung")
        sol_frame = ttk.Frame(self.res_nb)
        self.txt_solution = tk.Text(sol_frame, height=8, font=self.f_mono, wrap="none", background="#f4f8ff")
        self.txt_solution.pack(fill="both", expand=True)
        self.res_nb.add(sol_frame, text="Lösungs-SQL")

        # --- rechte Seite: Datenbankstruktur
        self.db_nb = ttk.Notebook(right)
        self.db_nb.pack(fill="both", expand=True)
        self._build_er_tab()
        for t in TABLE_ORDER:
            self._build_table_tab(t)
        help_fr = ttk.Frame(self.db_nb)
        ht = tk.Text(help_fr, wrap="word", font=self.f_mono_small, padx=8, pady=8, background="#fffef5")
        ht.insert("1.0", HELP_TEXT)
        ht.configure(state="disabled")
        ht.pack(fill="both", expand=True)
        self.db_nb.add(help_fr, text="Hilfe")

    def _make_result_tab(self, nb, title):
        fr = ttk.Frame(nb)
        lbl = ttk.Label(fr, text="")
        lbl.pack(anchor="w")
        inner = ttk.Frame(fr)
        inner.pack(fill="both", expand=True)
        tree = ttk.Treeview(inner, show="headings")
        ys = ttk.Scrollbar(inner, orient="vertical", command=tree.yview)
        xs = ttk.Scrollbar(inner, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
        tree.grid(row=0, column=0, sticky="nsew")
        ys.grid(row=0, column=1, sticky="ns")
        xs.grid(row=1, column=0, sticky="ew")
        inner.rowconfigure(0, weight=1)
        inner.columnconfigure(0, weight=1)
        nb.add(fr, text=title)
        return tree, lbl

    def _fill_tree(self, tree, cols, rows, limit=1000):
        tree.delete(*tree.get_children())
        ids = [f"c{i}" for i in range(len(cols))]
        tree.configure(columns=ids)
        for i, c in zip(ids, cols):
            tree.heading(i, text=str(c), anchor="w")
            width = max(70, min(320, self.f_bold.measure(str(c)) + 24))
            for r in rows[:50]:
                v = fmt_value(r[ids.index(i)])
                width = max(width, min(320, tkfont.nametofont("TkDefaultFont").measure(v) + 20))
            tree.column(i, width=width, minwidth=50, stretch=False, anchor="w")
        for r in rows[:limit]:
            tree.insert("", "end", values=[fmt_value(v) for v in r])

    # ----------------------------------------------- Datenbankstruktur-Tabs
    def _build_table_tab(self, table):
        fr = ttk.Frame(self.db_nb)
        count = self.db.con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        ttk.Label(fr, text=f"{table}  –  {TABLE_INFO[table]}", font=self.f_bold).pack(anchor="w", padx=6, pady=(6, 0))
        ttk.Label(fr, text=f"insgesamt {count} Datensätze  ·  Doppelklick auf eine Spalte fügt den Namen in den Editor ein",
                  foreground="#555").pack(anchor="w", padx=6)

        cols = self.db.table_columns(table)
        fk = {c: (t2, c2) for (t1, c, t2, c2) in FOREIGN_KEYS if t1 == table}
        ct = ttk.Treeview(fr, columns=("s", "t", "k", "b"), show="headings", height=len(cols))
        for cid, title, w in (("s", "Spalte", 210), ("t", "Typ (MySQL)", 110), ("k", "Schlüssel", 200), ("b", "Bedeutung", 260)):
            ct.heading(cid, text=title, anchor="w")
            ct.column(cid, width=w, anchor="w", stretch=(cid == "b"))
        for c in cols:
            key = []
            if PRIMARY_KEYS[table] == c:
                key.append("PK")
            if c in fk:
                key.append(f"FK → {fk[c][0]}.{fk[c][1]}")
            ct.insert("", "end", values=(c, MYSQL_TYPES.get(c, ""), ", ".join(key), COLUMN_INFO.get(c, "")),
                      tags=("pk",) if c == PRIMARY_KEYS[table] else (("fk",) if c in fk else ()))
        ct.tag_configure("pk", background="#fff3c4")
        ct.tag_configure("fk", background="#e3f0ff")
        ct.pack(fill="x", padx=6, pady=6)
        ct.bind("<Double-1>", lambda e, tr=ct: self._insert_from_tree(tr, 0))

        ttk.Label(fr, text="5 Beispieldatensätze:", font=self.f_bold).pack(anchor="w", padx=6)
        inner = ttk.Frame(fr)
        inner.pack(fill="both", expand=True, padx=6, pady=(0, 6))
        tv = ttk.Treeview(inner, show="headings", height=6)
        xs = ttk.Scrollbar(inner, orient="horizontal", command=tv.xview)
        tv.configure(xscrollcommand=xs.set)
        tv.pack(fill="both", expand=True)
        xs.pack(fill="x")
        rows = self.db.con.execute(f"SELECT * FROM {table} LIMIT 5").fetchall()
        self._fill_tree(tv, cols, rows)
        tv.bind("<Double-1>", lambda e, tr=tv: self._insert_heading(e, tr, cols))
        self.db_nb.add(fr, text=table)

    def _insert_from_tree(self, tree, idx):
        sel = tree.focus()
        if sel:
            self._insert_text(tree.item(sel, "values")[idx])

    def _insert_heading(self, event, tree, cols):
        if tree.identify_region(event.x, event.y) == "heading":
            col = tree.identify_column(event.x)
            try:
                self._insert_text(cols[int(col.lstrip("#")) - 1])
            except (ValueError, IndexError):
                pass

    def _insert_text(self, s):
        self.editor.insert("insert", s)
        self.editor.focus_set()
        self._highlight()

    # ER-Diagramm
    def _build_er_tab(self):
        fr = ttk.Frame(self.db_nb)
        ttk.Label(fr, text="Beziehungen (PK = Primärschlüssel, FK = Fremdschlüssel; 1 —— n). Kästen sind verschiebbar.",
                  foreground="#555").pack(anchor="w", padx=6, pady=4)
        inner = ttk.Frame(fr)
        inner.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(inner, background="white", highlightthickness=0)
        ys = ttk.Scrollbar(inner, orient="vertical", command=self.canvas.yview)
        xs = ttk.Scrollbar(inner, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        ys.grid(row=0, column=1, sticky="ns")
        xs.grid(row=1, column=0, sticky="ew")
        inner.rowconfigure(0, weight=1)
        inner.columnconfigure(0, weight=1)
        self.canvas.bind("<ButtonPress-1>", self._drag_start)
        self.canvas.bind("<B1-Motion>", self._drag_move)
        self.canvas.bind("<ButtonRelease-1>", lambda e: setattr(self, "_drag", None))
        self.db_nb.add(fr, text="Beziehungen")
        self.table_cols = {t: self.db.table_columns(t) for t in TABLE_ORDER}
        self._auto_layout()
        self._draw_er()

    def _box_size(self, t):
        rh, pad = 17, 6
        cols = self.table_cols[t]
        w = max(self.f_mono_small.measure(f"PK {n}  {MYSQL_TYPES.get(n, '')}") for n in cols) + 2 * pad + 10
        w = max(w, self.f_mono_small_b.measure(t) + 2 * pad)
        return w, rh * (len(cols) + 1) + pad

    def _auto_layout(self):
        sz = {t: self._box_size(t) for t in TABLE_ORDER}
        x1 = 50
        x2 = x1 + max(sz[t][0] for t in ("tbPeople", "tbLecturers", "tbCourseSubjects")) + 90
        y = 20
        for t in ("tbPeople", "tbLecturers", "tbCourseSubjects"):
            self.box_pos[t] = (x1, y)
            y += sz[t][1] + 50
        y = 20
        for t in ("tbCourseAttendees", "tbCourses"):
            self.box_pos[t] = (x2, y)
            y += sz[t][1] + 70

    def _draw_er(self):
        c = self.canvas
        c.delete("all")
        rh, pad = 17, 6
        geo = {}
        fkcols = {(t, col) for (t, col, _, _) in FOREIGN_KEYS}
        for t in TABLE_ORDER:
            x, y = self.box_pos[t]
            cols = self.table_cols[t]
            lines = []
            for col in cols:
                mark = "PK" if PRIMARY_KEYS[t] == col else ("FK" if (t, col) in fkcols else "  ")
                lines.append((mark, col, MYSQL_TYPES.get(col, "")))
            w, h = self._box_size(t)
            tag = ("box", f"box:{t}")
            c.create_rectangle(x + 3, y + 3, x + w + 3, y + h + 3, fill="#d8d8d8", outline="", tags=tag)
            c.create_rectangle(x, y, x + w, y + h, fill="#ffffff", outline="#2b4c7e", width=2, tags=tag)
            c.create_rectangle(x, y, x + w, y + rh + 2, fill="#2b4c7e", outline="#2b4c7e", tags=tag)
            c.create_text(x + pad, y + rh / 2 + 1, text=t, anchor="w", fill="white", font=self.f_mono_small_b, tags=tag)
            rows_y = {}
            for i, (mark, n, ty) in enumerate(lines):
                yy = y + rh * (i + 1) + rh / 2 + 3
                rows_y[n] = yy
                color = "#a06800" if mark == "PK" else ("#1f5fbf" if mark == "FK" else "#222")
                if mark == "PK":
                    c.create_rectangle(x + 2, yy - rh / 2 + 1, x + w - 2, yy + rh / 2 - 1, fill="#fff3c4", outline="", tags=tag)
                c.create_text(x + pad, yy, text=f"{mark} {n}", anchor="w", font=self.f_mono_small, fill=color, tags=tag)
                c.create_text(x + w - pad, yy, text=ty, anchor="e", font=self.f_mono_small, fill="#888", tags=tag)
            geo[t] = (x, y, w, h, rows_y)
        for (t1, col1, t2, col2) in FOREIGN_KEYS:
            x1, y1, w1, h1, r1 = geo[t1]
            x2, y2, w2, h2, r2 = geo[t2]
            ya, yb = r1[col1], r2[col2]
            if t1 == t2:   # Selbstbezug
                xr = x1 + w1
                pts = [xr, ya, xr + 30, ya, xr + 30, yb, xr, yb]
                lab_n, lab_1 = (xr + 8, ya - 7), (xr + 8, yb - 7)
            else:
                if x1 + w1 / 2 <= x2 + w2 / 2:
                    xa, xb = x1 + w1, x2
                else:
                    xa, xb = x1, x2 + w2
                if abs(x1 - x2) < 60:   # übereinander -> links herum führen
                    xa, xb = x1, x2
                    xm = min(xa, xb) - 28
                    lab_n, lab_1 = (xa - 8, ya - 7), (xb - 8, yb - 7)
                else:
                    xm = (xa + xb) / 2
                    dir_a = 1 if xb > xa else -1
                    lab_n, lab_1 = (xa + 8 * dir_a, ya - 7), (xb - 8 * dir_a, yb - 7)
                pts = [xa, ya, xm, ya, xm, yb, xb, yb]
            c.create_line(*pts, fill="#c0392b", width=2, tags="rel")
            c.create_text(*lab_n, text="n", fill="#c0392b", font=self.f_mono_small_b, tags="rel")
            c.create_text(*lab_1, text="1", fill="#c0392b", font=self.f_mono_small_b, tags="rel")
        c.tag_raise("box")
        bbox = c.bbox("all")
        if bbox:
            c.configure(scrollregion=(0, 0, bbox[2] + 40, bbox[3] + 40))

    def _drag_start(self, e):
        x, y = self.canvas.canvasx(e.x), self.canvas.canvasy(e.y)
        for item in reversed(self.canvas.find_overlapping(x, y, x, y)):
            for tag in self.canvas.gettags(item):
                if tag.startswith("box:"):
                    self._drag = (tag[4:], x, y)
                    return
        self._drag = None

    def _drag_move(self, e):
        if not self._drag:
            return
        t, x0, y0 = self._drag
        x, y = self.canvas.canvasx(e.x), self.canvas.canvasy(e.y)
        bx, by = self.box_pos[t]
        self.box_pos[t] = (max(0, bx + x - x0), max(0, by + y - y0))
        self._drag = (t, x, y)
        self._draw_er()

    # ------------------------------------------------------------- Ablauf
    def _bind_keys(self):
        self.root.bind("<Control-Return>", lambda e: (self.check(), "break")[1])
        self.editor.bind("<Control-Return>", lambda e: (self.check(), "break")[1])
        self.root.bind("<F5>", lambda e: self.run_only())
        self.root.bind("<Control-n>", lambda e: self.next_question())
        self.root.bind("<Control-N>", lambda e: self.next_question())

    def _new_round(self, announce=True):
        cat = self.cat_var.get()
        idx = [i for i, q in enumerate(QUESTIONS) if cat == "Alle Themen" or q["cat"] == cat]
        self.rnd.shuffle(idx)
        self.order, self.pos = idx, -1
        if announce:
            messagebox.showinfo("Runde geschafft",
                                "Alle Fragen dieser Auswahl wurden einmal gestellt.\n"
                                "Es beginnt eine neue Runde in neuer Reihenfolge – mit neu gewürfelten Werten.")

    def next_question(self):
        if (self.current is not None and not self.solved_current and not self.solution_shown
                and not self.failed_current):
            self.stats["uebersprungen"] += 1
        self.pos += 1
        if self.pos >= len(self.order):
            self._new_round()
            self.pos = 0
        q = QUESTIONS[self.order[self.pos]]
        try:
            self.current = instantiate(q, self.db, self.pools, self.rnd)
        except QueryError as e:   # sollte nicht vorkommen
            messagebox.showerror("Interner Fehler", f"Musterlösung fehlerhaft:\n{e}")
            return
        self.solved_current = self.failed_current = self.solution_shown = False
        self.hint_level = 0
        self.lbl_progress.configure(text=f"Frage {self.pos + 1} von {len(self.order)}")
        self.lbl_cat.configure(text=f"Thema: {q['cat']}")
        self.lbl_question.configure(text=self.current["text"])
        self.editor.delete("1.0", "end")
        self.editor.focus_set()
        self._feedback("Schreibe deine Abfrage und drücke Strg+Enter zum Prüfen.", "#eeeeee", "#333")
        for tree, lbl in ((self.tree_user, self.lbl_user), (self.tree_ref, self.lbl_ref)):
            tree.delete(*tree.get_children())
            tree.configure(columns=())
            lbl.configure(text="")
        self.txt_solution.delete("1.0", "end")
        self.res_nb.select(0)
        self._update_score()

    def _feedback(self, text, bg, fg="#000"):
        self.lbl_feedback.configure(text=text, background=bg, foreground=fg)

    def _update_score(self):
        s = self.stats
        total = s["richtig"] + s["falsch"]
        quote = f"  ({100 * s['richtig'] / total:.0f} %)" if total else ""
        self.lbl_score.configure(text=f"✔ richtig: {s['richtig']}   ✘ falsch: {s['falsch']}{quote}   "
                                      f"übersprungen: {s['uebersprungen']}   Lösung angesehen: {s['geloest_angesehen']}")

    def _run_user(self):
        sql = self.editor.get("1.0", "end").strip()
        if not sql:
            self._feedback("Bitte zuerst eine Abfrage eingeben.", "#fff3c4")
            return None
        try:
            cols, rows, trunc = self.db.query(sql)
        except QueryError as e:
            self._feedback(str(e), "#fde2e1", "#8a1c1c")
            return None
        self._fill_tree(self.tree_user, cols, rows)
        info = f"{len(rows)} Zeile(n), {len(cols)} Spalte(n)"
        if len(rows) > 1000:
            info += " – angezeigt werden die ersten 1000"
        if trunc:
            info += f" – Ergebnis nach {Database.MAX_ROWS} Zeilen abgeschnitten"
        self.lbl_user.configure(text=info)
        self.res_nb.select(0)
        return cols, rows, trunc

    def run_only(self):
        r = self._run_user()
        if r:
            self._feedback(f"Ausgeführt: {len(r[1])} Zeile(n). Zum Bewerten Strg+Enter drücken.", "#e8eef7", "#1d3557")

    def check(self):
        if not self.current:
            return
        r = self._run_user()
        if not r:
            return
        cols, rows, trunc = r
        if trunc:
            self._feedback(f"Dein Ergebnis hat mehr als {Database.MAX_ROWS} Zeilen – fehlt eine JOIN-Bedingung?",
                           "#fde2e1", "#8a1c1c")
            self._count_fail()
            return
        cur = self.current
        ok, msg = grade(dict(order=cur["q"]["order"], aliases=cur["aliases"]), cur["cols"], cur["rows"], cols, rows)
        if ok:
            if not self.solved_current and not self.solution_shown and not self.failed_current:
                self.stats["richtig"] += 1
            self.solved_current = True
            self._feedback("✔ " + msg + "   (Strg+N → nächste Frage)", "#d9f2d9", "#14532d")
            self._show_reference()
            self.res_nb.select(0)
        else:
            self._count_fail()
            self._feedback("✘ " + msg, "#fde2e1", "#8a1c1c")
        self._update_score()

    def _count_fail(self):
        if not self.failed_current and not self.solved_current and not self.solution_shown:
            self.stats["falsch"] += 1
            self.failed_current = True
        self._update_score()

    def hint(self):
        if not self.current:
            return
        q = self.current["q"]
        tabs = tables_in(self.current["sql"])
        self.hint_level += 1
        cols = self.current["cols"]
        if self.hint_level == 1:
            txt = f"Tipp: Benötigte Tabelle(n): {', '.join(tabs)}.  Erwartet: {len(cols)} Spalte(n), {len(self.current['rows'])} Zeile(n)."
        else:
            kws = []
            s = self.current["sql"].upper()
            for kw in ("LEFT JOIN", "CROSS JOIN", "JOIN", "DISTINCT", "GROUP BY", "HAVING", "ORDER BY", "LIMIT",
                       "LIKE", "BETWEEN", " IN ", "IS NULL", "IS NOT NULL", "CASE", "(SELECT"):
                if kw in s and not (kw == "JOIN" and ("LEFT JOIN" in kws or "CROSS JOIN" in kws) and s.count("JOIN") == 1):
                    kws.append(kw.strip().replace("(SELECT", "Unterabfrage"))
            txt = (f"Tipp: Benötigte Tabelle(n): {', '.join(tabs)}.\n   Nützliche Bausteine: {', '.join(kws) or 'einfaches SELECT'}."
                   f"\n   Spalten der Musterlösung: {', '.join(cols)}")
        self._feedback(txt, "#fff7d6", "#5c4400")

    def _show_reference(self):
        cur = self.current
        self._fill_tree(self.tree_ref, cur["cols"], cur["rows"])
        self.lbl_ref.configure(text=f"{len(cur['rows'])} Zeile(n), {len(cur['cols'])} Spalte(n)")
        self.txt_solution.delete("1.0", "end")
        self.txt_solution.insert("1.0", cur["sql"] + ";")

    def show_solution(self):
        if not self.current:
            return
        if not self.solved_current and not self.solution_shown:
            self.stats["geloest_angesehen"] += 1
        self.solution_shown = True
        self._show_reference()
        self.res_nb.select(2)
        self._feedback("Musterlösung angezeigt (zählt nicht als richtig). Andere korrekte Lösungen sind natürlich möglich.",
                       "#e8eef7", "#1d3557")
        self._update_score()

    # -------------------------------------------------------- Highlighting
    def _highlight(self):
        t = self.editor
        text = t.get("1.0", "end-1c")
        for tag in ("kw", "str", "num", "cmt"):
            t.tag_remove(tag, "1.0", "end")

        def add(tag, a, b):
            t.tag_add(tag, f"1.0+{a}c", f"1.0+{b}c")

        for m in re.finditer(SQL_KEYWORDS, text, re.I):
            add("kw", m.start(), m.end())
        for m in re.finditer(r"\b\d+(\.\d+)?\b", text):
            add("num", m.start(), m.end())
        for m in re.finditer(r"'[^']*'?", text):
            add("str", m.start(), m.end())
        for m in re.finditer(r"--[^\n]*|/\*.*?(\*/|$)", text, re.S):
            add("cmt", m.start(), m.end())


# ----------------------------------------------------------------------------
# Start
# ----------------------------------------------------------------------------

def load_database():
    script = zlib.decompress(base64.b64decode("".join(DB_BLOB.split()))).decode("utf-8")
    return Database(script)


def selftest():
    db = load_database()
    pools = build_pools(db)
    rnd = random.Random(42)
    problems = 0
    for i, q in enumerate(QUESTIONS):
        for _ in range(10 if q["p"] else 1):
            inst = instantiate(q, db, pools, rnd)
            ok, msg = grade(dict(order=q["order"], aliases=inst["aliases"]),
                            inst["cols"], inst["rows"], inst["cols"], inst["rows"])
            if not ok or (not inst["rows"] and not q["empty_ok"]):
                problems += 1
                print(f"Problem bei Frage {i + 1}: {msg} / {len(inst['rows'])} Zeilen")
    print(f"{len(QUESTIONS)} Fragen geprüft, {problems} Probleme.")
    return problems == 0


def main():
    global tk, ttk, messagebox, tkfont
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    import tkinter as _tk
    from tkinter import ttk as _ttk, messagebox as _mb, font as _font
    tk, ttk, messagebox, tkfont = _tk, _ttk, _mb, _font
    db = load_database()
    pools = build_pools(db)
    root = tk.Tk()
    TrainerApp(root, db, pools)
    root.mainloop()


DB_BLOB = """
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
"""

if __name__ == "__main__":
    main()

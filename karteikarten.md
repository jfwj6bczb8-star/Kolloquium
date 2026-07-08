# Karteikarten · Kolloquium (Stichpunkte je Klick)

Eine Karte pro Folie. **Fette Zahl = Klick** (0 = Startzustand). Kursiv = Regie. Zeit = Start → Budget → Weiter spätestens bei.

---

## Karte 1 · Titel — 0:00 → 0:45 → 0:45

- **0** Herzlich willkommen + Dank für die Einleitung
- Ich: eigentlich Informatik-Student
- Georg musste mir also erstmal erklären: Schraube — Drehrichtung, Funktion, **Wirkflächen**
- → um solche Wirkflächen geht es heute: wie sie sich **clustern** lassen

---

## Karte 2 · Motivation — 0:45 → 1:45 → 2:30

- **0** Systemmodell nach **motegoMethod**, RFLP-Ansatz
- Anforderungen · Funktionen · logische Lösungen · Produktstruktur (rechts)
- Kette: Funktionen bestimmen → Lösungen festlegen → Lösungen **ausgestalten**
- dafür: **Wirkflächen** = erste geometrische Elemente (Kontaktbereiche: Energie / Stoff / Info)
- erster Schritt der Ausgestaltung = Wirkflächen **gruppieren/clustern**
- Lupe = hier setzt meine Arbeit an
- **1** Ziel: aus Wirkflächen → **Bauteile**; Kontext dieser Arbeit: nur **additive Fertigung** (3D-Druck)
- Frage: Welche WF bilden gemeinsam ein Bauteil?
- **2** Ablauf: links WF (Form, Größe, Material, Position) → **WFGs** → Bauteile
- Schritt in der Mitte = meine Arbeit: **Optimierungsaufgabe**

---

## Karte 3 · Verlauf — 2:30 → 0:30 → 3:00

- Fahrplan: Motivation ✓ → **Stand der Technik** → Problemstellung → **Lösungsverfahren** (Hauptteil) → Fallbeispiel Dezentrale Hydraulik II auswerten
- *keine Klicks*

---

## Karte 4 · Ausgangspunkt Scholl — 3:00 → 1:30 → 4:30

- **0** Ausgangspunkt: Masterarbeit **Sebastian Scholl** (auch bei Georg)
- vergleicht je zwei WF → paarweise Ähnlichkeit → Schritt für Schritt WFGs
- zwei Beispiele; sichtbar: **Materialähnlichkeit** — „Scholl nennt das" absolutes Kriterium
- kompatibel oder nicht; inkompatibel = nie im selben Bauteil → **Cannot-Link**
- **1** **Positionsähnlichkeit** — Optimierungskriterium
- kleiner Abstand = hohe Ähnlichkeit = eher zusammen
- Überleitung: Verfahren hat eine **Vereinfachung** → nächste Folie

---

## Karte 5 · Problem: feste Werte — 4:30 → 1:30 → 6:00

- **0** Vereinfachung: je WF genau **ein festes** Material + **eine feste** Position
- frühe Produktentwicklung: steht **nicht unbedingt** fest
- gleiche Funktion ↔ verschiedene Materialien
- Beispiel: WF1 {Stahl, Alu} · WF2 {Alu, Kunststoff} → gemeinsam **nur Alu**
- Stahl/Kunststoff vorab gewählt = Kombination ausgeschlossen
- **1** Position: graue Kästen = **Intervalle**
- Realisation A: WF1 nah WF2 · Realisation B: WF1 nah WF3 → **Zuordnung kippt**
- Fazit: vorab festlegen = **Lösungsraum eingeschränkt**, gültige Varianten weg
- keine feste Ähnlichkeitszahl mehr → **Scholl hier nicht anwendbar**
- → Ansatz nötig, der Material + Position **variabel** lässt

---

## Karte 6 · Komplexität — ⚠ 6:00 → 0:30 → 6:30

- **0** variabel → Lösungsraum wächst; **3 Entscheidungen gleichzeitig**: Cluster · Material je WF · Position je WF
- **1** nur Clustering: **10¹¹** (> 700 Mrd. — 20 Objekte, 5 Cluster)
- **2** gekoppelt: **10²⁸**
- **3** Lösungsraum = **Produkt** aus allem + technische Restriktionen
- **4** durchprobieren aussichtslos → **systematisches Verfahren**
- *max. 30 Sekunden! Zahlenfragen → Backup B3*

---

## Karte 7 · Deklarativer Ansatz — 6:30 → 2:00 → 8:30

- **0** zwei Ansätze. **Heuristisch**: eigener Algorithmus sucht Schritt für Schritt
- Problem: 3 gekoppelte Entscheidungen von Hand; jede Regel = komplizierter → eher ungeeignet
- **Deklarativ**: beschreiben **was** gültig/gut ist — **wie** findet der Solver
- Entscheidungen: Cluster · Material · Position + harte Regeln:
- **1** **Must-Link** = müssen zusammen · **Cannot-Link** = dürfen nicht (→ Materialbeispiel eben)
- **2** **Mindestgröße** — einzelne WF ergibt kein Bauteil
- **3** **gemeinsames Material** — mind. ein geteiltes Material pro Gruppe
- **4** **Bauraum** — 3D-Drucker begrenzt, Gruppe muss passen
- **5** **Zielfunktion**: wenige/gute Materialien · wenige Cluster · kompakte Bounding-Box
- **6** Frage: Wie **mathematisch modellieren**?

---

## Karte 8 · LP / MILP — 8:30 → 1:30 → 10:00

- **0** Mittel der Wahl: **lineare Optimierung** — *„kurz eintauchen, wir kommen wieder raus"*
- sichtbar: **LP** = lineares Gleichungs-/Ungleichungssystem, kontinuierliche Variablen, Zielfunktion optimieren
- **1** **MILP**: einzelne Variablen ganzzahlig (nur 0/1) → **diskrete Entscheidungen** (Zuordnung, Auswahl, Aktivierung)
- **2** Aufbau: Variablen → Zielfunktion → Nebenbedingungen · Solver: **Gurobi**
- **3** Beispiel: WF i in Cluster c? **Ja: x = 1 · Nein: x = 0** → Ja-Nein-Frage

---

## Karte 9 · Regeln → Restriktionen — 10:00 → 1:30 → 11:30

- **0** nicht nur Zuordnung — viele fachliche Regeln; sichtbar: **Must-Link-Paare** müssen zusammen in eine WFG
- **1** „wird zu…"
- **2** Formel **setzt zwei Entscheidungen gleich** (WF k & WF j, gleiches Cluster)
- sagt eine ja → muss die andere auch ja sagen
- **3** **Cannot-Link** = das Gegenteil
- **4** „auch übersetzt…"
- **5** Entscheidungen **addiert, Summe ≤ 1** → nur eine darf ja (oder beide nein)
- beide ja → „2 ≤ 1" = Nebenbedingung nicht erfüllt
- Prinzip: **jede Regel → eine Zeile Mathematik**

---

## Karte 10 · Das vollständige MILP-Modell — 11:30 → 1:30 → 13:00

- **0** das vollständige Modell — sehr viele → nur Beispiele; Block 1 **Entscheidungsvariablen**: wichtigste **y** = WF i in Cluster c mit Position p
- koppelt Zuordnung + Positionswahl in einer Entscheidung
- **1** Block 2 **Zuweisung & Aktivierung**; Mindestgröße: Summe Ja ≥ **µ = 2**
- **2** Block 3 **technisch**: 1 Material je Cluster · ML/CL · Geometrie
- **3** Geometrie = **Bounding-Box**: Quader um Cluster, muss in Bauraum
- **4** *(OPTIONAL, nur bei Zeit/Nachfrage)* Popup: **U** obere / **L** untere Grenze je Dimension · **R** = Differenz
- R minimieren → kompakte Box → kompaktes Bauteil

---

## Karte 11 · Zielfunktion — 13:00 → 1:30 → 14:30

- **0** Zielfunktion: Solver **minimiert Summenwert**
- **1** Term 1 **Material**: jedes Material eigenes Gewicht (Preis, Dichte) → wenige + günstige
- **2** Term 2 zählt **aktive Cluster** (× Clustergewicht) → wenige separate Bauteile
- **3** Term 3 **Kompaktheit**: das R von der Bounding-Box eben! Summe aller BBs, alle Dimensionen → klein ziehen
- **4** **Gewichte = Schwerpunkt**: Clustergewicht hoch → erst wenige Cluster; dann Material …
- Priorisierung → so entstehen **Varianten** → jetzt Fallbeispiel

---

## Karte 12 · Fallbeispiel — ⚠ 14:30 → 0:20 → 14:50

- **0** Fallbeispiel **Dezentrale Hydraulik II**
- Bagger: hydraulische Kompaktachse, **elektrohydraulischer Aktuator**, powert den Baggerarm
- reales, modellbasiert entwickeltes Produkt → Wirkflächendaten
- daneben: reales Bauteil, markierte WF
- **1** *Klick bei „daraus leiten wir ab"* → **Abstraktion**; damit arbeitet mein System
- **2** **94 WF · 229 Paarbeziehungen**
- **3** Materialauswertung = laufende Masterarbeit → **2 vorgegebene Listen** (mehr / weniger Optionen)
- *ein Satz pro Bild!*

---

## Karte 13 · Vom Modell zum Programm — 14:50 → 1:10 → 16:00

- **0** handfestes Produkt — lauffähiges Programm · *Video starten (nativ 2×, ~51 s)*
- **1** Einstellungen: max. Bounding-Box, Material-/Cluster-/BB-Gewicht → Varianten
- **2** **Solve** drücken
- **3** läuft im Minutenbereich
- **4** Ergebnis **visualisieren**
- **5** BBs ein-/ausblenden · **jede Farbe = ein Cluster**
- → so ein Ergebnis schauen wir uns jetzt an

---

## Karte 14 · Varianten A/B — 16:00 → 2:00 → 18:00

- **0** *(Variante A groß)* **Blau + Türkis**: Kühlkanal-Aufspaltung perfekt abgebildet
- → sehr nah an Georgs echter Konstruktion (EHA)
- **Lila**: Kühlflächen **zusammengelegt** mit Schraubverbindungen
- Mehrwert: kraftleitend **und** wärmeleitend → Kühlfläche maximieren
- **1** *(Variante B groß)* Materialliste mit **mehr Optionen**
- rechte Seite anders gelöst: alles **ein Bauteil**, Trennfläche zur anderen Seite
- **2** *(Vergleich + Tabelle)* B = **ein Cluster weniger**
- mehr Materialoptionen → neue Lösungsansätze → **weniger Gesamtbauteile**

---

## Karte 15 · Was wurde erreicht? — 18:00 → 1:00 → 19:00

- **0** Also — was wurde erreicht? Sichtbar: Material + Position als **variable Optionen** ins Modell
- **1** alles in **einem Modell**, Entscheidungen **gekoppelt**
- **2** harte Regeln **fest integriert** (ML/CL, Mindestgröße, Bauraum) — nichts nachträglich prüfen
- **3** Varianten vielversprechend; Positionsspielräume → **deutlich kompakter**
- **4** endgültige Bewertung erst nach **Ausgestaltung** → Folgearbeit

---

## Karte 16 · Ausblick — 19:00 → 0:45 → 19:45

- **0** Ausblick — vier Punkte; sichtbar: **Folgearbeit läuft**: konkrete Ausgestaltung der WFGs
- **1** **Analyse**: Symmetrien, Pattern-Matching, Vorclustern (Welle erkennen → Must-Link)
- **2** Einsatz im **laufenden Entwicklungsprozess**
- **3** **Materialbewertung** verfeinern (€/kg × Dichte → Kopplung an Bauteilgröße)
- „Damit bin ich am Ende meines Vortrags."

---

## Karte 17 · Vielen Dank — 19:45 → 0:15 → 20:00

- Danke für die Aufmerksamkeit — freue mich auf Fragen
- *Backups: Pfeil nach unten (Reihenfolge → folienuebersicht.md)*
- *Q&A-Anker: Bewertung erst nach Ausgestaltung (Folgearbeit) · Warum AF? Gestaltungsfreiheit · Warum Gurobi? Standard, Alternativen gleichwertig (B17)*

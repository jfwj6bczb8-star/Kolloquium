# Kolloquium – Vortragsskript & Zeitplan (20 Minuten)

**Jan Michael Hendriks** · Clustering von Wirkflächen nach Merkmalsintervallen zur Optimierung der Bauteilstruktur in MBSE-Systemmodellen

*Richtwert: 20 Min für 16 Folien (≈ 1,25 Min/Folie). Diskussion/Fragen separat. Puffer: bewusst knapp gehalten – bei Zeitdruck zuerst Folie 8/9/13 straffen.*

## Zeitplan im Überblick

| # | Folie | Abschnitt | Dauer | Ende bei |
|---|-------|-----------|:-----:|:--------:|
| 1 | Motivation – Von der Funktion zur Bauteilstruktur | Motivation | 1,5 | 1:30 |
| 2 | Verlauf der Präsentation | Motivation | 0,5 | 2:00 |
| 3 | Ausgangspunkt Scholl – Ähnlichkeitswerte | Stand der Technik | 1,0 | 3:00 |
| 4 | Scholl-Methode – Matrixmodell | Stand der Technik | 1,5 | 4:30 |
| 5 | Problem mit Scholl – feste Werte | Problemstellung | 1,5 | 6:00 |
| 6 | Komplexität – Kombinatorische Optimierung | Problemstellung | 1,5 | 7:30 |
| 7 | Deklarativer Ansatz statt Suchheuristik | Lösungsverfahren | 1,0 | 8:30 |
| 8 | Was ist LP / MILP? | Lösungsverfahren | 1,0 | 9:30 |
| 9 | Beispiel LP / MILP | Lösungsverfahren | 1,0 | 10:30 |
| 10 | Übergang zu unserem Problem (Modell-Überblick) | Lösungsverfahren | 1,5 | 12:00 |
| 11 | Zielfunktion – drei gewichtete Ziele | Lösungsverfahren | 1,5 | 13:30 |
| 12 | Fallbeispiel – Dezentrale Hydraulik II | Auswerten | 2,0 | 15:30 |
| 13 | GUI / Workflow | Auswerten | 0,5 | 16:00 |
| 14 | Materialauswahlliste und Varianten A/B | Auswerten | 1,5 | 17:30 |
| 15 | Ergebnisüberleitung – Was wurde erreicht? | Auswerten | 1,5 | 19:00 |
| 16 | Ausblick | Auswerten | 1,0 | 20:00 |
| | **Summe** | | **20,0** | |

---

## Stichpunkte je Folie

### 1 · Motivation – Von der Funktion zur Bauteilstruktur (1,5 Min)
- Komplexität der Produktentwicklung im Maschinenbau steigt (Digitalisierung, Funktionsintegration, Interdisziplinarität).
- MBSE strukturiert das über den **RFLP-Ansatz**: Requirements → Functions → Logical Solutions → Product.
- **Wirkflächen** = erste geometrische Elemente der Lösungsebene: Kontakt-/Wirkbereiche, über die Bauteile Energie, Stoff oder Information austauschen.
- Fokus dieser Arbeit: der Übergang **Solution → Structure Element** (Lupe auf der Folie) – Wirkflächen zu Bauteilen (WFGs) gruppieren. Bisher erfahrungsbasiert; Ziel: regelbasiert/automatisiert mit variabler Material- und Positionswahl.

### 2 · Verlauf der Präsentation (0,5 Min)
- Kurz die fünf Abschnitte nennen: Motivation · Stand der Technik · Problemstellung · Lösungsverfahren · Auswerten.
- Roter Faden in einem Satz: **das Problem abstrahieren und als Optimierungsmodell (MILP) formulieren.**

### 3 · Ausgangspunkt Scholl – Ähnlichkeitswerte (1,0 Min)
- Scholl (2024): Verfahren zur Aggregation von Wirkflächen zu Bauteilskeletten über ein Clustering.
- Gruppierung anhand von **Ähnlichkeitskriterien**: Material (binär: kompatibel/nicht) und Position (Abstandsmaß) – bei **fest angenommenen** Eigenschaften.
- Ergebnis: Wirkflächengruppen (B₁, B₂, …) als Ausgangspunkt für Bauteile.

### 4 · Scholl-Methode – Matrixmodell (1,5 Min)
- **Absolutes Kriterium** (z. B. Material): binär, mehrere Matrizen werden **elementweise multipliziert** → eine einzige 0 schließt das Paar aus.
- **Optimierungskriterium** (z. B. Position): Ähnlichkeit 0–1, Matrizen **gewichtet addiert**.
- Zusammenführung zur **Gesamtmatrix** → daraus die Gruppierung (Pipeline bis M_ges).
- Kernaussage: feste Merkmalswerte → genau **eine** Ähnlichkeitsmatrix.

### 5 · Problem mit Scholl – feste Werte (1,5 Min)
- In der frühen Produktentwicklung stehen Material/Position oft **noch nicht fest**: dieselbe Funktion durch verschiedene Materialien; Position innerhalb Toleranz variabel.
- Damit hängt die Ähnlichkeit von der **gewählten Kombination** ab → Gruppierung, Material- und Positionswahl sind **gekoppelt**, nicht unabhängig.
- Beispiel: WF₁ {Stahl, Alu}, WF₂ {Alu, Kunststoff} → gemeinsam nur bei **Alu** möglich.
- Feste Vorabwahl schließt gültige Varianten vorzeitig aus → **Erweiterungsbedarf**.

### 6 · Komplexität – Kombinatorische Optimierung (1,5 Min)
- Drei gekoppelte Entscheidungen: **Clusterzuordnung · Materialwahl · Positionswahl**.
- Aus fester Paarbewertung wird eine **zustandsabhängige** Beziehung S(θ, m).
- Schon die reine Clusterzuordnung wächst kombinatorisch (Partitionen/Bell-Zahlen; z. B. S(20,5) ≈ 7,5·10¹¹).
- Mit Material und Position vervielfacht sich der Raum → Lösungsraum = Cluster × Material × Position × technische Restriktionen.

### 7 · Deklarativer Ansatz statt Suchheuristik (1,0 Min)
- **Heuristisch** (Scholl): beschreibt die Suchschritte; Kopplungen müssen von Hand behandelt werden.
- **Deklarativ**: man beschreibt **mathematisch, was** eine gültige & gute Lösung ausmacht; **wie** sie gefunden wird, übernimmt der Solver.
- Bausteine: Entscheidungen (Cluster/Material/Position), **harte Regeln** (ML/CL, Mindestgröße, Material, Bauraum – je mit Begründung), Zielfunktion.
- Brückenfrage: „Wie lassen sich diese Bedingungen mathematisch modellieren?" → LP/MILP.

### 8 · Was ist LP / MILP? (1,0 Min)
- **LP**: lineare Zielfunktion + lineare Nebenbedingungen, kontinuierliche Variablen.
- **MILP**: einzelne Variablen **ganzzahlig/binär** → diskrete Entscheidungen (Zuordnung, Auswahl, Aktivierung) modellierbar.
- Aufbau eines Modells: Variablen (Beispiel-Entscheidung x_{i,c} ∈ {0,1}: liegt WF i in Cluster c?) · Zielfunktion · Nebenbedingungen · Solver (**Gurobi**).

### 9 · Beispiel LP / MILP (1,0 Min)
- Prinzip an einer Regel zeigen: **fachliche Regel → lineare Restriktion**.
- Cannot-Link: x_{i,c} + x_{j,c} ≤ 1 · Must-Link: x_{i,c} = x_{j,c}.
- Botschaft: technische Bedingungen lassen sich systematisch in lineare Ungleichungen übersetzen.

### 10 · Übergang zu unserem Problem – Modell-Überblick (1,5 Min)
- Das gesamte Modell **auf einen Blick**, ohne jede Formel zu zeigen.
- **Entscheidungsvariablen**: Kern y_{i,c,p} (WF i in Cluster c mit Position p), daraus abgeleitet x_{i,c}; a_c (Cluster aktiv), h_{c,m}/z_m (Material), L/U/R (Bounding-Box).
- **Zuweisung & Aktivierung**: jede WF genau einer WFG (Σy = 1), Kopplung x = Σy, Mindestgröße μ = 2, Aktivierungsschranke.
- **Technische Nebenbedingungen**: Material, Must-/Cannot-Link, Geometrie/Bauraum. → Die Zielfunktion folgt als eigener Schritt.

### 11 · Zielfunktion – drei gewichtete Ziele (1,5 Min)
- min: Σ K_m z_m (Material) + w_C Σ a_c (Anzahl Cluster) + β Σ R_{c,d} (Kompaktheit).
- Fachlicher Zweck: **wenige/gute Materialien**, **wenige aktive WFGs**, **kompakte Bounding-Box**.
- Gewichtete Summe = Skalarisierung eines multikriteriellen Problems; **pseudo-lexikographische** Priorisierung (w_C ≫ K_m ≫ β).
- Andere Gewichte/Verhältnisse → andere Lösungsvariante.

### 12 · Fallbeispiel – Dezentrale Hydraulik II (2,0 Min)
- Reales Produkt aus dem Forschungsprojekt „Dezentrale Hydraulik II": **hydraulische Kompaktachse** (elektrohydraulischer Aktuator, EHA) zur Ansteuerung eines Baggerarms; erprobt im **Prüfbagger des ifas**, modellbasiert entwickelt.
- Instanz: **94 aktive Wirkflächen**, **? Materialoptionen** (zwei getestete Listen), **229 Paarbeziehungen**.
- Choreografie: Bagger + Projekt → **reale Wirkflächen** → **Abstraktion** (Flächen 1–5) → Übersicht.
- Zur „?": Die genaue Bestimmung der zulässigen Materialoptionen je Wirkfläche ist **laufende Arbeit**; hier zwei Listen (reduziert/erweitert) getestet.

### 13 · GUI / Workflow (0,5 Min)
- Kurz das Werkzeug: Excel-Eingabe → JSON → **Java-Solver (Gurobi)** → Plotly-Visualisierung.
- Ermöglicht **Parametervariation** und damit die Variantenbildung (Überleitung zu A/B).

### 14 · Materialauswahlliste und Varianten A/B (1,5 Min)
- Zwei Materiallisten (eingeschränkt / erweitert) → zwei Lösungsvarianten (interaktive 3D-Ansicht: Cluster + Bounding-Boxen).
- **Variante A**: 7 aktive Cluster, referenznah, integriert zusätzlich funktionsübergreifende Wirkflächen.
- **Variante B**: 6 aktive Cluster, durch erweiterte Materialauswahl **kompakter** (Bounding-Box-Summe 2473,73 → 2270,92 mm).
- Botschaft: erweiterte Materialoptionen verändern nicht nur das Material, sondern die **mögliche Bauteilstruktur**.

### 15 · Ergebnisüberleitung – Was wurde erreicht? (1,5 Min)
- **Drei Forschungsfragen beantwortet**: F1 variable Optionen (intervallbasiert), F2 ein gemeinsames MILP (gekoppelt), F3 harte Regeln direkt integriert.
- **Nachweis am Fallbeispiel**: ~37 % kleinere Bounding-Box durch Positionsspielräume; Varianten A & B fachlich eingeordnet.
- **Offen**: Validierung – für WFGs existiert keine eindeutige Ground Truth.
- **Fazit**: intervallbasiertes Clustering als MILP ist geeignet zur automatisierten Bauteilstrukturierung in MBSE; Zielsetzung vollumfänglich erfüllt.

### 16 · Ausblick (1,0 Min)
- Differenziertere **Materialbewertung** (mengenabhängig; Kosten, Gewicht, Performance gemeinsam).
- **Trennflächen** automatisiert als Cannot-Link erkennen (statt manuell).
- Anwendung auf **weitere Datensätze**; Symmetrie-Kriterien via Pattern-Matching; **Vorklassifikation** typischer Bauteile (z. B. Welle).
- **Einbindung in einen realen Entwicklungsprozess** und Nutzenbewertung.
- Abschlusssatz + Dank, dann Übergang zur Diskussion.

---

*Tipp: An natürlichen Schnittstellen die Fortschrittsleiste oben rechts als Orientierung nutzen (Motivation → Stand der Technik → Problemstellung → Lösungsverfahren → Auswerten). Backups (↓ auf „Ausblick") für Detailfragen bereithalten.*

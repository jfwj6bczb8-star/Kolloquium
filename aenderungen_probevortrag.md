# Änderungen aus dem Probevortrag (Feedback Henrik & Georg)

> Begriffe mit der BA abgeglichen: **motegoMethod** (nicht „Moteco"), **Henrik Thillmann**, **Sebastian Scholl [Sch25]**, **Stirling-Zahl zweiter Art** S(20,5) = 749 206 090 500 ≈ 7,49 · 10¹¹ (die Bell-Zahl Bₙ ist die Summe der S(n,k)). Aktuator-Begriff laut Betreuer-Feedback: **„elektrohydraulischer Aktuator (EHA)"** (in der BA-Kurzfassung steht noch „elektrohydrostatisch") — siehe Anmerkung Folie 13.

Quelle: „Neue Aufnahme 26 Transkript" · Abgleich mit dem aktuellen Reveal-Deck (`slides/ba-deck.html`, Reihenfolge inkl. `main.js`-Umsortierung).
Foliennummern = Vortragsreihenfolge (Folie 1 = Titel).

---

## Teil 1 · Gesamtänderungen (gelten für den ganzen Vortrag)

**Zeit: 32 → max. 20 Minuten.** Kernaussage Informatik wären 15 Min, mit „Engineering-Joker" 20. Hauptmittel: kürzen, nicht schneller reden.

**Nur Relevantes sagen.** Viele Infos, bei denen der Zuhörer nicht weiß, wozu er sie braucht (z. B. wie Scholls Verfahren im Detail funktioniert, dass der Solver „Gurobi" heißt). Vor jeder Folie fragen: Was soll der Zuhörer hier verstehen — das Verfahren oder die Limitierung? Lieber ein bis zwei Dinge bewusst weglassen.

**Nicht dem eigenen Vortrag vorgreifen (roter Faden).** Prominentes Beispiel: Erst wird erklärt, was Scholl gemacht hat, dabei schon gesagt, was später anders gemacht wird, dann das Problem, dann nochmal das Anders-Machen. Neue Reihenfolge: Scholl hat X gemacht → X hat anhand eines Beispiels folgende Limitierung → also machen wir es anders. Betrifft v. a. Folien 3, 4 und die Tonspur, nicht zwingend die Folien selbst.

**Textmenge überall reduzieren.** Je mehr Text auf der Folie, desto mehr lesen die Leute statt zuzuhören. Kleine graue Zusatztexte, Untertitel und Erklärsätze streichen und mündlich bringen. Mindestschriftgröße ~12 pt.

**Takeaway-Satz unten prüfen (alle Folien).** Der Satz unten lenkt ab, weil er von Anfang an dasteht und teils vorgreift. Für jede Folie prüfen: Braucht es ihn wirklich, oder reicht es, ihn am Ende zu sagen?

**Sprache:**
- Einfache, kurze Sätze; ruhig erklären („So in your face: Einfache Sätze durchreden, fertig.")
- „ich" statt „ihr"/„wir" — es ist deine Methode.
- Keine „tut"-Konstruktionen („tut wir übergeben"), keine plattdeutschen Füller.
- Beim Zeigen Farben benennen: „das Cluster hier in Lila", „das Orange".
- Zahlen abkürzen bzw. als Zehnerpotenz („mehr als 700 Milliarden" / „7,49 · 10¹¹").
- „Gurobi" ist ein Eigenname → überall kursiv oder in Anführungszeichen.
- Tiefe Passagen sprachlich ein- und ausleiten: „Jetzt gehe ich kurz in die fachliche Tiefe der Informatik … und jetzt kommen wir wieder raus."

**Vortragsvorbereitung:**
- Ersten Satz je Folie (weiter) vorformulieren; Anfang (erste 2 Folien) und Schluss fast wörtlich können, Mitte frei erzählen.
- Üben, üben, üben; Probelauf bilateral: **Montag 14 Uhr** (zugesagt).

**Q&A-Vorbereitung (heißer Tipp):** Ob eine Wirkflächengruppe ein gutes Bauteil ergibt, kann erst **nach der Ausgestaltung** bewertet werden — das war nie Aufgabe dieser Arbeit; die Ausgestaltung ist die Folgearbeit (Masterarbeit Frederic Bunte). Diese Antwort sicher parat haben.

**Backup-Strategie:** Matrixmodell-Folie und manuelle Referenz-Zuordnung als Backup-Folien mitnehmen und nur auf Nachfrage ziehen.

---

## Teil 2 · Änderungen je Folie

### Folie 1 · Titel (`title.html`)
- Titel nicht vorlesen — Georg macht die Einleitung (liest ggf. den Titel). Stattdessen: „Zu diesem Thema habe ich meine Bachelorarbeit geschrieben (bei Georg)."
- Vorweg sagen, dass du **Informatiker** bist — gern mit Joke („Informatiker, der mal aus seinem Kämmerchen in den Maschinenbau wollte"). Macht sympathisch und setzt die Erwartung an Maschinenbau-Erklärungen richtig. Humor ist ausdrücklich erlaubt, wenn er gut ist.
- Gern erwähnen, dass Sebastian Scholl seine Arbeit ebenfalls bei Georg geschrieben hat.

### Folie 2 · Motivation – Von der Funktion zur Bauteilstruktur
- **Sprachlich:** nicht „die motego-Darstellung", sondern „Darstellung eines Systemmodells nach der motegoMethod" — die motegoMethod ist die Methode, nicht das Objekt (Schreibweise laut BA: „motegoMethod").
- **Ziel klarer machen:** Die Motivation muss deutlich sagen: Wir haben Wirkflächen in einem Systemmodell / einer funktionalen Beschreibung und wollen daraus **Bauteile erzeugen** — konkret: erkennen, welche Bauteile für die **additive Fertigung** darin stecken und wie sie aussehen. Der Schritt „Wirkflächen-Gruppierung variieren" ist nur ein Teil davon. Vorschlag Georg (übernehmbar): **„MBSE-Wirkflächen ausgestalten zu Bauteilen für die additive Fertigung."** Begründung im Zweifel: „siehe Paper" (Zweiteilung des Papers 1:1 übernehmen — „erlaubt").
- **Reduzieren:** Material-Details Alu/ABS/PC in der SVG-Legende raus — braucht der Zuhörer hier nicht. Von den zwei Motivationssätzen (Frage-Karte + Takeaway) einen streichen.
- Takeaway-Satz unten: Kandidat fürs Streichen (lenkt ab).

### Folie 3 · Verlauf der Präsentation
- Block 3 umbenennen: **„Erweiterte Problemstellung" → „Problemstellung"** — hier wird sonst auf Scholl vorgegriffen, bevor irgendjemand weiß, was das Problem ist. Nicht sagen „die Problemstellung wird erweitert", sondern: „Motivation haben wir → jetzt Stand der Technik → dann wie ich an die Lösung gegangen bin."
- **Untertitel/Innereien der Blöcke entfernen** (zu klein, z. B. die drei 9,5-px-Zeilen unter „Erweiterte Problemstellung"). Ausnahmen:
  - Block 1 Motivation: statt „MBSE-Wirkflächen" (das ist keine Motivation) → **„MBSE-Wirkflächen ausgestalten zu Produkten/Bauteilen"**.
  - Block 5 Auswertung: **„Fallbeispiel Dezentrale Hydraulik II" stehen lassen** (darf blau bleiben), damit man weiß, wohin die Reise geht.
- **Takeaway-Satz unten raus** — er greift dem Stand der Technik vor („variable Material- und Positionswahl …").

### Folie 4 · Ausgangspunkt Scholl – Ähnlichkeitswerte
- **Nicht vorgreifen:** Hier nur sagen, was Sebastian gemacht hat (Ähnlichkeitsbetrachtung mit Matrizen; absolutes Kriterium Material, Optimierungskriterium Position). **Nicht** erwähnen, was du später anders machst. Der Problem-Satz („Material/Position stehen noch nicht fest") gehört auf Folie 6, wo er schon steht → **hier raus** (betrifft `ba-scholl-source-note` und den Takeaway „diese Arbeit macht … variabel").
- Tonspur: „Ausgangspunkt: Masterarbeit Scholl, ebenfalls bei Georg geschrieben."
- **Linker Kasten schwächer als die rechten beiden:** Überlegen, ob statt des Textblocks **zwei Beispiel-Matrizen** deklarativ hingestellt werden — der Text wird ohnehin gesprochen, die Matrizen wären die schönere visuelle Darstellung von Scholls Ansatz.
- Text generell einkürzen.

### Folie 5 · Scholl-Methode – Matrixmodell
- **Komplett 1:1 ins Backup schieben.** Der Zuhörer muss das Verfahren nicht im Detail verstehen, um deinen Ansatz zu würdigen.
- Die Frage „Erklären Sie mal, was Scholl gemacht hat" kann gut kommen → dann Backup-Folie ziehen.
- Tonspur-Ersatz beim Übergang 4 → 6: „Scholl hat Ähnlichkeitsmatrizen genutzt; das hat anhand dieses Beispiels folgende Limitierung → also müssen wir es anders machen." Spart das doppelte „das mache ich später anders".

### Folie 6 · Problem mit Scholl – feste Werte
- **Einfacher erklären** (hier wurden die Zuhörer abgehängt): Problem 1: Die Merkmale stehen nicht fest — eine Wirkfläche hat nicht exakt ein Material, sondern z. B. zwei. Eine feste Ähnlichkeitsfunktion für mehrere Möglichkeiten zu schreiben — das geht nicht. Formulierung behalten (kam gut an): „verschiedene Materialien, die zur Funktionserfüllung genutzt werden können".
- **Kürzer auf die Folie:** Den Text neben dem grünen ✓ und roten ✗ (die beiden `ba7-case`-Zeilen) **von der Folie nehmen** und nur mündlich erklären.
- Positionsbeispiel (2. Fragment): visuell schon deutlich besser (weniger Zeug). Erklärung vereinfachen: „Durch das Variieren der Position ändert sich die Ähnlichkeit — und damit die Clusterzuordnung. Beispiel links, Beispiel rechts." Einfache Sätze, fertig.
- Allgemeine Text-/Mengenregeln gelten auch hier (Lead-Absatz oben prüfen/kürzen).

### Folie 7 · Komplexität – Kombinatorische Optimierung
- **Zu viel Text, zu viele verschiedene Schriftgrößen** → schwer zu folgen. Große Wörter/Überschriften raus, kleine Erklärsätze runter von der Folie — die sagst du eh.
- Beispiel S(20,5) bleibt („finde ich als Beispiel cool"), aber: die zwei kleinen Kommentar-/Erklärzeilen dazu sparen. Mündlich: „Schon für nur 20 Objekte und 5 vorgegebene Cluster gibt es so viele Partitionen." (Laut BA ist S(20,5) die **Stirling-Zahl zweiter Art**, nicht die Bell-Zahl — Bₙ ist deren Summe. Auf der Folie korrigiert.)
- **Zahlen als Zehnerpotenz und vergleichbar machen:** statt „749 206 090 500" → „mehr als 700 Milliarden" bzw. **7,49 · 10¹¹**. Beide Beispiele in derselben Notation (10¹¹ oben und unten), damit man die Steigerung der Potenzen direkt sieht.
- **Behalten:** die Lösungsraum-Zeile unten („Clusterzuordnung × Materialwahl × Positionswahl × technische Restriktionen") — bringt die Ingenieursseite gut rein.

### Folie 8 · Deklarativer Ansatz statt Suchheuristik
- Aufbau gut, **Textmenge schlecht** — v. a. die kleinen grauen „Warum:"-Zeilen unter den harten Regeln raus.
- Heuristik-Spalte: entweder auf **zwei Stichpunkte** kürzen **und ergänzen, warum heuristisch hier nicht geht** (fehlt aktuell!) — oder die Heuristik-Spalte ganz weglassen und nur sagen: „Ich habe einen deklarativen Ansatz gewählt, weil 1, 2, 3." Dann kann der hellblaue Deklarativ-Kasten auf die volle Folienbreite.
- **Nicht anfassen:** die sechs Chips **Cluster, Material, Position** und **wenige/gute Materialien, wenige Cluster, kompakte Bounding-Box** müssen stehen bleiben — „nimmst du die raus, geht die Folie kaputt".
- Solver-Zeile: einfach ein großes Oval mit „*Gurobi*" — kein Erklärtext nötig.

### Folie 9 · Was ist LP / MILP?
- Folie und Übergang von Folie 8 hierauf **sehr gut** (Unterschied LP ↔ MILP klar dargestellt). Wenig ändern.
- Den Satz oben ggf. weg; ein Satz ist doppelt mit der Nachbarfolie (Aussage „fachliche Regeln als lineares System" ist nicht MILP-spezifisch und kommt zweimal) → **auf einer der beiden Folien streichen** (empfohlen: auf der früheren).
- „Gurobi (Branch-and-Bound)": kursiv setzen (Eigenname).

### Folie 10 · Beispiel LP / MILP
- „More of the same — finde ich gut." Nur Kleinigkeiten:
- Text kürzen: **„Fachliche Regel" nicht in jede Box**, sondern einmal links oben drüberschreiben — oder Folientitel zu **„Die Bedingungen werden zu Restriktionen"** ändern und „Fachliche Regel" aus den linken Boxen ganz raus.
- *Gurobi* kursiv, falls erwähnt.

### Folie 11 · Übergang zu unserem Problem (Modell-Überblick)
- Harter Tiefgang ist hier **okay** — aber sprachlich einleiten und wieder rausführen: „Jetzt gehe ich einmal kurz in die fachliche Tiefe der Informatik … und dann kommen wir wieder raus." Kurzes Abhängen der Zuhörer ist fein, solange du sie danach wieder einfängst. (Das Erklären der Variablen/Zahlen oben drüber war schon sehr gut.)
- Sprachliche Führung statt Vollständigkeit: „Das sind alle Formeln *(geschweifte Klammer auf)* — weil das viel ist, konzentrieren wir uns auf diese beiden, die zeige ich im Detail."
- Wunsch nach konkretem Beispiel zum Durchleiten: allen fiel keins ein → kein Muss; ruhig und sauber erklären reicht. Exemplarisch statt jede einzelne Formel.

### Folie 12 · Zielfunktion – drei gewichtete Ziele
- **Überleitung holprig:** Von den Einzelgleichungen (Folie 11) zur Gesamtzielfunktion sprachlich oder visuell deutlicher machen, dass die Teile **ineinander eingesetzt** werden.
- **Visuelle Verknüpfung ergänzen:** Um \(K_m\), \(w_C\) und \(\beta\) in der Formel je einen **gelben, blauen und grünen Kasten** ziehen (oder Pfeile), passend zu den drei Term-Karten darunter, damit klar ist, was wo herkommt.
- Gut und behalten: dass du sagst, was in die Elemente der Zielfunktion eingeht.

### Folie 13 · Fallbeispiel – Dezentrale Hydraulik II
- Begriff: **„elektrohydraulischer Aktuator"**, nicht „elektrohydrostatischer" — bestätigt und auf Folie, Skript und Speaker-Notes geändert. Achtung: In der BA-Kurzfassung steht noch „elektrohydrostatischer Aktuator (EHA)" — dort ggf. ebenfalls korrigieren, falls noch möglich.
- Tonspur: **kein „aktuelles" Projekt** — es ist ein **abgeschlossenes** Forschungsprojekt.
- **Materialoptionen-Kasten stark kürzen:** Der lange „Warum ?"-Erklärtext ist Redetext. Auf der Folie nur: **„Auswahl der Materialoptionen: laufende Masterarbeit (bei Georg)."** Mündlich: „Für das Fallbeispiel wurden die Materiallisten vom Betreuer vorgegeben" — dann gehen Detailfragen dazu nicht an dich.
- **Nicht „zwei Materialoptionen" sagen** (verwirrt Maschinenbauer — klingt nach genau zwei Materialien), sondern „zwei Material-**Optionslisten**" bzw. „die Auswahl der Materialien wurde von Georg vorgegeben".

### Folie 14 · GUI / Workflow (Video)
- **Video auf halbe Länge beschleunigen (Speed ×2)** — aktuell ~2 Min, du wartest aufs Video und verlierst Zeit. Einfach im Hintergrund laufen lassen und drüber reden; du musst nicht synchron zu den Klicks sein.
- Callout **„3 · Gurobi ausführen" → „Solver ausführen"** — dass es gerade *Gurobi* ist, muss der Zuhörer an der Stelle nicht wissen.

### Folie 15 · Materialauswahlliste und Varianten A/B (3D-Ansichten)
- **Farben prüfen (Hendriks E-Mail):** Die große (rechte) Fläche sah von beiden Seiten gleich hell/dunkelblau aus — prüfen, ob in der 3D-Darstellung etwas kaputt ist.
- **Beide Modelle im gleichen Blickwinkel** zeigen.
- Im Redefluss **nicht an den Modellen drehen/spielen** — erst bei Nachfragen die Dinger umdrehen. Spart Zeit. (Ein-/Ausblenden der Flächen nur wenn nötig.)
- Beim Erklären **Farben benennen**: „hier in Lila ist das Cluster …".
- Erlaubter Joke: „Der Algorithmus hat was anderes/Besseres gefunden als Georg" — Georg hat die Referenz 1:1 selbst konstruiert.
- **Manuelle (Referenz-)Zuordnung nicht im Hauptteil erklären** (keine Zeit), sondern auf eine **Backup-Folie** — nur ziehen, wenn jemand fragt, was „manuelle Zuordnung" heißt.
- Zusatz-Geometrie in der 3D-Ansicht benennen können (Q&A / ggf. Legende): grau = **Referenzflächen** (nur zur Verortung, ohne Bedeutung — auch das Viereck und der große graue Zylinder um den E-Motor); Klemmelemente; **Öl-Ein-/Ausgänge des Hydraulikzylinders** (Kolben); **In-/Out-Ports der Pumpe** (Ölverbindung Pumpe ↔ Ventilblock); rechts **Kühlflächen** und **Lufteingangsflächen** (voll definiert, daher die Ausrichtung); E-Motor = großer Block hinten.

### Folie 16 · Ergebnisüberleitung – Was wurde erreicht?
- **„Ground Truth" ist das falsche Wort** (Zeile „Offen: Validierung, da … keine eindeutige Ground Truth"). Stattdessen: Es sind **„interessante Varianten, die es auszugestalten gilt, um abschließend sagen zu können, wie gut sie sind."** Kernbotschaft: Die Bewertung einer WFG ist erst **nach der Ausgestaltung** möglich — das macht Frederic Bunte (Verweis auf die Folgearbeit).
- **Schriftgrößen:** Variante A/B und der Nachweis-Block sind gut; **alles darunter ist zu klein** — Minimum ~12 pt, eher größer. Textmenge insgesamt prüfen.

### Folie 17 · Ausblick
- **Text ein Stück größer**, Menge ist okay.
- **„Trennflächen"-Karte raus** — stiftet im Ausblick mehr Verwirrung, als sie erklärt.
- **„Validierung"-Karte raus** — klingt, als wäre gar keine Validierung gemacht worden.
- Es bleiben **vier Karten**: Materialbewertung · Bewertungskriterien · Entwicklungsprozess · WFG-Ausgestaltung.
- **„Bewertungskriterien" umbenennen** in „Analyse" (o. ä., Richtung Pattern Recognition) und inhaltlich fassen als: **direkte/indirekte Symmetrien + Vorclustering durch Erkennen charakteristischer Bauteile** (z. B. Welle → Vorklassifizierung aus der BA).
- Im Ausblick zusätzlich mündlich: „Ich kann Wirkflächengruppen erzeugen — es fehlt die Ausgestaltung, und die macht Frederic Bunte."

### Backup-Folien
- **Neu ins Backup:** Folie 5 (Matrixmodell, 1:1) · manuelle Referenz-Zuordnung (Variante-A/B-Kontext).
- **Backup Materialliste:** Namen des Erstellers der Liste nennen — **Masterarbeit Kartik** (steht bereits als „Listenerzeugung: Masterarbeit Kartik" drauf → ok, im Zweifel Schreibweise des Namens bei Georg erfragen).

---

## Status der Umsetzung (im Deck erledigt)

Alle Folienänderungen der Checkliste sind in `slides/ba-deck.html` bzw. `css/layout.css` umgesetzt: Folie 2 (Ziel/Legende/Takeaway), 3 (Blocktitel, Untertitel, Takeaway), 4 (Vorgriffe raus), 5 (→ Backup), 6 (Lead + ✓/✗ gekürzt), 7 (Stirling-Zahl, 7,49·10¹¹, Kommentare raus), 8 (Warum-Zeilen raus, Heuristik inkl. „warum nicht", *Gurobi*-Oval), 9 (Dublette raus, *Gurobi* kursiv), 10 (Titel „Fachliche Regeln werden zu Restriktionen"), 12 (Farbkästen um die drei Terme + Überleitungszeile), 13 (Materialoptionen-Kasten 1 Zeile), 14 (Video läuft mit 2×-Speed, „Solver ausführen"), 15 (neue Backup-Folie „Manuelle Zuordnung (Referenz)"), 16 (Ground-Truth-Zeile ersetzt, Schrift 14/15 px), 17 (Trennflächen + Validierung raus, „Analyse"-Karte, 2×2-Grid, Schrift größer).

**Noch offen / manuell prüfen:** Farben der großen Fläche in den 3D-Ansichten (Variante A/B, Henriks E-Mail) und gleicher Blickwinkel beider Viewer · optional Video echt neu encodieren statt 2×-Playback · alle Tonspur-Punkte (Sprache, roter Faden, Intro) sind Übungssache. (Geklärt und umgesetzt: EHA-Begriff „elektrohydraulisch", Name „Frederic Bunte".)

---

## Kompakte Checkliste (Folienänderungen zum Abarbeiten)

| Folie | Änderung |
|---|---|
| alle | Text reduzieren, Takeaway-Sätze prüfen/streichen, min. 12 pt, *Gurobi* kursiv |
| 2 | Ziel „Wirkflächen → Bauteile (additive Fertigung)" klar; Alu/ABS/PC-Legende raus; 1 Motivationssatz streichen |
| 3 | „Erweiterte Problemstellung" → „Problemstellung"; Block-Untertitel raus (außer „Ausgestalten zu Bauteilen…" + „Fallbeispiel Dez. Hydraulik II"); Takeaway raus |
| 4 | Vorgriffe raus (source-note + Takeaway); linken Textkasten ggf. durch 2 Beispiel-Matrizen ersetzen |
| 5 | komplett ins Backup |
| 6 | ✓/✗-Erklärtexte von der Folie; Lead kürzen |
| 7 | Schriftgrößen vereinheitlichen; Kommentarzeilen raus; Zahlen als 10^x, vergleichbar |
| 8 | „Warum:"-Zeilen raus; Heuristik kürzen + „warum nicht heuristisch" ODER weglassen; 6 Chips behalten; Gurobi-Oval |
| 9 | Satz oben weg; Dublette mit Nachbarfolie einmal streichen |
| 10 | „Fachliche Regel" nur 1× (oben links) oder in den Titel |
| 11 | keine Folienänderung — sprachliche Ein-/Ausleitung + „diese beiden im Detail" |
| 12 | Farbkästen/Pfeile K_m, w_C, β ↔ Term-Karten; Überleitung „einsetzen" verdeutlichen |
| 13 | „elektrohydraulisch" prüfen; Materialoptionen-Kasten → 1 Zeile; nicht „zwei Materialien" sagen |
| 14 | Video ×2; „Gurobi ausführen" → „Solver ausführen" |
| 15 | Farben der großen Fläche prüfen; gleicher Blickwinkel; manuelle Zuordnung → Backup |
| 16 | „Ground Truth" → „Varianten, die es auszugestalten gilt"; Schriftgrößen hoch |
| 17 | Trennflächen + Validierung raus; „Bewertungskriterien" → „Analyse" (Symmetrien, Vorclustering); Text größer |

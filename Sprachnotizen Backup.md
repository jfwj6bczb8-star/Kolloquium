# Sprachnotizen Backup · Kolloquium BA Hendriks
Stand: 06.07.2026 · extrahiert aus den Speaker-Notes (title.html + ba-deck.html)

## Folie 1 · Titel

Vielen Dank für die Einleitung.

Zu dem Thema, das Sie hier sehen, habe ich meine Bachelorarbeit bei Georg Hartmann geschrieben.

Vorweg vielleicht eine Sache über mich: Ich bin von Haus aus Informatiker.

Als ich mit dieser Arbeit angefangen habe, musste Georg mir erstmal erklären, in welche Richtung man eine Schraube dreht – und wie genau eine Schraube überhaupt funktioniert, inklusive der Frage, welche Wirkflächen dabei eine Rolle spielen.

Und um genau solche Wirkflächen soll es heute unter anderem auch gehen – insbesondere darum, wie sie sich clustern lassen.

(→ nächste Folie)

---

## Folie 2 · Motivation - Von der Funktion zur Bauteilstruktur

Fangen wir damit an, worum es überhaupt geht.

Sie sehen hier die Darstellung eines Systemmodells nach der motegoMethod, aufgebaut nach dem RFLP-Ansatz: Anforderungen, Funktionen, logische Lösungen und ganz rechts die Produktstruktur.

In der modellbasierten Entwicklung beschreibt man ein Produkt also zuerst über seine Funktionen, bevor es konkrete Bauteile gibt.

Auf der Lösungsebene tauchen dabei die sogenannten Wirkflächen auf.

Das sind die ersten geometrischen Elemente im Modell – die Kontaktbereiche, über die Bauteile Energie, Stoff oder Information austauschen.

Und genau hier, an diesem Übergang – Sie sehen die Lupe – setzt meine Arbeit an.

[Klick 1 – Ziel-Karte] Das Ziel ist: Aus den Wirkflächen des Systemmodells sollen Bauteile entstehen, und zwar Bauteile für die additive Fertigung, also den 3D-Druck.

Die Frage lautet: Welche Wirkflächen bilden gemeinsam ein Bauteil?

[Klick 2 – Ablauf-Grafik] Sie sehen das hier im Ablauf: Links haben wir einzelne Wirkflächen mit Form, Größe, Material und Position.

Diese fasse ich zu Wirkflächengruppen zusammen – kurz WFGs.

Und jede dieser Gruppen ist der Ausgangspunkt für ein späteres Bauteil.

Der Schritt in der Mitte, diese Zusammenfassung, ist eine Optimierungsaufgabe.

Und die ist der Kern meiner Arbeit.

---

## Folie 3 · Verlauf der Präsentation

Damit Sie wissen, wo die Reise hingeht, kurz der Fahrplan.

Die Motivation haben wir gerade gesehen.

Ich zeige Ihnen als Nächstes den Stand der Technik, auf dem ich aufbaue.

Danach schauen wir uns die Problemstellung an.

Dann kommt der Hauptteil: mein Lösungsverfahren.

Und zum Schluss werten wir das Ganze am Fallbeispiel Dezentrale Hydraulik II aus.

(Keine Klicks.)

---

## Folie 4 · Ausgangspunkt Scholl - Ähnlichkeitswerte

Ausgangspunkt meiner Arbeit ist die Masterarbeit von Sebastian Scholl.

Auch er hat bei Georg geschrieben.

Scholl vergleicht immer zwei Wirkflächen und berechnet ihre Ähnlichkeit.

Aus diesen Werten bildet er Schritt für Schritt Wirkflächengruppen.

Für diese Ähnlichkeitskriterien wollen wir uns einmal zwei Beispiele anschauen.

[Klick 1 – Materialähnlichkeit] Erstens die Materialähnlichkeit.

Das ist ein absolutes Kriterium – zwei Wirkflächen sind entweder materialkompatibel oder nicht.

Eins oder null.

Ist ein Paar inkompatibel, darf es nie im selben Bauteil landen – so einen Ausschluss nennt man dann Cannot-Link.

[Klick 2 – Positionsähnlichkeit] Zweitens die Positionsähnlichkeit.

Das ist ein Optimierungskriterium: Je kleiner der räumliche Abstand zweier Wirkflächen, desto höher ihre Ähnlichkeit – und desto eher gehören sie zusammen.

Diesem Verfahren liegt allerdings eine Vereinfachung zugrunde, welche wir uns nun anschauen werden.

---

## Folie 5 · Problem mit Scholl - feste Werte

[Start – Materialbeispiel sichtbar] Scholl setzt nämlich voraus, dass jede Wirkfläche genau ein festes Material und eine feste Position hat.

In der frühen Entwicklung ist genau das aber noch nicht entschieden.

Dieselbe Funktion lässt sich nämlich durch verschiedene Materialien erfüllen.

Ein Beispiel: Wirkfläche 1 kann aus Stahl oder Aluminium gefertigt werden, Wirkfläche 2 aus Aluminium oder Kunststoff.

Gemeinsam möglich ist für beide nur Aluminium.

Wähle ich Aluminium, dürfen die beiden ein gemeinsames Bauteil bilden.

Wähle ich Stahl oder Kunststoff, geht das nicht.

Ob zwei Wirkflächen gruppierbar sind, hängt also von einer Entscheidung ab, die noch gar nicht gefallen ist.

Eine einzige feste Ähnlichkeitszahl lässt sich dafür nicht mehr sinnvoll festlegen.

[Klick 1 – Wechsel zum Positionsbeispiel] Und dasselbe gilt für die Position.

Sie sehen hier zweimal dieselben Positionsintervalle, also die erlaubten Spielräume.

Im linken Bild liegt Wirkfläche 1 nahe an Wirkfläche 2 – ihre Ähnlichkeit ist hoch.

Im rechten Bild ist Wirkfläche 1 innerhalb ihres Intervalls verschoben und liegt nahe an Wirkfläche 3 – jetzt ist diese Ähnlichkeit hoch.

Durch das Variieren der Position ändert sich die Ähnlichkeit, und damit ändert sich die Zuordnung.

Das Fazit dieser Folie: Eine feste Vorabwahl von Material und Position schließt gültige Varianten aus, bevor man sie überhaupt bewerten konnte.

Genau diese Lücke schließt meine Arbeit.

---

## Folie 6 · Komplexität - Kombinatorische Optimierung

Wenn man Material und Position variabel lässt, wird aus dem Clustering allerdings ein deutlich größeres Problem.

Wir treffen jetzt drei Entscheidungen gleichzeitig: Erstens die Clusterzuordnung – welche Wirkflächen bilden eine Gruppe?

Zweitens die Materialwahl – sie muss für jede Wirkfläche ein Material festlegen.

Drittens die Positionswahl – sie muss für jede Wirkfläche eine Position festlegen.

[Klick 1 – Beziehungs-Formel] Und diese drei Entscheidungen hängen voneinander ab: Aus der festen Paarbewertung von vorhin wird eine Beziehung, die vom gewählten Zustand abhängt.

[Klick 2 – Karte Clustering] Wie groß das Problem ist, zeigt schon das reine Clustering.

Die Stirling-Zahl zählt die möglichen Aufteilungen: Für nur 20 Objekte und 5 Cluster sind das rund 7,5 mal 10 hoch 11 Möglichkeiten – also mehr als 700 Milliarden.

[Klick 3 – Karte gekoppelte Realisierung] Und jetzt kommt die Kopplung dazu: Jede einzelne dieser 700 Milliarden Aufteilungen kann noch unterschiedlich realisiert werden – jedes der fünf Cluster bekommt eines von drei Materialien, jede der zwanzig Wirkflächen eine von fünf Positionen.

Damit sind wir bei rund 10 hoch 28 Varianten.

Sie sehen an den Exponenten: Alle Möglichkeiten durchzuprobieren ist aussichtslos.

[Klick 4 – Lösungsraum-Zeile] Der Lösungsraum ist das Produkt aus Clusterzuordnung, Materialwahl, Positionswahl und den technischen Restriktionen.

[Klick 5 – Fazit-Zeile] Für so ein Problem braucht es ein systematisches Verfahren.

---

## Folie 7 · Deklarativer Ansatz statt Suchheuristik

Dafür gibt es grundsätzlich zwei Wege.

Der erste ist der heuristische Weg, den auch Scholl geht: Man beschreibt die Suchschritte selbst – bewerten, auswählen, aktualisieren.

Das Problem dabei: Unsere drei gekoppelten Entscheidungen müsste man alle von Hand im Ablauf behandeln.

Bei jeder Regel, die dazukommt, wird der Algorithmus komplizierter.

Für dieses Problem ist das ungeeignet.

Ich bin deshalb den zweiten Weg gegangen, den deklarativen.

Die Idee: Ich beschreibe mathematisch, was eine gültige und gute Lösung ausmacht – und wie sie gefunden wird, übernimmt ein Solver.

Konkret definiere ich die drei Entscheidungen – Cluster, Material, Position – und dazu harte Regeln, die jede Lösung erfüllen muss.

[Klick 1 – Must-/Cannot-Link] Must-Link bedeutet: Zwei Wirkflächen müssen zusammen gruppiert werden.

Cannot-Link bedeutet: Sie dürfen nicht zusammen gruppiert werden.

[Klick 2 – Mindestgröße] Jede Gruppe braucht mindestens zwei Wirkflächen – eine einzelne Wirkfläche ergibt kein sinnvolles Bauteil.

[Klick 3 – Material] Jede Gruppe braucht ein gemeinsames zulässiges Material, weil ein Bauteil aus einem homogenen Material besteht.

[Klick 4 – Bauraum] Und jede Gruppe muss in den Bauraum der Fertigungsanlage passen.

Dazu kommt die Zielfunktion, die sagt, was eine gute Lösung ist: wenige und günstige Materialien, wenige Cluster, kompakte Bauteile.

Das alles übergebe ich dem Solver – Gurobi –, und der sucht die beste zulässige Lösung.

[Klick 5 – Brückenfrage] Bleibt die Frage: Wie schreibt man solche Bedingungen mathematisch auf?

---

## Folie 8 · Was ist LP / MILP?

Dafür gehe ich einmal kurz in die Grundlagen der Informatik – und ich verspreche, wir kommen auch wieder heraus.

[Klick 1 – Kasten LP] Das Werkzeug heißt lineare Optimierung, kurz LP.

Bei einem LP sind die Zielfunktion und alle Nebenbedingungen lineare Funktionen der Variablen.

Gesucht ist die Lösung, die dieses lineare Gleichungs- und Ungleichungssystem erfüllt und dabei die Zielfunktion optimiert.

[Klick 2 – Kasten MILP] Für uns entscheidend ist die Erweiterung: das MILP, die gemischt-ganzzahlige lineare Optimierung.

Da dürfen einzelne Variablen nur ganze Zahlen annehmen, oft nur null oder eins.

Und genau das macht diskrete Entscheidungen modellierbar.

[Klick 3 – Aufbau-Tafel] Ein Modell besteht damit immer aus denselben Bausteinen: Variablen, eine lineare Zielfunktion, lineare Nebenbedingungen – und der Solver Gurobi löst das Ganze.

[Klick 4 – Beispiel-Sprechblase] Ein Beispiel für so eine Variable: x von i und c ist eins, wenn Wirkfläche i in Cluster c liegt, und sonst null.

Das ist eine Ja-Nein-Entscheidung als Zahl.

---

## Folie 9 · Beispiel: Fachliche Regeln werden zu Restriktionen

Wie das konkret aussieht, zeige ich Ihnen an zwei Regeln aus meinem Modell.

[Klick 1 – erste Regel-Karte] Erste Regel: Must-Link-Paare müssen gemeinsam in derselben Wirkflächengruppe liegen.

[Klick 2 – Pfeil „wird zu"] Diese Regel übersetze ich in Mathematik.

[Klick 3 – erste Formel] Daraus wird eine Gleichung: x von k und c ist gleich x von j und c.

Ist die eine Wirkfläche im Cluster, muss die andere auch hinein.

[Klick 4 – zweite Regel-Karte] Zweite Regel: Cannot-Link-Paare dürfen nicht gemeinsam in einem Cluster liegen.

[Klick 5 – Pfeil „wird zu"] Auch die wird übersetzt.

[Klick 6 – zweite Formel] Daraus wird eine Ungleichung: x von k und c plus x von j und c ist kleiner oder gleich eins.

Das heißt einfach: Von den beiden Wirkflächen darf höchstens eine in dem Cluster sein – beide gleichzeitig geht nicht.

Sie sehen das Prinzip: Jede fachliche Bedingung wird zu einer linearen Restriktion.

Und nach diesem Prinzip habe ich das gesamte Problem übersetzt.

---

## Folie 10 · Übergang zu unserem Problem

Jetzt gehe ich einmal kurz in die fachliche Tiefe meines Modells – das ist die technischste Folie des Vortrags, danach tauchen wir wieder auf.

[Klick 1 – Block 1: Entscheidungsvariablen] Das sind die Entscheidungsvariablen, und weil das viel ist, konzentrieren wir uns auf das Wichtigste: die Kernvariable ganz oben, y von i, c und p.

Sie ist eins, wenn Wirkfläche i in Cluster c liegt und dabei Position p nutzt.

Diese eine Variable koppelt also Zuordnung und Positionswahl.

Alles andere leitet sich daraus ab – ob ein Cluster aktiv ist und welches Material es bekommt.

[Klick 2 – Block 2: Zuweisung & Aktivierung] Der mittlere Block regelt die Grundlogik: Jede Wirkfläche gehört zu genau einer Gruppe mit genau einer Position, und jede aktive Gruppe hat mindestens zwei Wirkflächen.

[Klick 3 – Block 3: technische Nebenbedingungen] Und hier rechts stehen die technischen Nebenbedingungen: genau ein zulässiges Material je Cluster, Must- und Cannot-Link – und die Geometrie.

[Klick 4 – Bounding-Box-Zeilen rot markiert] Die Geometrie schauen wir uns als zweites Detail genauer an – die rot markierten Zeilen gehören zur sogenannten Bounding-Box.

[Klick 5 – Popup mit 3D-Ansicht] Für jedes Cluster spannt das Modell aus den gewählten Positionen einen Quader auf: Aus der Obergrenze und der Untergrenze je Raumrichtung ergibt sich die Ausdehnung, und die muss in den Bauraum der Anlage passen.

Die Bounding-Box ist bewusst ein Kompromiss: geometrisch einfach genug, um linear zu bleiben, aber aussagekräftig genug für Kompaktheit und Bauraum.

Damit ist beschrieben, was zulässig ist.

Kommen wir wieder heraus aus der Tiefe – zur Frage, was eine gute Lösung ist.

---

## Folie 11 · Zielfunktion – drei gewichtete Ziele

Die einzelnen Bewertungsterme werden gewichtet zu einer Zielfunktion zusammengesetzt – das ist die Formel hier oben, und sie wird minimiert.

Sie besteht aus drei Termen, und die farbigen Kästen zeigen die Zuordnung zu den drei Zielen.

[Klick 1 – Karte Material] Der erste Term, im gelblichen Kasten, bewertet das Material: Jedes verwendete Material kostet, und jedes Material ist einzeln gewichtbar, zum Beispiel über Kosten und Dichte.

So werden günstige Materialien bevorzugt und unnötige Materialvielfalt vermieden.

[Klick 2 – Karte Anzahl Cluster] Der zweite Term, im blauen Kasten, zählt die aktiven Cluster: Weniger Gruppen heißt weniger separate Bauteile.

[Klick 3 – Karte Kompaktheit] Der dritte Term, im grünen Kasten, summiert die Bounding-Box-Ausdehnungen: Er belohnt kompakte Bauteile, die sich im begrenzten Bauraum fertigen lassen.

[Klick 4 – Gewichte-Kasten] Wichtig ist: Nicht die absoluten Gewichte zählen, sondern ihre Verhältnisse.

Das Verhältnis von Clustergewicht zu Kompaktheitsgewicht steuert, ob ich wenige große oder mehrere kompakte Gruppen bekomme.

Und über diese Verhältnisse lassen sich Prioritäten setzen: Wählt man zum Beispiel das Clustergewicht deutlich größer als das Materialgewicht und dieses wiederum deutlich größer als die Kompaktheit, entscheidet zuerst die Anzahl der Gruppen, dann das Material und zuletzt die Kompaktheit.

Und das ist der eigentliche Charme: Andere Verhältnisse ergeben einen anderen Schwerpunkt – und damit eine andere Lösungsvariante.

Ob das in der Praxis funktioniert, zeige ich Ihnen jetzt am Fallbeispiel.

---

## Folie 12 · Fallbeispiel - Dezentrale Hydraulik II

[Start – Bagger groß] Das Fallbeispiel kommt aus dem abgeschlossenen Forschungsprojekt Dezentrale Hydraulik II – hier im Prüfbagger des Instituts verbaut.

[Klick 1 – Bagger rückt nach links, Stichpunkte] Das ist eine hydraulische Kompaktachse, ein elektrohydraulischer Aktuator, der den Baggerarm bewegt.

Das Schöne daran: Es ist ein reales Produkt, das modellbasiert entwickelt wurde.

Es gibt also ein echtes Systemmodell mit echten Wirkflächen – die Datengrundlage meiner Arbeit.

[Klick 2 – Foto mit markierten Wirkflächen] Hier sehen Sie die markierten Wirkflächen am realen Bauteil.

[Klick 3 – abstrahierte Darstellung] Und das ist die abstrahierte Darstellung, mit der mein Verfahren arbeitet.

[Klick 4 – Zahlen] In Zahlen: 94 Wirkflächen und 229 Paarbeziehungen, also Must- und Cannot-Links.

Beim Material sehen Sie ein Fragezeichen.

[Klick 5 – Materialoptionen-Kasten] Die Bestimmung der zulässigen Materialoptionen je Wirkfläche ist Gegenstand einer laufenden Masterarbeit.

Für das Fallbeispiel wurden die Materiallisten deshalb von meinem Betreuer vorgegeben – eine Kurz-Liste und eine Maximal-Liste.

Warum das interessant ist, sehen Sie gleich bei den Ergebnissen.

---

## Folie 13 · GUI / Workflow

[Start – Video anklicken und laufen lassen; läuft automatisch mit 2facher Geschwindigkeit] Vorher noch ganz kurz zur Umsetzung – aus dem Modell ist ein bedienbares Werkzeug geworden, das Video läuft hier beschleunigt im Hintergrund.

[Klick 1] Der Ablauf: Zuerst Parameter setzen, also zum Beispiel die Gewichte und die Materialliste.

[Klick 2] Dann den Solve starten.

[Klick 3] Der Solver rechnet das Modell durch.

[Klick 4] Anschließend öffnet sich die 3D-Visualisierung.

[Klick 5] Und dann kann man das Ergebnis auswerten.

Genau das machen wir jetzt.

---

## Folie 14 · Materialauswahlliste und Varianten A/B

[Start – Variante A groß] Hier sehen Sie die erste berechnete Lösungsvariante in der 3D-Ansicht – jede Farbe ist eine Wirkflächengruppe, also ein Bauteilkandidat.

Beide Läufe, die ich Ihnen zeige, verwenden dieselben 94 Wirkflächen und exakt dieselben Gewichte – der einzige Unterschied ist die Materialoptionsliste.

Variante A nutzt die Kurz-Liste, die sich am ursprünglichen Entwurf orientiert.

Das Ergebnis: sieben aktive Cluster, in weiten Teilen ähnlich zur manuellen Referenzgruppierung.

Einen Unterschied finde ich besonders spannend: Am Ventilblock fasst das Verfahren die wärmeabführenden Kühlflächen mit der Haltestruktur zusammen.

Und das hat einen echten konstruktiven Mehrwert: Wird die Haltestruktur gemeinsam mit dem Kühlkörper additiv gefertigt, kann sie neben ihrer kraftleitenden Aufgabe zusätzlich als Wärmesenke wirken – die wirksame Kühlfläche wächst, ohne dass ein separates Bauteil nötig ist.

[Klick 1 – Variante B groß] Variante B nutzt die Maximal-Liste: Für ausgewählte Wirkflächen sind zusätzlich Aluminiumlegierungen zugelassen.

Der Effekt: Eine der beiden Trennflächen des Lüftungskanals wird einem anderen Cluster zugeordnet – dadurch können zwei in Variante A noch getrennte Cluster dasselbe Material wählen und verschmelzen zu einer Gruppe.

Sechs statt sieben Cluster.

Wichtig dabei: Die montagebedingte Trennung der beiden Kanalhälften bleibt als Cannot-Link erhalten – die Lösung ist also weiterhin zulässig.

[Klick 2 – Vergleich mit Tabelle] Im direkten Vergleich: sieben gegen sechs Cluster, und die Bounding-Box-Summe sinkt von rund 2474 auf 2271 Millimeter.

In der manuellen Referenz wird diese Materialvereinheitlichung nicht vorgenommen – das Verfahren macht hier also eine zulässige Strukturierungsoption sichtbar, die sich erst durch die variable Materialwahl ergibt.

Das ist die Kernaussage dieser Folie: Erweiterte Materialoptionen verändern nicht nur das Material, sie verändern die Bauteilstruktur selbst.

(Nicht an den 3D-Modellen drehen – nur bei Nachfragen.

Beim Zeigen die Farben benennen.)

---

## Folie 15 · Ergebnisüberleitung - Was wurde erreicht?

Was wurde damit insgesamt erreicht?

Drei Dinge.

[Klick 1 – F1] Erstens: variable Optionen.

Material und Position sind nicht mehr fest vorgegeben, sondern werden intervallbasiert als Auswahl modelliert.

[Klick 2 – F2] Zweitens: ein gemeinsames Modell.

Zuordnung, Material- und Positionswahl werden gekoppelt in einem einzigen MILP entschieden statt nacheinander.

[Klick 3 – F3] Drittens: Die harten Regeln – Must- und Cannot-Link, Mindestgröße, Bauraum – werden direkt im Modell erzwungen.

Es kann also gar keine unzulässige Lösung herauskommen.

[Klick 4 – Nachweis-Block] Der Nachweis am Fallbeispiel mit 94 Wirkflächen: Allein durch die Nutzung der Positionsspielräume wurde die Bounding-Box im betrachteten Cluster um rund 37 Prozent kleiner.

Variante A entspricht weitgehend der manuellen Referenz – das ist der Plausibilitätsnachweis.

Und da, wo sie abweicht, steckt ein Mehrwert drin: zum Beispiel die Kühlflächen, die mit der Haltestruktur zusammengelegt wurden.

Variante B zeigt darüber hinaus, dass erweiterte Materialoptionen zu einer kompakteren Lösung mit weniger Gruppen führen.

[Klick 5 – Ergebnis-Zeile] Das Ergebnis sind also interessante Varianten, die es nun auszugestalten gilt – denn ob eine Wirkflächengruppe wirklich ein gutes Bauteil ergibt, lässt sich erst nach der geometrischen Ausgestaltung abschließend bewerten.

Und genau da geht es weiter.

---

## Folie 16 · Ausblick

Damit zum Ausblick – vier Punkte.

[Klick 1 – Materialbewertung] Erstens die Materialbewertung: Aktuell wird ein Material unabhängig von der Menge bewertet – sinnvoll wäre die Kopplung an Clustergröße, Bauteilvolumen und Materialkosten.

[Klick 2 – Analyse] Zweitens die Analyse: direkte und indirekte Symmetrien einbeziehen und charakteristische Bauteile wie Wellen automatisch erkennen, um sie vorzuclustern.

[Klick 3 – Entwicklungsprozess] Drittens der Entwicklungsprozess: das Verfahren nicht nur nachträglich, sondern während eines laufenden Produktentwicklungsprozesses einsetzen.

[Klick 4 – WFG-Ausgestaltung] Und viertens die WFG-Ausgestaltung: Die konkrete geometrische Ausgestaltung der Wirkflächengruppen ist bereits eine laufende Folgearbeit – sie liefert dann auch die Bewertung, von der ich gerade gesprochen habe.

Zusammengefasst: Das MILP ist eine erweiterbare Grundlage, um Bauteilstrukturen in MBSE-Systemmodellen systematisch und automatisiert zu erzeugen.

---

## Folie 17 · Vielen Dank

Vielen Dank für Ihre Aufmerksamkeit – ich freue mich auf Ihre Fragen.

(Backups liegen unter dieser Folie: Pfeil nach unten.

U. a. Scholl-Matrixmodell, manuelle Referenz-Zuordnung, Materialliste/Kartik, Gurobi, Kernrestriktionen.)

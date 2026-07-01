# README

Dieses Verzeichnis enthält die Implementierung des im Rahmen der Bachelorarbeit entwickelten Optimierungsverfahrens zur Gruppierung von Wirkflächen.

## Bewertungsrelevanter Code

Die zentrale Codebasis des entwickelten Verfahrens befindet sich im Ordner `Java`. Für die Bewertung des im Rahmen der Bachelorarbeit entwickelten Verfahrens sollen ausschließlich die Java-Dateien als Anhang der Bachelorarbeit berücksichtigt werden. Sie enthalten die eigentliche Implementierung des beschriebenen Optimierungsansatzes. Die übrigen Dateien werden lediglich ergänzend bereitgestellt, um die Ausführung, Prüfung und Visualisierung des Verfahrens nachvollziehbar zu machen.

| Datei | Inhalt |
|---|---|
| `Main.java` | Einstiegspunkt des Programms, Laden der Eingabedaten und Start des Solvers |
| `Preprocessing.java` | Aufbereitung der Wirkflächendaten, Paarrelationen, Materialinformationen und Verschiebegruppen |
| `Solver.java` | Aufbau und Lösung des MILP-Modells mit Gurobi |
| `SolverConfig.java` | Konfiguration der Zielfunktion, Solverparameter und Nebenbedingungen |
| `PostProcesses.java` | Auswertung der Gurobi-Lösung und Schreiben der Ergebnisdatei |

Diese fünf Dateien bilden die eigentliche Implementierung des von mir entwickelten Verfahrens, das in der Bachelorarbeit beschrieben wird.

## Datensätze

Die für die Ausführung und Prüfung bereitgestellten Datensätze befinden sich im Ordner `Gui_Python/Datensatz`.

| Datei / Ordner | Inhalt |
|---|---|
| `00_ListeUndMatrizenKorrigiert_langLang_mitToleranzen_v2.xlsx` | ursprüngliche Excel-Datengrundlage der Wirkflächen |
| `Materialgewichte.xlsx` | im Rahmen der Bachelorarbeit erstellte Materialgewichtung |
| `Variante A/data.json` | vorbereiteter JSON-Datensatz für Variante A |
| `Variante A/solver-config.json` | Solverkonfiguration für Variante A |
| `Variante B/data.json` | vorbereiteter JSON-Datensatz für Variante B |
| `Variante B/solver-config.json` | Solverkonfiguration für Variante B |

## Zusatzdateien zur Ausführung

Neben den Java-Dateien enthält der Ordner weitere Dateien, damit das Verfahren standalone ausgeführt werden kann.

| Ordner | Zweck |
|---|---|
| `Input` | aktueller Eingabedatensatz und aktuelle Solverkonfiguration |
| `lib` | externe Bibliotheken `gurobi.jar` und `gson.jar` |
| `Gui_Python/gui` | minimale Oberfläche und Startskripte zur lokalen Ausführung |
| `Gui_Python/Plotly_Visualisierung` | Skripte zur 3D-Visualisierung der Ergebnisse |
| `Output` | automatisch erzeugte Laufzeit- und Solverausgaben |

Die Datei `gurobi.jar` wird benötigt, um das Optimierungsmodell mit Gurobi zu lösen. Die Datei `gson.jar` wird zum Einlesen und Schreiben der JSON-Dateien verwendet.

## Einordnung der Python-Dateien

Langfristig ist vorgesehen, das Verfahren als Plug-in in Cameo zu integrieren. Die aktuell enthaltene grafische Benutzeroberfläche sowie mehrere Python-Skripte dienen nur als temporäres Grundgerüst, um das Verfahren außerhalb von Cameo konfigurieren, starten und visualisieren zu können.

Die Visualisierungsskripte wurden von meinem Betreuer Georg Hartmann für die Auswertung und Analyse bereitgestellt. Die übrigen temporären Python-Skripte wurden mithilfe von KI erstellt und dienen ausschließlich dazu, die Standalone-Ausführung des Verfahrens bis zu einer späteren Cameo-Integration zu ermöglichen. Diese Integration war nicht Bestandteil der Bachelorarbeit.

## Datengrundlage

Der Wirkflächen-Datensatz wurde von meinem Betreuer Georg Hartmann zur Verfügung gestellt. Der Materiallisten-Datensatz und die Materialgewichtung wurden im Rahmen dieser Bachelorarbeit erstellt.

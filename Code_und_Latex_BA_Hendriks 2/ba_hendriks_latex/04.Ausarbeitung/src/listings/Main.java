package Standalone.Best.ME;

import java.nio.file.Files;
import java.nio.file.Path;

public class Main {
    private static final Path STANDARD_DATENPFAD = Path.of("Input", "data.json");
    private static final Path ALTERNATIVER_DATENPFAD = Path.of("data.json");

    public static void main(String[] args) {
        LaufEinstellungen einstellungen = leseLaufEinstellungen(args);
        vorverarbeiten(einstellungen);
        Solver.SolverLauf lauf = loesen(einstellungen);
        nachbereiten(einstellungen, lauf);
    }

    private static LaufEinstellungen leseLaufEinstellungen(String[] args) {
        GeleseneArgumente argumente = leseArgumente(args);
        return new LaufEinstellungen(
                findeDatenDatei(argumente.datenPfad),
                argumente.configPfad,
                !argumente.nurModellBauen,
                alsPfad(argumente.ausgabeJsonPfad));
    }

    private static void vorverarbeiten(LaufEinstellungen einstellungen) {
        System.out.println("Starte Preprocessing...");
        Preprocessing.ladeDaten(einstellungen.datenPfad);
        ladeZusatzConfig(einstellungen.configPfad);
    }

    private static Solver.SolverLauf loesen(LaufEinstellungen einstellungen) {
        schreibeSolverStart(einstellungen.sollOptimieren);
        return Solver.loese(Preprocessing.config, einstellungen.sollOptimieren);
    }

    private static void nachbereiten(LaufEinstellungen einstellungen, Solver.SolverLauf lauf) {
        try (Solver.SolverLauf ignored = lauf) {
            PostProcesses.nachbereiten(lauf, einstellungen.ausgabeJsonPfad, einstellungen.sollOptimieren);
        } catch (Exception e) {
            throw new RuntimeException("Fehler beim Abschliessen des Laufs: " + e.getMessage(), e);
        }
    }

    private static void ladeZusatzConfig(String configPfad) {
        if (configPfad == null) {
            return;
        }
        Path pfad = pruefeLesbareEingabedatei(Path.of(configPfad), "Solver-Konfiguration");
        SolverConfig zusatzConfig = SolverConfig.ueberschreibungAusDateiLaden(pfad.toString());
        Preprocessing.uebernehmeConfig(SolverConfig.zusammenfuehren(Preprocessing.config, zusatzConfig));
        System.out.println("Externe Solver-Konfiguration aus " + pfad + " geladen.");
        System.out.println("Mindest-WFs pro aktivem Cluster: " + Preprocessing.minWfsProAktivemCluster);
        System.out.println("Max. aktive Cluster nach Mindestgroesse: " + Preprocessing.maxMoeglicheAktiveCluster
                + " (im Modell wirksam: " + Preprocessing.maxMoeglicheAktiveClusterImModell + ")");
    }

    private static void schreibeSolverStart(boolean sollOptimieren) {
        if (sollOptimieren) {
            System.out.println("Starte Solver...");
            return;
        }
        System.out.println("Baue Modell (ohne Optimize)...");
    }

    private static Path alsPfad(String text) {
        if (text == null) {
            return null;
        }
        return Path.of(text).toAbsolutePath().normalize();
    }

    private static String findeDatenDatei(String gewuenschterPfad) {
        if (gewuenschterPfad != null) {
            return pruefeLesbareEingabedatei(Path.of(gewuenschterPfad), "Datendatei").toString();
        }

        for (Path kandidat : new Path[] { STANDARD_DATENPFAD, ALTERNATIVER_DATENPFAD }) {
            Path pfad = kandidat.toAbsolutePath().normalize();
            if (Files.isRegularFile(pfad) && Files.isReadable(pfad)) {
                return pfad.toString();
            }
        }

        throw new IllegalArgumentException("Keine lesbare Datendatei gefunden. Erwartet: "
                + STANDARD_DATENPFAD + " oder " + ALTERNATIVER_DATENPFAD);
    }

    private static Path pruefeLesbareEingabedatei(Path pfad, String bezeichnung) {
        Path normalisiert = pfad.toAbsolutePath().normalize();
        if (!Files.isRegularFile(normalisiert) || !Files.isReadable(normalisiert)) {
            throw new IllegalArgumentException(bezeichnung + " ist nicht lesbar: " + normalisiert);
        }
        return normalisiert;
    }

    private static GeleseneArgumente leseArgumente(String[] args) {
        GeleseneArgumente argumente = new GeleseneArgumente();
        for (int index = 0; index < args.length; index++) {
            String arg = args[index];
            if ("--build-only".equals(arg)) {
                argumente.nurModellBauen = true;
            } else if ("--output-json".equals(arg)) {
                argumente.ausgabeJsonPfad = leseNaechstenWert(args, ++index, "--output-json");
            } else if (arg.startsWith("--")) {
                throw new IllegalArgumentException("Unbekannte Option: " + arg);
            } else if (argumente.datenPfad == null) {
                argumente.datenPfad = arg;
            } else if (argumente.configPfad == null) {
                argumente.configPfad = arg;
            } else {
                throw new IllegalArgumentException(
                        "Zu viele Argumente. Erwartet: [data.json] [solver-config.json] [--build-only] [--output-json PATH]");
            }
        }
        return argumente;
    }

    private static String leseNaechstenWert(String[] args, int index, String optionName) {
        if (index >= args.length) {
            throw new IllegalArgumentException(optionName + " erwartet einen Dateipfad.");
        }
        return args[index];
    }

    private static final class LaufEinstellungen {
        private final String datenPfad;
        private final String configPfad;
        private final boolean sollOptimieren;
        private final Path ausgabeJsonPfad;

        private LaufEinstellungen(String datenPfad, String configPfad, boolean sollOptimieren, Path ausgabeJsonPfad) {
            this.datenPfad = datenPfad;
            this.configPfad = configPfad;
            this.sollOptimieren = sollOptimieren;
            this.ausgabeJsonPfad = ausgabeJsonPfad;
        }
    }

    private static final class GeleseneArgumente {
        private String datenPfad;
        private String configPfad;
        private boolean nurModellBauen;
        private String ausgabeJsonPfad;
    }
}

package Standalone.Best.ME;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.annotations.SerializedName;
import com.gurobi.gurobi.GRB;
import com.gurobi.gurobi.GRBException;
import com.gurobi.gurobi.GRBModel;
import java.io.IOException;
import java.io.Writer;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

final class PostProcesses {

    private PostProcesses() {
    }

    static void nachbereiten(Solver.SolverLauf lauf, Path ausgabeJsonPfad, boolean sollOptimieren)
            throws GRBException, IOException {
        if (sollOptimieren) {
            nachbereiten(lauf, ausgabeJsonPfad);
            return;
        }
        schreibeLoesungsJsonFallsAngegeben(ausgabeJsonPfad, lauf.uebersicht);
    }

    static void nachbereiten(Solver.SolverLauf lauf, Path ausgabeJsonPfad) throws GRBException, IOException {
        fuelleLoesungsUebersicht(lauf.gurobiModell, lauf.uebersicht);
        druckeKurzErgebnis(lauf.uebersicht);
        schreibeLoesungsJsonFallsAngegeben(ausgabeJsonPfad, lauf.uebersicht);
    }

    static void schreibeLoesungsJson(Path ausgabePfad, Solver.LoesungsUebersicht uebersicht) throws IOException {
        LoesungsJson json = new LoesungsJson();
        json.status = uebersicht.statusName;
        json.solver = solverJson(uebersicht);
        json.config = configJson();
        json.objective = objectiveJson(uebersicht);

        if (uebersicht.zuweisungen != null) {
            json.zuweisungen = new ArrayList<>(uebersicht.zuweisungen.length);
            for (int wfIndex = 0; wfIndex < uebersicht.zuweisungen.length; wfIndex++) {
                GewaehlteZuweisung zuweisung = uebersicht.zuweisungen[wfIndex];
                ZuweisungJson eintrag = new ZuweisungJson();
                eintrag.wfIndex = wfIndex;
                eintrag.wfName = Preprocessing.wirkflaechen.get(wfIndex).name;
                eintrag.clusterId = zuweisung.clusterIndex;
                eintrag.positionIndex = zuweisung.positionIndex;
                eintrag.shiftGroupId = Preprocessing.wirkflaechen.get(wfIndex).shiftGroupId;
                eintrag.shiftKey = zuweisung.shiftKey;
                eintrag.dx = zuweisung.dx;
                eintrag.dy = zuweisung.dy;
                eintrag.dz = zuweisung.dz;
                eintrag.materialId = zuweisung.materialName;
                eintrag.point = new double[] { zuweisung.x, zuweisung.y, zuweisung.z };
                eintrag.surfaceMin = zuweisung.surfaceMin;
                eintrag.surfaceMax = zuweisung.surfaceMax;
                json.zuweisungen.add(eintrag);
            }
        }

        if (uebersicht.aktiveCluster != null && uebersicht.clusterMaterialNamen != null
                && uebersicht.zuweisungen != null) {
            json.cluster = new ArrayList<>();
            for (int clusterIndex = 0; clusterIndex < uebersicht.aktiveCluster.length; clusterIndex++) {
                if (!uebersicht.aktiveCluster[clusterIndex]) {
                    continue;
                }

                ClusterJson clusterEintrag = new ClusterJson();
                clusterEintrag.clusterId = clusterIndex;
                clusterEintrag.materialId = uebersicht.clusterMaterialNamen[clusterIndex];
                clusterEintrag.elements = new ArrayList<>();
                clusterEintrag.elementNames = new ArrayList<>();
                clusterEintrag.positionsByWf = new ArrayList<>();
                List<GewaehlteZuweisung> clusterZuweisungen = new ArrayList<>();

                for (int wfIndex = 0; wfIndex < uebersicht.zuweisungen.length; wfIndex++) {
                    GewaehlteZuweisung zuweisung = uebersicht.zuweisungen[wfIndex];
                    if (zuweisung.clusterIndex != clusterIndex) {
                        continue;
                    }

                    clusterEintrag.elements.add(wfIndex);
                    clusterEintrag.elementNames.add(Preprocessing.wirkflaechen.get(wfIndex).name);

                    PositionJson position = new PositionJson();
                    position.wfIndex = wfIndex;
                    position.positionIndex = zuweisung.positionIndex;
                    position.shiftKey = zuweisung.shiftKey;
                    position.point = new double[] { zuweisung.x, zuweisung.y, zuweisung.z };
                    position.surfaceMin = zuweisung.surfaceMin;
                    position.surfaceMax = zuweisung.surfaceMax;
                    clusterEintrag.positionsByWf.add(position);
                    clusterZuweisungen.add(zuweisung);
                }

                fuelleClusterBox(clusterEintrag, clusterZuweisungen);
                json.cluster.add(clusterEintrag);
            }
        }

        Path ziel = ausgabePfad.toAbsolutePath().normalize();
        Path parent = ziel.getParent();
        if (parent != null) {
            Files.createDirectories(parent);
        }
        Gson gson = new GsonBuilder().setPrettyPrinting().create();
        try (Writer writer = Files.newBufferedWriter(ziel, StandardCharsets.UTF_8)) {
            gson.toJson(json, writer);
        }
    }

    private static void schreibeLoesungsJsonFallsAngegeben(Path ausgabeJsonPfad, Solver.LoesungsUebersicht uebersicht)
            throws IOException {
        if (ausgabeJsonPfad == null) {
            return;
        }
        schreibeLoesungsJson(ausgabeJsonPfad, uebersicht);
        System.out.println("Loesungs-JSON nach " + ausgabeJsonPfad.toAbsolutePath().normalize() + " geschrieben.");
    }

    private static void fuelleLoesungsUebersicht(GRBModel gurobiModell, Solver.LoesungsUebersicht uebersicht)
            throws GRBException {
        uebersicht.statusCode = gurobiModell.get(GRB.IntAttr.Status);
        uebersicht.statusName = statusText(uebersicht.statusCode);
        uebersicht.laufzeitSekunden = gurobiModell.get(GRB.DoubleAttr.Runtime);
        uebersicht.loesungsAnzahl = gurobiModell.get(GRB.IntAttr.SolCount);
        uebersicht.variablenAnzahl = gurobiModell.get(GRB.IntAttr.NumVars);
        uebersicht.nebenbedingungenAnzahl = gurobiModell.get(GRB.IntAttr.NumConstrs);
        uebersicht.knotenAnzahl = gurobiModell.get(GRB.DoubleAttr.NodeCount);
        uebersicht.bestBound = gurobiModell.get(GRB.DoubleAttr.ObjBound);

        if (uebersicht.loesungsAnzahl <= 0) {
            return;
        }

        uebersicht.hatLoesung = true;
        uebersicht.zielwert = gurobiModell.get(GRB.DoubleAttr.ObjVal);
        uebersicht.mipGap = gurobiModell.get(GRB.DoubleAttr.MIPGap);
        uebersicht.aktiveCluster = leseAktiveCluster();
        uebersicht.clusterMaterialNamen = leseClusterMaterialNamen();
        uebersicht.zuweisungen = leseZuweisungen(uebersicht.clusterMaterialNamen);
        uebersicht.aktiveKatalogMaterialien = leseAktiveKatalogMaterialien();
        berechneZielanteile(uebersicht);
    }

    private static boolean[] leseAktiveKatalogMaterialien() throws GRBException {
        boolean[] aktiv = new boolean[Solver.anzahlMaterialien];
        for (int materialIndex = 0; materialIndex < Solver.anzahlMaterialien; materialIndex++) {
            aktiv[materialIndex] = Solver.materialImKatalog[materialIndex].get(GRB.DoubleAttr.X) > 0.5;
        }
        return aktiv;
    }

    private static int[] leseClusterMaterialIndizes() throws GRBException {
        int[] materialJeCluster = new int[Solver.anzahlCluster];
        java.util.Arrays.fill(materialJeCluster, -1);

        for (int clusterIndex = 0; clusterIndex < Solver.anzahlCluster; clusterIndex++) {
            double besterWert = -1.0;
            for (int materialIndex = 0; materialIndex < Solver.anzahlMaterialien; materialIndex++) {
                double value = Solver.clusterHatMaterial[clusterIndex][materialIndex].get(GRB.DoubleAttr.X);
                if (value > 0.5) {
                    materialJeCluster[clusterIndex] = materialIndex;
                    break;
                }
                if (value > besterWert) {
                    besterWert = value;
                    materialJeCluster[clusterIndex] = materialIndex;
                }
            }
            if (Solver.clusterAktiv[clusterIndex].get(GRB.DoubleAttr.X) <= 0.5) {
                materialJeCluster[clusterIndex] = -1;
            }
        }

        return materialJeCluster;
    }

    private static boolean[] leseAktiveCluster() throws GRBException {
        boolean[] aktiv = new boolean[Solver.anzahlCluster];
        for (int clusterIndex = 0; clusterIndex < Solver.anzahlCluster; clusterIndex++) {
            aktiv[clusterIndex] = Solver.clusterAktiv[clusterIndex].get(GRB.DoubleAttr.X) > 0.5;
        }
        return aktiv;
    }

    private static String[] leseClusterMaterialNamen() throws GRBException {
        int[] materialIndizes = leseClusterMaterialIndizes();
        String[] materialJeCluster = new String[Solver.anzahlCluster];
        for (int clusterIndex = 0; clusterIndex < Solver.anzahlCluster; clusterIndex++) {
            if (materialIndizes[clusterIndex] >= 0) {
                materialJeCluster[clusterIndex] = Solver.materialNamen[materialIndizes[clusterIndex]];
            }
        }
        return materialJeCluster;
    }

    private static GewaehlteZuweisung[] leseZuweisungen(String[] materialJeCluster) throws GRBException {
        GewaehlteZuweisung[] zuweisungen = new GewaehlteZuweisung[Solver.wirkflaechen.size()];

        for (int wfIndex = 0; wfIndex < Solver.wirkflaechen.size(); wfIndex++) {
            int besterCluster = -1;
            int bestePosition = -1;
            double besterWert = -1.0;

            for (int clusterIndex = 0; clusterIndex < Solver.anzahlCluster; clusterIndex++) {
                for (int positionIndex = 0; positionIndex < Solver.positionInClusterGewaehlt[wfIndex][clusterIndex].length; positionIndex++) {
                    double value = Solver.positionInClusterGewaehlt[wfIndex][clusterIndex][positionIndex]
                            .get(GRB.DoubleAttr.X);
                    if (value > 0.5 || value > besterWert) {
                        besterWert = value;
                        besterCluster = clusterIndex;
                        bestePosition = positionIndex;
                    }
                }
            }

            Preprocessing.Position gewaehltePosition = Solver.wirkflaechen.get(wfIndex).positionen.get(bestePosition);
            zuweisungen[wfIndex] = new GewaehlteZuweisung(besterCluster, bestePosition, gewaehltePosition.x,
                    gewaehltePosition.y, gewaehltePosition.z, materialJeCluster[besterCluster],
                    gewaehltePosition.shiftKey, gewaehltePosition.dx, gewaehltePosition.dy, gewaehltePosition.dz,
                    flaechenGrenze(gewaehltePosition, false), flaechenGrenze(gewaehltePosition, true));
        }

        return zuweisungen;
    }

    private static void druckeKurzErgebnis(Solver.LoesungsUebersicht uebersicht) {
        System.out.println();
        System.out.println("--- ERGEBNIS ---");
        System.out.println("Status: " + uebersicht.statusName);
        if (uebersicht.hatLoesung()) {
            System.out.println("Aktive Cluster: " + zaehleAktiveCluster(uebersicht.aktiveCluster));
            System.out.println("Zielfunktionswert: " + format(uebersicht.zielwert));
            System.out.println("Best Bound: " + format(uebersicht.bestBound));
            System.out.println("MIP-Gap: " + formatProzent(uebersicht.mipGap));
            System.out.println("Laufzeit: " + format(uebersicht.laufzeitSekunden) + " s");
        } else {
            System.out.println("Keine zulässige Lösung verfügbar.");
        }
    }

    private static void berechneZielanteile(Solver.LoesungsUebersicht uebersicht) {
        uebersicht.anzahlAktiveCluster = zaehleAktiveCluster(uebersicht.aktiveCluster);
        uebersicht.anzahlKatalogMaterialien = zaehleAktiveCluster(uebersicht.aktiveKatalogMaterialien);
        uebersicht.boundingBoxSummeMm = berechneBoundingBoxSumme(uebersicht.zuweisungen, uebersicht.aktiveCluster);
        uebersicht.katalogMaterialGewichte = leseKatalogMaterialGewichte();
        uebersicht.materialTerm = berechneMaterialTerm(uebersicht);
        uebersicht.clusterTerm = Solver.config.gewichtCluster * uebersicht.anzahlAktiveCluster;
        uebersicht.boundingBoxTerm = Solver.config.gewichtBoundingBox * uebersicht.boundingBoxSummeMm;
        uebersicht.zielwertAusAnteilen = uebersicht.materialTerm + uebersicht.clusterTerm + uebersicht.boundingBoxTerm;
    }

    private static double[] leseKatalogMaterialGewichte() {
        double[] gewichte = new double[Solver.anzahlMaterialien];
        for (int materialIndex = 0; materialIndex < Solver.anzahlMaterialien; materialIndex++) {
            gewichte[materialIndex] = Solver.config.gewichtFuerMaterial(Solver.materialNamen[materialIndex]);
        }
        return gewichte;
    }

    private static double berechneMaterialTerm(Solver.LoesungsUebersicht uebersicht) {
        if (uebersicht.aktiveKatalogMaterialien == null || uebersicht.katalogMaterialGewichte == null) {
            return Double.NaN;
        }
        double summe = 0.0;
        for (int materialIndex = 0; materialIndex < uebersicht.aktiveKatalogMaterialien.length; materialIndex++) {
            if (uebersicht.aktiveKatalogMaterialien[materialIndex]) {
                summe += uebersicht.katalogMaterialGewichte[materialIndex];
            }
        }
        return summe;
    }

    private static double berechneBoundingBoxSumme(GewaehlteZuweisung[] zuweisungen, boolean[] aktiveCluster) {
        if (zuweisungen == null || aktiveCluster == null) {
            return Double.NaN;
        }

        double summe = 0.0;
        for (int clusterIndex = 0; clusterIndex < aktiveCluster.length; clusterIndex++) {
            if (!aktiveCluster[clusterIndex]) {
                continue;
            }
            double[] min = { Double.POSITIVE_INFINITY, Double.POSITIVE_INFINITY, Double.POSITIVE_INFINITY };
            double[] max = { Double.NEGATIVE_INFINITY, Double.NEGATIVE_INFINITY, Double.NEGATIVE_INFINITY };
            boolean hatPunkt = false;
            for (GewaehlteZuweisung zuweisung : zuweisungen) {
                if (zuweisung.clusterIndex != clusterIndex) {
                    continue;
                }
                hatPunkt = true;
                for (int dimension = 0; dimension < 3; dimension++) {
                    min[dimension] = Math.min(min[dimension], zuweisung.surfaceMin[dimension]);
                    max[dimension] = Math.max(max[dimension], zuweisung.surfaceMax[dimension]);
                }
            }
            if (hatPunkt) {
                summe += (max[0] - min[0]) + (max[1] - min[1]) + (max[2] - min[2]);
            }
        }
        return summe;
    }

    private static int zaehleAktiveCluster(boolean[] aktiveCluster) {
        if (aktiveCluster == null) {
            return 0;
        }
        int count = 0;
        for (boolean aktiv : aktiveCluster) {
            if (aktiv) {
                count++;
            }
        }
        return count;
    }

    private static String statusText(int status) {
        return switch (status) {
            case GRB.OPTIMAL -> "OPTIMAL";
            case GRB.INFEASIBLE -> "INFEASIBLE";
            case GRB.UNBOUNDED -> "UNBOUNDED";
            case GRB.TIME_LIMIT -> "TIME_LIMIT";
            case GRB.INTERRUPTED -> "INTERRUPTED";
            case GRB.SUBOPTIMAL -> "SUBOPTIMAL";
            default -> "STATUS_" + status;
        };
    }

    private static SolverJson solverJson(Solver.LoesungsUebersicht uebersicht) {
        SolverJson json = new SolverJson();
        json.statusCode = uebersicht.statusCode;
        json.statusName = uebersicht.statusName;
        json.objectiveValue = wertOderNull(uebersicht.zielwert);
        json.bestBound = wertOderNull(uebersicht.bestBound);
        json.mipGap = wertOderNull(uebersicht.mipGap);
        json.runtimeSeconds = wertOderNull(uebersicht.laufzeitSekunden);
        json.nodeCount = wertOderNull(uebersicht.knotenAnzahl);
        json.solutionCount = uebersicht.loesungsAnzahl;
        json.variableCount = uebersicht.variablenAnzahl;
        json.constraintCount = uebersicht.nebenbedingungenAnzahl;
        return json;
    }

    private static ConfigJson configJson() {
        ConfigJson json = new ConfigJson();
        json.materialWeight = Solver.config.gewichtMaterial;
        json.clusterWeight = Solver.config.gewichtCluster;
        json.betaBoundingBox = Solver.config.gewichtBoundingBox;
        json.maxClusterWidthX = Solver.config.maxClusterBreiteX;
        json.maxClusterWidthY = Solver.config.maxClusterBreiteY;
        json.maxClusterWidthZ = Solver.config.maxClusterBreiteZ;
        json.minWfsPerCluster = Solver.config.minWfsProAktivemCluster;
        json.minActiveClusters = Solver.config.minAktiveCluster;
        json.maxActiveClusters = Solver.config.maxAktiveCluster;
        json.minActiveMaterials = Solver.config.minAktiveMaterialien;
        json.maxActiveMaterials = Solver.config.maxAktiveMaterialien;
        json.timeLimitSeconds = Solver.config.zeitLimitSekunden;
        json.mipFocus = Solver.config.mipFokus;
        json.heuristics = Solver.config.heuristikAnteil;
        json.noRelHeurTime = Solver.config.noRelHeuristikZeit;
        json.useSharedShiftGroups = Solver.config.nutzeGemeinsameVerschiebegruppen;
        json.requiredMaterials = Solver.config.pflichtMaterialien;
        json.forbiddenMaterials = Solver.config.verboteneMaterialien;
        if (Solver.config.materialGewichteNachName != null && !Solver.config.materialGewichteNachName.isEmpty()) {
            json.materialWeightsByName = new LinkedHashMap<>(Solver.config.materialGewichteNachName);
        }
        return json;
    }

    private static ObjectiveJson objectiveJson(Solver.LoesungsUebersicht uebersicht) {
        ObjectiveJson json = new ObjectiveJson();
        json.materialCount = uebersicht.anzahlKatalogMaterialien;
        json.clusterCount = uebersicht.anzahlAktiveCluster;
        json.boundingBoxSumMm = wertOderNull(uebersicht.boundingBoxSummeMm);
        json.materialTerm = wertOderNull(uebersicht.materialTerm);
        json.clusterTerm = wertOderNull(uebersicht.clusterTerm);
        json.boundingBoxTerm = wertOderNull(uebersicht.boundingBoxTerm);
        json.totalFromParts = wertOderNull(uebersicht.zielwertAusAnteilen);
        json.materialWeights = materialGewichteJson(uebersicht);
        return json;
    }

    private static List<MaterialGewichtJson> materialGewichteJson(Solver.LoesungsUebersicht uebersicht) {
        List<MaterialGewichtJson> zeilen = new ArrayList<>();
        if (uebersicht.katalogMaterialGewichte == null || uebersicht.aktiveKatalogMaterialien == null) {
            return zeilen;
        }
        for (int materialIndex = 0; materialIndex < Solver.anzahlMaterialien; materialIndex++) {
            MaterialGewichtJson zeile = new MaterialGewichtJson();
            zeile.materialId = Solver.materialNamen[materialIndex];
            zeile.weight = uebersicht.katalogMaterialGewichte[materialIndex];
            zeile.active = uebersicht.aktiveKatalogMaterialien[materialIndex];
            zeile.term = zeile.active ? zeile.weight : 0.0;
            zeilen.add(zeile);
        }
        return zeilen;
    }

    private static void fuelleClusterBox(ClusterJson cluster, List<GewaehlteZuweisung> zuweisungen) {
        if (zuweisungen.isEmpty()) {
            cluster.extentX = 0.0;
            cluster.extentY = 0.0;
            cluster.extentZ = 0.0;
            cluster.boundingBoxSumMm = 0.0;
            cluster.maxExtentMm = 0.0;
            return;
        }

        double[] min = { Double.POSITIVE_INFINITY, Double.POSITIVE_INFINITY, Double.POSITIVE_INFINITY };
        double[] max = { Double.NEGATIVE_INFINITY, Double.NEGATIVE_INFINITY, Double.NEGATIVE_INFINITY };
        for (GewaehlteZuweisung zuweisung : zuweisungen) {
            for (int dimension = 0; dimension < 3; dimension++) {
                min[dimension] = Math.min(min[dimension], zuweisung.surfaceMin[dimension]);
                max[dimension] = Math.max(max[dimension], zuweisung.surfaceMax[dimension]);
            }
        }

        cluster.extentX = max[0] - min[0];
        cluster.extentY = max[1] - min[1];
        cluster.extentZ = max[2] - min[2];
        cluster.boundingBoxSumMm = cluster.extentX + cluster.extentY + cluster.extentZ;
        cluster.maxExtentMm = Math.max(cluster.extentX, Math.max(cluster.extentY, cluster.extentZ));
    }

    private static Double wertOderNull(double wert) {
        return Double.isNaN(wert) ? null : wert;
    }

    private static double[] flaechenGrenze(Preprocessing.Position position, boolean obereGrenze) {
        return new double[] {
                Solver.flaechenKoordinate(position, 0, obereGrenze),
                Solver.flaechenKoordinate(position, 1, obereGrenze),
                Solver.flaechenKoordinate(position, 2, obereGrenze),
        };
    }

    private static String format(double wert) {
        if (Double.isNaN(wert)) {
            return "n/a";
        }
        return String.format(java.util.Locale.US, "%.3f", wert);
    }

    private static String formatProzent(double wert) {
        if (Double.isNaN(wert)) {
            return "n/a";
        }
        return String.format(java.util.Locale.US, "%.2f%%", wert * 100.0);
    }

    static final class GewaehlteZuweisung {
        final int clusterIndex;
        final int positionIndex;
        final double x;
        final double y;
        final double z;
        final String materialName;
        final String shiftKey;
        final Double dx;
        final Double dy;
        final Double dz;
        final double[] surfaceMin;
        final double[] surfaceMax;

        GewaehlteZuweisung(int clusterIndex, int positionIndex, double x, double y, double z, String materialName,
                String shiftKey, Double dx, Double dy, Double dz, double[] surfaceMin, double[] surfaceMax) {
            this.clusterIndex = clusterIndex;
            this.positionIndex = positionIndex;
            this.x = x;
            this.y = y;
            this.z = z;
            this.materialName = materialName;
            this.shiftKey = shiftKey;
            this.dx = dx;
            this.dy = dy;
            this.dz = dz;
            this.surfaceMin = surfaceMin;
            this.surfaceMax = surfaceMax;
        }
    }

    private static final class LoesungsJson {
        @SerializedName("status")
        private String status;
        private SolverJson solver;
        private ConfigJson config;
        private ObjectiveJson objective;
        @SerializedName("assignments")
        private List<ZuweisungJson> zuweisungen;
        @SerializedName("clusters")
        private List<ClusterJson> cluster;
    }

    private static final class SolverJson {
        private int statusCode;
        private String statusName;
        private Double objectiveValue;
        private Double bestBound;
        private Double mipGap;
        private Double runtimeSeconds;
        private Double nodeCount;
        private int solutionCount;
        private int variableCount;
        private int constraintCount;
    }

    private static final class ConfigJson {
        private double materialWeight;
        private double clusterWeight;
        private double betaBoundingBox;
        private Double maxClusterWidthX;
        private Double maxClusterWidthY;
        private Double maxClusterWidthZ;
        private int minWfsPerCluster;
        private Integer minActiveClusters;
        private Integer maxActiveClusters;
        private Integer minActiveMaterials;
        private Integer maxActiveMaterials;
        private Double timeLimitSeconds;
        private Integer mipFocus;
        private Double heuristics;
        private Double noRelHeurTime;
        private boolean useSharedShiftGroups;
        private List<String> requiredMaterials;
        private List<String> forbiddenMaterials;
        private Map<String, Double> materialWeightsByName;
    }

    private static final class ObjectiveJson {
        private int materialCount;
        private int clusterCount;
        private Double boundingBoxSumMm;
        private Double materialTerm;
        private Double clusterTerm;
        private Double boundingBoxTerm;
        private Double totalFromParts;
        private List<MaterialGewichtJson> materialWeights;
    }

    private static final class MaterialGewichtJson {
        private String materialId;
        private double weight;
        private boolean active;
        private double term;
    }

    private static final class ZuweisungJson {
        private int wfIndex;
        private String wfName;
        private String shiftGroupId;
        private int clusterId;
        private int positionIndex;
        private String shiftKey;
        private Double dx;
        private Double dy;
        private Double dz;
        private String materialId;
        private double[] point;
        private double[] surfaceMin;
        private double[] surfaceMax;
    }

    private static final class ClusterJson {
        private int clusterId;
        private String materialId;
        private double extentX;
        private double extentY;
        private double extentZ;
        private double boundingBoxSumMm;
        private double maxExtentMm;
        private List<Integer> elements;
        private List<String> elementNames;
        private List<PositionJson> positionsByWf;
    }

    private static final class PositionJson {
        private int wfIndex;
        private int positionIndex;
        private String shiftKey;
        private double[] point;
        private double[] surfaceMin;
        private double[] surfaceMax;
    }
}

package Standalone.Best.ME;

import com.google.gson.Gson;
import com.google.gson.annotations.SerializedName;
import java.io.FileReader;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

public class Preprocessing {

    public static class Position {
        public double x, y, z;
        public String shiftKey;
        public Double dx, dy, dz;
        public Double surfaceMinX, surfaceMinY, surfaceMinZ;
        public Double surfaceMaxX, surfaceMaxY, surfaceMaxZ;

        public Position(double x, double y, double z) {
            this.x = x;
            this.y = y;
            this.z = z;
            this.shiftKey = "ORIGIN";
            this.dx = 0.0;
            this.dy = 0.0;
            this.dz = 0.0;
            this.surfaceMinX = x;
            this.surfaceMinY = y;
            this.surfaceMinZ = z;
            this.surfaceMaxX = x;
            this.surfaceMaxY = y;
            this.surfaceMaxZ = z;
        }
    }

    public static class WF {
        public String name;
        public String shiftGroupId;
        @SerializedName("positions")
        public List<Position> positionen;
        @SerializedName("possibleMaterials")
        public List<String> moeglicheMaterialien;

        public WF(String name, List<Position> positionen, List<String> moeglicheMaterialien) {
            this.name = name;
            this.positionen = positionen;
            this.moeglicheMaterialien = moeglicheMaterialien;
        }
    }

    public static class PaarRelationEingabe {
        @SerializedName("first")
        public Integer ersterIndex;
        @SerializedName("second")
        public Integer zweiterIndex;
        @SerializedName("firstName")
        public String ersterName;
        @SerializedName("secondName")
        public String zweiterName;
        @SerializedName("relation")
        public PaarRelation relation;
    }

    public static class ModelData {
        public int anzahlCluster;
        public int anzahlMaterialien;
        @SerializedName("materialNames")
        public String[] materialNamen;
        @SerializedName("wfList")
        public List<WF> wirkflaechen;
        @SerializedName("pairRelations")
        public List<PaarRelationEingabe> paarRelationenEingabe;
        @SerializedName("solverConfig")
        public SolverConfig config;
    }

    public static class PaarDiagnose {
        public int expliziteMustLinkPaare;
        public int expliziteCannotLinkPaare;
        public int materialUnvertraeglichePaare;
    }

    public static class MustLinkKomponente {
        public int komponentenId;
        public List<Integer> wfIndizes;
        public List<String> wfNamen;
        public int[] gemeinsameMaterialIndizes;
        public List<String> gemeinsameMaterialNamen;
    }

    public static class MaterialAbdeckungsCut {
        public int komponentenId;
        public int[] materialIndizes;
    }

    public static class Verschiebegruppe {
        public String gruppenId;
        public List<Integer> wfIndizes;
        public List<String> shiftKeys;
    }

    public enum PaarRelation {
        CANNOT_LINK, CAN_LINK, MUST_LINK
    }

    public static int anzahlCluster;
    public static int anzahlMaterialien;
    public static String[] materialNamen;
    public static List<WF> wirkflaechen;
    public static PaarRelation[][] paarRelationen;
    public static boolean[][] materialUnvertraeglicheMatrix;
    public static PaarDiagnose paarDiagnose;
    public static SolverConfig config;
    public static List<MustLinkKomponente> mustLinkKomponenten;
    public static List<Verschiebegruppe> verschiebegruppen;
    public static List<MaterialAbdeckungsCut> materialAbdeckungsCuts;
    public static int globaleMaterialUntergrenze;
    public static int minWfsProAktivemCluster;
    public static int maxMoeglicheAktiveCluster;
    public static int maxMoeglicheAktiveClusterImModell;

    public static void ladeDaten(String jsonPfad) {
        try (FileReader reader = new FileReader(jsonPfad)) {
            ModelData daten = new Gson().fromJson(reader, ModelData.class);
            ladeDaten(daten);
            System.out.println("Daten erfolgreich aus " + jsonPfad + " geladen.");
        } catch (Exception e) {
            System.err.println("Fehler beim Laden der JSON-Datei (" + jsonPfad + "): " + e.getMessage());
            throw new RuntimeException("Konnte Daten nicht laden. Programmabbruch.", e);
        }
    }

    public static void ladeDaten(ModelData daten) {
        if (daten == null) {
            throw new IllegalArgumentException("ModelData darf nicht null sein.");
        }

        anzahlCluster = daten.anzahlCluster;
        materialNamen = daten.materialNamen;
        anzahlMaterialien = daten.anzahlMaterialien > 0 ? daten.anzahlMaterialien
                : (materialNamen == null ? 0 : materialNamen.length);
        wirkflaechen = daten.wirkflaechen;
        uebernehmeConfig(daten.config);

        bauePaarMatrix(daten.paarRelationenEingabe);
        baueMustLinkKomponenten();
        baueVerschiebegruppen();
        bereiteMaterialSchrankenVor();
        markiereMaterialUnvertraeglichePaare();

        System.out.println("Paar-Relationen erfolgreich (" + wirkflaechen.size() + "x" + wirkflaechen.size()
                + ") erstellt. Explizit: MUST_LINK=" + paarDiagnose.expliziteMustLinkPaare
                + ", CANNOT_LINK=" + paarDiagnose.expliziteCannotLinkPaare + ".");
        System.out.println("MUST_LINK-Komponenten: " + mustLinkKomponenten.size());
        System.out.println("Gemeinsame Verschiebegruppen: " + verschiebegruppen.size());
        System.out.println("Mindest-WFs pro aktivem Cluster: " + minWfsProAktivemCluster);
        System.out.println("Max. aktive Cluster nach Mindestgroesse: " + maxMoeglicheAktiveCluster
                + " (im Modell wirksam: " + maxMoeglicheAktiveClusterImModell + ")");
        System.out.println("Material-Schrankendaten: MaterialAbdeckungsCuts=" + materialAbdeckungsCuts.size()
                + ", globale Untergrenze=" + globaleMaterialUntergrenze);
        System.out.println("Materialkompatibilitaet analysiert. Material-unvertraegliche Paare: "
                + paarDiagnose.materialUnvertraeglichePaare);
    }

    public static void uebernehmeConfig(SolverConfig neueConfig) {
        config = SolverConfig.normalisiert(neueConfig);
        minWfsProAktivemCluster = config.minWfsProAktivemCluster;
        berechneMaxMoeglicheAktiveCluster();
    }

    private static void berechneMaxMoeglicheAktiveCluster() {
        if (wirkflaechen == null || wirkflaechen.isEmpty()) {
            maxMoeglicheAktiveCluster = 0;
            maxMoeglicheAktiveClusterImModell = 0;
            return;
        }

        maxMoeglicheAktiveCluster = wirkflaechen.size() / minWfsProAktivemCluster;
        maxMoeglicheAktiveClusterImModell = Math.min(anzahlCluster, maxMoeglicheAktiveCluster);
    }

    public static void bauePaarMatrix(List<PaarRelationEingabe> eingaben) {
        int anzahlWfs = wirkflaechen.size();
        paarRelationen = new PaarRelation[anzahlWfs][anzahlWfs];
        paarDiagnose = new PaarDiagnose();

        for (int erster = 0; erster < anzahlWfs; erster++) {
            for (int zweiter = 0; zweiter < anzahlWfs; zweiter++) {
                paarRelationen[erster][zweiter] = PaarRelation.CAN_LINK;
            }
        }

        if (eingaben == null || eingaben.isEmpty()) {
            return;
        }

        Map<String, Integer> wfNameZuIndex = baueWfNameZuIndex();
        for (PaarRelationEingabe eingabe : eingaben) {
            if (eingabe == null || eingabe.relation == null) {
                continue;
            }

            int erster = findeWfIndex(eingabe.ersterIndex, eingabe.ersterName, wfNameZuIndex);
            int zweiter = findeWfIndex(eingabe.zweiterIndex, eingabe.zweiterName, wfNameZuIndex);
            if (erster == zweiter) {
                throw new IllegalArgumentException("PaarRelation darf keine Selbstkante sein: " + erster);
            }

            PaarRelation bisher = paarRelationen[erster][zweiter];
            PaarRelation neu = eingabe.relation;
            if (bisher != PaarRelation.CAN_LINK && bisher != neu) {
                throw new IllegalArgumentException(
                        "Widerspruechliche PaarRelation fuer " + wirkflaechen.get(erster).name + " / "
                                + wirkflaechen.get(zweiter).name + ": " + bisher + " vs. " + neu);
            }

            paarRelationen[erster][zweiter] = neu;
            paarRelationen[zweiter][erster] = neu;
        }

        zaehleExplizitePaarRelationen();
    }

    private static void baueMustLinkKomponenten() {
        int anzahlWfs = wirkflaechen.size();
        UnionFind unionFind = new UnionFind(anzahlWfs);

        for (int erster = 0; erster < anzahlWfs; erster++) {
            for (int zweiter = erster + 1; zweiter < anzahlWfs; zweiter++) {
                if (paarRelationen[erster][zweiter] == PaarRelation.MUST_LINK) {
                    unionFind.union(erster, zweiter);
                }
            }
        }

        Map<Integer, List<Integer>> nachWurzel = new HashMap<>();
        for (int wfIndex = 0; wfIndex < anzahlWfs; wfIndex++) {
            nachWurzel.computeIfAbsent(unionFind.find(wfIndex), key -> new ArrayList<>()).add(wfIndex);
        }

        Map<String, Integer> materialNameZuIndex = baueMaterialNameZuIndex();
        List<List<Integer>> gruppen = new ArrayList<>(nachWurzel.values());
        gruppen.sort((erste, zweite) -> Integer.compare(Collections.min(erste), Collections.min(zweite)));

        mustLinkKomponenten = new ArrayList<>(gruppen.size());

        for (int komponentenIndex = 0; komponentenIndex < gruppen.size(); komponentenIndex++) {
            List<Integer> wfIndizes = gruppen.get(komponentenIndex);
            MustLinkKomponente komponente = new MustLinkKomponente();
            komponente.komponentenId = komponentenIndex;
            komponente.wfIndizes = new ArrayList<>(wfIndizes);
            komponente.wfNamen = new ArrayList<>(wfIndizes.size());

            Set<String> gemeinsameMaterialien = null;
            for (int wfIndex : wfIndizes) {
                komponente.wfNamen.add(wirkflaechen.get(wfIndex).name);

                if (gemeinsameMaterialien == null) {
                    gemeinsameMaterialien = new HashSet<>(wirkflaechen.get(wfIndex).moeglicheMaterialien);
                } else {
                    gemeinsameMaterialien.retainAll(wirkflaechen.get(wfIndex).moeglicheMaterialien);
                }
            }

            if (gemeinsameMaterialien == null || gemeinsameMaterialien.isEmpty()) {
                throw new IllegalStateException(
                        "Unloesbare MUST_LINK-Komponente ohne gemeinsames Material: " + komponente.wfNamen);
            }

            List<String> sortierteMaterialien = new ArrayList<>(gemeinsameMaterialien);
            sortierteMaterialien.sort(String::compareTo);
            komponente.gemeinsameMaterialNamen = sortierteMaterialien;
            komponente.gemeinsameMaterialIndizes = new int[sortierteMaterialien.size()];
            for (int offset = 0; offset < sortierteMaterialien.size(); offset++) {
                Integer materialIndex = materialNameZuIndex.get(sortierteMaterialien.get(offset));
                if (materialIndex == null) {
                    throw new IllegalStateException("Unbekanntes Material in MUST_LINK-Komponente: "
                            + sortierteMaterialien.get(offset));
                }
                komponente.gemeinsameMaterialIndizes[offset] = materialIndex;
            }

            mustLinkKomponenten.add(komponente);
        }
    }

    private static void baueVerschiebegruppen() {
        Map<String, List<Integer>> nachGruppe = new LinkedHashMap<>();
        for (int wfIndex = 0; wfIndex < wirkflaechen.size(); wfIndex++) {
            String gruppenId = bereinigterText(wirkflaechen.get(wfIndex).shiftGroupId);
            if (gruppenId == null) {
                continue;
            }
            nachGruppe.computeIfAbsent(gruppenId, key -> new ArrayList<>()).add(wfIndex);
        }

        verschiebegruppen = new ArrayList<>();
        for (Map.Entry<String, List<Integer>> eintrag : nachGruppe.entrySet()) {
            if (eintrag.getValue().size() < 2) {
                continue;
            }

            Verschiebegruppe gruppe = new Verschiebegruppe();
            gruppe.gruppenId = eintrag.getKey();
            gruppe.wfIndizes = new ArrayList<>(eintrag.getValue());
            gruppe.shiftKeys = gemeinsameShiftKeysPruefen(gruppe.gruppenId, gruppe.wfIndizes);
            verschiebegruppen.add(gruppe);
        }
    }

    private static List<String> gemeinsameShiftKeysPruefen(String gruppenId, List<Integer> wfIndizes) {
        Map<String, String> referenz = null;
        for (int wfIndex : wfIndizes) {
            Map<String, String> shiftVektoren = shiftVektorenFuerWf(wfIndex);
            if (referenz == null) {
                referenz = shiftVektoren;
                continue;
            }
            if (!referenz.equals(shiftVektoren)) {
                throw new IllegalArgumentException("Verschiebegruppe " + gruppenId
                        + " hat unterschiedliche shiftKeys oder Shift-Vektoren. WF "
                        + wirkflaechen.get(wfIndex).name
                        + " besitzt " + shiftVektoren + ", erwartet " + referenz + ".");
            }
        }
        return new ArrayList<>(referenz == null ? Collections.emptySet() : referenz.keySet());
    }

    private static Map<String, String> shiftVektorenFuerWf(int wfIndex) {
        Map<String, String> shiftVektoren = new LinkedHashMap<>();
        List<Position> positionen = wirkflaechen.get(wfIndex).positionen;
        if (positionen == null || positionen.isEmpty()) {
            throw new IllegalArgumentException("WF ohne Positionen: " + wirkflaechen.get(wfIndex).name);
        }
        for (int positionIndex = 0; positionIndex < positionen.size(); positionIndex++) {
            Position position = positionen.get(positionIndex);
            String shiftKey = bereinigterText(position.shiftKey);
            if (shiftKey == null) {
                throw new IllegalArgumentException("WF " + wirkflaechen.get(wfIndex).name
                        + " in Verschiebegruppe braucht shiftKey an Position " + positionIndex + ".");
            }
            String vektor = shiftVektorText(position);
            if (shiftVektoren.put(shiftKey, vektor) != null) {
                throw new IllegalArgumentException("WF " + wirkflaechen.get(wfIndex).name
                        + " hat shiftKey doppelt: " + shiftKey);
            }
        }
        return shiftVektoren;
    }

    private static String shiftVektorText(Position position) {
        return rundeShift(position.dx) + "," + rundeShift(position.dy) + "," + rundeShift(position.dz);
    }

    private static String rundeShift(Double wert) {
        double zahl = wert == null ? 0.0 : wert;
        return String.format(java.util.Locale.US, "%.6f", zahl);
    }

    private static String bereinigterText(String text) {
        if (text == null) {
            return null;
        }
        String wert = text.trim();
        if (wert.isEmpty()) {
            return null;
        }
        return wert;
    }

    private static void markiereMaterialUnvertraeglichePaare() {
        int anzahlWfs = wirkflaechen.size();
        materialUnvertraeglicheMatrix = new boolean[anzahlWfs][anzahlWfs];
        paarDiagnose.materialUnvertraeglichePaare = 0;

        for (int erster = 0; erster < anzahlWfs; erster++) {
            for (int zweiter = erster + 1; zweiter < anzahlWfs; zweiter++) {
                boolean unvertraeglich = hatKeinGemeinsamesMaterial(wirkflaechen.get(erster),
                        wirkflaechen.get(zweiter));
                materialUnvertraeglicheMatrix[erster][zweiter] = unvertraeglich;
                materialUnvertraeglicheMatrix[zweiter][erster] = unvertraeglich;
                if (unvertraeglich) {
                    paarDiagnose.materialUnvertraeglichePaare++;
                }
            }
        }
    }

    private static void bereiteMaterialSchrankenVor() {
        materialAbdeckungsCuts = new ArrayList<>(mustLinkKomponenten.size());
        List<int[]> komponentenMaterialien = new ArrayList<>(mustLinkKomponenten.size());

        for (MustLinkKomponente komponente : mustLinkKomponenten) {
            MaterialAbdeckungsCut cut = new MaterialAbdeckungsCut();
            cut.komponentenId = komponente.komponentenId;
            cut.materialIndizes = komponente.gemeinsameMaterialIndizes.clone();
            materialAbdeckungsCuts.add(cut);
            komponentenMaterialien.add(cut.materialIndizes);
        }

        globaleMaterialUntergrenze = berechneGlobaleMaterialUntergrenze(komponentenMaterialien);
    }

    private static int berechneGlobaleMaterialUntergrenze(List<int[]> komponentenMaterialien) {
        if (anzahlMaterialien <= 0 || komponentenMaterialien.isEmpty()) {
            return 0;
        }

        komponentenMaterialien.sort(Comparator.comparingInt(materialien -> materialien.length));
        return sucheMaterialUntergrenze(komponentenMaterialien, new boolean[anzahlMaterialien], 0, 0,
                anzahlMaterialien + 1);
    }

    private static int sucheMaterialUntergrenze(List<int[]> komponentenMaterialien, boolean[] gewaehlteMaterialien,
            int startIndex, int genutzteAnzahl, int besteBekannteAnzahl) {
        if (genutzteAnzahl >= besteBekannteAnzahl) {
            return besteBekannteAnzahl;
        }

        int naechsteKomponente = ersteUngedeckteKomponente(komponentenMaterialien, gewaehlteMaterialien, startIndex);
        if (naechsteKomponente < 0) {
            return genutzteAnzahl;
        }

        int bestesErgebnis = besteBekannteAnzahl;
        for (int materialIndex : komponentenMaterialien.get(naechsteKomponente)) {
            boolean neuGewaehlt = !gewaehlteMaterialien[materialIndex];
            gewaehlteMaterialien[materialIndex] = true;
            bestesErgebnis = Math.min(bestesErgebnis, sucheMaterialUntergrenze(komponentenMaterialien,
                    gewaehlteMaterialien, naechsteKomponente + 1,
                    genutzteAnzahl + (neuGewaehlt ? 1 : 0), bestesErgebnis));
            if (neuGewaehlt) {
                gewaehlteMaterialien[materialIndex] = false;
            }
        }
        return bestesErgebnis;
    }

    private static int ersteUngedeckteKomponente(List<int[]> komponentenMaterialien, boolean[] gewaehlteMaterialien,
            int startIndex) {
        for (int komponentenIndex = startIndex; komponentenIndex < komponentenMaterialien.size(); komponentenIndex++) {
            boolean abgedeckt = false;
            for (int materialIndex : komponentenMaterialien.get(komponentenIndex)) {
                if (gewaehlteMaterialien[materialIndex]) {
                    abgedeckt = true;
                    break;
                }
            }
            if (!abgedeckt) {
                return komponentenIndex;
            }
        }
        return -1;
    }

    private static void zaehleExplizitePaarRelationen() {
        paarDiagnose.expliziteMustLinkPaare = 0;
        paarDiagnose.expliziteCannotLinkPaare = 0;

        for (int erster = 0; erster < wirkflaechen.size(); erster++) {
            for (int zweiter = erster + 1; zweiter < wirkflaechen.size(); zweiter++) {
                PaarRelation relation = paarRelationen[erster][zweiter];
                if (relation == PaarRelation.MUST_LINK) {
                    paarDiagnose.expliziteMustLinkPaare++;
                } else if (relation == PaarRelation.CANNOT_LINK) {
                    paarDiagnose.expliziteCannotLinkPaare++;
                }
            }
        }
    }

    private static Map<String, Integer> baueWfNameZuIndex() {
        Map<String, Integer> nachName = new HashMap<>();
        for (int index = 0; index < wirkflaechen.size(); index++) {
            nachName.put(wirkflaechen.get(index).name, index);
        }
        return nachName;
    }

    private static Map<String, Integer> baueMaterialNameZuIndex() {
        Map<String, Integer> nachName = new HashMap<>();
        if (materialNamen == null) {
            return nachName;
        }
        for (int materialIndex = 0; materialIndex < materialNamen.length; materialIndex++) {
            nachName.put(materialNamen[materialIndex], materialIndex);
        }
        return nachName;
    }

    private static int findeWfIndex(Integer index, String name, Map<String, Integer> wfNameZuIndex) {
        if (index != null) {
            if (index < 0 || index >= wirkflaechen.size()) {
                throw new IllegalArgumentException("WF-Index ausserhalb des gueltigen Bereichs: " + index);
            }
            return index;
        }

        if (name == null || name.isEmpty()) {
            throw new IllegalArgumentException("PaarRelation braucht Index oder Namen.");
        }

        Integer gefundenerIndex = wfNameZuIndex.get(name);
        if (gefundenerIndex == null) {
            throw new IllegalArgumentException("Unbekannter WF-Name in PaarRelation: " + name);
        }
        return gefundenerIndex;
    }

    private static boolean hatKeinGemeinsamesMaterial(WF erster, WF zweiter) {
        Set<String> materialienErster = new HashSet<>(erster.moeglicheMaterialien);
        for (String material : zweiter.moeglicheMaterialien) {
            if (materialienErster.contains(material)) {
                return false;
            }
        }
        return true;
    }

    private static final class UnionFind {
        private final int[] parent;
        private final int[] rank;

        private UnionFind(int size) {
            this.parent = new int[size];
            this.rank = new int[size];
            for (int index = 0; index < size; index++) {
                parent[index] = index;
            }
        }

        private int find(int index) {
            if (parent[index] != index) {
                parent[index] = find(parent[index]);
            }
            return parent[index];
        }

        private void union(int erster, int zweiter) {
            int wurzelErster = find(erster);
            int wurzelZweiter = find(zweiter);
            if (wurzelErster == wurzelZweiter) {
                return;
            }

            if (rank[wurzelErster] < rank[wurzelZweiter]) {
                parent[wurzelErster] = wurzelZweiter;
            } else if (rank[wurzelErster] > rank[wurzelZweiter]) {
                parent[wurzelZweiter] = wurzelErster;
            } else {
                parent[wurzelZweiter] = wurzelErster;
                rank[wurzelErster]++;
            }
        }
    }
}

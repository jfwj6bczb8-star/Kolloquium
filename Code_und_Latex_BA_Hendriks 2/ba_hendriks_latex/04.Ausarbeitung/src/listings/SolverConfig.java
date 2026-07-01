package Standalone.Best.ME;

import com.google.gson.Gson;
import com.google.gson.JsonParseException;
import com.google.gson.annotations.SerializedName;
import java.io.IOException;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public class SolverConfig {

    @SerializedName("betaBoundingBox")
    public Double gewichtBoundingBox;
    @SerializedName(value = "materialWeight", alternate = { "materialCatalogWeight" })
    public Double gewichtMaterial;
    @SerializedName(value = "materialWeightsByName", alternate = { "materialCostsByName", "materialWeights" })
    public Map<String, Double> materialGewichteNachName;
    @SerializedName(value = "clusterWeight", alternate = { "clusterActivationWeight", "fixedClusterCost" })
    public Double gewichtCluster;
    @SerializedName("maxClusterWidthX")
    public Double maxClusterBreiteX;
    @SerializedName("maxClusterWidthY")
    public Double maxClusterBreiteY;
    @SerializedName("maxClusterWidthZ")
    public Double maxClusterBreiteZ;

    @SerializedName("enableSymmetryBreaking")
    public Boolean nutzeSymmetrieBrechung;
    @SerializedName("enableSizeOrdering")
    public Boolean nutzeGroessenSortierung;
    @SerializedName("enableRepresentativeOrdering")
    public Boolean nutzeRepraesentantenSortierung;
    @SerializedName("addMaterialDerivedCannotLinkConstraints")
    public Boolean nutzeMaterialCannotLinkConstraints;

    @SerializedName("timeLimitSeconds")
    public Double zeitLimitSekunden;
    @SerializedName("mipFocus")
    public Integer mipFokus;
    @SerializedName("heuristics")
    public Double heuristikAnteil;
    @SerializedName("noRelHeurTime")
    public Double noRelHeuristikZeit;

    @SerializedName("enableMaterialCoverCuts")
    public Boolean nutzeMaterialAbdeckungsCuts;
    @SerializedName("enableGlobalMaterialLowerBound")
    public Boolean nutzeGlobaleMaterialUntergrenze;
    @SerializedName("enableUsageLinkingCuts")
    public Boolean nutzeNutzungsKopplungsCuts;
    @SerializedName("branchPriorityMaterialsAndClusters")
    public Boolean nutzeBranchPrioritaeten;
    @SerializedName("minWfsPerCluster")
    public Integer minWfsProAktivemCluster;
    @SerializedName(value = "minActiveClusters", alternate = { "minClusterCount", "minClusters" })
    public Integer minAktiveCluster;
    @SerializedName(value = "maxActiveClusters", alternate = { "maxClusterCount", "maxClusters" })
    public Integer maxAktiveCluster;
    @SerializedName(value = "minActiveMaterials", alternate = { "minMaterialCount", "minMaterials",
            "minCatalogMaterials" })
    public Integer minAktiveMaterialien;
    @SerializedName(value = "maxActiveMaterials", alternate = { "maxMaterialCount", "maxMaterials",
            "maxCatalogMaterials" })
    public Integer maxAktiveMaterialien;
    @SerializedName(value = "nutzeGemeinsameVerschiebegruppen", alternate = {
            "useSharedShiftGroups", "enableSharedShiftGroups" })
    public Boolean nutzeGemeinsameVerschiebegruppen;
    @SerializedName(value = "requiredMaterials", alternate = { "pflichtMaterialien", "requiredActiveMaterials" })
    public List<String> pflichtMaterialien;
    @SerializedName(value = "forbiddenMaterials", alternate = { "verboteneMaterialien",
            "forbiddenActiveMaterials" })
    public List<String> verboteneMaterialien;
    @SerializedName("exportModelLp")
    public Boolean exportiereLpModell;
    @SerializedName("modelExportPath")
    public String modellExportPfad;

    public static SolverConfig standard() {
        return new SolverConfig().normalisiert();
    }

    public static SolverConfig normalisiert(SolverConfig config) {
        return config == null ? standard() : config.normalisiert();
    }

    public SolverConfig normalisiert() {
        SolverConfig wert = new SolverConfig();
        wert.gewichtBoundingBox = gewichtBoundingBox != null ? gewichtBoundingBox : 1.0;
        wert.gewichtMaterial = gewichtMaterial != null ? gewichtMaterial : 25.0;
        wert.materialGewichteNachName = normalisiereMaterialGewichte(materialGewichteNachName);
        wert.gewichtCluster = gewichtCluster != null ? gewichtCluster : 400.0;
        wert.maxClusterBreiteX = maxClusterBreiteX;
        wert.maxClusterBreiteY = maxClusterBreiteY;
        wert.maxClusterBreiteZ = maxClusterBreiteZ;
        wert.nutzeSymmetrieBrechung = nutzeSymmetrieBrechung != null ? nutzeSymmetrieBrechung : true;
        wert.nutzeGroessenSortierung = nutzeGroessenSortierung != null ? nutzeGroessenSortierung : false;
        wert.nutzeRepraesentantenSortierung = nutzeRepraesentantenSortierung != null
                ? nutzeRepraesentantenSortierung
                : true;
        pruefeSymmetriebrechung(wert);
        wert.nutzeMaterialCannotLinkConstraints = nutzeMaterialCannotLinkConstraints != null
                ? nutzeMaterialCannotLinkConstraints
                : false;
        wert.zeitLimitSekunden = zeitLimitSekunden;
        wert.mipFokus = mipFokus;
        wert.heuristikAnteil = heuristikAnteil;
        wert.noRelHeuristikZeit = noRelHeuristikZeit;
        wert.nutzeMaterialAbdeckungsCuts = nutzeMaterialAbdeckungsCuts != null ? nutzeMaterialAbdeckungsCuts : true;
        wert.nutzeGlobaleMaterialUntergrenze = nutzeGlobaleMaterialUntergrenze != null
                ? nutzeGlobaleMaterialUntergrenze
                : true;
        wert.nutzeNutzungsKopplungsCuts = nutzeNutzungsKopplungsCuts != null ? nutzeNutzungsKopplungsCuts : true;
        wert.nutzeBranchPrioritaeten = nutzeBranchPrioritaeten != null ? nutzeBranchPrioritaeten : true;
        wert.minWfsProAktivemCluster = minWfsProAktivemCluster != null ? pruefeMinWfs(minWfsProAktivemCluster) : 2;
        wert.minAktiveCluster = pruefeNichtNegativ(minAktiveCluster, "minActiveClusters");
        wert.maxAktiveCluster = pruefeNichtNegativ(maxAktiveCluster, "maxActiveClusters");
        pruefeIntervall(wert.minAktiveCluster, wert.maxAktiveCluster, "aktive Cluster");
        wert.minAktiveMaterialien = pruefeNichtNegativ(minAktiveMaterialien, "minActiveMaterials");
        wert.maxAktiveMaterialien = pruefeNichtNegativ(maxAktiveMaterialien, "maxActiveMaterials");
        pruefeIntervall(wert.minAktiveMaterialien, wert.maxAktiveMaterialien, "aktive Materialien");
        wert.nutzeGemeinsameVerschiebegruppen = nutzeGemeinsameVerschiebegruppen != null
                ? nutzeGemeinsameVerschiebegruppen
                : true;
        wert.pflichtMaterialien = normalisiereMaterialListe(pflichtMaterialien);
        wert.verboteneMaterialien = normalisiereMaterialListe(verboteneMaterialien);
        pruefeMaterialListenKonflikt(wert.pflichtMaterialien, wert.verboteneMaterialien);
        wert.exportiereLpModell = exportiereLpModell != null ? exportiereLpModell : false;
        wert.modellExportPfad = modellExportPfad;
        return wert;
    }

    public static SolverConfig zusammenfuehren(SolverConfig basis, SolverConfig ueberschreibung) {
        SolverConfig ergebnis = new SolverConfig();
        kopiereNach(ergebnis, normalisiert(basis));
        if (ueberschreibung != null) {
            uebernehmeGesetzteWerte(ergebnis, ueberschreibung);
        }
        return ergebnis.normalisiert();
    }

    public static SolverConfig ausDateiLaden(String jsonPfad) {
        return ladeRohAusDatei(jsonPfad).normalisiert();
    }

    public static SolverConfig ueberschreibungAusDateiLaden(String jsonPfad) {
        return ladeRohAusDatei(jsonPfad);
    }

    private static SolverConfig ladeRohAusDatei(String jsonPfad) {
        if (jsonPfad == null || jsonPfad.isBlank()) {
            throw new IllegalArgumentException("Konfigurationspfad ist leer.");
        }
        Path pfad = Path.of(jsonPfad).toAbsolutePath().normalize();
        if (!Files.isRegularFile(pfad) || !Files.isReadable(pfad)) {
            throw new IllegalArgumentException("Konfigurationsdatei ist nicht lesbar: " + pfad);
        }
        try (Reader reader = Files.newBufferedReader(pfad, StandardCharsets.UTF_8)) {
            SolverConfig geladen = new Gson().fromJson(reader, SolverConfig.class);
            if (geladen == null) {
                throw new IllegalArgumentException("Konfigurationsdatei ist leer: " + pfad);
            }
            return geladen;
        } catch (JsonParseException e) {
            throw new IllegalArgumentException("Konfigurationsdatei ist kein gueltiges JSON: " + pfad, e);
        } catch (IOException e) {
            throw new IllegalArgumentException("Konnte Solver-Konfiguration nicht laden: " + pfad, e);
        }
    }

    public Double maxClusterBreite(int dimension) {
        if (dimension == 0) {
            return maxClusterBreiteX;
        }
        if (dimension == 1) {
            return maxClusterBreiteY;
        }
        return maxClusterBreiteZ;
    }

    public double gewichtFuerMaterial(String materialName) {
        if (materialName != null && materialGewichteNachName != null) {
            Double gewicht = materialGewichteNachName.get(materialName.trim());
            if (gewicht != null) {
                return gewicht;
            }
        }
        return gewichtMaterial;
    }

    private static void kopiereNach(SolverConfig ziel, SolverConfig quelle) {
        ziel.gewichtBoundingBox = quelle.gewichtBoundingBox;
        ziel.gewichtMaterial = quelle.gewichtMaterial;
        ziel.materialGewichteNachName = normalisiereMaterialGewichte(quelle.materialGewichteNachName);
        ziel.gewichtCluster = quelle.gewichtCluster;
        ziel.maxClusterBreiteX = quelle.maxClusterBreiteX;
        ziel.maxClusterBreiteY = quelle.maxClusterBreiteY;
        ziel.maxClusterBreiteZ = quelle.maxClusterBreiteZ;
        ziel.nutzeSymmetrieBrechung = quelle.nutzeSymmetrieBrechung;
        ziel.nutzeGroessenSortierung = quelle.nutzeGroessenSortierung;
        ziel.nutzeRepraesentantenSortierung = quelle.nutzeRepraesentantenSortierung;
        ziel.nutzeMaterialCannotLinkConstraints = quelle.nutzeMaterialCannotLinkConstraints;
        ziel.zeitLimitSekunden = quelle.zeitLimitSekunden;
        ziel.mipFokus = quelle.mipFokus;
        ziel.heuristikAnteil = quelle.heuristikAnteil;
        ziel.noRelHeuristikZeit = quelle.noRelHeuristikZeit;
        ziel.nutzeMaterialAbdeckungsCuts = quelle.nutzeMaterialAbdeckungsCuts;
        ziel.nutzeGlobaleMaterialUntergrenze = quelle.nutzeGlobaleMaterialUntergrenze;
        ziel.nutzeNutzungsKopplungsCuts = quelle.nutzeNutzungsKopplungsCuts;
        ziel.nutzeBranchPrioritaeten = quelle.nutzeBranchPrioritaeten;
        ziel.minWfsProAktivemCluster = quelle.minWfsProAktivemCluster;
        ziel.minAktiveCluster = quelle.minAktiveCluster;
        ziel.maxAktiveCluster = quelle.maxAktiveCluster;
        ziel.minAktiveMaterialien = quelle.minAktiveMaterialien;
        ziel.maxAktiveMaterialien = quelle.maxAktiveMaterialien;
        ziel.nutzeGemeinsameVerschiebegruppen = quelle.nutzeGemeinsameVerschiebegruppen;
        ziel.pflichtMaterialien = normalisiereMaterialListe(quelle.pflichtMaterialien);
        ziel.verboteneMaterialien = normalisiereMaterialListe(quelle.verboteneMaterialien);
        ziel.exportiereLpModell = quelle.exportiereLpModell;
        ziel.modellExportPfad = quelle.modellExportPfad;
    }

    private static void uebernehmeGesetzteWerte(SolverConfig ziel, SolverConfig quelle) {
        if (quelle.gewichtBoundingBox != null) {
            ziel.gewichtBoundingBox = quelle.gewichtBoundingBox;
        }
        if (quelle.gewichtMaterial != null) {
            ziel.gewichtMaterial = quelle.gewichtMaterial;
        }
        if (quelle.materialGewichteNachName != null) {
            ziel.materialGewichteNachName = normalisiereMaterialGewichte(quelle.materialGewichteNachName);
        }
        if (quelle.gewichtCluster != null) {
            ziel.gewichtCluster = quelle.gewichtCluster;
        }
        if (quelle.maxClusterBreiteX != null) {
            ziel.maxClusterBreiteX = quelle.maxClusterBreiteX;
        }
        if (quelle.maxClusterBreiteY != null) {
            ziel.maxClusterBreiteY = quelle.maxClusterBreiteY;
        }
        if (quelle.maxClusterBreiteZ != null) {
            ziel.maxClusterBreiteZ = quelle.maxClusterBreiteZ;
        }
        if (quelle.nutzeSymmetrieBrechung != null) {
            ziel.nutzeSymmetrieBrechung = quelle.nutzeSymmetrieBrechung;
        }
        if (quelle.nutzeGroessenSortierung != null) {
            ziel.nutzeGroessenSortierung = quelle.nutzeGroessenSortierung;
        }
        if (quelle.nutzeRepraesentantenSortierung != null) {
            ziel.nutzeRepraesentantenSortierung = quelle.nutzeRepraesentantenSortierung;
        }
        if (quelle.nutzeMaterialCannotLinkConstraints != null) {
            ziel.nutzeMaterialCannotLinkConstraints = quelle.nutzeMaterialCannotLinkConstraints;
        }
        if (quelle.zeitLimitSekunden != null) {
            ziel.zeitLimitSekunden = quelle.zeitLimitSekunden;
        }
        if (quelle.mipFokus != null) {
            ziel.mipFokus = quelle.mipFokus;
        }
        if (quelle.heuristikAnteil != null) {
            ziel.heuristikAnteil = quelle.heuristikAnteil;
        }
        if (quelle.noRelHeuristikZeit != null) {
            ziel.noRelHeuristikZeit = quelle.noRelHeuristikZeit;
        }
        if (quelle.nutzeMaterialAbdeckungsCuts != null) {
            ziel.nutzeMaterialAbdeckungsCuts = quelle.nutzeMaterialAbdeckungsCuts;
        }
        if (quelle.nutzeGlobaleMaterialUntergrenze != null) {
            ziel.nutzeGlobaleMaterialUntergrenze = quelle.nutzeGlobaleMaterialUntergrenze;
        }
        if (quelle.nutzeNutzungsKopplungsCuts != null) {
            ziel.nutzeNutzungsKopplungsCuts = quelle.nutzeNutzungsKopplungsCuts;
        }
        if (quelle.nutzeBranchPrioritaeten != null) {
            ziel.nutzeBranchPrioritaeten = quelle.nutzeBranchPrioritaeten;
        }
        if (quelle.minWfsProAktivemCluster != null) {
            ziel.minWfsProAktivemCluster = quelle.minWfsProAktivemCluster;
        }
        if (quelle.minAktiveCluster != null) {
            ziel.minAktiveCluster = quelle.minAktiveCluster;
        }
        if (quelle.maxAktiveCluster != null) {
            ziel.maxAktiveCluster = quelle.maxAktiveCluster;
        }
        if (quelle.minAktiveMaterialien != null) {
            ziel.minAktiveMaterialien = quelle.minAktiveMaterialien;
        }
        if (quelle.maxAktiveMaterialien != null) {
            ziel.maxAktiveMaterialien = quelle.maxAktiveMaterialien;
        }
        if (quelle.nutzeGemeinsameVerschiebegruppen != null) {
            ziel.nutzeGemeinsameVerschiebegruppen = quelle.nutzeGemeinsameVerschiebegruppen;
        }
        if (quelle.pflichtMaterialien != null) {
            ziel.pflichtMaterialien = normalisiereMaterialListe(quelle.pflichtMaterialien);
        }
        if (quelle.verboteneMaterialien != null) {
            ziel.verboteneMaterialien = normalisiereMaterialListe(quelle.verboteneMaterialien);
        }
        if (quelle.exportiereLpModell != null) {
            ziel.exportiereLpModell = quelle.exportiereLpModell;
        }
        if (quelle.modellExportPfad != null) {
            ziel.modellExportPfad = quelle.modellExportPfad;
        }
    }

    private static int pruefeMinWfs(int wert) {
        if (wert < 1) {
            throw new IllegalArgumentException("minWfsPerCluster muss mindestens 1 sein.");
        }
        return wert;
    }

    private static void pruefeSymmetriebrechung(SolverConfig wert) {
        if (Boolean.TRUE.equals(wert.nutzeSymmetrieBrechung)
                && Boolean.TRUE.equals(wert.nutzeGroessenSortierung)
                && Boolean.TRUE.equals(wert.nutzeRepraesentantenSortierung)) {
            throw new IllegalArgumentException(
                    "enableSizeOrdering und enableRepresentativeOrdering duerfen nicht gleichzeitig aktiv sein.");
        }
    }

    private static Integer pruefeNichtNegativ(Integer wert, String name) {
        if (wert == null) {
            return null;
        }
        if (wert < 0) {
            throw new IllegalArgumentException(name + " darf nicht negativ sein.");
        }
        return wert;
    }

    private static void pruefeIntervall(Integer minimum, Integer maximum, String name) {
        if (minimum != null && maximum != null && minimum > maximum) {
            throw new IllegalArgumentException("Minimum fuer " + name + " darf nicht groesser als Maximum sein.");
        }
    }

    private static void pruefeMaterialListenKonflikt(List<String> pflicht, List<String> verboten) {
        for (String material : pflicht) {
            if (verboten.contains(material)) {
                throw new IllegalArgumentException(
                        "Material darf nicht zugleich Pflicht und verboten sein: " + material);
            }
        }
    }

    private static List<String> normalisiereMaterialListe(List<String> materialien) {
        List<String> ergebnis = new ArrayList<>();
        if (materialien == null) {
            return ergebnis;
        }
        for (String material : materialien) {
            if (material == null) {
                continue;
            }
            String name = material.trim();
            if (!name.isEmpty() && !ergebnis.contains(name)) {
                ergebnis.add(name);
            }
        }
        return ergebnis;
    }

    private static Map<String, Double> normalisiereMaterialGewichte(Map<String, Double> gewichte) {
        Map<String, Double> ergebnis = new LinkedHashMap<>();
        if (gewichte == null) {
            return ergebnis;
        }
        for (Map.Entry<String, Double> eintrag : gewichte.entrySet()) {
            if (eintrag.getKey() == null || eintrag.getValue() == null) {
                continue;
            }
            String material = eintrag.getKey().trim();
            if (!material.isEmpty()) {
                ergebnis.put(material, eintrag.getValue());
            }
        }
        return ergebnis;
    }
}

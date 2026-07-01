package Standalone.Best.ME;

import com.gurobi.gurobi.GRB;
import com.gurobi.gurobi.GRBEnv;
import com.gurobi.gurobi.GRBException;
import com.gurobi.gurobi.GRBLinExpr;
import com.gurobi.gurobi.GRBModel;
import com.gurobi.gurobi.GRBVar;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class Solver {

    static final int ANZAHL_DIMENSIONEN = 3;
    static final String[] ACHS_NAMEN = { "X", "Y", "Z" };
    private static final Path AUSGABE_VERZEICHNIS = Path.of("Output").toAbsolutePath().normalize();
    private static final Path GUROBI_LOG_PFAD = AUSGABE_VERZEICHNIS.resolve("optimization.log");
    private static final Path STANDARD_MODELL_EXPORT_PFAD = AUSGABE_VERZEICHNIS.resolve("model.lp");

    static GRBModel gurobiModell;

    static int anzahlCluster;
    static int anzahlMaterialien;
    static String[] materialNamen;
    static List<Preprocessing.WF> wirkflaechen;
    static Preprocessing.PaarRelation[][] paarRelationen;
    static boolean[][] materialUnvertraeglicheMatrix;
    static List<Preprocessing.MaterialAbdeckungsCut> materialAbdeckungsCuts;
    static List<Preprocessing.Verschiebegruppe> verschiebegruppen;
    static int globaleMaterialUntergrenze;
    static int minWfsProAktivemCluster;
    static SolverConfig config;

    static GRBVar[] materialImKatalog;
    static GRBVar[] clusterAktiv;
    static GRBVar[][] clusterHatMaterial;
    static GRBVar[][] wfInCluster;
    static GRBVar[][][] positionInClusterGewaehlt;

    static int[][] kompatibleMaterialIndizes;
    static KoordinatenGrenzen koordinatenGrenzen;

    static SolverLauf loese(SolverConfig configOverride, boolean optimize) {
        uebernehmePreprocessingDaten(configOverride);

        LoesungsUebersicht uebersicht = new LoesungsUebersicht();

        GRBEnv env = null;
        try {
            erstelleOutputOrdner();
            env = new GRBEnv(true);
            env.set("LogFile", GUROBI_LOG_PFAD.toString());
            env.start();

            gurobiModell = new GRBModel(env);
            gurobiModell.set(GRB.StringAttr.ModelName, "WFCluster_BoundingBox");
            setzeSolverParameter();

            erstelleEntscheidungsvariablen();
            baueZuweisungsNebenbedingungen();
            bauePaarNebenbedingungen();
            baueGemeinsameVerschiebegruppen();
            baueMaterialNebenbedingungen();
            baueSchrankenCuts();
            baueSymmetrieBrechung();

            Raumkosten raumkosten = baueRaumkosten();
            setzeZielfunktion(raumkosten);
            setzeBranchPrioritaeten();

            gurobiModell.update();
            exportiereModellFallsGewuenscht();

            if (!optimize) {
                uebersicht.statusName = "MODEL_BUILT";
                return new SolverLauf(env, gurobiModell, uebersicht);
            }

            gurobiModell.optimize();
            return new SolverLauf(env, gurobiModell, uebersicht);
        } catch (GRBException e) {
            sicherFreigeben(gurobiModell);
            sicherFreigeben(env);
            gurobiModell = null;
            throw new RuntimeException("Gurobi Fehler Code: " + e.getErrorCode() + ". " + e.getMessage(), e);
        } catch (RuntimeException e) {
            sicherFreigeben(gurobiModell);
            sicherFreigeben(env);
            gurobiModell = null;
            throw e;
        }
    }

    private static void uebernehmePreprocessingDaten(SolverConfig configOverride) {
        config = SolverConfig.normalisiert(configOverride != null ? configOverride : Preprocessing.config);
        Preprocessing.uebernehmeConfig(config);

        anzahlCluster = Preprocessing.anzahlCluster;
        anzahlMaterialien = Preprocessing.anzahlMaterialien;
        materialNamen = Preprocessing.materialNamen;
        wirkflaechen = Preprocessing.wirkflaechen;
        paarRelationen = Preprocessing.paarRelationen;
        materialUnvertraeglicheMatrix = Preprocessing.materialUnvertraeglicheMatrix;
        materialAbdeckungsCuts = Preprocessing.materialAbdeckungsCuts;
        verschiebegruppen = Preprocessing.verschiebegruppen;
        globaleMaterialUntergrenze = Preprocessing.globaleMaterialUntergrenze;
        minWfsProAktivemCluster = Preprocessing.minWfsProAktivemCluster;
        if (wirkflaechen == null || wirkflaechen.isEmpty()) {
            throw new IllegalArgumentException("Keine WFs geladen.");
        }
        kompatibleMaterialIndizes = berechneKompatibleMaterialien();
        koordinatenGrenzen = berechneKoordinatenGrenzen();
    }

    private static void setzeSolverParameter() throws GRBException {
        if (config.zeitLimitSekunden != null) {
            gurobiModell.set(GRB.DoubleParam.TimeLimit, config.zeitLimitSekunden);
        }
        if (config.mipFokus != null) {
            gurobiModell.set(GRB.IntParam.MIPFocus, config.mipFokus);
        }
        if (config.heuristikAnteil != null) {
            gurobiModell.set(GRB.DoubleParam.Heuristics, config.heuristikAnteil);
        }
        if (config.noRelHeuristikZeit != null) {
            gurobiModell.set(GRB.DoubleParam.NoRelHeurTime, config.noRelHeuristikZeit);
        }
    }

    private static void exportiereModellFallsGewuenscht() throws GRBException {
        if (!Boolean.TRUE.equals(config.exportiereLpModell)) {
            return;
        }

        Path ziel = modellExportPfad();
        Path parent = ziel.getParent();
        if (parent != null) {
            erstelleVerzeichnis(parent, "Modell-Export-Verzeichnis");
        }
        gurobiModell.write(ziel.toString());
        System.out.println("LP-Modell exportiert nach " + ziel);
    }

    private static Path modellExportPfad() {
        if (config.modellExportPfad == null || config.modellExportPfad.isBlank()) {
            return STANDARD_MODELL_EXPORT_PFAD;
        }
        return Path.of(config.modellExportPfad).toAbsolutePath().normalize();
    }

    private static void erstelleEntscheidungsvariablen() throws GRBException {
        int anzahlWfs = wirkflaechen.size();

        materialImKatalog = new GRBVar[anzahlMaterialien];
        for (int materialIndex = 0; materialIndex < anzahlMaterialien; materialIndex++) {
            materialImKatalog[materialIndex] = gurobiModell.addVar(0.0, 1.0, 0.0, GRB.BINARY,
                    "Catalog_" + materialNamen[materialIndex]);
        }

        clusterAktiv = new GRBVar[anzahlCluster];
        for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
            clusterAktiv[clusterIndex] = gurobiModell.addVar(0.0, 1.0, 0.0, GRB.BINARY,
                    "ClusterActive_" + clusterIndex);
        }

        clusterHatMaterial = new GRBVar[anzahlCluster][anzahlMaterialien];
        for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
            for (int materialIndex = 0; materialIndex < anzahlMaterialien; materialIndex++) {
                clusterHatMaterial[clusterIndex][materialIndex] = gurobiModell.addVar(0.0, 1.0, 0.0, GRB.BINARY,
                        "Cluster" + clusterIndex + "_Material_" + materialNamen[materialIndex]);
            }
        }

        wfInCluster = new GRBVar[anzahlWfs][anzahlCluster];
        for (int wfIndex = 0; wfIndex < anzahlWfs; wfIndex++) {
            for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
                wfInCluster[wfIndex][clusterIndex] = gurobiModell.addVar(0.0, 1.0, 0.0, GRB.CONTINUOUS,
                        "Assign_" + wfIndex + "_C" + clusterIndex);
            }
        }

        positionInClusterGewaehlt = new GRBVar[anzahlWfs][anzahlCluster][];
        for (int wfIndex = 0; wfIndex < anzahlWfs; wfIndex++) {
            int anzahlPositionen = wirkflaechen.get(wfIndex).positionen.size();
            for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
                positionInClusterGewaehlt[wfIndex][clusterIndex] = new GRBVar[anzahlPositionen];
                for (int positionIndex = 0; positionIndex < anzahlPositionen; positionIndex++) {
                    positionInClusterGewaehlt[wfIndex][clusterIndex][positionIndex] = gurobiModell.addVar(0.0, 1.0, 0.0,
                            GRB.BINARY, "Y_" + wfIndex + "_C" + clusterIndex + "_P" + positionIndex);
                }
            }
        }
    }

    private static void baueZuweisungsNebenbedingungen() throws GRBException {
        int anzahlWfs = wirkflaechen.size();

        for (int wfIndex = 0; wfIndex < anzahlWfs; wfIndex++) {
            GRBLinExpr genauEinePosition = new GRBLinExpr();
            for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
                for (GRBVar yVar : positionInClusterGewaehlt[wfIndex][clusterIndex]) {
                    genauEinePosition.addTerm(1.0, yVar);
                }
            }
            gurobiModell.addConstr(genauEinePosition, GRB.EQUAL, 1.0, "AssignExactlyOnce_" + wfIndex);
        }

        for (int wfIndex = 0; wfIndex < anzahlWfs; wfIndex++) {
            for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
                GRBLinExpr zuweisungZuCluster = new GRBLinExpr();
                for (GRBVar yVar : positionInClusterGewaehlt[wfIndex][clusterIndex]) {
                    zuweisungZuCluster.addTerm(1.0, yVar);
                }
                gurobiModell.addConstr(wfInCluster[wfIndex][clusterIndex], GRB.EQUAL, zuweisungZuCluster,
                        "DeriveX_" + wfIndex + "_C" + clusterIndex);
            }
        }

        for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
            GRBLinExpr zugewieseneWfs = new GRBLinExpr();
            for (int wfIndex = 0; wfIndex < anzahlWfs; wfIndex++) {
                zugewieseneWfs.addTerm(1.0, wfInCluster[wfIndex][clusterIndex]);
            }
            zugewieseneWfs.addTerm(-minWfsProAktivemCluster, clusterAktiv[clusterIndex]);
            gurobiModell.addConstr(zugewieseneWfs, GRB.GREATER_EQUAL, 0.0,
                    "MinZweiWF_" + clusterIndex);
        }

        baueAktiveClusterAnzahlNebenbedingungen();
    }

    private static void baueAktiveClusterAnzahlNebenbedingungen() throws GRBException {
        if (config.minAktiveCluster == null && config.maxAktiveCluster == null) {
            return;
        }

        GRBLinExpr aktiveCluster = new GRBLinExpr();
        for (GRBVar variable : clusterAktiv) {
            aktiveCluster.addTerm(1.0, variable);
        }
        if (config.minAktiveCluster != null) {
            gurobiModell.addConstr(aktiveCluster, GRB.GREATER_EQUAL, config.minAktiveCluster,
                    "MinActiveClusters");
        }
        if (config.maxAktiveCluster != null) {
            gurobiModell.addConstr(aktiveCluster, GRB.LESS_EQUAL, config.maxAktiveCluster,
                    "MaxActiveClusters");
        }
    }

    private static void bauePaarNebenbedingungen() throws GRBException {
        for (int erster = 0; erster < wirkflaechen.size(); erster++) {
            for (int zweiter = erster + 1; zweiter < wirkflaechen.size(); zweiter++) {
                Preprocessing.PaarRelation relation = paarRelationen[erster][zweiter];
                switch (relation) {
                    case MUST_LINK -> baueMustLinkNebenbedingungen(erster, zweiter);
                    case CANNOT_LINK -> baueCannotLinkNebenbedingungen("CannotLink", erster, zweiter);
                    default -> {
                        if (materialUnvertraeglicheMatrix[erster][zweiter]
                                && config.nutzeMaterialCannotLinkConstraints) {
                            baueCannotLinkNebenbedingungen("MaterialCannotLink", erster, zweiter);
                        }
                    }
                }
            }
        }
    }

    private static void baueMustLinkNebenbedingungen(int erster, int zweiter) throws GRBException {
        for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
            gurobiModell.addConstr(wfInCluster[erster][clusterIndex], GRB.EQUAL,
                    wfInCluster[zweiter][clusterIndex],
                    "MustLink_" + erster + "_" + zweiter + "_C" + clusterIndex);
        }
    }

    private static void baueCannotLinkNebenbedingungen(String name, int erster, int zweiter) throws GRBException {
        for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
            GRBLinExpr nichtZusammen = new GRBLinExpr();
            nichtZusammen.addTerm(1.0, wfInCluster[erster][clusterIndex]);
            nichtZusammen.addTerm(1.0, wfInCluster[zweiter][clusterIndex]);
            gurobiModell.addConstr(nichtZusammen, GRB.LESS_EQUAL, 1.0,
                    name + "_" + erster + "_" + zweiter + "_C" + clusterIndex);
        }
    }

    private static void baueGemeinsameVerschiebegruppen() throws GRBException {
        if (!config.nutzeGemeinsameVerschiebegruppen || verschiebegruppen == null) {
            return;
        }

        for (Preprocessing.Verschiebegruppe gruppe : verschiebegruppen) {
            if (gruppe.wfIndizes.size() < 2) {
                continue;
            }
            int referenzWf = gruppe.wfIndizes.get(0);
            for (int offset = 1; offset < gruppe.wfIndizes.size(); offset++) {
                int wfIndex = gruppe.wfIndizes.get(offset);
                for (String shiftKey : gruppe.shiftKeys) {
                    GRBLinExpr gleicheVerschiebung = new GRBLinExpr();
                    fuegeShiftTermeHinzu(gleicheVerschiebung, wfIndex, shiftKey, 1.0);
                    fuegeShiftTermeHinzu(gleicheVerschiebung, referenzWf, shiftKey, -1.0);
                    gurobiModell.addConstr(gleicheVerschiebung, GRB.EQUAL, 0.0,
                            "SameShift_" + gruppe.gruppenId + "_WF" + wfIndex + "_" + shiftKey);
                }
            }
        }
    }

    private static void fuegeShiftTermeHinzu(GRBLinExpr expr, int wfIndex, String shiftKey, double faktor) {
        for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
            for (int positionIndex = 0; positionIndex < wirkflaechen.get(wfIndex).positionen.size(); positionIndex++) {
                Preprocessing.Position position = wirkflaechen.get(wfIndex).positionen.get(positionIndex);
                if (shiftKey.equals(position.shiftKey)) {
                    expr.addTerm(faktor, positionInClusterGewaehlt[wfIndex][clusterIndex][positionIndex]);
                }
            }
        }
    }

    private static void baueMaterialNebenbedingungen() throws GRBException {
        for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
            GRBLinExpr gewaehltesMaterial = new GRBLinExpr();
            for (int materialIndex = 0; materialIndex < anzahlMaterialien; materialIndex++) {
                gewaehltesMaterial.addTerm(1.0, clusterHatMaterial[clusterIndex][materialIndex]);
                gurobiModell.addConstr(clusterHatMaterial[clusterIndex][materialIndex], GRB.LESS_EQUAL,
                        materialImKatalog[materialIndex], "CatalogLink_C" + clusterIndex + "_M" + materialIndex);
            }
            gurobiModell.addConstr(gewaehltesMaterial, GRB.EQUAL, clusterAktiv[clusterIndex],
                    "OneMaterialIfActive_" + clusterIndex);
        }

        baueGlobaleMaterialNutzung();

        for (int wfIndex = 0; wfIndex < wirkflaechen.size(); wfIndex++) {
            for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
                GRBLinExpr kompatibleMaterialien = new GRBLinExpr();
                for (int materialIndex : kompatibleMaterialIndizes[wfIndex]) {
                    kompatibleMaterialien.addTerm(1.0, clusterHatMaterial[clusterIndex][materialIndex]);
                }
                gurobiModell.addConstr(wfInCluster[wfIndex][clusterIndex], GRB.LESS_EQUAL, kompatibleMaterialien,
                        "MaterialCompat_" + wfIndex + "_C" + clusterIndex);
            }
        }

        for (String materialName : config.pflichtMaterialien) {
            int materialIndex = materialIndex(materialName);
            gurobiModell.addConstr(materialImKatalog[materialIndex], GRB.EQUAL, 1.0,
                    "RequiredMaterial_" + materialName);
        }
        for (String materialName : config.verboteneMaterialien) {
            int materialIndex = materialIndex(materialName);
            gurobiModell.addConstr(materialImKatalog[materialIndex], GRB.EQUAL, 0.0,
                    "ForbiddenMaterial_" + materialName);
        }

        baueAktiveMaterialAnzahlNebenbedingungen();
    }

    private static void baueGlobaleMaterialNutzung() throws GRBException {
        for (int materialIndex = 0; materialIndex < anzahlMaterialien; materialIndex++) {
            GRBLinExpr nutzungInClustern = new GRBLinExpr();
            for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
                nutzungInClustern.addTerm(1.0, clusterHatMaterial[clusterIndex][materialIndex]);
            }
            nutzungInClustern.addTerm(-1.0, materialImKatalog[materialIndex]);
            gurobiModell.addConstr(nutzungInClustern, GRB.GREATER_EQUAL, 0.0,
                    "MaterialUsed_M" + materialIndex);
        }
    }

    private static void baueAktiveMaterialAnzahlNebenbedingungen() throws GRBException {
        if (config.minAktiveMaterialien == null && config.maxAktiveMaterialien == null) {
            return;
        }

        GRBLinExpr aktiveMaterialien = new GRBLinExpr();
        for (GRBVar variable : materialImKatalog) {
            aktiveMaterialien.addTerm(1.0, variable);
        }
        if (config.minAktiveMaterialien != null) {
            gurobiModell.addConstr(aktiveMaterialien, GRB.GREATER_EQUAL, config.minAktiveMaterialien,
                    "MinActiveMaterials");
        }
        if (config.maxAktiveMaterialien != null) {
            gurobiModell.addConstr(aktiveMaterialien, GRB.LESS_EQUAL, config.maxAktiveMaterialien,
                    "MaxActiveMaterials");
        }
    }

    private static void baueSchrankenCuts() throws GRBException {
        if (config.nutzeMaterialAbdeckungsCuts) {
            for (Preprocessing.MaterialAbdeckungsCut cut : materialAbdeckungsCuts) {
                GRBLinExpr materialAbdeckung = new GRBLinExpr();
                for (int materialIndex : cut.materialIndizes) {
                    materialAbdeckung.addTerm(1.0, materialImKatalog[materialIndex]);
                }
                gurobiModell.addConstr(materialAbdeckung, GRB.GREATER_EQUAL, 1.0,
                        "MaterialAbdeckung_Component_" + cut.komponentenId);
            }
        }

        if (config.nutzeGlobaleMaterialUntergrenze) {
            if (globaleMaterialUntergrenze > 0) {
                GRBLinExpr untergrenze = new GRBLinExpr();
                for (GRBVar materialVariable : materialImKatalog) {
                    untergrenze.addTerm(1.0, materialVariable);
                }
                gurobiModell.addConstr(untergrenze, GRB.GREATER_EQUAL, globaleMaterialUntergrenze,
                        "GlobalMaterialLowerBound");
            }
        }

        if (config.nutzeNutzungsKopplungsCuts) {
            for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
                for (int materialIndex = 0; materialIndex < anzahlMaterialien; materialIndex++) {
                    GRBLinExpr kompatibleNutzung = new GRBLinExpr();
                    for (int wfIndex = 0; wfIndex < wirkflaechen.size(); wfIndex++) {
                        if (enthaelt(kompatibleMaterialIndizes[wfIndex], materialIndex)) {
                            kompatibleNutzung.addTerm(1.0, wfInCluster[wfIndex][clusterIndex]);
                        }
                    }
                    gurobiModell.addConstr(kompatibleNutzung, GRB.GREATER_EQUAL,
                            clusterHatMaterial[clusterIndex][materialIndex],
                            "UsageMaterial_" + clusterIndex + "_M" + materialIndex);
                }
            }
        }
    }

    private static void setzeBranchPrioritaeten() throws GRBException {
        if (!config.nutzeBranchPrioritaeten) {
            return;
        }

        for (GRBVar materialVar : materialImKatalog) {
            materialVar.set(GRB.IntAttr.BranchPriority, 30);
        }
        for (GRBVar activeVar : clusterAktiv) {
            activeVar.set(GRB.IntAttr.BranchPriority, 20);
        }
        for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
            for (int materialIndex = 0; materialIndex < anzahlMaterialien; materialIndex++) {
                clusterHatMaterial[clusterIndex][materialIndex].set(GRB.IntAttr.BranchPriority, 10);
            }
        }
    }

    private static void baueSymmetrieBrechung() throws GRBException {
        if (!config.nutzeSymmetrieBrechung) {
            return;
        }

        for (int clusterIndex = 0; clusterIndex < anzahlCluster - 1; clusterIndex++) {
            gurobiModell.addConstr(clusterAktiv[clusterIndex], GRB.GREATER_EQUAL, clusterAktiv[clusterIndex + 1],
                    "ActiveOrdering_" + clusterIndex);
        }

        if (config.nutzeGroessenSortierung) {
            for (int clusterIndex = 0; clusterIndex < anzahlCluster - 1; clusterIndex++) {
                GRBLinExpr aktuelleGroesse = new GRBLinExpr();
                GRBLinExpr naechsteGroesse = new GRBLinExpr();
                for (int wfIndex = 0; wfIndex < wirkflaechen.size(); wfIndex++) {
                    aktuelleGroesse.addTerm(1.0, wfInCluster[wfIndex][clusterIndex]);
                    naechsteGroesse.addTerm(1.0, wfInCluster[wfIndex][clusterIndex + 1]);
                }
                gurobiModell.addConstr(aktuelleGroesse, GRB.GREATER_EQUAL, naechsteGroesse,
                        "SizeOrdering_" + clusterIndex);
            }
        }

        if (config.nutzeRepraesentantenSortierung) {
            baueRepraesentantenSortierung();
        }
    }

    private static void baueRepraesentantenSortierung() throws GRBException {
        int anzahlWfs = wirkflaechen.size();
        GRBVar[][] prefixZuweisung = new GRBVar[anzahlCluster][anzahlWfs];

        for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
            for (int wfIndex = 0; wfIndex < anzahlWfs; wfIndex++) {
                prefixZuweisung[clusterIndex][wfIndex] = gurobiModell.addVar(0.0, anzahlWfs, 0.0, GRB.CONTINUOUS,
                        "Prefix_" + clusterIndex + "_" + wfIndex);
            }
        }

        for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
            gurobiModell.addConstr(prefixZuweisung[clusterIndex][0], GRB.EQUAL, wfInCluster[0][clusterIndex],
                    "PrefixInit_" + clusterIndex);
            for (int wfIndex = 1; wfIndex < anzahlWfs; wfIndex++) {
                GRBLinExpr prefixSumme = new GRBLinExpr();
                prefixSumme.addTerm(1.0, prefixZuweisung[clusterIndex][wfIndex - 1]);
                prefixSumme.addTerm(1.0, wfInCluster[wfIndex][clusterIndex]);
                gurobiModell.addConstr(prefixZuweisung[clusterIndex][wfIndex], GRB.EQUAL, prefixSumme,
                        "PrefixStep_" + clusterIndex + "_" + wfIndex);
            }
        }

        for (int clusterIndex = 1; clusterIndex < anzahlCluster; clusterIndex++) {
            gurobiModell.addConstr(wfInCluster[0][clusterIndex], GRB.LESS_EQUAL, 0.0,
                    "RepOrderRoot_" + clusterIndex);
            for (int wfIndex = 1; wfIndex < anzahlWfs; wfIndex++) {
                gurobiModell.addConstr(wfInCluster[wfIndex][clusterIndex], GRB.LESS_EQUAL,
                        prefixZuweisung[clusterIndex - 1][wfIndex - 1],
                        "RepOrder_" + clusterIndex + "_" + wfIndex);
            }
        }
    }

    private static Raumkosten baueRaumkosten() throws GRBException {
        Raumkosten raumkosten = new Raumkosten();
        baueBoundingBoxKosten(raumkosten);
        return raumkosten;
    }

    private static void baueBoundingBoxKosten(Raumkosten raumkosten) throws GRBException {
        GRBVar[][] untereGrenze = new GRBVar[anzahlCluster][ANZAHL_DIMENSIONEN];
        GRBVar[][] obereGrenze = new GRBVar[anzahlCluster][ANZAHL_DIMENSIONEN];
        GRBVar[][] ausdehnung = new GRBVar[anzahlCluster][ANZAHL_DIMENSIONEN];

        for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
            for (int dimension = 0; dimension < ANZAHL_DIMENSIONEN; dimension++) {
                double achsBreite = koordinatenGrenzen.width[dimension];
                untereGrenze[clusterIndex][dimension] = gurobiModell.addVar(0.0, achsBreite, 0.0, GRB.CONTINUOUS,
                        "Lower_" + clusterIndex + "_" + ACHS_NAMEN[dimension]);
                obereGrenze[clusterIndex][dimension] = gurobiModell.addVar(0.0, achsBreite, 0.0, GRB.CONTINUOUS,
                        "Upper_" + clusterIndex + "_" + ACHS_NAMEN[dimension]);
                ausdehnung[clusterIndex][dimension] = gurobiModell.addVar(0.0, achsBreite, 0.0, GRB.CONTINUOUS,
                        "Range_" + clusterIndex + "_" + ACHS_NAMEN[dimension]);

                GRBLinExpr obereGrenzeNurWennAktiv = new GRBLinExpr();
                obereGrenzeNurWennAktiv.addTerm(achsBreite, clusterAktiv[clusterIndex]);
                gurobiModell.addConstr(obereGrenze[clusterIndex][dimension], GRB.LESS_EQUAL,
                        obereGrenzeNurWennAktiv,
                        "UpperOnlyIfActive_" + clusterIndex + "_" + dimension);

                GRBLinExpr ausdehnungsDefinition = new GRBLinExpr();
                ausdehnungsDefinition.addTerm(1.0, obereGrenze[clusterIndex][dimension]);
                ausdehnungsDefinition.addTerm(-1.0, untereGrenze[clusterIndex][dimension]);
                gurobiModell.addConstr(ausdehnung[clusterIndex][dimension], GRB.GREATER_EQUAL, ausdehnungsDefinition,
                        "RangeDef_" + clusterIndex + "_" + dimension);

                Double maxBreite = config.maxClusterBreite(dimension);
                if (maxBreite != null) {
                    GRBLinExpr maxBreiteWennAktiv = new GRBLinExpr();
                    maxBreiteWennAktiv.addTerm(maxBreite, clusterAktiv[clusterIndex]);
                    gurobiModell.addConstr(ausdehnung[clusterIndex][dimension], GRB.LESS_EQUAL, maxBreiteWennAktiv,
                            "MaxWidth_" + clusterIndex + "_" + dimension);
                }

                raumkosten.addiereBoundingBoxTerm(ausdehnung[clusterIndex][dimension], config.gewichtBoundingBox);
            }
        }

        for (int wfIndex = 0; wfIndex < wirkflaechen.size(); wfIndex++) {
            for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
                for (int dimension = 0; dimension < ANZAHL_DIMENSIONEN; dimension++) {
                    double verschiebung = koordinatenGrenzen.lower[dimension];
                    double achsBreite = koordinatenGrenzen.width[dimension];

                    GRBLinExpr obereFlaechengrenze = clusterFlaechengrenze(wfIndex, clusterIndex, dimension,
                            verschiebung, true);
                    gurobiModell.addConstr(obereGrenze[clusterIndex][dimension], GRB.GREATER_EQUAL,
                            obereFlaechengrenze,
                            "UpperCover_" + wfIndex + "_" + clusterIndex + "_" + dimension);

                    GRBLinExpr untereGrenzeWennZugewiesen = clusterFlaechengrenze(wfIndex, clusterIndex, dimension,
                            verschiebung, false);
                    untereGrenzeWennZugewiesen.addTerm(-achsBreite, wfInCluster[wfIndex][clusterIndex]);
                    untereGrenzeWennZugewiesen.addConstant(achsBreite);
                    gurobiModell.addConstr(untereGrenze[clusterIndex][dimension], GRB.LESS_EQUAL,
                            untereGrenzeWennZugewiesen,
                            "LowerCover_" + wfIndex + "_" + clusterIndex + "_" + dimension);
                }
            }
        }
    }

    private static void setzeZielfunktion(Raumkosten raumkosten) throws GRBException {
        GRBLinExpr zielfunktion = new GRBLinExpr();

        for (int materialIndex = 0; materialIndex < anzahlMaterialien; materialIndex++) {
            zielfunktion.addTerm(config.gewichtFuerMaterial(materialNamen[materialIndex]),
                    materialImKatalog[materialIndex]);
        }

        for (int clusterIndex = 0; clusterIndex < anzahlCluster; clusterIndex++) {
            zielfunktion.addTerm(config.gewichtCluster, clusterAktiv[clusterIndex]);
        }

        zielfunktion.add(raumkosten.zielAusdruck);
        gurobiModell.setObjective(zielfunktion, GRB.MINIMIZE);
    }

    private static KoordinatenGrenzen berechneKoordinatenGrenzen() {
        double[] lower = { Double.POSITIVE_INFINITY, Double.POSITIVE_INFINITY, Double.POSITIVE_INFINITY };
        double[] upper = { Double.NEGATIVE_INFINITY, Double.NEGATIVE_INFINITY, Double.NEGATIVE_INFINITY };

        for (Preprocessing.WF wf : wirkflaechen) {
            for (Preprocessing.Position position : wf.positionen) {
                for (int dimension = 0; dimension < ANZAHL_DIMENSIONEN; dimension++) {
                    lower[dimension] = Math.min(lower[dimension], flaechenKoordinate(position, dimension, false));
                    upper[dimension] = Math.max(upper[dimension], flaechenKoordinate(position, dimension, true));
                }
            }
        }

        return new KoordinatenGrenzen(lower, upper);
    }

    private static int[][] berechneKompatibleMaterialien() {
        Map<String, Integer> materialNameZuIndex = new HashMap<>();
        for (int materialIndex = 0; materialIndex < anzahlMaterialien; materialIndex++) {
            materialNameZuIndex.put(materialNamen[materialIndex], materialIndex);
        }

        int[][] kompatibel = new int[wirkflaechen.size()][];
        for (int wfIndex = 0; wfIndex < wirkflaechen.size(); wfIndex++) {
            List<Integer> materialIndizes = new ArrayList<>();
            for (String materialName : wirkflaechen.get(wfIndex).moeglicheMaterialien) {
                Integer materialIndex = materialNameZuIndex.get(materialName);
                if (materialIndex != null) {
                    materialIndizes.add(materialIndex);
                }
            }
            kompatibel[wfIndex] = new int[materialIndizes.size()];
            for (int index = 0; index < materialIndizes.size(); index++) {
                kompatibel[wfIndex][index] = materialIndizes.get(index);
            }
        }
        return kompatibel;
    }

    private static GRBLinExpr clusterFlaechengrenze(int wfIndex, int clusterIndex, int dimension, double shift,
            boolean obereGrenze) {
        GRBLinExpr expr = new GRBLinExpr();
        fuegeFlaechenTermeHinzu(expr, wfIndex, clusterIndex, dimension, shift, obereGrenze);
        return expr;
    }

    private static void fuegeFlaechenTermeHinzu(GRBLinExpr expr, int wfIndex, int clusterIndex, int dimension,
            double shift, boolean obereGrenze) {
        for (int positionIndex = 0; positionIndex < wirkflaechen.get(wfIndex).positionen.size(); positionIndex++) {
            double coordinate = flaechenKoordinate(wirkflaechen.get(wfIndex).positionen.get(positionIndex),
                    dimension, obereGrenze) - shift;
            if (Math.abs(coordinate) < 1e-9) {
                coordinate = 0.0;
            }
            expr.addTerm(coordinate, positionInClusterGewaehlt[wfIndex][clusterIndex][positionIndex]);
        }
    }

    private static boolean enthaelt(int[] values, int target) {
        for (int value : values) {
            if (value == target) {
                return true;
            }
        }
        return false;
    }

    private static int materialIndex(String materialName) {
        for (int materialIndex = 0; materialIndex < anzahlMaterialien; materialIndex++) {
            if (materialNamen[materialIndex].equals(materialName)) {
                return materialIndex;
            }
        }
        throw new IllegalArgumentException("Materialregel verweist auf unbekanntes Material: " + materialName);
    }

    private static double koordinate(Preprocessing.Position position, int dimension) {
        return switch (dimension) {
            case 0 -> position.x;
            case 1 -> position.y;
            default -> position.z;
        };
    }

    static double flaechenKoordinate(Preprocessing.Position position, int dimension, boolean obereGrenze) {
        Double wert = switch (dimension) {
            case 0 -> obereGrenze ? position.surfaceMaxX : position.surfaceMinX;
            case 1 -> obereGrenze ? position.surfaceMaxY : position.surfaceMinY;
            default -> obereGrenze ? position.surfaceMaxZ : position.surfaceMinZ;
        };
        return wert != null ? wert : koordinate(position, dimension);
    }

    private static void sicherFreigeben(GRBModel modelToDispose) {
        if (modelToDispose != null) {
            modelToDispose.dispose();
        }
    }

    private static void sicherFreigeben(GRBEnv envToDispose) {
        if (envToDispose != null) {
            try {
                envToDispose.dispose();
            } catch (GRBException ignored) {
            }
        }
    }

    private static void erstelleOutputOrdner() {
        erstelleVerzeichnis(AUSGABE_VERZEICHNIS, "Ausgabeverzeichnis");
    }

    private static void erstelleVerzeichnis(Path verzeichnis, String bezeichnung) {
        try {
            Files.createDirectories(verzeichnis);
        } catch (IOException e) {
            throw new IllegalStateException(bezeichnung + " konnte nicht angelegt werden: " + verzeichnis, e);
        }
    }

    static final class LoesungsUebersicht {
        public int statusCode = Integer.MIN_VALUE;
        public String statusName = "NOT_RUN";
        public boolean hatLoesung;
        public double zielwert = Double.NaN;
        public double bestBound = Double.NaN;
        public double mipGap = Double.NaN;
        public double laufzeitSekunden = Double.NaN;
        public double knotenAnzahl = Double.NaN;
        public int loesungsAnzahl;
        public int variablenAnzahl;
        public int nebenbedingungenAnzahl;
        public int anzahlKatalogMaterialien;
        public int anzahlAktiveCluster;
        public double boundingBoxSummeMm = Double.NaN;
        public double materialTerm = Double.NaN;
        public double clusterTerm = Double.NaN;
        public double boundingBoxTerm = Double.NaN;
        public double zielwertAusAnteilen = Double.NaN;
        public double[] katalogMaterialGewichte;
        public boolean[] aktiveCluster;
        public boolean[] aktiveKatalogMaterialien;
        public String[] clusterMaterialNamen;
        public PostProcesses.GewaehlteZuweisung[] zuweisungen;

        public boolean hatLoesung() {
            return hatLoesung;
        }
    }

    static final class SolverLauf implements AutoCloseable {
        final GRBEnv env;
        final GRBModel gurobiModell;
        final LoesungsUebersicht uebersicht;

        SolverLauf(GRBEnv env, GRBModel gurobiModell, LoesungsUebersicht uebersicht) {
            this.env = env;
            this.gurobiModell = gurobiModell;
            this.uebersicht = uebersicht;
        }

        @Override
        public void close() {
            sicherFreigeben(gurobiModell);
            sicherFreigeben(env);
            if (Solver.gurobiModell == gurobiModell) {
                Solver.gurobiModell = null;
            }
        }
    }

    private static final class KoordinatenGrenzen {
        private final double[] lower;
        private final double[] upper;
        private final double[] width;

        private KoordinatenGrenzen(double[] lower, double[] upper) {
            this.lower = lower;
            this.upper = upper;
            this.width = new double[ANZAHL_DIMENSIONEN];
            for (int dimension = 0; dimension < ANZAHL_DIMENSIONEN; dimension++) {
                this.width[dimension] = upper[dimension] - lower[dimension];
            }
        }
    }

    static final class Raumkosten {
        final GRBLinExpr zielAusdruck = new GRBLinExpr();

        private void addiereBoundingBoxTerm(GRBVar variable, double coefficient) {
            zielAusdruck.addTerm(coefficient, variable);
        }
    }

}

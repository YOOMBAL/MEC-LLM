# -*- coding: utf-8 -*-
"""
MEC-LLM — ESPACE EXPÉRIMENTAL E · contrôleur de reprise (C10)
=============================================================
Périmètre autorisé (mandat C10 du décideur) : mécanisme de démarrage contrôlé
dans ESPACE_EXP_E — aucun moteur gelé, aucun banc, aucun historique antérieur
modifié ; AUCUNE réparation automatique (les traces originales ne sont jamais
écrasées ; les restaurations se font explicitement depuis une sauvegarde).

À chaque reprise, diagnostic() :
 1. lit l'état de reprise ;                     6. identifie le dernier cycle terminé ;
 2. vérifie son intégrité structurelle ;        7. identifie le cycle commencé non terminé ;
 3. vérifie les empreintes des composants ;     8. identifie les tâches suivantes ;
 4. vérifie le registre des décisions ;         9. détecte les décisions humaines en attente ;
 5. vérifie la cohérence journal/registre/état ;10. produit un diagnostic AVANT toute modification.

Un cycle n'est JAMAIS supposé terminé parce qu'un numéro apparaît dans un
fichier : les traces réellement présentes (journal, registre, empreintes)
sont croisées. CLASSIFICATION : « corruption » (fichier illisible, empreinte
divergente, fichier incomplet) ≠ « décalage » (versions d'état/registre/
journal qui divergent sans falsification) ≠ « conforme ».
"""
import hashlib, json, os, re

from memoire_connaissances_e1 import MemoireConnaissances
from decisions_e6 import RegistreDecisions, ErreurDecisions

CLE_OBLIGATOIRES_ETAT = ("protocole", "dernier_cycle", "cycles_termines",
                         "tache_suivante", "blocages", "evidences")

MAPPAGE_EVIDENCES = {
 "coherence_report": "V61_EXPERIMENTAL/ETAPE_D/D3_R/consolidation_v1_0_3/RAPPORT_COHERENCE_INDEPENDANT_V1_0_3.md",
 "preuves_coherence": "V61_EXPERIMENTAL/ETAPE_D/D3_R/consolidation_v1_0_3/_preuves_coherence.json",
 "outil_verif_lexique": "V61_EXPERIMENTAL/outils/verif_lexique_infinitifs.py",
 "lexique_v1_0_3": "V61_EXPERIMENTAL/ETAPE_D/D3_R/cloture_lexique/lexique_infinitifs_v1_0_3_CANDIDAT.json",
 "memoire_e1": "ESPACE_EXP_E/memoire_connaissances_e1.py",
 "tests_e1": "ESPACE_EXP_E/tests_memoire_e1.py",
 "relations_e2": "ESPACE_EXP_E/relations_typees_e2.py",
 "tests_e2": "ESPACE_EXP_E/tests_relations_e2.py",
 "questions_e3": "ESPACE_EXP_E/questions_hypotheses_e3.py",
 "tests_e3": "ESPACE_EXP_E/tests_questions_e3.py",
 "autoevaluation_e4": "ESPACE_EXP_E/autoevaluation_e4.py",
 "tests_e4": "ESPACE_EXP_E/tests_autoevaluation_e4.py",
 "etat_autoevaluation": "ESPACE_EXP_E/AUTOEVALUATION_ETAT.json",
 "readme_e": "ESPACE_EXP_E/README_ESPACE_EXP_E.md",
 "boucle_e5": "ESPACE_EXP_E/boucle_experimentale_e5.py",
 "tests_e5": "ESPACE_EXP_E/tests_boucle_e5.py",
 "tests_integration_e1_e5": "ESPACE_EXP_E/tests_integration_e1_e5.py",
 "pilote_c08": "ESPACE_EXP_E/pilote_c08.py",
 "jeu_dev": "ESPACE_EXP_E/jeux_experimentaux/DEV_scenarios.json",
 "jeu_val": "ESPACE_EXP_E/jeux_experimentaux/VAL_scenarios.json",
 "resultats_c08": "ESPACE_EXP_E/RESULTATS_C08_SCENARIOS.json",
 "decisions_e6": "ESPACE_EXP_E/decisions_e6.py",
 "tests_e6": "ESPACE_EXP_E/tests_decisions_e6.py",
 "registre_decisions": "ESPACE_EXP_E/REGISTRE_DECISIONS_ETAT.json",
 "registre_decisions_memoire": "ESPACE_EXP_E/REGISTRE_DECISIONS_MEMOIRE_E1.json",
 "sauvegarde_avant_e2": "ESPACE_EXP_E/sauvegardes/avant_e2_2026-12-30/MANIFESTE_SHA256.txt",
 "sauvegarde_avant_e3": "ESPACE_EXP_E/sauvegardes/avant_e3_2026-12-30/MANIFESTE_SHA256.txt",
 "sauvegarde_avant_e4": "ESPACE_EXP_E/sauvegardes/avant_e4_2026-12-30/MANIFESTE_SHA256.txt",
 "sauvegarde_avant_e5": "ESPACE_EXP_E/sauvegardes/avant_e5_2026-12-30/MANIFESTE_SHA256.txt",
 "sauvegarde_avant_e6": "ESPACE_EXP_E/sauvegardes/avant_e6_2026-12-30/MANIFESTE_SHA256.txt",
 # C10/C11 : continuité + mémoire longue (extension — aucune entrée antérieure modifiée)
 "reprise_controlee": "ESPACE_EXP_E/reprise_controlee_c10.py",
 "tests_continuite": "ESPACE_EXP_E/tests_continuite_c10.py",
 "sauvegarde_avant_c10": "ESPACE_EXP_E/sauvegardes/avant_c10_2026-12-30/MANIFESTE_SHA256.txt",
 "memoire_longue_e7": "ESPACE_EXP_E/memoire_longue_e7.py",
 "tests_e7": "ESPACE_EXP_E/tests_memoire_longue_e7.py",
 "campagne_c11": "ESPACE_EXP_E/campagne_c11.py",
 "resultats_c11": "ESPACE_EXP_E/RESULTATS_C11_CAMPAGNE.json",
 "sauvegarde_avant_c11": "ESPACE_EXP_E/sauvegardes/avant_c11_2026-12-31/MANIFESTE_SHA256.txt",
}


def _sha(chemin):
    return hashlib.sha256(open(chemin, "rb").read()).hexdigest()


class ControleurReprise:
    """Diagnostic de reprise — lecture seule, jamais de réparation."""

    def __init__(self, racine="/home/user/MEC-LLM"):
        self._racine = racine

    # ---------- utilitaires ----------
    def _chemin(self, chemin_relatif):
        return os.path.join(self._racine, chemin_relatif)

    def cycles_du_journal(self, chemin_journal):
        entetes = []
        if not os.path.isfile(chemin_journal):
            return entetes, ["journal absent : %s" % chemin_journal]
        for ligne in open(chemin_journal, encoding="utf-8"):
            m = re.match(r"^## CYCLE (C\d+)", ligne)
            if m:
                entetes.append(m.group(1))
        return entetes, []

    def _empreintes_composants(self, etat):
        resultat = {}
        for cle, empreinte in sorted(etat.get("evidences", {}).items()):
            chemin_relatif = MAPPAGE_EVIDENCES.get(cle)
            if chemin_relatif is None:
                resultat[cle] = {"statut": "sans_mappage"}
                continue
            chemin = self._chemin(chemin_relatif)
            if not os.path.isfile(chemin):
                resultat[cle] = {"statut": "absent", "chemin": chemin_relatif}
                continue
            reel = _sha(chemin)
            if reel == empreinte:
                resultat[cle] = {"statut": "conforme", "chemin": chemin_relatif}
            else:
                resultat[cle] = {"statut": "incoherent", "chemin": chemin_relatif,
                                 "attendu": empreinte[:12], "reel": reel[:12]}
        return resultat

    def verifier_sauvegarde(self, chemin_manifeste):
        """Vérifie un manifeste de sauvegarde (fichier, empreinte) — lecture seule."""
        problemes = []
        if not os.path.isfile(chemin_manifeste):
            return {"ok": False, "problemes": ["manifeste absent : %s" % chemin_manifeste]}
        base = os.path.dirname(chemin_manifeste)
        for ligne in open(chemin_manifeste, encoding="utf-8"):
            morceaux = ligne.split()
            if len(morceaux) != 2:
                continue
            empreinte, nom = morceaux
            chemin = os.path.join(base, nom)
            if not os.path.isfile(chemin):
                problemes.append("fichier de sauvegarde absent : %s" % nom)
            elif _sha(chemin) != empreinte:
                problemes.append("fichier de sauvegarde divergent : %s" % nom)
        return {"ok": not problemes, "problemes": problemes}

    # ---------- diagnostic complet ----------
    def diagnostic(self, chemin_etat, chemin_journal, chemin_registre,
                   chemin_memoire_registre):
        corruption, ecarts, notes = [], [], []
        # 1-2. état de reprise : lecture + intégrité structurelle
        etat = None
        if not os.path.isfile(chemin_etat):
            corruption.append("état de reprise absent : %s" % chemin_etat)
        else:
            try:
                etat = json.load(open(chemin_etat, encoding="utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError) as err:
                corruption.append("état de reprise illisible (JSON invalide) : %s" % err)
        integrite_etat = {"ok": False, "cles_manquantes": []}
        if etat is not None:
            manquantes = [cle for cle in CLE_OBLIGATOIRES_ETAT if cle not in etat]
            integrite_etat = {"ok": not manquantes, "cles_manquantes": manquantes}
            if manquantes:
                corruption.append("état incomplet : clés absentes %s" % manquantes)
        # 3. empreintes des composants
        empreintes = self._empreintes_composants(etat or {})
        incoherents = [v["chemin"] for v in empreintes.values() if v["statut"] == "incoherent"]
        absents = [v["chemin"] for v in empreintes.values() if v["statut"] == "absent"]
        if incoherents:
            ecarts.append("fichiers incohérents avec les empreintes de l'état : %s"
                          % incoherents)
        if absents:
            corruption.append("fichiers d'evidences absents : %s" % absents)
        # 4. registre des décisions + mémoire e1 associée
        registre, memoire_registre = None, None
        for chemin, nom in ((chemin_registre, "registre"), (chemin_memoire_registre,
                                                            "mémoire du registre")):
            if not os.path.isfile(chemin):
                corruption.append("%s absent : %s" % (nom, chemin))
        if os.path.isfile(chemin_registre) and os.path.isfile(chemin_memoire_registre):
            try:
                memoire_registre = MemoireConnaissances.charger(chemin_memoire_registre)
            except Exception as err:
                corruption.append("mémoire du registre illisible ou altérée : %s" % err)
            try:
                registre = RegistreDecisions.charger(chemin_registre, memoire_registre)
                integrite = registre.verifier_integrite()
                if not integrite["ok"]:
                    ecarts.append("registre : %s" % integrite["problemes"])
                coherence = registre.verifier_coherence()
                if not coherence["ok"]:
                    ecarts.append("cohérence des liens : %s" % coherence["problemes"])
            except ErreurDecisions as err:
                corruption.append("registre illisible ou altéré : %s" % err)
        # 5-8. cohérence journal ↔ état ↔ registre ; dernier cycle ; tâches
        journal_cycles, problemes_journal = self.cycles_du_journal(chemin_journal)
        if problemes_journal:
            corruption.extend(problemes_journal)
        dernier_termine, commence_non_termine = None, None
        taches_suivantes = None
        if etat is not None and not [p for p in corruption if "journal absent" in p]:
            ids_termines = [str(c).split("_")[0] for c in etat.get("cycles_termines", [])]
            derniers = set(journal_cycles)
            sans_trace = [c for c in ids_termines if c not in derniers]
            if sans_trace:
                ecarts.append("cycles déclarés terminés sans entête de journal : %s"
                              % sans_trace)
            match = re.match(r"^(C\d+)", str(etat.get("dernier_cycle", "")))
            dernier_declare = match.group(1) if match else None
            if dernier_declare and dernier_declare not in ids_termines:
                if dernier_declare in derniers:
                    commence_non_termine = dernier_declare
                    notes.append("cycle %s commencé mais non terminé (traces présentes "
                                 "dans le journal)" % dernier_declare)
                else:
                    ecarts.append("dernier_cycle déclaré (%s) sans trace de journal"
                                  % dernier_declare)
            if ids_termines:
                dernier_termine = ids_termines[-1]
                if journal_cycles and ids_termines[-1] != journal_cycles[-1] \
                        and dernier_declare not in journal_cycles:
                    ecarts.append("dernier entête de journal (%s) ≠ dernier cycle terminé "
                                  "de l'état (%s)" % (journal_cycles[-1], dernier_termine))
            taches_suivantes = etat.get("tache_suivante")
            # registre vs état (décalages de version, pas des corruptions)
            if registre is not None:
                cycles_registre = registre.cycles_executes()
                cycles_etat = set(ids_termines)
                seulement_registre = [c for c in cycles_registre
                                      if c not in cycles_etat and not c.startswith("CX")]
                if seulement_registre:
                    ecarts.append("registre plus récent que l'état (cycles exécutés non "
                                  "consignés terminés) : %s" % seulement_registre)
                seulement_etat = [c for c in ids_termines
                                  if c.startswith("C1") and c not in cycles_registre
                                  and c in derniers]
                if seulement_etat and cycles_registre:
                    ecarts.append("état plus récent que le registre (cycles terminés sans "
                                  "exécution consignée) : %s" % seulement_etat)
        # 9. décisions humaines en attente
        propositions = registre.en_attente_decideur() if registre is not None else []
        blocages = etat.get("blocages", {}).get("decisions_decideur_en_attente", []) \
            if etat is not None else []
        if etat is not None and propositions and len(propositions) < len(blocages) \
                and "registre" not in [p.split()[0] for p in corruption]:
            notes.append("%d propositions dans le registre vs %d décisions décideur "
                         "dans l'état — vérifier la migration" % (len(propositions),
                                                                  len(blocages)))
        # 10. verdict — JAMAIS de réparation automatique ici
        verdict = ("corruption_detectee" if corruption
                   else ("ecarts_a_examiner" if ecarts else "reprise_possible"))
        return {"verdict": verdict,
                "corruption": corruption, "ecarts": ecarts, "notes": notes,
                "etat_integrite": integrite_etat,
                "empreintes": empreintes,
                "empreintes_resume": {"conformes": sum(1 for v in empreintes.values()
                                                       if v["statut"] == "conforme"),
                                      "incoherents": len(incoherents),
                                      "absents": len(absents),
                                      "sans_mappage": sum(1 for v in empreintes.values()
                                                          if v["statut"] == "sans_mappage")},
                "registre": {"decision_count": (registre.nb() if registre else None),
                             "propositions_en_attente": propositions,
                             "cycles_executes": (registre.cycles_executes()
                                                 if registre else [])},
                "journal_cycles": journal_cycles,
                "dernier_cycle_termine": dernier_termine,
                "cycle_commence_non_termine": commence_non_termine,
                "taches_suivantes": taches_suivantes,
                "decisions_decideur_en_attente": blocages}

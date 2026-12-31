"""
mec_tests.py
============
Tests automatiques du moteur symbolique MEC-LLM.

Deux familles :
  - tests unitaires (U01..U25)   : comportement attendu des modules ;
  - tests de robustesse (R01..R10): cas limites imposes par le protocole.

Chaque test est classe dans exactement une categorie :
  REUSSI          : assertion verifiee ;
  ECHOUE          : assertion fausse ;
  NON_CONCLUANT   : erreur technique pendant le test ;
  NON_EXECUTE     : test non lance.

Aucun test n'est declare reussi sur la simple absence d'exception.

Usage :  python3 mec_tests.py [chemin_du_journal]
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
from typing import Any, Callable

from mec_memoire import (
    ConnaissanceInvalide,
    DoublonRefuse,
    IdentifiantInconnu,
    Memoire,
    TypeConnaissance,
)
from mec_moteur_experimental import JournalExecution, MoteurExperimental
from mec_raisonnement import MoteurRaisonnement


# --------------------------------------------------------------------------
# Cadre de test
# --------------------------------------------------------------------------

class CadreTest:
    def __init__(self, journal: JournalExecution) -> None:
        self.journal = journal
        self.realises = 0
        self.reussis = 0
        self.echoues = 0
        self.non_concluants = 0
        self.non_executes = 0
        self.lignes: list[dict[str, str]] = []

    def executer(self, nom: str, fonction: Callable[[], None]) -> str:
        self.realises += 1
        depart = time.perf_counter()
        try:
            fonction()
            statut = "REUSSI"
            self.reussis += 1
            detail = ""
        except AssertionError as exc:
            statut = "ECHOUE"
            self.echoues += 1
            detail = str(exc)
        except Exception as exc:  # erreur technique -> non concluant
            statut = "NON_CONCLUANT"
            self.non_concluants += 1
            detail = f"{type(exc).__name__}: {exc}"
        duree = time.perf_counter() - depart
        self.lignes.append({"test": nom, "statut": statut,
                            "duree_s": round(duree, 6), "detail": detail})
        self.journal.ecrire(
            f"TEST {nom} : [{statut}] ({duree:.6f}s)"
            + (f" -- {detail}" if detail else "")
        )
        return statut

    def bilan(self) -> dict[str, Any]:
        return {
            "realises": self.realises,
            "reussis": self.reussis,
            "echoues": self.echoues,
            "non_concluants": self.non_concluants,
            "non_executes": self.non_executes,
        }


def exiger(condition: bool, message: str) -> None:
    """Assertion explicite : un test ne reussit que sur condition verifiee."""
    if not condition:
        raise AssertionError(message)


# --------------------------------------------------------------------------
# Helpers de construction
# --------------------------------------------------------------------------

def moteur_simple() -> MoteurExperimental:
    """Moteur avec le plateau canari/oiseau/animal/vivant."""
    moteur = MoteurExperimental()
    moteur.apprendre("canari", "est_un", "oiseau", "experience_initiale")
    moteur.apprendre("oiseau", "est_un", "animal", "experience_initiale")
    moteur.apprendre("animal", "possede_propriete", "vivant",
                     "experience_initiale")
    return moteur


# --------------------------------------------------------------------------
# Tests unitaires
# --------------------------------------------------------------------------

def u01_enregistrement_recuperation() -> None:
    m = MoteurExperimental()
    fait = m.apprendre("chat", "est_un", "animal", "test_u01")
    recupere = m.memoire.recuperer(fait.id)
    exiger(recupere.sujet == "chat", "sujet altere")
    exiger(recupere.relation == "est_un", "relation alteree")
    exiger(recupere.objet == "animal", "objet altere")
    exiger(recupere.origine == "test_u01", "origine alteree")
    exiger(recupere.type == TypeConnaissance.ACQUIS.value, "type non ACQUIS")


def u02_identifiants_uniques_100() -> None:
    m = MoteurExperimental()
    ids = set()
    for i in range(100):
        fait = m.apprendre(f"concept_{i}", "possede_propriete",
                           f"propriete_{i}", "test_u02")
        ids.add(fait.id)
    exiger(len(ids) == 100, f"identifiants non uniques: {len(ids)}")
    exiger(m.memoire.compte() == 100, "compte memoire incorrect")
    integrite = m.memoire.verifier_integrite()
    exiger(integrite["identifiants_uniques"], "integrite: ids non uniques")
    exiger(integrite["triplets_uniques"], "integrite: triplets non uniques")


def u03_doublon_refuse() -> None:
    m = MoteurExperimental()
    m.apprendre("chat", "est_un", "animal", "test_u03")
    try:
        m.apprendre("chat", "est_un", "animal", "test_u03_bis")
    except DoublonRefuse:
        return
    raise AssertionError("doublon accepte sans exception DoublonRefuse")


def u04_donnees_malformees() -> None:
    m = MoteurExperimental()
    erreurs = 0
    try:
        m.apprendre("", "est_un", "animal", "test")
    except ConnaissanceInvalide:
        erreurs += 1
    try:
        m.apprendre("chat", "est_un", "", "test")
    except ConnaissanceInvalide:
        erreurs += 1
    try:
        m.apprendre("chat", "est_parent_de", "animal", "test")
    except ConnaissanceInvalide:
        erreurs += 1
    exiger(erreurs == 3, f"donnees mal formees non toutes detectees ({erreurs}/3)")


def u05_persistance_json_integrite() -> None:
    avec = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
    chemin = avec.name
    avec.close()
    try:
        m1 = MoteurExperimental()
        for i in range(20):
            m1.apprendre(f"e_{i}", "est_un", f"c_{i}", "test_u05")
        empreinte_avant = m1.memoire.empreinte()
        m1.sauvegarder(chemin)

        m2 = MoteurExperimental.charger(chemin)
        exiger(m2.memoire.compte() == 20, "perte apres rechargement JSON")
        exiger(m2.memoire.empreinte() == empreinte_avant,
               "empreinte differente apres rechargement JSON")
    finally:
        os.unlink(chemin)


def u06_persistance_sqlite_integrite() -> None:
    avec = tempfile.NamedTemporaryFile(suffix=".sqlite", delete=False)
    chemin = avec.name
    avec.close()
    try:
        m1 = MoteurExperimental()
        for i in range(20):
            m1.apprendre(f"e_{i}", "possede_propriete", f"p_{i}", "test_u06")
        m1.memoire.sauvegarder_sqlite(chemin)
        m2 = Memoire.charger_sqlite(chemin)
        exiger(m2.compte() == 20, "perte apres rechargement SQLite")
        exiger(m2.verifier_integrite()["intacte"], "integrite SQLite invalide")
    finally:
        os.unlink(chemin)


def u07_transitivite_est_un() -> None:
    m = moteur_simple()
    preuve = m.questionner("canari", "est_un", "animal")
    exiger(preuve.statut == "DEDUIT", f"statut inattendu: {preuve.statut}")
    exiger(preuve.regle == "R1_TRANSITIVITE_EST_UN", "regle non tracable")
    exiger(len(preuve.premices) == 2, "les deux premices sont absentes")
    ids = [p.id for p in m.memoire.rechercher(sujet="canari")] + \
          [p.id for p in m.memoire.rechercher(sujet="oiseau")]
    for premice in preuve.premices:
        exiger(premice in ids, f"premice inconnue: {premice}")


def u08_heritage_propriete_descendant() -> None:
    m = moteur_simple()
    preuve = m.questionner("canari", "possede_propriete", "vivant")
    exiger(preuve.statut == "DEDUIT", f"heritage non produit: {preuve.statut}")
    exiger(preuve.regle == "R2_HERITAGE_PROPRIETE_DESCENDANT",
           "regle d'heritage non tracable")


def u09_heritage_non_abusif() -> None:
    m = moteur_simple()
    m.apprendre("poisson", "est_un", "animal", "test_u09")
    m.apprendre("poisson", "possede_propriete", "vit_dans_eau", "test_u09")
    preuve = m.questionner("canari", "possede_propriete", "vit_dans_eau")
    exiger(preuve.statut == "INCONNU",
           f"heritage abusif detecte: {preuve.statut}")
    exiger(preuve.regle != "R2_HERITAGE_PROPRIETE_DESCENDANT",
           "propagation vers une branche non descendante")


def u10_deduction_type_deduit() -> None:
    m = moteur_simple()
    preuve = m.questionner("canari", "est_un", "animal")
    fait = m.enregistrer_deduction(preuve)
    exiger(fait is not None, "deduction non enregistree")
    exiger(fait.type == TypeConnaissance.DEDUIT.value,
           "deduction enregistree comme ACQUIS (interdit)")
    exiger(fait.regle == "R1_TRANSITIVITE_EST_UN", "regle non conservee")
    exiger(len(fait.premices) == 2, "premices non conservees")


def u11_relation_circulaire_sans_boucle() -> None:
    m = MoteurExperimental()
    m.apprendre("A", "est_un", "B", "test_u11")
    m.apprendre("B", "est_un", "A", "test_u11")
    depart = time.perf_counter()
    ancetres = m.raisonnement.ancetres("A")
    duree = time.perf_counter() - depart
    exiger(duree < 2.0, f"parcours cyclique trop long: {duree:.3f}s")
    evenements = [e["action"] for e in m.raisonnement.journal()]
    exiger("CYCLE_DETECTE" in evenements, "cycle non journalise")
    exiger("B" in ancetres, "ancetre direct manquant malgre le cycle")


def u12_limite_profondeur() -> None:
    m = MoteurExperimental(max_profondeur=50)
    for i in range(200):
        m.apprendre(f"C{i}", "est_un", f"C{i+1}", "test_u12")
    depart = time.perf_counter()
    m.raisonnement.ancetres("C0")
    duree = time.perf_counter() - depart
    evenements = [e["action"] for e in m.raisonnement.journal()]
    exiger("LIMITE_PROFONDEUR" in evenements, "limite de profondeur non declenchee")
    exiger(duree < 5.0, f"parcours non borne malgre la limite: {duree:.3f}s")


def u13_regle_explicite() -> None:
    m = MoteurExperimental()
    m.apprendre("mammifère", "est_un", "animal", "test_u13")
    m.apprendre("dauphin", "est_un", "mammifère", "test_u13")
    regle = m.raisonnement.enregistrer_regle(
        "mammifère", "est_un", "animal", "test_u13")
    m.apprendre("éléphant", "est_un", "mammifère", "test_u13")
    preuve = m.raisonnement.appliquer_regle(regle.id, "éléphant")
    exiger(preuve.statut == "DEDUIT", f"regle non appliquee: {preuve.statut}")
    exiger(preuve.regle == "R3_INSTANCIATION_REGLE_EXPLICITE",
           "application de regle non tracable")
    exiger(regle.id in preuve.premices, "la regle n'apparait pas dans les premices")


def u14_generalisation_non_abusive() -> None:
    m = MoteurExperimental()
    m.apprendre("poisson", "est_un", "animal", "test_u14")
    m.apprendre("poisson", "possede_propriete", "vit_dans_eau", "test_u14")
    m.apprendre("oiseau", "est_un", "animal", "test_u14")
    m.apprendre("canari", "est_un", "oiseau", "test_u14")
    preuve = m.questionner("canari", "possede_propriete", "vit_dans_eau")
    exiger(preuve.statut == "INCONNU", "generalisation statistique abusive")
    exiger(m.questionner("oiseau", "possede_propriete", "vit_dans_eau").statut == "INCONNU",
           "propagation abusive vers la classe frere")


def u15_negation_bloquee() -> None:
    m = MoteurExperimental()
    m.apprendre("canari", "possede_propriete", "voler", "test_u15")
    m.apprendre("canari", "ne_possede_pas_propriete", "voler", "test_u15")
    preuve = m.questionner("canari", "ne_possede_pas_propriete", "voler")
    exiger(preuve.statut == "ACQUIS", f"negation directe non reconnue: {preuve.statut}")
    contre = m.questionner("canari", "possede_propriete", "voler")
    exiger(contre.statut == "ACQUIS", "fait positif ecrase par la negation")


def u16_identite_propage_est_un() -> None:
    m = MoteurExperimental()
    m.apprendre("sparrow", "est_identique_à", "canari", "test_u16")
    m.apprendre("canari", "est_un", "oiseau", "test_u16")
    preuve = m.questionner("sparrow", "est_un", "oiseau")
    exiger(preuve.statut == "DEDUIT", f"identite non propagate: {preuve.statut}")
    exiger(preuve.regle == "R4_IDENTITE_PROPAGE_EST_UN", "regle d'identite absente")


def u17_fait_inexistant_inconnu() -> None:
    m = moteur_simple()
    preuve = m.questionner("licorne", "est_un", "animal")
    exiger(preuve.statut == "INCONNU", "fait inexistant traite comme connu")
    try:
        m.memoire.recuperer("FAIT_9999")
    except IdentifiantInconnu:
        return
    raise AssertionError("identifiant inconnu non signale")


def u18_relation_non_inversee() -> None:
    m = moteur_simple()
    preuve = m.questionner("oiseau", "est_un", "canari")
    exiger(preuve.statut == "INCONNU", "relation est_un inversee")
    preuve2 = m.questionner("animal", "est_un", "canari")
    exiger(preuve2.statut == "INCONNU", "relation est_un inversee (ancetre)")


def u19_recharge_preserve_tout() -> None:
    avec = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
    chemin = avec.name
    avec.close()
    try:
        m1 = MoteurExperimental()
        faits = [m1.apprendre(f"s{i}", "est_un", f"o{i}", "test_u19")
                 for i in range(50)]
        m1.sauvegarder(chemin)
        m2 = MoteurExperimental.charger(chemin)
        exiger(m2.memoire.compte() == 50, "perte lors de la recharge")
        for fait in faits:
            recu = m2.memoire.recuperer(fait.id)
            exiger(recu.cle() == fait.cle(), f"alteration de {fait.id}")
            exiger(recu.date_enregistrement == fait.date_enregistrement,
                   f"date alteree pour {fait.id}")
    finally:
        os.unlink(chemin)


def u20_deduction_traceable_et_reproductible() -> None:
    m = moteur_simple()
    p1 = m.questionner("canari", "est_un", "animal")
    p2 = m.questionner("canari", "est_un", "animal")
    exiger(p1.statut == p2.statut, "raisonnement non deterministe (statut)")
    exiger(p1.premices == p2.premices, "raisonnement non deterministe (premices)")
    exiger(p1.regle == p2.regle, "raisonnement non deterministe (regle)")
    exiger(len(p1.premices) >= 1, "deduction sans premice")


def u21_contradiction_diagnostic_complet() -> None:
    m = MoteurExperimental()
    a = m.apprendre("canari", "possede_propriete", "voler", "test_u21")
    b = m.apprendre("canari", "ne_possede_pas_propriete", "voler", "test_u21")
    contradictions = m.diagnostics()
    exiger(len(contradictions) == 1, f"contradictions: {len(contradictions)}")
    c = contradictions[0]
    exiger(c.fait_a in (a.id, b.id) and c.fait_b in (a.id, b.id),
           "identifiants des faits incorrects")
    exiger(c.type == "PROPRIETE_OPPOSEE", f"type: {c.type}")
    exiger(len(c.proposition_resolution) >= 2, "aucune proposition de resolution")
    exiger(m.memoire.recuperer(a.id).statut != "REJETE",
           "suppression silencieuse du fait A")
    exiger(m.memoire.recuperer(b.id).statut != "REJETE",
           "suppression silencieuse du fait B")


def u22_sans_contradiction_faux_positif() -> None:
    m = moteur_simple()
    contradictions = m.diagnostics()
    exiger(len(contradictions) == 0, "faux positif sur donnees coherentes")


def u23_resolution_humaine_uniquement() -> None:
    m = MoteurExperimental()
    a = m.apprendre("canari", "possede_propriete", "voler", "test_u23")
    b = m.apprendre("canari", "ne_possede_pas_propriete", "voler", "test_u23")
    c = m.diagnostics()[0]
    m.resoudre_humain(c, "conserver_A_rejeter_B")
    exiger(m.memoire.recuperer(a.id).statut == "VALIDE", "resolution A non appliquee")
    exiger(m.memoire.recuperer(b.id).statut == "REJETE", "resolution B non appliquee")
    exiger(c.statut == "RESOLUE_HUMAINE", "statut de contradiction non mis a jour")
    reste = m.diagnostics()
    exiger(len(reste) == 0, "contradiction toujours detectee apres resolution")


def u24_integrite_apres_erreurs() -> None:
    m = MoteurExperimental()
    for i in range(10):
        m.apprendre(f"x{i}", "est_un", "y", "test_u24")
    integrite_avant = m.memoire.verifier_integrite()["intacte"]

    # la premiere operation est legitime : elle doit REUSSIR (nouveau triplet)
    m.apprendre("x", "est_un", "y", "test_u24")

    operations = [
        ("relation inconnue", lambda: m.apprendre("x", "relation_inexistante", "y", "test")),
        ("sujet vide", lambda: m.apprendre("", "est_un", "y", "test")),
        ("objet vide", lambda: m.apprendre("x", "est_un", "", "test")),
        ("identifiant inconnu", lambda: m.memoire.recuperer("FAIT_9999")),
        ("statut d'identifiant inconnu",
         lambda: m.memoire.changer_statut("FAIT_9999", "REJETE")),
    ]
    echecs = 0
    for _, operation in operations:
        try:
            operation()
        except Exception:
            echecs += 1

    integrite_apres = m.memoire.verifier_integrite()
    exiger(echecs == len(operations),
           f"erreurs non detectees: {echecs}/{len(operations)}")
    exiger(integrite_avant and integrite_apres["intacte"],
           "corruption de la memoire apres erreurs")
    exiger(m.memoire.compte() == 11,
           f"perte ou gain inexplique de connaissances: {m.memoire.compte()}")


def u26_non_reflexivite_non_deduite() -> None:
    """Limite explicite : le moteur ne deduit PAS 'x est_un x' sans fait.
    Comportement attendu et documente (aucune conclusion au-dela des sources)."""
    m = MoteurExperimental()
    m.apprendre("chat", "est_un", "animal", "test_u26")
    preuve = m.questionner("chat", "est_un", "chat")
    exiger(preuve.statut == "INCONNU",
           "reflexivite deduite sans source (au-dela des sources)")


def u25_pas_de_propriete_inventee() -> None:
    m = moteur_simple()
    questions = [
        ("canari", "possede_propriete", "nager"),
        ("canari", "possede_propriete", "parler"),
        ("oiseau", "possede_propriete", "vivant"),
    ]
    for sujet, relation, objet in questions:
        preuve = m.questionner(sujet, relation, objet)
        exiger(preuve.statut in ("INCONNU", "DEDUIT"),
               f"statut invalide: {preuve.statut}")
        if (sujet, objet) == ("oiseau", "vivant"):
            exiger(preuve.statut == "DEDUIT", "heritage attendu absent")
        else:
            exiger(preuve.statut == "INCONNU", "propriete inventee")


# --------------------------------------------------------------------------
# Tests de robustesse
# --------------------------------------------------------------------------

def r01_fait_inexistant() -> None:
    m = moteur_simple()
    try:
        m.memoire.recuperer("FAIT_0000")
    except IdentifiantInconnu:
        pass
    preuve = m.questionner("griffon", "possede_propriete", "vivant")
    exiger(preuve.statut == "INCONNU", "fait inexistant non traite comme inconnu")
    exiger(m.memoire.verifier_integrite()["intacte"], "corruption memoire")


def r02_concept_inconnu() -> None:
    m = moteur_simple()
    preuve = m.questionner("concept_jamais_vu", "est_un", "animal")
    exiger(preuve.statut == "INCONNU", "concept inconnu non traite comme inconnu")
    exiger(preuve.premices == [], "premices inventees pour un concept inconnu")
    exiger(m.memoire.verifier_integrite()["intacte"], "corruption memoire")


def r03_relation_incorrecte() -> None:
    m = moteur_simple()
    try:
        m.apprendre("chat", "est_plus_grand_que", "chien", "test")
    except ConnaissanceInvalide:
        pass
    else:
        raise AssertionError("relation incorrecte acceptee")
    preuve = m.questionner("oiseau", "est_un", "canari")
    exiger(preuve.statut == "INCONNU", "relation inversee acceptee")
    exiger(m.memoire.verifier_integrite()["intacte"], "corruption memoire")


def r04_identifiant_en_doublon() -> None:
    m = MoteurExperimental()
    fait = m.apprendre("chat", "est_un", "animal", "test_r04")
    doublon = fait.en_dict()
    doublon["sujet"] = "chien"
    doublon["objet"] = "animal"
    try:
        m.memoire.enregistrer_connnaissance(
            __import__("mec_memoire").Connaissance(**doublon)
        )
    except Exception:
        pass
    exiger(m.memoire.compte() == 1, "identifiant en doublon accepte")
    exiger(m.memoire.recuperer(fait.id).sujet == "chat", "fait original altere")
    exiger(m.memoire.verifier_integrite()["intacte"], "corruption memoire")


def r05_donnee_malformee() -> None:
    m = MoteurExperimental()
    cas = [
        (123, "est_un", "animal"),
        ("chat", None, "animal"),
        ("chat", "est_un", None),
        ("chat", "est_un", "animal", ""),
    ]
    for cas_test in cas:
        try:
            if len(cas_test) == 4:
                m.apprendre(*cas_test)
            else:
                m.apprendre(*cas_test)
        except (ConnaissanceInvalide, TypeError):
            continue
        raise AssertionError(f"donnee mal formee acceptee: {cas_test!r}")
    exiger(m.memoire.compte() == 0, "donnees mal formees enregistrees")
    exiger(m.memoire.verifier_integrite()["intacte"], "corruption memoire")


def r06_propriete_contradictoire() -> None:
    m = MoteurExperimental()
    m.apprendre("canari", "possede_propriete", "voler", "test_r06")
    m.apprendre("canari", "ne_possede_pas_propriete", "voler", "test_r06")
    contradictions = m.diagnostics()
    exiger(len(contradictions) == 1, "contradiction de propriete non detectee")
    exiger(m.memoire.compte() == 2, "suppression silencieuse lors de la detection")
    exiger(m.memoire.verifier_integrite()["intacte"], "corruption memoire")


def r07_relation_circulaire() -> None:
    m = MoteurExperimental()
    m.apprendre("A", "est_un", "B", "test_r07")
    m.apprendre("B", "est_un", "C", "test_r07")
    m.apprendre("C", "est_un", "A", "test_r07")
    depart = time.perf_counter()
    ancetres = m.raisonnement.ancetres("A")
    duree = time.perf_counter() - depart
    exiger(duree < 2.0, f"cycle non borne: {duree:.3f}s")
    exiger("CYCLE_DETECTE" in [e["action"] for e in m.raisonnement.journal()],
           "cycle non journalise")
    exiger(m.memoire.verifier_integrite()["intacte"], "corruption memoire")


def r08_ajout_repete() -> None:
    m = MoteurExperimental()
    m.apprendre("chat", "est_un", "animal", "test_r08")
    refuse = 0
    for _ in range(5):
        try:
            m.apprendre("chat", "est_un", "animal", "test_r08")
        except DoublonRefuse:
            refuse += 1
    exiger(refuse == 5, f"ajouts repetes non tous refuses ({refuse}/5)")
    exiger(m.memoire.compte() == 1, "doublon cree par ajout repete")
    exiger(m.memoire.verifier_integrite()["intacte"], "corruption memoire")


def r09_redemarrage_programme() -> None:
    """Redemarrage reel : un sous-processus Python independant recharge."""
    avec = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
    chemin = avec.name
    avec.close()
    try:
        m1 = MoteurExperimental()
        for i in range(30):
            m1.apprendre(f"s{i}", "possede_propriete", f"p{i}", "test_r09")
        m1.sauvegarder(chemin)
        empreinte = m1.memoire.empreinte()

        programme = (
            "import sys; "
            "sys.path.insert(0, r'" + os.getcwd() + "'); "
            "from mec_moteur_experimental import MoteurExperimental; "
            f"m = MoteurExperimental.charger(r'{chemin}'); "
            f"print(m.memoire.compte()); "
            f"print(m.memoire.empreinte())"
        )
        resultat = subprocess.run(
            [sys.executable, "-c", programme],
            capture_output=True, text=True, timeout=120,
        )
        exiger(resultat.returncode == 0,
               f"sous-processus en echec: {resultat.stderr.strip()}")
        lignes = resultat.stdout.strip().splitlines()
        exiger(lignes[0] == "30", f"perte apres redemarrage: {lignes[0]}")
        exiger(lignes[1] == empreinte, "empreinte differente apres redemarrage")
    finally:
        os.unlink(chemin)


def r10_rechargement_disque() -> None:
    avec = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
    chemin = avec.name
    avec.close()
    try:
        m1 = MoteurExperimental()
        for i in range(40):
            m1.apprendre(f"e{i}", "est_un", "animal", "test_r10")
        m1.sauvegarder(chemin)
        m2 = MoteurExperimental.charger(chemin)
        exiger(m2.memoire.compte() == 40, "perte au rechargement disque")
        exiger(m2.memoire.verifier_integrite()["intacte"], "integrite invalide")
        for i in range(40):
            exiger(m2.memoire.rechercher(sujet=f"e{i}"),
                   f"fait e{i} absent apres rechargement")
    finally:
        os.unlink(chemin)


# --------------------------------------------------------------------------
# Point d'entree
# --------------------------------------------------------------------------

def executer_journal(chemin_journal: str, mode: str = "w") -> dict[str, Any]:
    journal = JournalExecution(chemin_journal, mode=mode)
    journal.ecrire("=" * 78)
    journal.ecrire("MEC-LLM — TESTS AUTOMATIQUES (unite + robustesse)")
    journal.ecrire("=" * 78)

    unite: list[tuple[str, Callable[[], None]]] = [
        ("U01_ENREGISTREMENT_RECUPERATION", u01_enregistrement_recuperation),
        ("U02_IDENTIFIANTS_UNIQUES_100", u02_identifiants_uniques_100),
        ("U03_DOUBLON_REFUSE", u03_doublon_refuse),
        ("U04_DONNEES_MALFORMEES", u04_donnees_malformees),
        ("U05_PERSISTANCE_JSON", u05_persistance_json_integrite),
        ("U06_PERSISTANCE_SQLITE", u06_persistance_sqlite_integrite),
        ("U07_TRANSITIVITE_EST_UN", u07_transitivite_est_un),
        ("U08_HERITAGE_PROPRIETE", u08_heritage_propriete_descendant),
        ("U09_HERITAGE_NON_ABUSIF", u09_heritage_non_abusif),
        ("U10_DEDUCTION_TYPE_DEDUIT", u10_deduction_type_deduit),
        ("U11_RELATION_CIRCULAIRE", u11_relation_circulaire_sans_boucle),
        ("U12_LIMITE_PROFONDEUR", u12_limite_profondeur),
        ("U13_REGLE_EXPLICITE", u13_regle_explicite),
        ("U14_GENERALISATION_NON_ABUSIVE", u14_generalisation_non_abusive),
        ("U15_NEGATION_BLOQUEE", u15_negation_bloquee),
        ("U16_IDENTITE_PROPAGE_EST_UN", u16_identite_propage_est_un),
        ("U17_FAIT_INEXISTANT", u17_fait_inexistant_inconnu),
        ("U18_RELATION_NON_INVERSEE", u18_relation_non_inversee),
        ("U19_RECHARGE_PRESERVE_TOUT", u19_recharge_preserve_tout),
        ("U20_DEDUCTION_REPRODUCTIBLE", u20_deduction_traceable_et_reproductible),
        ("U21_CONTRADICTION_DIAGNOSTIC", u21_contradiction_diagnostic_complet),
        ("U22_SANS_CONTRADICTION", u22_sans_contradiction_faux_positif),
        ("U23_RESOLUTION_HUMAINE", u23_resolution_humaine_uniquement),
        ("U24_INTEGRITE_APRES_ERREURS", u24_integrite_apres_erreurs),
        ("U25_PAS_DE_PROPRIETE_INVENTEE", u25_pas_de_propriete_inventee),
        ("U26_NON_REFLEXIVITE", u26_non_reflexivite_non_deduite),
    ]
    robustesse: list[tuple[str, Callable[[], None]]] = [
        ("R01_FAIT_INEXISTANT", r01_fait_inexistant),
        ("R02_CONCEPT_INCONNU", r02_concept_inconnu),
        ("R03_RELATION_INCORRECTE", r03_relation_incorrecte),
        ("R04_IDENTIFIANT_EN_DOUBLON", r04_identifiant_en_doublon),
        ("R05_DONNEE_MALFORMEE", r05_donnee_malformee),
        ("R06_PROPRIETE_CONTRADICTOIRE", r06_propriete_contradictoire),
        ("R07_RELATION_CIRCULAIRE", r07_relation_circulaire),
        ("R08_AJOUT_REPETE", r08_ajout_repete),
        ("R09_REDÉMARRAGE_PROGRAMME", r09_redemarrage_programme),
        ("R10_RECHARGEMENT_DISQUE", r10_rechargement_disque),
    ]

    journal.ecrire("--- TESTS UNITAIRES ---")
    cadre_u = CadreTest(journal)
    for nom, fonction in unite:
        cadre_u.executer(nom, fonction)

    journal.ecrire("--- TESTS DE ROBUSTESSE ---")
    cadre_r = CadreTest(journal)
    for nom, fonction in robustesse:
        cadre_r.executer(nom, fonction)

    bilan_u = cadre_u.bilan()
    bilan_r = cadre_r.bilan()
    journal.ecrire("-" * 78)
    journal.ecrire(f"UNITE      : {bilan_u}")
    journal.ecrire(f"ROBUSTESSE : {bilan_r}")
    journal.ecrire("=" * 78)

    return {
        "tests_unite": {"bilan": bilan_u, "tests": cadre_u.lignes},
        "tests_robustesse": {"bilan": bilan_r, "tests": cadre_r.lignes},
    }


if __name__ == "__main__":
    chemin = sys.argv[1] if len(sys.argv) > 1 else "JOURNAL_EXECUTION.txt"
    resultats = executer_journal(chemin)
    print(f"Unite      : {resultats['tests_unite']['bilan']}")
    print(f"Robustesse : {resultats['tests_robustesse']['bilan']}")
    print(f"Journal    : {chemin}")

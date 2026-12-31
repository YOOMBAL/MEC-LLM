"""
mec_tests_corrections.py — VERSION V25
======================================
Suite INDEPENDANTE des corrections F1, F2, F3c, F5 + tests de non-regression.

Exigences couvertes par l'arbitrage officiel :
  - exécution individuelle et ensemble ;
  - exécution apres redemarrage ;
  - cas coherents, contradictoires, limites, inconnus ;
  - verification des resultats ET des preuves / relations utilisees.

Chaque test possede : identifiant, objectif, entrees, attendu, observe,
statut, preuve (contenu reel de la preuve du moteur).

Usage :
  python3 mec_tests_corrections.py tout
  python3 mec_tests_corrections.py F1.1
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Optional

from mec_moteur_experimental import MoteurExperimental


# --------------------------------------------------------------------------
# Cadre
# --------------------------------------------------------------------------

@dataclass
class TestCorrection:
    identifiant: str
    objectif: str
    categorie: str
    entrees: dict[str, Any] = field(default_factory=dict)
    attendu: Any = None
    observe: Any = None
    statut: str = "NON_EXECUTE"
    preuve: dict[str, Any] = field(default_factory=dict)
    duree_s: float = 0.0

    def en_dict(self) -> dict[str, Any]:
        return {
            "identifiant": self.identifiant, "objectif": self.objectif,
            "categorie": self.categorie, "entrees": self.entrees,
            "attendu": self.attendu, "observe": self.observe,
            "statut": self.statut, "preuve": self.preuve,
            "duree_s": round(self.duree_s, 6),
        }


class CadreCorrections:
    def __init__(self, journal=None) -> None:
        self.journal = journal
        self.tests: dict[str, TestCorrection] = {}
        self.ordre: list[str] = []

    def enregistrer(self, test: TestCorrection) -> None:
        self.tests[test.identifiant] = test
        self.ordre.append(test.identifiant)

    def executer(self, identifiant: str,
                 fonction: Callable[[TestCorrection], None]) -> str:
        test = self.tests[identifiant]
        depart = time.perf_counter()
        try:
            fonction(test)
            test.statut = "REUSSI" if test.attendu == test.observe else "ECHOUE"
        except AssertionError as exc:
            test.statut = "ECHOUE"
            test.preuve = {"assertion": str(exc)}
        except Exception as exc:
            test.statut = "NON_CONCLUANT"
            test.preuve = {"exception": f"{type(exc).__name__}: {exc}"}
        test.duree_s = time.perf_counter() - depart
        if self.journal:
            self.journal.ecrire(
                f"TEST {identifiant} [{test.categorie}] : [{test.statut}] "
                f"({test.duree_s:.6f}s) attendu={test.attendu!r} "
                f"observe={test.observe!r}")
        return test.statut

    def bilan(self) -> dict[str, int]:
        statuts = {"realises": 0, "REUSSI": 0, "ECHOUE": 0,
                   "NON_CONCLUANT": 0, "NON_EXECUTE": 0}
        for test in self.tests.values():
            if test.statut != "NON_EXECUTE":
                statuts["realises"] += 1
            statuts[test.statut] = statuts.get(test.statut, 0) + 1
        return statuts


def exiger(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def moteur_plateau() -> MoteurExperimental:
    """Plateau canari/oiseau/animal/vivant."""
    m = MoteurExperimental()
    m.apprendre("canari", "est_un", "oiseau", "test")
    m.apprendre("oiseau", "est_un", "animal", "test")
    m.apprendre("animal", "possede_propriete", "vivant", "test")
    return m


# ==========================================================================
# F1 — la negation explicite bloque l'heritage positif
# ==========================================================================

def f1_1(t: TestCorrection) -> None:
    """Négation directe : l'héritage positif est bloqué."""
    m = MoteurExperimental()
    m.apprendre("canari", "est_un", "oiseau", "test")
    m.apprendre("oiseau", "est_un", "animal", "test")
    m.apprendre("animal", "possede_propriete", "vivant", "test")
    m.apprendre("canari", "ne_possede_pas_propriete", "vivant", "test")
    p = m.questionner("canari", "possede_propriete", "vivant")
    t.observe = p.statut
    t.attendu = "CONTREDIT"
    t.preuve = p.en_dict()
    exiger(p.statut == "CONTREDIT", f"F1.1 obtenu: {p.statut}")
    exiger("R5_NEGATION_BLOQUE" == p.regle, f"F1.1 regle: {p.regle}")
    exiger(len(p.premices) >= 2, "F1.1 les deux prémisses doivent être présentes")


def f1_2(t: TestCorrection) -> None:
    """Négation héritée (avec règle R7) : l'héritage positif reste bloqué."""
    m = MoteurExperimental()
    m.apprendre("oiseau", "est_un", "animal", "test")
    m.apprendre("animal", "possede_propriete", "vivant", "test")
    m.apprendre("canari", "est_un", "oiseau", "test")
    m.enregistrer_regle_negation("oiseau", "vivant", "test")
    m.apprendre("oiseau", "ne_possede_pas_propriete", "vivant", "test")
    p = m.questionner("canari", "possede_propriete", "vivant")
    n = m.questionner("canari", "ne_possede_pas_propriete", "vivant")
    t.observe = (p.statut, n.statut)
    t.attendu = ("CONTREDIT", "DEDUIT")
    t.preuve = {"positif": p.en_dict(), "negatif": n.en_dict()}
    exiger(p.statut == "CONTREDIT", f"F1.2 positif: {p.statut}")
    exiger(n.statut == "DEDUIT", f"F1.2 negatif: {n.statut}")


def f1_3(t: TestCorrection) -> None:
    """Négation + propriété positive : conflit explicite conservé."""
    m = MoteurExperimental()
    m.apprendre("canari", "possede_propriete", "voler", "test")
    m.apprendre("canari", "ne_possede_pas_propriete", "voler", "test")
    p = m.questionner("canari", "possede_propriete", "voler")
    t.observe = p.statut
    t.attendu = "CONTREDIT"
    t.preuve = p.en_dict()
    exiger(p.statut == "CONTREDIT", f"F1.3 obtenu: {p.statut}")


def f1_4(t: TestCorrection) -> None:
    """Conflit multi-niveaux : ancêtre positif + descendant qui nie."""
    m = MoteurExperimental()
    m.apprendre("canari", "est_un", "oiseau", "test")
    m.apprendre("oiseau", "est_un", "animal", "test")
    m.apprendre("animal", "possede_propriete", "vivant", "test")
    m.apprendre("oiseau", "possede_propriete", "vivant", "test")
    m.apprendre("canari", "ne_possede_pas_propriete", "vivant", "test")
    p = m.questionner("canari", "possede_propriete", "vivant")
    t.observe = p.statut
    t.attendu = "CONTREDIT"
    t.preuve = p.en_dict()
    exiger(p.statut == "CONTREDIT", f"F1.4 obtenu: {p.statut}")


def f1_5(t: TestCorrection) -> None:
    """Négation invalidée par décision humaine : l'héritage redevient possible."""
    m = MoteurExperimental()
    m.apprendre("canari", "est_un", "oiseau", "test")
    m.apprendre("oiseau", "est_un", "animal", "test")
    m.apprendre("animal", "possede_propriete", "vivant", "test")
    neg = m.apprendre("canari", "ne_possede_pas_propriete", "vivant", "test")
    p1 = m.questionner("canari", "possede_propriete", "vivant")
    exiger(p1.statut == "CONTREDIT", f"F1.5 avant: {p1.statut}")
    # decision humaine : la negation est invalidee
    m.memoire.changer_statut(neg.id, "REJETE")
    p2 = m.questionner("canari", "possede_propriete", "vivant")
    t.observe = (p1.statut, p2.statut)
    t.attendu = ("CONTREDIT", "DEDUIT")
    t.preuve = {"avant": p1.en_dict(), "apres_invalidation": p2.en_dict(),
                "negation_statut": m.memoire.recuperer(neg.id).statut}
    exiger(p2.statut == "DEDUIT", f"F1.5 apres: {p2.statut}")
    exiger(m.memoire.recuperer(neg.id).statut == "REJETE",
           "F1.5 la négation rejetée doit rester conservée")


# ==========================================================================
# F2 — R5 avant R1
# ==========================================================================

def f2_1(t: TestCorrection) -> None:
    """Transitivité bloquée par une différence explicite."""
    m = MoteurExperimental()
    m.apprendre("A", "est_un", "C", "test")
    m.apprendre("C", "est_un", "B", "test")
    m.apprendre("A", "est_différent_de", "B", "test")
    p = m.questionner("A", "est_un", "B")
    t.observe = p.statut
    t.attendu = "CONTREDIT"
    t.preuve = p.en_dict()
    exiger(p.statut == "CONTREDIT", f"F2.1 obtenu: {p.statut}")
    exiger(p.regle == "R5_NEGATION_BLOQUE", f"F2.1 regle: {p.regle}")


def f2_2(t: TestCorrection) -> None:
    """Non-contournement par un chemin long (3 sauts)."""
    m = MoteurExperimental()
    m.apprendre("A", "est_un", "C1", "test")
    m.apprendre("C1", "est_un", "C2", "test")
    m.apprendre("C2", "est_un", "C3", "test")
    m.apprendre("C3", "est_un", "B", "test")
    m.apprendre("A", "est_différent_de", "B", "test")
    p = m.questionner("A", "est_un", "B")
    t.observe = p.statut
    t.attendu = "CONTREDIT"
    t.preuve = p.en_dict()
    exiger(p.statut == "CONTREDIT", f"F2.2 obtenu: {p.statut}")


def f2_3(t: TestCorrection) -> None:
    """Non-contournement par l'identité."""
    m = MoteurExperimental()
    m.apprendre("A", "est_identique_à", "C", "test")
    m.apprendre("C", "est_un", "B", "test")
    m.apprendre("A", "est_différent_de", "B", "test")
    p = m.questionner("A", "est_un", "B")
    t.observe = p.statut
    t.attendu = "CONTREDIT"
    t.preuve = p.en_dict()
    exiger(p.statut == "CONTREDIT", f"F2.3 obtenu: {p.statut}")


def f2_4(t: TestCorrection) -> None:
    """Non-contournement par une règle explicite (R3)."""
    m = MoteurExperimental()
    m.apprendre("C", "est_un", "B", "test")
    m.apprendre("A", "est_un", "C", "test")
    m.apprendre("A", "est_différent_de", "B", "test")
    regle = m.raisonnement.enregistrer_regle("C", "est_un", "B", "test")
    p = m.raisonnement.appliquer_regle(regle.id, "A")
    t.observe = p.statut
    t.attendu = "CONTREDIT"
    t.preuve = p.en_dict()
    exiger(p.statut == "CONTREDIT", f"F2.4 obtenu: {p.statut}")
    exiger(p.regle == "R5_NEGATION_BLOQUE", f"F2.4 regle: {p.regle}")


def f2_5(t: TestCorrection) -> None:
    """Fait direct + différence explicite : le conflit est signalé."""
    m = MoteurExperimental()
    m.apprendre("A", "est_un", "B", "test")
    m.apprendre("A", "est_différent_de", "B", "test")
    p = m.questionner("A", "est_un", "B")
    t.observe = p.statut
    t.attendu = "CONTREDIT"
    t.preuve = p.en_dict()
    exiger(p.statut == "CONTREDIT", f"F2.5 obtenu: {p.statut}")


def f2_6(t: TestCorrection) -> None:
    """L'ordre R5-avant-R1 est respecté dans heriter_proprietes aussi."""
    m = MoteurExperimental()
    m.apprendre("canari", "est_un", "oiseau", "test")
    m.apprendre("oiseau", "possede_propriete", "voler", "test")
    m.apprendre("canari", "ne_possede_pas_propriete", "voler", "test")
    preuves = m.raisonnement.heriter_proprietes("canari")
    bloques = [p for p in preuves if p.objet == "voler"]
    t.observe = [p.statut for p in bloques]
    t.attendu = ["CONTREDIT"]
    t.preuve = [p.en_dict() for p in bloques]
    exiger(len(bloques) == 1, f"F2.6 preuves: {len(bloques)}")
    exiger(bloques[0].statut == "CONTREDIT", f"F2.6: {bloques[0].statut}")


# ==========================================================================
# F3c — symétrie de est_identique_à (+ R8 transitivité, décision distincte)
# ==========================================================================

def f3_1(t: TestCorrection) -> None:
    """Symétrie : B est_identique_à A déduit de A est_identique_à B."""
    m = MoteurExperimental()
    m.apprendre("sparrow", "est_identique_à", "canari", "test")
    p = m.questionner("canari", "est_identique_à", "sparrow")
    t.observe = p.statut
    t.attendu = "DEDUIT"
    t.preuve = p.en_dict()
    exiger(p.statut == "DEDUIT", f"F3.1 obtenu: {p.statut}")
    exiger(p.regle == "R6_IDENTITE_SYMETRIE", f"F3.1 regle: {p.regle}")


def f3_2(t: TestCorrection) -> None:
    """Symétrie dans les deux sens (aller-retour)."""
    m = MoteurExperimental()
    m.apprendre("sparrow", "est_identique_à", "canari", "test")
    p1 = m.questionner("canari", "est_identique_à", "sparrow")
    p2 = m.questionner("sparrow", "est_identique_à", "canari")
    t.observe = (p1.statut, p2.statut)
    t.attendu = ("DEDUIT", "ACQUIS")
    t.preuve = {"aller": p1.en_dict(), "retour": p2.en_dict()}
    exiger(p1.statut == "DEDUIT" and p2.statut == "ACQUIS",
           f"F3.2: {p1.statut}/{p2.statut}")


def f3_3(t: TestCorrection) -> None:
    """Pas de duplication inutile dans les prémisses."""
    m = MoteurExperimental()
    m.apprendre("sparrow", "est_identique_à", "canari", "test")
    p = m.questionner("canari", "est_identique_à", "sparrow")
    t.observe = len(p.premices)
    t.attendu = 1
    t.preuve = p.en_dict()
    exiger(len(p.premices) == 1, f"F3.3 prémisses: {p.premices}")


def f3_4(t: TestCorrection) -> None:
    """Conservation de la provenance."""
    m = MoteurExperimental()
    fait = m.apprendre("sparrow", "est_identique_à", "canari", "source_x")
    p = m.questionner("canari", "est_identique_à", "sparrow")
    origine = m.memoire.recuperer(fait.id).origine
    t.observe = (p.statut, origine)
    t.attendu = ("DEDUIT", "source_x")
    t.preuve = {"preuve": p.en_dict(), "fait": m.memoire.recuperer(fait.id).en_dict()}
    exiger(origine == "source_x", "F3.4 provenance perdue")


def f3_5(t: TestCorrection) -> None:
    """Cohérence après redémarrage (sous-processus indépendant)."""
    avec = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
    chemin = avec.name
    avec.close()
    try:
        m = MoteurExperimental()
        m.apprendre("sparrow", "est_identique_à", "canari", "test")
        m.sauvegarder(chemin)
        programme = (
            "import sys; sys.path.insert(0, r'" + os.getcwd() + "'); "
            "from mec_moteur_experimental import MoteurExperimental; "
            f"m = MoteurExperimental.charger(r'{chemin}'); "
            "p = m.questionner('canari', 'est_identique_à', 'sparrow'); "
            "print(p.statut); print(p.regle)"
        )
        res = subprocess.run([sys.executable, "-c", programme],
                             capture_output=True, text=True, timeout=120)
        lignes = res.stdout.strip().splitlines()
        t.observe = lignes[:2]
        t.attendu = ["DEDUIT", "R6_IDENTITE_SYMETRIE"]
        t.preuve = {"stdout": res.stdout, "stderr": res.stderr}
        exiger(res.returncode == 0, "F3.5 sous-processus en échec")
        exiger(lignes[:2] == ["DEDUIT", "R6_IDENTITE_SYMETRIE"],
               f"F3.5 après redémarrage: {lignes[:2]}")
    finally:
        os.unlink(chemin)


def f3_6(t: TestCorrection) -> None:
    """Identités contradictoires détectées."""
    m = MoteurExperimental()
    m.apprendre("A", "est_identique_à", "B", "test")
    m.apprendre("A", "est_différent_de", "B", "test")
    diags = m.diagnostics()
    t.observe = len(diags)
    t.attendu = 1
    t.preuve = [d.en_dict() for d in diags]
    exiger(len(diags) == 1, f"F3.6 contradictions: {len(diags)}")
    exiger(diags[0].type == "IDENTITE_OPPOSEE", "F3.6 type inattendu")


def f3_7(t: TestCorrection) -> None:
    """Transitivité de l'identité (R8) — décision distincte de la symétrie."""
    m = MoteurExperimental()
    m.apprendre("A", "est_identique_à", "B", "test")
    m.apprendre("B", "est_identique_à", "C", "test")
    p = m.questionner("A", "est_identique_à", "C")
    t.observe = p.statut
    t.attendu = "DEDUIT"
    t.preuve = p.en_dict()
    exiger(p.statut == "DEDUIT", f"F3.7 obtenu: {p.statut}")
    exiger(p.regle == "R8_IDENTITE_TRANSITIVITE", f"F3.7 regle: {p.regle}")


def f3_8(t: TestCorrection) -> None:
    """Symétrie ≠ transitivité : les deux règles sont distinctes et tracables."""
    m = MoteurExperimental()
    m.apprendre("A", "est_identique_à", "B", "test")
    m.apprendre("B", "est_identique_à", "C", "test")
    sym = m.questionner("B", "est_identique_à", "A")
    tra = m.questionner("A", "est_identique_à", "C")
    t.observe = (sym.regle, tra.regle)
    t.attendu = ("R6_IDENTITE_SYMETRIE", "R8_IDENTITE_TRANSITIVITE")
    t.preuve = {"symetrie": sym.en_dict(), "transitivite": tra.en_dict()}
    exiger(sym.regle == "R6_IDENTITE_SYMETRIE", "F3.8 symétrie")
    exiger(tra.regle == "R8_IDENTITE_TRANSITIVITE", "F3.8 transitivité")


# ==========================================================================
# F5 — héritage des négations
# ==========================================================================

def f5_1(t: TestCorrection) -> None:
    """Sans règle R7, une négation parente donne A_VERIFIER."""
    m = MoteurExperimental()
    m.apprendre("oiseau", "ne_possede_pas_propriete", "nager", "test")
    m.apprendre("canari", "est_un", "oiseau", "test")
    p = m.questionner("canari", "ne_possede_pas_propriete", "nager")
    t.observe = p.statut
    t.attendu = "A_VERIFIER"
    t.preuve = p.en_dict()
    exiger(p.statut == "A_VERIFIER", f"F5.1 obtenu: {p.statut}")


def f5_2(t: TestCorrection) -> None:
    """Avec une règle R7 explicite, la négation est héritée."""
    m = MoteurExperimental()
    m.apprendre("oiseau", "ne_possede_pas_propriete", "nager", "test")
    m.apprendre("canari", "est_un", "oiseau", "test")
    m.enregistrer_regle_negation("oiseau", "nager", "test")
    p = m.questionner("canari", "ne_possede_pas_propriete", "nager")
    t.observe = p.statut
    t.attendu = "DEDUIT"
    t.preuve = p.en_dict()
    exiger(p.statut == "DEDUIT", f"F5.2 obtenu: {p.statut}")
    exiger(p.regle == "R7_NEGATION_HERITABLE", f"F5.2 regle: {p.regle}")


def f5_3(t: TestCorrection) -> None:
    """Les cinq états sont distingués par etat_propriete."""
    m = MoteurExperimental()
    m.apprendre("chat", "possede_propriete", "poil", "test")
    m.apprendre("poisson", "ne_possede_pas_propriete", "poil", "test")
    m.apprendre("oiseau", "est_un", "animal", "test")
    m.apprendre("animal", "possede_propriete", "vivant", "test")
    m.apprendre("canari", "est_un", "oiseau", "test")
    m.apprendre("canari", "possede_propriete", "x", "test")
    m.apprendre("canari", "ne_possede_pas_propriete", "x", "test")
    etats = {
        "positive_acquise": m.etat_propriete("chat", "poil")["etat"],
        "negative_acquise": m.etat_propriete("poisson", "poil")["etat"],
        "positive_deduite": m.etat_propriete("canari", "vivant")["etat"],
        "contradiction": m.etat_propriete("canari", "x")["etat"],
        "inconnue": m.etat_propriete("chat", "nager")["etat"],
    }
    t.observe = etats
    t.attendu = {
        "positive_acquise": "POSITIVE_ACQUISE",
        "negative_acquise": "NEGATIVE_ACQUISE",
        "positive_deduite": "POSITIVE_DEDUITE",
        "contradiction": "CONTRADICTION_EXPLICITE",
        "inconnue": "INCONNUE",
    }
    t.preuve = etats
    exiger(etats == t.attendu, f"F5.3: {etats}")


def f5_4(t: TestCorrection) -> None:
    """Une négation de classe entière n'est pas propagée sans justification."""
    m = MoteurExperimental()
    m.apprendre("oiseau", "ne_possede_pas_propriete", "nager", "test")
    m.apprendre("canari", "est_un", "oiseau", "test")
    m.apprendre("pinson", "est_un", "oiseau", "test")
    p1 = m.questionner("canari", "ne_possede_pas_propriete", "nager")
    p2 = m.questionner("pinson", "ne_possede_pas_propriete", "nager")
    t.observe = (p1.statut, p2.statut)
    t.attendu = ("A_VERIFIER", "A_VERIFIER")
    t.preuve = {"canari": p1.en_dict(), "pinson": p2.en_dict()}
    exiger(p1.statut == "A_VERIFIER" and p2.statut == "A_VERIFIER",
           "F5.4 propagation automatique injustifiée")


def f5_5(t: TestCorrection) -> None:
    """Ambiguïté : jamais de conclusion certaine."""
    m = MoteurExperimental()
    m.apprendre("oiseau", "ne_possede_pas_propriete", "nager", "test")
    m.apprendre("canari", "est_un", "oiseau", "test")
    p = m.questionner("canari", "ne_possede_pas_propriete", "nager")
    t.observe = p.statut
    t.attendu = "A_VERIFIER"
    t.preuve = p.en_dict()
    exiger(p.statut == "A_VERIFIER", f"F5.5: {p.statut}")
    exiger("certaine interdite" in " ".join(p.etapes),
           "F5.5 la justification doit expliquer le choix")


def f5_6(t: TestCorrection) -> None:
    """La négation héritée ne crée pas de doublon."""
    m = MoteurExperimental()
    m.apprendre("oiseau", "ne_possede_pas_propriete", "nager", "test")
    m.apprendre("canari", "est_un", "oiseau", "test")
    m.enregistrer_regle_negation("oiseau", "nager", "test")
    p = m.raisonnement.verifier("canari", "ne_possede_pas_propriete", "nager")
    m.enregistrer_deduction(p)
    avant = m.memoire.compte()
    p2 = m.raisonnement.verifier("canari", "ne_possede_pas_propriete", "nager")
    t.observe = (avant, m.memoire.compte())
    t.attendu = (avant, avant)
    t.preuve = {"premiere": p.en_dict(), "seconde": p2.en_dict(),
                "compte": m.memoire.compte()}
    exiger(m.memoire.compte() == avant, "F5.6 doublon créé")


# ==========================================================================
# G — non-régression V24
# ==========================================================================

def g_1(t: TestCorrection) -> None:
    """Transitivité simple."""
    m = moteur_plateau()
    p = m.questionner("canari", "est_un", "animal")
    t.observe = p.statut
    t.attendu = "DEDUIT"
    t.preuve = p.en_dict()
    exiger(p.statut == "DEDUIT", "G.1")


def g_2(t: TestCorrection) -> None:
    """Héritage non abusif."""
    m = moteur_plateau()
    m.apprendre("poisson", "est_un", "animal", "test")
    m.apprendre("poisson", "possede_propriete", "vit_dans_eau", "test")
    p = m.questionner("canari", "possede_propriete", "vit_dans_eau")
    t.observe = p.statut
    t.attendu = "INCONNU"
    t.preuve = p.en_dict()
    exiger(p.statut == "INCONNU", "G.2")


def g_3(t: TestCorrection) -> None:
    """Aucune propriété inventée."""
    m = moteur_plateau()
    p = m.questionner("canari", "possede_propriete", "parler")
    t.observe = p.statut
    t.attendu = "INCONNU"
    t.preuve = p.en_dict()
    exiger(p.statut == "INCONNU", "G.3")


def g_4(t: TestCorrection) -> None:
    """Relation non inversée."""
    m = moteur_plateau()
    p = m.questionner("oiseau", "est_un", "canari")
    t.observe = p.statut
    t.attendu = "INCONNU"
    t.preuve = p.en_dict()
    exiger(p.statut == "INCONNU", "G.4")


def g_5(t: TestCorrection) -> None:
    """Une déduction n'est jamais enregistrée comme ACQUIS."""
    m = moteur_plateau()
    p = m.questionner("canari", "est_un", "animal")
    f = m.enregistrer_deduction(p)
    t.observe = f.type
    t.attendu = "DEDUIT"
    t.preuve = f.en_dict()
    exiger(f.type == "DEDUIT", "G.5")


def g_6(t: TestCorrection) -> None:
    """Contradiction explicite détectée (deux faits opposés en mémoire)."""
    m = MoteurExperimental()
    m.apprendre("canari", "possede_propriete", "vivant", "test")
    m.apprendre("canari", "ne_possede_pas_propriete", "vivant", "test")
    diags = m.diagnostics()
    t.observe = len(diags)
    t.attendu = 1
    t.preuve = [d.en_dict() for d in diags]
    exiger(len(diags) == 1, f"G.6: {len(diags)}")


def g_7(t: TestCorrection) -> None:
    """Cycle borné."""
    m = MoteurExperimental(max_profondeur=50)
    m.apprendre("A", "est_un", "B", "test")
    m.apprendre("B", "est_un", "A", "test")
    import time as _time
    depart = _time.perf_counter()
    m.raisonnement.ancetres("A")
    duree = _time.perf_counter() - depart
    t.observe = duree < 2.0
    t.attendu = True
    t.preuve = {"duree_s": duree,
                "cycles": [e for e in m.raisonnement.journal()
                           if e["action"] == "CYCLE_DETECTE"]}
    exiger(duree < 2.0, f"G.7 durée: {duree:.3f}s")


def g_8(t: TestCorrection) -> None:
    """Persistance JSON/SQLite."""
    avec = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
    chemin = avec.name
    avec.close()
    avec2 = tempfile.NamedTemporaryFile(suffix=".sqlite", delete=False)
    chemin2 = avec2.name
    avec2.close()
    try:
        m = MoteurExperimental()
        m.apprendre("sparrow", "est_identique_à", "canari", "test")
        m.apprendre("canari", "est_un", "oiseau", "test")
        m.sauvegarder(chemin, chemin2)
        from mec_memoire import Memoire
        m2 = Memoire.charger_json(chemin)
        m3 = Memoire.charger_sqlite(chemin2)
        t.observe = (m2.compte(), m3.compte())
        t.attendu = (2, 2)
        t.preuve = {"json": m2.verifier_integrite(),
                    "sqlite": m3.verifier_integrite()}
        exiger(m2.compte() == 2 and m3.compte() == 2, "G.8")
    finally:
        os.unlink(chemin)
        os.unlink(chemin2)


def g_9(t: TestCorrection) -> None:
    """Redémarrage : corrections préservées après rechargement."""
    avec = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
    chemin = avec.name
    avec.close()
    try:
        m = MoteurExperimental()
        m.apprendre("oiseau", "possede_propriete", "voler", "test")
        m.apprendre("canari", "est_un", "oiseau", "test")
        m.apprendre("canari", "ne_possede_pas_propriete", "voler", "test")
        m.sauvegarder(chemin)
        programme = (
            "import sys; sys.path.insert(0, r'" + os.getcwd() + "'); "
            "from mec_moteur_experimental import MoteurExperimental; "
            f"m = MoteurExperimental.charger(r'{chemin}'); "
            "p = m.questionner('canari', 'possede_propriete', 'voler'); "
            "print(p.statut)"
        )
        res = subprocess.run([sys.executable, "-c", programme],
                             capture_output=True, text=True, timeout=120)
        t.observe = res.stdout.strip()
        t.attendu = "CONTREDIT"
        t.preuve = {"stdout": res.stdout, "stderr": res.stderr}
        exiger(res.stdout.strip() == "CONTREDIT", f"G.9: {res.stdout.strip()}")
    finally:
        os.unlink(chemin)


def g_10(t: TestCorrection) -> None:
    """Mémoire : 100 faits enregistrés et retrouvés."""
    m = MoteurExperimental()
    ids = [m.apprendre(f"e{i}", "possede_propriete", f"p{i}", "test").id
           for i in range(100)]
    ok = all(m.memoire.existe(i) for i in ids)
    t.observe = (len(ids), ok)
    t.attendu = (100, True)
    t.preuve = {"compte": m.memoire.compte(),
                "integrite": m.memoire.verifier_integrite()}
    exiger(len(ids) == 100 and ok, "G.10")


# ==========================================================================
# Registre
# ==========================================================================

REGISTRE: list[tuple[str, str, str, Callable[[TestCorrection], None]]] = [
    ("F1.1", "négation directe bloque l'héritage", "F1", f1_1),
    ("F1.2", "négation héritée (R7) bloque l'héritage", "F1", f1_2),
    ("F1.3", "négation + positive = conflit conservé", "F1", f1_3),
    ("F1.4", "conflit multi-niveaux", "F1", f1_4),
    ("F1.5", "négation invalidée par l'humain", "F1", f1_5),
    ("F2.1", "R5 avant R1 (2 sauts)", "F2", f2_1),
    ("F2.2", "R5 avant R1 (chemin long)", "F2", f2_2),
    ("F2.3", "R5 avant identité", "F2", f2_3),
    ("F2.4", "R5 avant règle explicite", "F2", f2_4),
    ("F2.5", "fait direct + différence", "F2", f2_5),
    ("F2.6", "R5 appliquée dans heriter_proprietes", "F2", f2_6),
    ("F3.1", "symétrie de l'identité", "F3c", f3_1),
    ("F3.2", "symétrie aller-retour", "F3c", f3_2),
    ("F3.3", "pas de duplication de prémisse", "F3c", f3_3),
    ("F3.4", "conservation de la provenance", "F3c", f3_4),
    ("F3.5", "symétrie après redémarrage", "F3c", f3_5),
    ("F3.6", "identités contradictoires détectées", "F3c", f3_6),
    ("F3.7", "transitivité de l'identité (R8)", "F3c", f3_7),
    ("F3.8", "symétrie ≠ transitivité (tracabilité)", "F3c", f3_8),
    ("F5.1", "sans R7 : A_VERIFIER", "F5", f5_1),
    ("F5.2", "avec R7 : DEDUIT", "F5", f5_2),
    ("F5.3", "cinq états distingués", "F5", f5_3),
    ("F5.4", "négation de classe non propagée sans R7", "F5", f5_4),
    ("F5.5", "ambiguïté → A_VERIFIER", "F5", f5_5),
    ("F5.6", "pas de doublon de négation héritée", "F5", f5_6),
    ("G.1", "non-régression transitivité", "G", g_1),
    ("G.2", "non-régression héritage non abusif", "G", g_2),
    ("G.3", "non-régression pas d'invention", "G", g_3),
    ("G.4", "non-régression relation non inversée", "G", g_4),
    ("G.5", "non-régression déduction jamais ACQUIS", "G", g_5),
    ("G.6", "non-régression contradiction détectée", "G", g_6),
    ("G.7", "non-régression cycle borné", "G", g_7),
    ("G.8", "non-régression persistance", "G", g_8),
    ("G.9", "non-régression corrections après redémarrage", "G", g_9),
    ("G.10", "non-régression mémoire 100", "G", g_10),
]


def construire_cadre() -> CadreCorrections:
    cadre = CadreCorrections()
    for identifiant, objectif, categorie, fonction in REGISTRE:
        cadre.enregistrer(TestCorrection(identifiant=identifiant,
                                         objectif=objectif,
                                         categorie=categorie))
    return cadre


def executer(individuel: Optional[str] = None, journal=None) -> dict[str, Any]:
    cadre = construire_cadre()
    if journal:
        cadre.journal = journal
    if individuel:
        identifiants = [individuel]
    else:
        identifiants = list(cadre.ordre)
    for identifiant, _, _, fonction in REGISTRE:
        if identifiant in identifiants:
            cadre.executer(identifiant, fonction)
    return {
        "bilan": cadre.bilan(),
        "tests": [cadre.tests[i].en_dict() for i in cadre.ordre
                  if i in identifiants],
    }


if __name__ == "__main__":
    cible = sys.argv[1] if len(sys.argv) > 1 else "tout"
    resultats = executer(None if cible == "tout" else cible)
    print(json.dumps(resultats["bilan"], ensure_ascii=False))
    for test in resultats["tests"]:
        print(f"[{test['statut']}] {test['identifiant']} — {test['objectif']}")

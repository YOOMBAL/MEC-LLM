"""
mec_induction.py — VERSION V25
==============================
Induction de REGLES CANDIDATES a partir d'observations.

Principes intransgressables
---------------------------
1. Une regle candidate n'est JAMAIS une connaissance validee.
   Statuts : HYPOTHESE | A_VERIFIER | PARTIELLE | REFUTEE | INSUFFISANT.
2. Aucune transformation automatique en regle utilisable :
   seule une validation humaine explicite (valider_regle_candidate) le permet.
3. Une coïncidence n'est pas une regularite : on exige un seuil de support
   et une classe candidate specifique.
4. Les contre-exemples sont recherches activement, pas subis.
5. Les donnees insuffisantes produisent INSUFFISANT, jamais une regle.

Distinction epistemologique
--------------------------
  OBSERVATION : fait acquis (souvent un individu possede une propriete)
  HYPOTHESE   : regle candidate non validee
  DEDUCTION   : application d'une regle validee
  REFUTATION  : une candidate mise en defaut par un contre-exemple
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Iterable, Optional

from mec_memoire import TypeConnaissance
from mec_raisonnement import MoteurRaisonnement, Regle


def _maintenant() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Observation:
    """Une observation brute (jamais une regle)."""
    sujet: str
    relation: str
    objet: str
    origine: str = "observation"
    meta: dict[str, Any] = field(default_factory=dict)

    def en_dict(self) -> dict[str, Any]:
        return {"sujet": self.sujet, "relation": self.relation,
                "objet": self.objet, "origine": self.origine, "meta": self.meta}


@dataclass
class RegleCandidate:
    """Regle candidate — jamais utilisable sans validation humaine."""
    id: str
    classe: str
    relation: str
    objet: str
    statut: str                       # HYPOTHESE | A_VERIFIER | PARTIELLE | REFUTEE | INSUFFISANT
    support: int
    couverture: int
    contre_exemples: list[str]
    precision: float
    rappel: float
    observations_positives: list[str]
    classe_ancetre_commune: bool
    justification: list[str] = field(default_factory=list)
    date_proposition: str = ""
    origine: str = "induction_v25"
    validation_humaine: Optional[dict[str, Any]] = None
    refutations: list[dict[str, Any]] = field(default_factory=list)

    def en_dict(self) -> dict[str, Any]:
        return {
            "id": self.id, "classe": self.classe, "relation": self.relation,
            "objet": self.objet, "statut": self.statut, "support": self.support,
            "couverture": self.couverture,
            "contre_exemples": self.contre_exemples,
            "precision": round(self.precision, 4),
            "rappel": round(self.rappel, 4),
            "observations_positives": self.observations_positives,
            "classe_ancetre_commune": self.classe_ancetre_commune,
            "justification": self.justification,
            "date_proposition": self.date_proposition,
            "origine": self.origine,
            "validation_humaine": self.validation_humaine,
            "refutations": self.refutations,
        }


class Inducteur:
    """
    Propose des regles candidates a partir d'observations,
    les teste, cherche des contre-exemples, mesure les erreurs.
    """

    def __init__(self, moteur, seuil_support: int = 3) -> None:
        self.moteur = moteur
        self.raisonnement: MoteurRaisonnement = moteur.raisonnement
        self.memoire = moteur.memoire
        self.seuil_support = seuil_support
        self.candidates: dict[str, RegleCandidate] = {}
        self._compteur = 0
        self._journal: list[dict[str, Any]] = []

    # ------------------------- outils -------------------------------

    def _journaliser(self, action: str, details: dict[str, Any]) -> None:
        entree = {"date": _maintenant(), "action": action}
        entree.update(details)
        self._journal.append(entree)

    def _appartient(self, sujet: str, classe: str) -> bool:
        preuve = self.raisonnement.verifier(sujet, "est_un", classe)
        return preuve.statut in ("ACQUIS", "DEDUIT")

    def _possede(self, sujet: str, propriete: str) -> bool:
        preuve = self.raisonnement.verifier(sujet, "possede_propriete", propriete)
        return preuve.statut in ("ACQUIS", "DEDUIT")

    def _nie(self, sujet: str, propriete: str) -> bool:
        for f in self.memoire.tous():
            if (f.sujet == sujet and f.objet == propriete
                    and f.relation == "ne_possede_pas_propriete"
                    and f.statut != "REJETE"):
                return True
        return False

    def _plus_specifiques(self, ancetres_communs: Iterable[str]) -> list[str]:
        """Ancetres communs maximaux (personne n'en est un descendant)."""
        communs = list(dict.fromkeys(ancetres_communs))
        maximaux: list[str] = []
        for a in communs:
            plus_haut = False
            for b in communs:
                if b == a:
                    continue
                if a in self.raisonnement.ancetres(b):
                    plus_haut = True
                    break
            if not plus_haut:
                maximaux.append(a)
        return maximaux

    # ------------------------- observations -------------------------

    def enregistrer_observations(self, observations: list[Observation],
                                 origine: str = "observation"
                                 ) -> list[dict[str, Any]]:
        """Enregistre les observations comme faits ACQUIS (jamais DEDUIT)."""
        resultats = []
        for obs in observations:
            try:
                fait = self.memoire.enregistrer(
                    sujet=obs.sujet, relation=obs.relation, objet=obs.objet,
                    origine=obs.origine or origine,
                    type=TypeConnaissance.ACQUIS.value,
                    meta={"observation": obs.en_dict()},
                )
                resultats.append({"id": fait.id, "ok": True})
            except Exception as exc:
                resultats.append({"sujet": obs.sujet, "ok": False,
                                  "erreur": repr(exc)})
        self._journaliser("OBSERVATIONS_ENREGISTREES",
                          {"nombre": len(observations),
                           "resultats": resultats})
        return resultats

    # ------------------------- induction ----------------------------

    def proposer(self, observations: list[Observation],
                 origine: str = "induction_v25") -> list[RegleCandidate]:
        """
        Propose des regles candidates expliquant les observations positives.
        Ne propose RIEN si les observations sont insuffisantes.
        """
        self.enregistrer_observations(observations, origine=origine)

        # regrouper les positives par (relation, propriete)
        groupes: dict[tuple[str, str], list[str]] = {}
        for obs in observations:
            if obs.relation == "possede_propriete":
                groupes.setdefault(("possede_propriete", obs.objet),
                                   []).append(obs.sujet)

        candidates: list[RegleCandidate] = []
        for (relation, propriete), sujets in sorted(groupes.items()):
            candidat = self._evaluer_groupe(relation, propriete, sujets,
                                            observations, origine=origine)
            if candidat is not None:
                candidates.append(candidat)

        # regrouper aussi les observations est_un pour proposer des candidats
        # de type "tout K est_un C" (regularite hierarchique)
        groupes_est_un: dict[str, list[str]] = {}
        for obs in observations:
            if obs.relation == "est_un":
                groupes_est_un.setdefault(obs.objet, []).append(obs.sujet)
        for classe, sujets in sorted(groupes_est_un.items()):
            candidat = self._evaluer_groupe_est_un(classe, sujets,
                                                   origine=origine)
            if candidat is not None:
                candidates.append(candidat)

        for candidat in candidates:
            self.candidates[candidat.id] = candidat
        self._journaliser("PROPOSITIONS",
                          {"candidates": [c.id for c in candidates],
                           "statuts": {c.id: c.statut for c in candidates}})
        return candidates

    def _evaluer_groupe(self, relation: str, propriete: str,
                        sujets: list[str],
                        observations: list[Observation],
                        origine: str) -> Optional[RegleCandidate]:
        """Evalue la candidate 'tout <classe> possede <propriete>'."""
        self._compteur += 1
        identifiant = f"CAND_{self._compteur:03d}"
        uniques = list(dict.fromkeys(sujets))
        # Le support compte TOUTES les observations pertinentes :
        # les positives ET les negatives (les contre-exemples sont des donnees).
        negatifs = [o.sujet for o in observations
                    if o.relation == "ne_possede_pas_propriete"
                    and o.objet == propriete]
        support = len(set(uniques) | set(negatifs))
        justification: list[str] = []

        # --- support insuffisant ---
        if support < self.seuil_support:
            return RegleCandidate(
                id=identifiant, classe="(aucune)", relation=relation,
                objet=propriete, statut="INSUFFISANT", support=support,
                couverture=0, contre_exemples=[], precision=0.0, rappel=0.0,
                observations_positives=uniques,
                classe_ancetre_commune=False,
                justification=[f"support {support} < seuil {self.seuil_support}"],
                date_proposition=_maintenant(), origine=origine,
            )

        # --- ancetre commun le plus specifique ---
        ancetres_sujets = [set(self.raisonnement.ancetres(s))
                           for s in uniques]
        communs = set.intersection(*ancetres_sujets) if ancetres_sujets else set()
        if not communs:
            return RegleCandidate(
                id=identifiant, classe="(aucune)", relation=relation,
                objet=propriete, statut="INSUFFISANT", support=support,
                couverture=0, contre_exemples=[], precision=0.0, rappel=0.0,
                observations_positives=uniques, classe_ancetre_commune=False,
                justification=["aucun ancetre commun aux sujets observes"],
                date_proposition=_maintenant(), origine=origine,
            )

        maximaux = self._plus_specifiques(communs)
        classe = maximaux[0]
        justification.append(f"classe candidate: {classe}")
        justification.append(f"ancetre commun: {sorted(communs)}")

        # --- couverture et contre-exemples ---
        # Un sujet ne compte qu'UNE fois : un sujet qui possede ET nie la
        # propriete est un contre-exemple (contradictoire), jamais une
        # couverture. (Correction du double comptage initial.)
        membres_positifs: list[str] = []
        contre_exemples: list[str] = []
        for s in uniques:
            if not self._appartient(s, classe):
                continue
            positif = self._possede(s, propriete)
            negatif = self._nie(s, propriete)
            if negatif:
                contre_exemples.append(s)
            elif positif:
                membres_positifs.append(s)
        # contre-exemples additionnels : membres connus de la classe qui nient
        for f in self.memoire.tous():
            if f.relation == "ne_possede_pas_propriete" and f.objet == propriete:
                if (self._appartient(f.sujet, classe)
                        and f.sujet not in contre_exemples):
                    contre_exemples.append(f.sujet)

        couverture = len(membres_positifs)
        denominateur = couverture + len(contre_exemples)
        precision = couverture / denominateur if denominateur else 0.0
        rappel = couverture / support if support else 0.0

        if contre_exemples:
            statut = "REFUTEE" if precision <= 0 else "PARTIELLE"
        else:
            statut = "HYPOTHESE"

        # --- specificite minimale : refuser une classe trop haute ---
        profondeur = len(self.raisonnement.ancetres(classe)) if communs else 0
        if profondeur == 0 and len(maximaux) == 1:
            statut = "A_VERIFIER"
            justification.append(
                "classe candidate a profondeur 0 : specificite insuffisante"
            )

        justification.append(f"couverture={couverture}, "
                             f"contre_exemples={len(contre_exemples)}, "
                             f"precision={precision:.2f}")

        return RegleCandidate(
            id=identifiant, classe=classe, relation=relation, objet=propriete,
            statut=statut, support=support, couverture=couverture,
            contre_exemples=contre_exemples, precision=precision,
            rappel=rappel, observations_positives=uniques,
            classe_ancetre_commune=True, justification=justification,
            date_proposition=_maintenant(), origine=origine,
        )

    def _evaluer_groupe_est_un(self, classe: str, sujets: list[str],
                               origine: str) -> Optional[RegleCandidate]:
        """Evalue 'tout <classe> est_un <super_classe>'."""
        self._compteur += 1
        identifiant = f"CAND_{self._compteur:03d}"
        uniques = list(dict.fromkeys(sujets))
        support = len(uniques)
        if support < self.seuil_support:
            return RegleCandidate(
                id=identifiant, classe=classe, relation="est_un",
                objet="(inconnu)", statut="INSUFFISANT", support=support,
                couverture=0, contre_exemples=[], precision=0.0, rappel=0.0,
                observations_positives=uniques, classe_ancetre_commune=False,
                justification=[f"support {support} < seuil {self.seuil_support}"],
                date_proposition=_maintenant(), origine=origine,
            )
        ancetres = [set(self.raisonnement.ancetres(s)) for s in uniques]
        communs = set.intersection(*ancetres) if ancetres else set()
        if not communs:
            return RegleCandidate(
                id=identifiant, classe=classe, relation="est_un",
                objet="(inconnu)", statut="INSUFFISANT", support=support,
                couverture=0, contre_exemples=[], precision=0.0, rappel=0.0,
                observations_positives=uniques, classe_ancetre_commune=False,
                justification=["aucun ancetre commun"],
                date_proposition=_maintenant(), origine=origine,
            )
        cible = self._plus_specifiques(communs)[0]
        couverture = sum(1 for s in uniques if self._appartient(s, cible))
        contre = [s for s in uniques
                  if not self._appartient(s, cible)]
        precision = (couverture - len(contre)) / couverture if couverture else 0.0
        return RegleCandidate(
            id=identifiant, classe=classe, relation="est_un", objet=cible,
            statut=("HYPOTHESE" if not contre else "PARTIELLE"),
            support=support, couverture=couverture,
            contre_exemples=contre, precision=precision,
            rappel=couverture / support if support else 0.0,
            observations_positives=uniques, classe_ancetre_commune=True,
            justification=[f"classe={classe} est_un {cible}"],
            date_proposition=_maintenant(), origine=origine,
        )

    # ------------------------- test sur donnees nouvelles -----------

    def tester(self, candidat_id: str, observations_test: list[Observation],
               origine: str = "test") -> dict[str, Any]:
        """
        V25.1 — Teste une candidate sur des observations jamais utilisees
        SANS contaminer la memoire d'apprentissage.
        Les verites de reference restent hors de la memoire et sont comparees
        aux predictions apres generation de celles-ci.
        """
        candidat = self.candidates[candidat_id]

        resultat = {
            "candidat": candidat_id, "statut": candidat.statut,
            "classe": candidat.classe, "objet": candidat.objet,
            "predictions": [], "erreurs": [], "faux_positifs": [],
            "faux_negatifs": [], "metriques": {},
            "memoire_modifiee": False,
        }
        vrais_positifs = 0
        vrais_negatifs = 0
        for obs in observations_test:
            if obs.objet != candidat.objet:
                continue
            if obs.relation not in ("possede_propriete", "ne_possede_pas_propriete"):
                continue
            # 1) Prediction basee uniquement sur l'etat d'apprentissage actuel
            predit = self._appartient(obs.sujet, candidat.classe)
            # 2) Revelation de la verite de reference (jamais ecrite en memoire)
            positif_reel = (obs.relation == "possede_propriete")
            resultat["predictions"].append(
                {"sujet": obs.sujet, "predit": predit, "reel": positif_reel})
            if predit and positif_reel:
                vrais_positifs += 1
            elif predit and not positif_reel:
                resultat["faux_positifs"].append(obs.sujet)
            elif (not predit) and positif_reel:
                resultat["faux_negatifs"].append(obs.sujet)
            else:
                vrais_negatifs += 1
        total = len(resultat["predictions"])
        resultat["metriques"] = {
            "predictions": total,
            "vrais_positifs": vrais_positifs,
            "vrais_negatifs": vrais_negatifs,
            "faux_positifs": len(resultat["faux_positifs"]),
            "faux_negatifs": len(resultat["faux_negatifs"]),
            "precision_test": (vrais_positifs / (vrais_positifs
                               + len(resultat["faux_positifs"]))
                               if (vrais_positifs
                                   + len(resultat["faux_positifs"])) else 0.0),
        }
        self._journaliser("TEST_CANDIDATE", {"candidat": candidat_id,
                                             "origine": origine,
                                             "memoire_modifiee": False,
                                             "metriques": resultat["metriques"]})
        return resultat

    # ------------------------- validation humaine -------------------

    def valider(self, candidat_id: str, decideur: str,
                decision: str = "VALIDE") -> dict[str, Any]:
        """
        Transformation en regle utilisable UNIQUEMENT sur decision humaine.
        decision : 'VALIDE' | 'REJETEE' | 'MAIN_A_VERIFIER'
        """
        if candidat_id not in self.candidates:
            raise ValueError(f"candidate inconnue: {candidat_id}")
        if decision not in ("VALIDE", "REJETEE", "MAIN_A_VERIFIER"):
            raise ValueError(f"decision inconnue: {decision}")
        candidat = self.candidates[candidat_id]
        enregistrement = {
            "candidat": candidat_id, "decideur": decideur,
            "decision": decision, "date": _maintenant(),
        }
        candidat.validation_humaine = enregistrement
        if decision == "VALIDE":
            regle = self.raisonnement.enregistrer_regle(
                candidat.classe, candidat.relation, candidat.objet,
                origine=f"validation_humaine:{decideur}",
                meta={"candidate": candidat.en_dict()},
            )
            enregistrement["regle_creée"] = regle.id
            self._journaliser("CANDIDATE_VALIDEE", enregistrement)
        else:
            enregistrement["statut_final"] = ("REFUTEE" if decision == "REJETEE"
                                              else "A_VERIFIER")
            candidat.statut = enregistrement["statut_final"]
            self._journaliser("CANDIDATE_NON_VALIDEE", enregistrement)
        return enregistrement

    # ------------------------- divers -------------------------------

    def journal(self) -> list[dict[str, Any]]:
        return list(self._journal)

    def statistiques(self) -> dict[str, Any]:
        statuts: dict[str, int] = {}
        for c in self.candidates.values():
            statuts[c.statut] = statuts.get(c.statut, 0) + 1
        return {
            "candidates": len(self.candidates),
            "par_statut": statuts,
            "seuil_support": self.seuil_support,
        }

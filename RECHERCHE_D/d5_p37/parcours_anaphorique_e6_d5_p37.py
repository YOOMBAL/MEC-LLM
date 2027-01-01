# -*- coding: utf-8 -*-
"""D5-P37 — parcours intégré de deux pronoms résolus vers un arbitrage E6.

Chaîne : antécédents explicites P35 -> observations P17 via P36 -> faits
structurés C12 -> ancrage P19 -> évaluation P17 et proposition humaine E6 P18.
Aucun label humain n'est créé automatiquement.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys

_ROOT = Path(__file__).resolve().parents[1]
for _dossier in ("d5_p15", "d5_p16", "d5_p17", "d5_p18", "d5_p19", "d5_p35", "d5_p36", "d5_p37", "d5_p38", "d5_p40", "d5_p42", "d5_p43", "d5_p45", "d5_p46", "d5_p47", "d5_p48", "d5_p49", "d5_p50", "d5_p51", "d5_p52", "d5_p53", "d5_p54", "d5_p55"):
    _chemin = str(_ROOT / _dossier)
    if _chemin not in sys.path:
        sys.path.insert(0, _chemin)
_C12 = Path(__file__).resolve().parents[2] / "C12_EXPERIMENTAL"
_ESPACE = Path(__file__).resolve().parents[2] / "ESPACE_EXP_E"
for _chemin in (_C12, _ESPACE):
    if str(_chemin) not in sys.path:
        sys.path.insert(0, str(_chemin))

from integration_cognitive_c12 import ComprehensionSituation
from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, EntreeVerbeP22, tokeniser
from resolution_pronom_objet_p35 import (
    ContexteAnaphoriqueP35, ResultatResolutionP35,
)
from resolution_pronom_compose_p40 import EntreeParticipePasseP40, resoudre_pronom_objet_p40
from pronoms_indirects_lui_leur_p45 import EntreeVerbeDativeP45
from passe_compose_pronom_indirect_p47 import EntreeParticipeDativeP47
from double_clitique_cod_coi_p48 import (
    ResultatDoublePronomP48, ResultatObservationP48,
    est_double_clitique_p48,
    resoudre_double_clitique_agent_patient_destinataire_p48,
    convertir_double_clitique_p48_en_observation_p17,
)
from negation_double_clitique_p49 import (
    est_double_clitique_negatif_p49,
    resoudre_double_clitique_negatif_p49,
)
from double_clitique_passe_compose_p50 import (
    est_double_clitique_passe_compose_p50,
    resoudre_double_clitique_passe_compose_p50,
)
from negation_double_clitique_passe_compose_p51 import (
    est_double_clitique_negatif_passe_compose_p51,
    resoudre_double_clitique_negatif_passe_compose_p51,
)
from accords_cod_pluriel_double_clitique_p52 import EntreeAccordDoubleP52
from negation_cod_pluriel_double_clitique_p53 import (
    resoudre_negation_double_clitique_cod_pluriel_passe_compose_p53,
)
from complement_datif_nominal_p54 import (
    ResultatDativeExpliciteP54, ResultatObservationDativeP54,
    est_construction_dative_explicite_p54,
    resoudre_complement_datif_nominal_p54,
    convertir_dative_explicite_p54_en_observation_p17,
)
from complement_datif_contracte_p55 import (
    est_construction_dative_contractee_p55,
    resoudre_complement_datif_contracte_p55,
)
from pont_pronom_observation_p17_d5_p36 import (
    RequeteObservationP36, ResultatObservationP36,
    convertir_resolution_p35_en_observation_p17,
)
from ancrage_c12_relations_d5_p19 import (
    ResultatAncrageP19, orchestrer_avec_ancrage_C12,
)


class ErreurParcoursAnaphoriqueP37(ValueError):
    """Contrat du parcours pronominal C12/P17/E6 violé."""


@dataclass(frozen=True)
class RequeteParcoursP37:
    situation_id: str
    phrase_source: str
    phrase_cible: str
    contexte_source: ContexteAnaphoriqueP35
    contexte_cible: ContexteAnaphoriqueP35
    domaine_source: str
    domaine_cible: str
    observation_source_id: str
    observation_cible_id: str
    preuve_source_id: str
    preuve_cible_id: str
    localisateur_source: str
    localisateur_cible: str
    justification_ancrage: str
    contexte_observation_source: tuple[str, ...] = ()
    contexte_observation_cible: tuple[str, ...] = ()
    contexte_patient_source: ContexteAnaphoriqueP35 | None = None
    contexte_destinataire_source: ContexteAnaphoriqueP35 | None = None
    contexte_patient_cible: ContexteAnaphoriqueP35 | None = None
    contexte_destinataire_cible: ContexteAnaphoriqueP35 | None = None

    def __post_init__(self):
        requis = (
            self.situation_id, self.phrase_source, self.phrase_cible,
            self.domaine_source, self.domaine_cible,
            self.observation_source_id, self.observation_cible_id,
            self.preuve_source_id, self.preuve_cible_id,
            self.localisateur_source, self.localisateur_cible,
            self.justification_ancrage,
        )
        if any(not isinstance(x, str) or not x.strip() for x in requis):
            raise ErreurParcoursAnaphoriqueP37("champs_obligatoires_absents")
        if self.domaine_source == self.domaine_cible:
            raise ErreurParcoursAnaphoriqueP37(
                "un_transfert_interdomaines_exige_deux_domaines_distincts"
            )
        if self.observation_source_id == self.observation_cible_id:
            raise ErreurParcoursAnaphoriqueP37(
                "identifiants_observation_source_cible_doivent_etre_distincts"
            )
        if not isinstance(self.contexte_source, ContexteAnaphoriqueP35):
            raise ErreurParcoursAnaphoriqueP37("contexte_source_P35_requis")
        if not isinstance(self.contexte_cible, ContexteAnaphoriqueP35):
            raise ErreurParcoursAnaphoriqueP37("contexte_cible_P35_requis")
        for nom_patient, nom_dest in (
            ("contexte_patient_source", "contexte_destinataire_source"),
            ("contexte_patient_cible", "contexte_destinataire_cible"),
        ):
            patient = getattr(self, nom_patient)
            destinataire = getattr(self, nom_dest)
            if (patient is None) != (destinataire is None):
                raise ErreurParcoursAnaphoriqueP37(
                    "les_contextes_patient_et_destinataire_doubles_doivent_etre_fournis_ensemble"
                )
            if patient is not None and (
                not isinstance(patient, ContexteAnaphoriqueP35)
                or not isinstance(destinataire, ContexteAnaphoriqueP35)
            ):
                raise ErreurParcoursAnaphoriqueP37(
                    "contextes_patient_destinataire_P35_invalides"
                )


@dataclass(frozen=True)
class ResultatParcoursP37:
    statut: str
    resolution_source: ResultatResolutionP35 | ResultatDoublePronomP48 | ResultatDativeExpliciteP54
    resolution_cible: ResultatResolutionP35 | ResultatDoublePronomP48 | ResultatDativeExpliciteP54
    observation_source: ResultatObservationP36 | ResultatObservationP48 | ResultatObservationDativeP54 | None
    observation_cible: ResultatObservationP36 | ResultatObservationP48 | ResultatObservationDativeP54 | None
    situation_c12: ComprehensionSituation | None
    ancrage_p19: ResultatAncrageP19 | None
    proposition_e6_id: str | None
    raisons: tuple[str, ...]


def _resoudre_phrase_p37(
    phrase,
    contexte_simple,
    contexte_patient,
    contexte_destinataire,
    lexique_entites,
    lexique_verbes,
    lexique_participes_passe_compose,
    lexique_verbes_datifs_p45,
    lexique_participes_datifs_p47,
    declarations_accord_double_p52=(),
):
    """Route les contractions P55, les GN non contractés P54, puis les clitiques."""
    if est_construction_dative_contractee_p55(
        phrase, lexique_verbes, lexique_verbes_datifs_p45
    ):
        return resoudre_complement_datif_contracte_p55(
            phrase, lexique_entites, lexique_verbes, lexique_verbes_datifs_p45,
        )
    if est_construction_dative_explicite_p54(
        phrase, lexique_verbes, lexique_verbes_datifs_p45
    ):
        return resoudre_complement_datif_nominal_p54(
            phrase, lexique_entites, lexique_verbes, lexique_verbes_datifs_p45,
        )
    if est_double_clitique_negatif_passe_compose_p51(phrase):
        try:
            jetons_p53 = tokeniser(phrase)
        except (TypeError, ValueError):
            jetons_p53 = ()
        if (
            declarations_accord_double_p52
            and len(jetons_p53) >= 6
            and jetons_p53[-5].normalise == "les"
        ):
            if contexte_patient is None or contexte_destinataire is None:
                return ResultatDoublePronomP48(
                    "INDETERMINE", None, None, None, None, None, None, None,
                    phrase,
                    ("deux_contextes_dedies_patient_et_destinataire_requis_pour_P53",),
                )
            return resoudre_negation_double_clitique_cod_pluriel_passe_compose_p53(
                phrase, contexte_patient, contexte_destinataire,
                lexique_entites, lexique_verbes, lexique_verbes_datifs_p45,
                declarations_accord_double_p52,
            )
        if contexte_patient is None or contexte_destinataire is None:
            return ResultatDoublePronomP48(
                "INDETERMINE", None, None, None, None, None, None, None,
                phrase,
                ("deux_contextes_dedies_patient_et_destinataire_requis_pour_P51",),
            )
        return resoudre_double_clitique_negatif_passe_compose_p51(
            phrase, contexte_patient, contexte_destinataire,
            lexique_entites, lexique_verbes,
            lexique_participes_passe_compose,
            lexique_verbes_datifs_p45, lexique_participes_datifs_p47,
        )
    if est_double_clitique_passe_compose_p50(phrase):
        if contexte_patient is None or contexte_destinataire is None:
            return ResultatDoublePronomP48(
                "INDETERMINE", None, None, None, None, None, None, None,
                phrase,
                ("deux_contextes_dedies_patient_et_destinataire_requis_pour_P50",),
            )
        return resoudre_double_clitique_passe_compose_p50(
            phrase, contexte_patient, contexte_destinataire,
            lexique_entites, lexique_verbes,
            lexique_participes_passe_compose,
            lexique_verbes_datifs_p45, lexique_participes_datifs_p47,
        )
    if est_double_clitique_negatif_p49(phrase):
        if contexte_patient is None or contexte_destinataire is None:
            return ResultatDoublePronomP48(
                "INDETERMINE", None, None, None, None, None, None, None,
                phrase,
                ("deux_contextes_dedies_patient_et_destinataire_requis_pour_P49",),
            )
        return resoudre_double_clitique_negatif_p49(
            phrase, contexte_patient, contexte_destinataire,
            lexique_entites, lexique_verbes, lexique_verbes_datifs_p45,
        )
    if est_double_clitique_p48(phrase):
        if contexte_patient is None or contexte_destinataire is None:
            return ResultatDoublePronomP48(
                "INDETERMINE", None, None, None, None, None, None, None,
                phrase,
                ("deux_contextes_dedies_patient_et_destinataire_requis_pour_P48",),
            )
        return resoudre_double_clitique_agent_patient_destinataire_p48(
            phrase, contexte_patient, contexte_destinataire,
            lexique_entites, lexique_verbes, lexique_verbes_datifs_p45,
        )
    return resoudre_pronom_objet_p40(
        phrase, contexte_simple, lexique_entites, lexique_verbes,
        lexique_participes_passe_compose, lexique_verbes_datifs_p45,
        lexique_participes_datifs_p47,
    )


def _convertir_observation_p37(resolution, requete):
    provenance = RequeteObservationP36(
        requete.identifiant_observation, requete.domaine,
        requete.preuve_id, requete.localisateur, requete.contexte,
    )
    if isinstance(resolution, ResultatDativeExpliciteP54):
        return convertir_dative_explicite_p54_en_observation_p17(
            resolution, provenance
        )
    if isinstance(resolution, ResultatDoublePronomP48):
        return convertir_double_clitique_p48_en_observation_p17(
            resolution, provenance
        )
    return convertir_resolution_p35_en_observation_p17(resolution, provenance)


def lancer_parcours_anaphorique_vers_e6(
    e1,
    e6,
    e7,
    moteur_c12,
    requete: RequeteParcoursP37,
    lexique_entites: dict[str, EntreeEntiteP22],
    lexique_verbes: tuple[EntreeVerbeP22, ...],
    lexique_participes_passe_compose: tuple[EntreeParticipePasseP40, ...] = (),
    lexique_verbes_datifs_p45: tuple[EntreeVerbeDativeP45, ...] = (),
    lexique_participes_datifs_p47: tuple[EntreeParticipeDativeP47, ...] = (),
    declarations_accord_double_p52: tuple[EntreeAccordDoubleP52, ...] = (),
    *,
    seuil: float = 0.62,
    marge_minimale: float = 0.12,
) -> ResultatParcoursP37:
    """Traite deux phrases à clitiques objets puis soumet un arbitrage humain.

    Toute ambiguïté, absence d'antécédent ou incompatibilité lexicale bloque la
    chaîne avant E6. Les deux observations doivent être candidates P17 sourcées.
    """
    if getattr(e7, "memoire", None) is not e1:
        raise ErreurParcoursAnaphoriqueP37("E7_et_E1_non_partages")
    if getattr(e6, "_memoire", None) is not e1:
        raise ErreurParcoursAnaphoriqueP37("E6_et_E1_non_partages")
    if getattr(moteur_c12, "_memoire", None) is not e1:
        raise ErreurParcoursAnaphoriqueP37("C12_et_E1_non_partages")
    if getattr(moteur_c12, "_e6", None) is not e6:
        raise ErreurParcoursAnaphoriqueP37("C12_et_E6_non_partages")
    if getattr(moteur_c12, "_e7", None) is not e7:
        raise ErreurParcoursAnaphoriqueP37("C12_et_E7_non_partages")
    if not isinstance(requete, RequeteParcoursP37):
        raise ErreurParcoursAnaphoriqueP37("RequeteParcoursP37_requise")

    resolution_source = _resoudre_phrase_p37(
        requete.phrase_source, requete.contexte_source,
        requete.contexte_patient_source, requete.contexte_destinataire_source,
        lexique_entites, lexique_verbes, lexique_participes_passe_compose,
        lexique_verbes_datifs_p45, lexique_participes_datifs_p47,
        declarations_accord_double_p52,
    )
    if resolution_source.statut != "CANDIDAT_A_VALIDER":
        resolution_cible = _resoudre_phrase_p37(
            requete.phrase_cible, requete.contexte_cible,
            requete.contexte_patient_cible, requete.contexte_destinataire_cible,
            lexique_entites, lexique_verbes, lexique_participes_passe_compose,
            lexique_verbes_datifs_p45, lexique_participes_datifs_p47,
            declarations_accord_double_p52,
        )
        return ResultatParcoursP37(
            resolution_source.statut, resolution_source, resolution_cible,
            None, None, None, None, None,
            ("phrase_source_non_resolue", "aucune_proposition_E6_creee"),
        )

    resolution_cible = _resoudre_phrase_p37(
        requete.phrase_cible, requete.contexte_cible,
        requete.contexte_patient_cible, requete.contexte_destinataire_cible,
        lexique_entites, lexique_verbes, lexique_participes_passe_compose,
        lexique_verbes_datifs_p45, lexique_participes_datifs_p47,
        declarations_accord_double_p52,
    )
    if resolution_cible.statut != "CANDIDAT_A_VALIDER":
        return ResultatParcoursP37(
            resolution_cible.statut, resolution_source, resolution_cible,
            None, None, None, None, None,
            ("phrase_cible_non_resolue", "aucune_proposition_E6_creee"),
        )

    observation_source = _convertir_observation_p37(
        resolution_source,
        RequeteObservationP36(
            requete.observation_source_id, requete.domaine_source,
            requete.preuve_source_id, requete.localisateur_source,
            requete.contexte_observation_source,
        ),
    )
    observation_cible = _convertir_observation_p37(
        resolution_cible,
        RequeteObservationP36(
            requete.observation_cible_id, requete.domaine_cible,
            requete.preuve_cible_id, requete.localisateur_cible,
            requete.contexte_observation_cible,
        ),
    )
    if (
        observation_source.statut != "CANDIDAT_A_VALIDER"
        or observation_source.observation is None
    ):
        return ResultatParcoursP37(
            observation_source.statut, resolution_source, resolution_cible,
            observation_source, observation_cible, None, None, None,
            ("observation_source_P17_non_resolue", "aucune_proposition_E6_creee"),
        )
    if (
        observation_cible.statut != "CANDIDAT_A_VALIDER"
        or observation_cible.observation is None
    ):
        return ResultatParcoursP37(
            observation_cible.statut, resolution_source, resolution_cible,
            observation_source, observation_cible, None, None, None,
            ("observation_cible_P17_non_resolue", "aucune_proposition_E6_creee"),
        )

    source_prop = resolution_source.proposition
    cible_prop = resolution_cible.proposition
    fragment_source = (
        f"FAIT: {source_prop.predicat}("
        + ",".join(a.identifiant for a in source_prop.arguments)
        + ")"
    )
    fragment_cible = (
        f"FAIT: {cible_prop.predicat}("
        + ",".join(a.identifiant for a in cible_prop.arguments)
        + ")"
    )
    texte_situation = "\n".join((
        f"OBJET: transfert anaphorique {requete.domaine_source} vers {requete.domaine_cible}",
        fragment_source,
        fragment_cible,
        f"PROPRIETE: polarite_source={source_prop.polarite}",
        f"PROPRIETE: polarite_cible={cible_prop.polarite}",
        "QUESTION: les deux relations peuvent-elles être rapprochées ?",
    ))
    situation = ComprehensionSituation(requete.situation_id, texte_situation)
    ancrage = {
        "fragment_source": fragment_source,
        "fragment_cible": fragment_cible,
        "justification": requete.justification_ancrage,
    }
    resultat_p19 = orchestrer_avec_ancrage_C12(
        e1, e6, e7, moteur_c12, situation,
        observation_source.observation,
        observation_cible.observation,
        ancrage,
        seuil=seuil, marge_minimale=marge_minimale, cycle="D5-P37",
    )
    orchestration = resultat_p19.orchestration_p18
    did = (
        orchestration.proposition_e6_id
        if orchestration is not None else None
    )
    if resultat_p19.statut_ancrage != "OK":
        return ResultatParcoursP37(
            resultat_p19.statut_ancrage,
            resolution_source, resolution_cible,
            observation_source, observation_cible,
            situation, resultat_p19, None,
            resultat_p19.raisons,
        )
    if orchestration is None or did is None:
        return ResultatParcoursP37(
            "REFUS_STRUCTUREL_P17",
            resolution_source, resolution_cible,
            observation_source, observation_cible,
            situation, resultat_p19, None,
            ("P17_a_refuse_la_comparaison_structurelle", "aucune_proposition_E6_creee"),
        )
    return ResultatParcoursP37(
        "PROPOSITION_E6_CREEE",
        resolution_source, resolution_cible,
        observation_source, observation_cible,
        situation, resultat_p19, did,
        (
            "deux_pronoms_resolus_par_antecedents_explicites",
            "observations_P17_creees_sans_persistance_automatique",
            "preuves_des_antécédents_conservees",
            "faits_C12_construits_depuis_les_identites_resolues",
            "ancrage_P19_verifie",
            "arbitrage_humain_E6_requis",
            "aucun_label_P17_ni_fait_valide_automatiquement",
        ),
    )

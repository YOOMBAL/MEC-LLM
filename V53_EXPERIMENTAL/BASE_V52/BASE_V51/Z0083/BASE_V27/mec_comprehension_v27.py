"""
mec_comprehension_v27.py — MEC-LLM V27 : Compréhension étendue et incertitude
==============================================================================
Combine :
  - normalisation de paraphrases (mec_paraphrases_v27) ;
  - résolution de coréférence (mec_contexte_v27) ;
  - désambiguïsation contextuelle (mec_sens_contextuel_v27) ;
  - extracteur de base V26 (BASE_V26/mec_comprehension_v26).

Distingue explicitement :
  REUSSI, AMBIGU, INCONNU/INSUFFISANT.
"""
from __future__ import annotations

import os
import sys
from typing import Any

DOSSIER = os.path.dirname(os.path.abspath(__file__))
BASE_V26 = os.path.join(DOSSIER, "BASE_V26")
if BASE_V26 not in sys.path:
    sys.path.insert(0, BASE_V26)

from mec_comprehension_v26 import analyser_phrase_fr  # noqa: E402
from mec_contexte_v27 import ContexteDiscoursV27  # noqa: E402
from mec_paraphrases_v27 import normaliser_paraphrase  # noqa: E402
from mec_sens_contextuel_v27 import LEXIQUE_POLYSEMIQUE, desambiguiser  # noqa: E402


class CompreneurV27:
    """Pipeline expérimental de compréhension contextuelle en français."""

    def __init__(self) -> None:
        self.contexte = ContexteDiscoursV27()

    def traiter_texte(self, phrases: list[str]) -> list[dict[str, Any]]:
        """Traite une séquence de phrases en conservant le contexte et les preuves."""
        sorties: list[dict[str, Any]] = []
        for phrase in phrases:
            # 1) Résolution de coréférence si pronom en tête
            res_cor = self.contexte.resoudre_phrase(phrase)
            if res_cor["statut"] == "AMBIGU":
                sorties.append({
                    "phrase": phrase,
                    "statut": "AMBIGU",
                    "raison": "coréférence ambiguë",
                    "details_coreference": res_cor,
                })
                continue

            effective = res_cor["phrase_resolue"]

            # 2) Analyse de base V26 (négations, causes, implications, est_un)
            analyse = analyser_phrase_fr(effective)
            regle = "ANALYSE_V26"

            # 3) Paraphrases étendues (appartient à, est celle de, détient...)
            para = normaliser_paraphrase(effective)
            if para["reconnu"] and (analyse["inconnu"] or para["regle"] != "PARAPHRASE_POSSESSION_DIRECTE"):
                analyse["sujet"] = para["sujet"]
                analyse["relation"] = para["relation"]
                analyse["objet"] = para["objet"]
                analyse["inconnu"] = False
                regle = para["regle"]

            # 4) Polysémie contextuelle si un mot polysémique est présent
            sens_trouves: dict[str, dict[str, Any]] = {}
            for mot in LEXIQUE_POLYSEMIQUE:
                if mot in effective.lower():
                    sens_trouves[mot] = desambiguiser(mot, effective)

            # Mise à jour du contexte avec les entités extraites
            if analyse.get("sujet"):
                self.contexte.enregistrer_entite(analyse["sujet"], role="sujet")
            if analyse.get("objet"):
                self.contexte.enregistrer_entite(analyse["objet"], role="objet")

            statut = "INSUFFISANT" if analyse["inconnu"] else "REUSSI"
            sorties.append({
                "phrase": phrase,
                "phrase_resolue": effective,
                "statut": statut,
                "regle": regle,
                "extraction": analyse,
                "coreference": res_cor,
                "polysemie": sens_trouves,
            })
        return sorties

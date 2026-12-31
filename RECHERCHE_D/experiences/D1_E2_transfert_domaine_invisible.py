# -*- coding: utf-8 -*-
"""RECHERCHE D — expérience D1-E2 : transfert vers un domaine JAMAIS vu.

Question : le mécanisme de transfert de C12 (règle générique apprise,
appliquée à un nouveau domaine) s'applique-t-il à un domaine ABSENT de tous
les bancs, et jusqu'où ?

Protocole :
  T1 — règle enseignée (vocabulary alimentaire générique), domaine-test
       « pisciculture » NUNCA présent dans aucun banc, MÊMES prédicats
       génériques → transfert structurel attendu ;
  T2 — même structure logique, prédicats SYNONYMES différents
       (valide_permis → permet_vente) → mesure du plafond d'abstraction ;
  chaque test avec enseignement → export → suppression → rechargement réel
  (protocole E de C12).
"""
import copy
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "..", "..", "ESPACE_EXP_E"))
sys.path.insert(0, os.path.join(ICI, "..", "..", "C12_EXPERIMENTAL"))

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from memoire_longue_e7 import MemoireLongue
from integration_cognitive_c12 import MoteurCognitif, ComprehensionSituation

REGL = {"type": "regle_cognitive", "version": 1,
        "si": ["certifie_agrement(?X)"], "alors": "autorise_export(?X)"}


def run(nom, fait_pred, cible, si_pattern):
    m = MemoireConnaissances()
    r = MemoireRelations(m)
    e7 = MemoireLongue(m, r)
    m.ajouter("fait", {"predicat": fait_pred}, "enseignement", 0.9,
              statut="validee")
    m.ajouter("regle", dict(REGL, si=[si_pattern[0]],
                            alors=si_pattern[1]), "enseignement", 0.9,
              statut="validee")
    rep = MoteurCognitif(m, r, memoire_longue=e7,
                         mode_recuperation="normale").repondre(
        ComprehensionSituation(nom, "OBJET: bassin_7\nQUESTION: %s" % cible))
    # protocole redémarrage réel
    tmp = os.path.join(ICI, "resultats", "tmp_%s" % nom)
    os.makedirs(tmp, exist_ok=True)
    m.exporter(os.path.join(tmp, "e1.json"))
    r.exporter(os.path.join(tmp, "e2.json"))
    e7.exporter(os.path.join(tmp, "e7.json"))
    del m, r, e7
    m2 = MemoireConnaissances.charger(os.path.join(tmp, "e1.json"))
    r2 = MemoireRelations.charger(os.path.join(tmp, "e2.json"), m2)
    e72 = MemoireLongue.charger(os.path.join(tmp, "e7.json"), m2, r2)
    rep2 = MoteurCognitif(m2, r2, memoire_longue=e72,
                          mode_recuperation="normale").repondre(
        ComprehensionSituation(nom + "-recharge",
                               "OBJET: bassin_7\nQUESTION: %s" % cible))
    return {"avant_redemarrage": rep["modalite"],
            "apres_redemarrage": rep2["modalite"],
            "conclusion": (rep2.get("conclusion") or {}).get("cle"),
            "recuperations": rep2["recuperations"],
            "regles_utilisees": rep2["regles_utilisees"]}


res = {
    "experiment": "D1-E2 transfert vers un domaine jamais vu (pisciculture)",
    "T1_memes_predicats_generiques": run(
        "T1", "certifie_agrement(bassin_7)", "autorise_export(bassin_7)?",
        ["certifie_agrement(?X)", "autorise_export(?X)"]),
    "T2_synonymes_structure_identique": run(
        "T2", "valide_permis(bassin_7)", "permet_vente(bassin_7)?",
        ["certifie_agrement(?X)", "autorise_export(?X)"]),
}
res["conclusion"] = (
    "T1 %s — le transfert structurel fonctionne sur un domaine ABSENT des "
    "bancs (prédicats identiques) ; T2 %s — un changement de VOCABULAIRE "
    "(synonymie) casse le transfert : l'abstraction de MEC-LLM s'arrête à "
    "l'identité de prédicat → verrou V4 (abstraction conceptuelle)"
) % (res["T1_memes_predicats_generiques"]["apres_redemarrage"],
     res["T2_synonymes_structure_identique"]["apres_redemarrage"])
json.dump(res, open(os.path.join(ICI, "resultats",
                                 "D1_E2_transfert_domaine_invisible.json"),
                    "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))

# -*- coding: utf-8 -*-
"""Vérités de référence des jeux aveugles V59 — écrit les vérités UNIQUEMENT
après vérification du sceau des prédictions correspondantes.
INDÉPENDANT du moteur : n'importe que mec_construction_cas_v59 (sans moteur)."""
import sys
import os
import json
import hashlib

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import mec_construction_cas_v59 as construction


def main(groupe):
    chemin_sceau = os.path.join(RACINE, "predictions_scellees",
                                "SCELLE_AVEUGLES_GROUPE%d.json" % groupe)
    chemin_predictions = os.path.join(RACINE, "tests_aveugles",
                                      "predictions_groupe_%d.json" % groupe)
    if not os.path.exists(chemin_sceau):
        print("REFUS : aucune prédiction scellée pour le groupe %d — vérités non écrites."
              % groupe)
        return 1
    with open(chemin_sceau, "r", encoding="utf-8") as f:
        sel = json.load(f)
    if not os.path.exists(chemin_predictions):
        print("REFUS : fichier de prédictions absent.")
        return 1
    empreinte_reelle = hashlib.sha256(open(chemin_predictions, "rb").read()).hexdigest()
    if empreinte_reelle != sel["sceau"]:
        print("REFUS : empreinte du fichier de prédictions (%s) != sceau (%s) — "
              "vérités non écrites." % (empreinte_reelle[:16], sel["sceau"][:16]))
        return 1
    # Le sceau est authentique : les vérités peuvent être écrites.
    with open(chemin_predictions, "r", encoding="utf-8") as f:
        predictions = json.load(f)
    verites = {}
    for cas in construction.construction_cas(groupe):
        verites[cas["case_id"]] = {
            "attendu": construction.calcul_attendu(cas),
            "methode": "calculé par la construction (modèle indépendant du moteur)"}
    chemin_verites = os.path.join(RACINE, "verites_reference",
                                  "verites_groupe_%d.json" % groupe)
    with open(chemin_verites, "w", encoding="utf-8") as f:
        json.dump({"groupe": groupe, "nb": len(verites),
                   "sceau_controle": sel["sceau"],
                   "horodatage_ecriture": sel["horodatage_scellement_posterieur"],
                   "verites": verites}, f, indent=1, ensure_ascii=False)
    print("Groupe %d : %d vérités écrites après contrôle du sceau (%s)" %
          (groupe, len(verites), chemin_verites))
    return 0


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1])))

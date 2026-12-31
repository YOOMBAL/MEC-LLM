# -*- coding: utf-8 -*-
"""Générateur des jeux aveugles V59 — écrit les cas SANS vérités.
INDÉPENDANT du moteur : n'importe que mec_construction_cas_v60 (sans moteur).
Doit être exécuté APRÈS le gel du code."""
import sys
import os
import json
import hashlib

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import mec_construction_cas_v60 as construction


def main(groupe):
    cas = construction.construction_cas(groupe)
    assert len(cas) == 50, "le groupe %d doit contenir 50 cas" % groupe
    chemin = os.path.join(RACINE, "tests_aveugles", "cases_groupe_%d.json" % groupe)
    # SÉCURITÉ : les vérités ne sont JAMAIS écrites dans ce fichier.
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump({"groupe": groupe, "nb_cas": len(cas),
                   "garde": "aucune vérité incluse ; vérités écrites seulement "
                            "après scellement par mec_verites_aveugles_v60.py",
                   "cas": cas}, f, indent=1, ensure_ascii=False)
    empreinte = hashlib.sha256(open(chemin, "rb").read()).hexdigest()
    print("Groupe %d : %d cas écrits (%s) empreinte=%s" %
          (groupe, len(cas), chemin, empreinte[:16]))
    return 0


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1])))

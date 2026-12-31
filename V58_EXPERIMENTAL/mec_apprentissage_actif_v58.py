"""
M05 — mec_apprentissage_actif_v58.py
Sélection active de l'observation la plus informative sous budget égal.
"""
from __future__ import annotations

from mec_conception_experiences_v58 import choisir_point_discriminant


def comparer_actif_passif(fn_reelle, fn_hyp_a, fn_hyp_b, candidats_x: list[float]) -> dict:
    # Stratégie active : choisit le x qui sépare le plus fn_hyp_a et fn_hyp_b
    choix = choisir_point_discriminant(fn_hyp_a, fn_hyp_b, candidats_x)
    x_act = choix["x_choisi"]
    obs_act = fn_reelle(x_act)
    ecart_act_a = abs(fn_hyp_a(x_act) - obs_act)
    ecart_act_b = abs(fn_hyp_b(x_act) - obs_act)
    actif_discrimine = abs(ecart_act_a - ecart_act_b) > 0

    # Stratégie passive : premier point de la liste
    x_pas = candidats_x[0]
    obs_pas = fn_reelle(x_pas)
    ecart_pas_a = abs(fn_hyp_a(x_pas) - obs_pas)
    ecart_pas_b = abs(fn_hyp_b(x_pas) - obs_pas)
    passif_discrimine = abs(ecart_pas_a - ecart_pas_b) > 0

    return {
        "x_actif": x_act,
        "actif_discrimine": actif_discrimine,
        "x_passif": x_pas,
        "passif_discrimine": passif_discrimine,
    }

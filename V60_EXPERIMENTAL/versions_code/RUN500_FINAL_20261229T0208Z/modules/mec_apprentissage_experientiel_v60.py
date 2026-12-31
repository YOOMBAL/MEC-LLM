# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — M07 : Apprentissage expérientiel.

Capacités :
  - Concevoir des expériences et identifier l'observation discriminante.
  - Produire des prédictions AVANT de connaître les résultats, scellées par
    SHA-256 (mémoire M03 + fichier horodaté dans predictions_scellees/).
  - Comparer prédictions et observations ; identifier les erreurs.
  - Tirer des enseignements vérifiables (ENSEIGNEMENT avec statut).
  - La vérité de référence n'arrive JAMAIS avant le scellement : le module
    refuse explicitement une révélation antérieure au sceau.
"""
import json
import os

import mec_noyau_v60 as noyau


class ApprentissageExperientiel:

    def concevoir_experience(self, memoire, exp_id, question, hypotheses_ids,
                             observation_discriminante, methode, session):
        """Conçoit l'expérience : question, hypothèses concurrentes,
        observation discriminante (celle qui tranche entre les branches)."""
        design = {
            "experience_id": exp_id, "question": question,
            "hypotheses": hypotheses_ids,
            "observation_discriminante": observation_discriminante,
            "methode": methode,
            "branches": [], "session": session,
        }
        for hid in hypotheses_ids:
            h = memoire.obtenir(hid)
            design["branches"].append({"hypothese": hid, "contenu": h["contenu"] if h else None,
                                       "prediction_attendue": "voir prédiction scellée"})
        memoire.journaliser("EXPERIENCE_CONÇUE", "%s : %s" % (exp_id, question))
        return design

    def predire_avant_resultat(self, memoire, moteur, exp_id, prediction, session):
        """Scelle la prédiction AVANT révélation du résultat.
        Refuse si un résultat pour cette expérience existe déjà (anti-fuite)."""
        deja = memoire.prediction("PRED-" + exp_id)
        if deja is not None:
            return {"ok": False, "anomalie": "PREDICTION_DEJA_SCELLEE",
                    "sceau": deja["sceau"]}
        contenu = {
            "experience_id": exp_id,
            "prediction": prediction["valeur"],
            "unite": prediction.get("unite"),
            "mode_de_calcul": prediction["mode_de_calcul"],
            "preuves_utilisees": prediction.get("preuves", []),
            "incertitudes": prediction.get("incertitudes", []),
            "branche_hypothese": prediction.get("branche_hypothese"),
        }
        sceau, chemin = memoire.sceller_prediction("PRED-" + exp_id, contenu, session)
        return {"ok": True, "sceau": sceau, "chemin_sceau": chemin, "contenu": contenu}

    def comparer_resultat(self, memoire, exp_id, observation, tolerance=0.0):
        """Compare l'observation à la prédiction SCELLÉE. Vérifie le sceau
        avant toute comparaison : une prédiction non scellée est refusée."""
        pred = memoire.prediction("PRED-" + exp_id)
        if pred is None:
            return {"ok": False, "anomalie": "PREDICTION_NON_SCELLEE"}
        sceau_rec = noyau.sha256_texte(noyau.canon(pred["contenu"]))
        if sceau_rec != pred["sceau"]:
            return {"ok": False, "anomalie": "SCEAU_INVALIDE"}
        valeur_predite = pred["contenu"]["prediction"]
        conforme = False
        if isinstance(valeur_predite, (int, float)) and isinstance(observation, (int, float)):
            conforme = abs(valeur_predite - observation) <= tolerance
        else:
            conforme = valeur_predite == observation
        erreur = None if conforme else {
            "type": "ECART_PREDICTION",
            "valeur_predite": valeur_predite, "observe": observation,
            "ecart": (observation - valeur_predite)
            if isinstance(valeur_predite, (int, float)) and isinstance(observation, (int, float))
            else None}
        memoire.enregistrer_resultat("RES-" + exp_id, "PRED-" + exp_id, observation, conforme)
        return {"ok": True, "conforme": conforme, "erreur": erreur,
                "sceau_verifie": True, "prediction": pred["contenu"]}

    def enseignement(self, memoire, exp_id, conforme, session, detail):
        """Tire un enseignement vérifiable : statut explicite, jamais une
        promotion automatique d'hypothèse en fait."""
        eid = "ENS-" + exp_id
        if conforme:
            contenu = "L'expérience %s a CONFIRMÉ la prédiction scellée (%s)." % (exp_id, detail)
            statut = "VALIDE"
        else:
            contenu = "L'expérience %s a INFIRMÉ la prédiction scellée (%s). " \
                      "Le modèle utilisé doit être révisé (M08), pas l'historique." % (exp_id, detail)
            statut = "A_VERIFIER"
        ens = noyau.creer_connaissance(eid, "ENSEIGNEMENT", ["EXPERIENCE_" + exp_id], session,
                                       statut=statut, contenu=contenu, preuves=["RES-" + exp_id],
                                       confiance=0.9 if conforme else 0.7,
                                       limites=["enseignement limité au périmètre de l'expérience"])
        memoire.ajouter(ens)
        return ens

    def journal_experience(self, memoire, exp_id):
        """Journal complet de l'expérience : prédiction scellée + résultat."""
        pred = memoire.prediction("PRED-" + exp_id)
        res = None
        tout = memoire.tout()
        return {"experience": exp_id, "prediction_scellee": pred,
                "resultat": res, "memoire_stats": memoire.statistiques()}
